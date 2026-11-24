"""Application service and SQLite repository for renewal workflows.

No AI call changes a job. Human approval creates a reviewed renewal and
explicit guarded commands move it through test, acceptance and billing.
"""

from __future__ import annotations

from contextlib import contextmanager
from datetime import date, datetime, timezone
import json
from pathlib import Path
import sqlite3
import uuid

FIELDS = ("property_name", "address", "utility", "assembly_id", "due_date")
STATES = ("Reviewed", "Scheduled", "Needs retest", "Tested", "Submitted", "Accepted", "Closed")


class APIError(Exception):
    def __init__(self, status: int, code: str, message: str):
        super().__init__(message)
        self.status, self.code, self.message = status, code, message


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def required_text(body, key, maximum=200):
    value = body.get(key)
    if not isinstance(value, str) or not value.strip() or len(value) > maximum:
        raise APIError(400, "VALIDATION_ERROR", f"{key} must be non-empty text of at most {maximum} characters.")
    # Keep line breaks only for notice bodies, not identifiers or audit names.
    value = value.strip()
    if maximum <= 200 and any(ord(c) < 32 for c in value):
        raise APIError(400, "VALIDATION_ERROR", f"{key} cannot contain control characters.")
    return value


def required_date(body, key):
    value = required_text(body, key, 10)
    try:
        parsed = date.fromisoformat(value)
        if parsed.isoformat() != value:
            raise ValueError()
    except ValueError:
        raise APIError(400, "VALIDATION_ERROR", f"{key} must be a valid YYYY-MM-DD date.") from None
    return value


class RenewalService:
    def __init__(self, path):
        self.path = str(path)
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        with self.connection() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS drafts (
                    id TEXT PRIMARY KEY, created_at TEXT NOT NULL, status TEXT NOT NULL,
                    payload TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS jobs (
                    id TEXT PRIMARY KEY, assembly_key TEXT NOT NULL, due_date TEXT NOT NULL,
                    status TEXT NOT NULL, version INTEGER NOT NULL, payload TEXT NOT NULL,
                    UNIQUE(assembly_key, due_date)
                );
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, job_id TEXT NOT NULL,
                    created_at TEXT NOT NULL, action TEXT NOT NULL, actor TEXT NOT NULL,
                    details TEXT NOT NULL, FOREIGN KEY(job_id) REFERENCES jobs(id)
                );
            """)

    @contextmanager
    def connection(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA journal_mode=WAL")
        try:
            with db:
                yield db
        finally:
            db.close()

    @staticmethod
    def _event(db, job_id, action, actor, details):
        db.execute("INSERT INTO events(job_id,created_at,action,actor,details) VALUES(?,?,?,?,?)",
                   (job_id, now(), action, actor, json.dumps(details)))

    @staticmethod
    def _read_job(db, job_id):
        row = db.execute("SELECT payload FROM jobs WHERE id=?", (job_id,)).fetchone()
        if not row:
            raise APIError(404, "NOT_FOUND", "Renewal job was not found.")
        job = json.loads(row["payload"])
        job["audit"] = [dict(event) for event in db.execute(
            "SELECT id,created_at,action,actor,details FROM events WHERE job_id=? ORDER BY id", (job_id,))]
        for event in job["audit"]:
            event["details"] = json.loads(event["details"])
        return job

    @staticmethod
    def _read_draft(db, draft_id):
        row = db.execute("SELECT payload FROM drafts WHERE id=?", (draft_id,)).fetchone()
        if not row:
            raise APIError(404, "NOT_FOUND", "Notice draft was not found.")
        return json.loads(row["payload"])

    def list_jobs(self):
        with self.connection() as db:
            ids = [r["id"] for r in db.execute("SELECT id FROM jobs ORDER BY due_date,id")]
            return [self._read_job(db, job_id) for job_id in ids]

    def get_job(self, job_id):
        with self.connection() as db:
            return self._read_job(db, job_id)

    def list_drafts(self):
        with self.connection() as db:
            return [json.loads(r["payload"]) for r in db.execute("SELECT payload FROM drafts ORDER BY created_at DESC,id DESC")]

    def create_draft(self, body, extraction=None):
        text = required_text(body, "text", 20000)
        filename = body.get("filename", "Pasted notice")
        if not isinstance(filename, str) or not filename.strip() or len(filename) > 200:
            raise APIError(400, "VALIDATION_ERROR", "filename must be text of at most 200 characters.")
        extraction = extraction or {"candidates": dict.fromkeys(FIELDS, ""),
            "field_evidence": dict.fromkeys(FIELDS, ""), "provider": "manual", "model": None,
            "warnings": ["Manual entry. No AI extraction was performed."]}
        draft = {"id": uuid.uuid4().hex, "filename": filename.strip(), "source_text": text,
                 **extraction, "status": "pending", "created_at": now()}
        with self.connection() as db:
            db.execute("INSERT INTO drafts VALUES(?,?,?,?)", (draft["id"], draft["created_at"], draft["status"], json.dumps(draft)))
        return draft

    def approve(self, draft_id, body):
        if body.get("reviewed") is not True:
            raise APIError(400, "REVIEW_REQUIRED", "Confirm that you reviewed every field against the original notice.")
        values = {key: required_text(body, key) for key in FIELDS if key != "due_date"}
        values["due_date"] = required_date(body, "due_date")
        reviewer = required_text(body, "reviewer", 80)
        with self.connection() as db:
            db.execute("BEGIN IMMEDIATE")
            draft = self._read_draft(db, draft_id)
            if draft["status"] != "pending":
                raise APIError(409, "DRAFT_ALREADY_REVIEWED", "This notice already has a review decision.")
            stamp = now()
            job = {"id": uuid.uuid4().hex, **values, "status": "Reviewed", "version": 1,
                   "created_at": stamp, "updated_at": stamp, "reviewer": reviewer,
                   "draft_id": draft_id, "test_attempts": [], "paid": False}
            try:
                db.execute("INSERT INTO jobs VALUES(?,?,?,?,?,?)", (job["id"], values["assembly_id"].casefold(),
                    values["due_date"], job["status"], 1, json.dumps(job)))
            except sqlite3.IntegrityError:
                raise APIError(409, "DUPLICATE_RENEWAL", "A renewal for this assembly and due date already exists.") from None
            corrections = {key: {"suggested": draft["candidates"].get(key, ""), "approved": values[key]}
                           for key in FIELDS if draft["candidates"].get(key, "") != values[key]}
            draft.update(status="approved", reviewer=reviewer, reviewed_at=stamp, job_id=job["id"])
            db.execute("UPDATE drafts SET status=?,payload=? WHERE id=?", (draft["status"], json.dumps(draft), draft_id))
            self._event(db, job["id"], "approve_notice", reviewer,
                        {"draft_id": draft_id, "provider": draft["provider"], "corrections": corrections})
            return self._read_job(db, job["id"]), draft

    def reject(self, draft_id, body):
        reviewer = required_text(body, "reviewer", 80)
        reason = required_text(body, "reason", 1000)
        with self.connection() as db:
            db.execute("BEGIN IMMEDIATE")
            draft = self._read_draft(db, draft_id)
            if draft["status"] != "pending":
                raise APIError(409, "DRAFT_ALREADY_REVIEWED", "This notice already has a review decision.")
            draft.update(status="rejected", reviewer=reviewer, reviewed_at=now(), rejection_reason=reason)
            db.execute("UPDATE drafts SET status=?,payload=? WHERE id=?", (draft["status"], json.dumps(draft), draft_id))
            return draft

    def transition(self, job_id, body):
        actor = required_text(body, "actor", 80)
        action = required_text(body, "action", 30)
        version = body.get("version")
        if type(version) is not int:
            raise APIError(400, "VALIDATION_ERROR", "version must be the current integer version.")
        with self.connection() as db:
            db.execute("BEGIN IMMEDIATE")
            job = self._read_job(db, job_id)
            if version != job["version"]:
                raise APIError(409, "VERSION_CONFLICT", "This job changed. Refresh before saving your action.")
            old = job["status"]
            allowed = {"schedule": ("Reviewed", "Needs retest"), "record_test": ("Scheduled",),
                       "submit": ("Tested",), "accept": ("Submitted",), "close": ("Accepted",)}
            if action not in allowed:
                raise APIError(400, "INVALID_ACTION", "Unknown workflow action.")
            if old not in allowed[action]:
                raise APIError(409, "INVALID_TRANSITION", f"Cannot {action.replace('_', ' ')} a job in {old} status.")
            if action == "schedule":
                changes = {"scheduled_date": required_date(body, "scheduled_date"),
                           "technician": required_text(body, "technician", 100)}
                if job["test_attempts"] and changes["scheduled_date"] < max(
                        attempt["tested_date"] for attempt in job["test_attempts"]):
                    raise APIError(400, "VALIDATION_ERROR", "A retest appointment cannot precede a recorded test attempt.")
                new = "Scheduled"
            elif action == "record_test":
                result = required_text(body, "result", 4).lower()
                if result not in ("pass", "fail"):
                    raise APIError(400, "VALIDATION_ERROR", "result must be pass or fail.")
                changes = {"tested_date": required_date(body, "tested_date"), "result": result,
                           "report_reference": required_text(body, "report_reference")}
                if changes["tested_date"] < job["scheduled_date"]:
                    raise APIError(400, "VALIDATION_ERROR", "tested_date cannot precede scheduled_date.")
                job["test_attempts"].append({**changes, "actor": actor, "technician": job["technician"], "recorded_at": now()})
                new = "Tested" if result == "pass" else "Needs retest"
            elif action == "submit":
                changes = {"utility_receipt": required_text(body, "utility_receipt")}
                new = "Submitted"
            elif action == "accept":
                changes = {"acceptance_reference": required_text(body, "acceptance_reference")}
                new = "Accepted"
            else:
                if body.get("paid") is not True:
                    raise APIError(400, "PAYMENT_REQUIRED", "Confirm recorded payment before closing the job.")
                changes = {"invoice_reference": required_text(body, "invoice_reference"),
                           "paid": True, "next_due_date": required_date(body, "next_due_date")}
                if changes["next_due_date"] <= job["due_date"]:
                    raise APIError(400, "VALIDATION_ERROR", "next_due_date must be later than the current due_date.")
                new = "Closed"
            job.pop("audit", None)
            job.update(changes, status=new, version=version + 1, updated_at=now())
            db.execute("UPDATE jobs SET status=?,version=?,payload=? WHERE id=? AND version=?",
                       (new, job["version"], json.dumps(job), job_id, version))
            self._event(db, job_id, action, actor, {"from": old, "to": new, **changes})
            return self._read_job(db, job_id)

    def summary(self, job_id):
        job = self.get_job(job_id)
        outstanding_by_state = {
            "Reviewed": ["Schedule a technician", "Record a passing test", "Record utility submission", "Record utility acceptance", "Record paid invoice and next due date"],
            "Scheduled": ["Record a passing test", "Record utility submission", "Record utility acceptance", "Record paid invoice and next due date"],
            "Needs retest": ["Schedule a retest after corrective work", "Record a passing test", "Record utility submission", "Record utility acceptance", "Record paid invoice and next due date"],
            "Tested": ["Record utility submission", "Record utility acceptance", "Record paid invoice and next due date"],
            "Submitted": ["Record utility acceptance", "Record paid invoice and next due date"],
            "Accepted": ["Record paid invoice and next due date"], "Closed": []}
        outstanding = outstanding_by_state[job["status"]]
        lines = ["Backflow Renew closeout summary", "Synthetic-data educational prototype",
                 f"Property: {job['property_name']}", f"Address: {job['address']}",
                 f"Utility: {job['utility']}", f"Assembly: {job['assembly_id']}",
                 f"Current due date: {job['due_date']}", f"Status: {job['status']}",
                 f"Notice reviewed by: {job['reviewer']}", f"Test attempts: {len(job['test_attempts'])}"]
        for attempt in job["test_attempts"]:
            lines.append(f"Test {attempt['tested_date']}: {attempt['result']}, report {attempt['report_reference']}")
        for key, label in (("utility_receipt", "Submission receipt"), ("acceptance_reference", "Utility acceptance"),
                           ("invoice_reference", "Invoice"), ("next_due_date", "Next due date")):
            lines.append(f"{label}: {job.get(key, 'Not recorded')}")
        lines.append(f"Payment recorded: {'Yes' if job.get('paid') else 'No'}")
        lines.append("Outstanding: " + ("; ".join(outstanding) if outstanding else "None in prototype workflow"))
        lines.append("Recorded references are user-entered evidence. No external utility, tester credential or payment system verification occurs.")
        return {"job": job, "summary_text": "\n".join(lines), "outstanding": outstanding, "audit": job["audit"]}

    def seed(self):
        # Explicit opt-in and idempotent: never reset or replace existing work.
        if self.list_jobs() or self.list_drafts():
            return []
        examples = [
            ("Cypress Court Demo", "120 Example Lane, Demo City, FL", "SYN-A100", "2026-12-15"),
            ("Harbor Offices Demo", "400 Sample Avenue, Demo City, FL", "SYN-B200", "2026-12-01"),
            ("Palmetto Plaza Demo", "88 Fictional Road, Demo City, FL", "SYN-C300", "2026-11-28")]
        jobs = []
        for name, address, assembly, due in examples:
            text = f"SYNTHETIC NOTICE\nProperty: {name}\nAddress: {address}\nUtility: Demo Water Authority\nAssembly ID: {assembly}\nDue date: {due}\n"
            draft = self.create_draft({"text": text, "filename": "Synthetic seed notice"})
            job, _ = self.approve(draft["id"], dict(reviewed=True, property_name=name, address=address,
                assembly_id=assembly, utility="Demo Water Authority", due_date=due, reviewer="Demo reviewer"))
            jobs.append(job)
        jobs[1] = self.transition(jobs[1]["id"], dict(version=1, action="schedule", actor="Demo reviewer",
            scheduled_date="2026-11-26", technician="Demo technician"))
        jobs[2] = self.transition(jobs[2]["id"], dict(version=1, action="schedule", actor="Demo reviewer",
            scheduled_date="2026-11-23", technician="Demo technician"))
        jobs[2] = self.transition(jobs[2]["id"], dict(version=2, action="record_test", actor="Demo technician",
            tested_date="2026-11-23", result="fail", report_reference="SYN-FAILED-TEST-01"))
        return jobs
