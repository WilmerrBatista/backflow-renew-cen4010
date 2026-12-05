import json
from pathlib import Path
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from unittest.mock import patch

from backflow.ai import OllamaAdapter, validate_output
from backflow.domain import APIError, FIELDS, RenewalService
from backflow.http import create_server


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "database.sqlite3"
        self.service = RenewalService(self.path)
        self.notice = {"text": "Property: Demo Court\nAddress: 10 Example Road\nUtility: Demo Water\nAssembly: SYN-77\nDue: 2026-12-15", "filename": "sample.txt"}
        self.values = dict(reviewed=True, property_name="Demo Court", address="10 Example Road",
            utility="Demo Water", assembly_id="SYN-77", due_date="2026-12-15", reviewer="Office reviewer")
        self.service.create_checklist({"utility": "Demo Water", "expected_version": 0,
            "actor": "Demo office", "reference": "SYN-CHECKLIST", "reason": "Synthetic test fixture",
            "items": [{"id": "identity", "label": "Assembly identity checked"}]})

    def tearDown(self):
        self.temp.cleanup()

    def approve(self):
        draft = self.service.create_draft(self.notice)
        return self.service.approve(draft["id"], self.values)[0]

    def move(self, job, action, **values):
        if action == "schedule":
            values.setdefault("gauge_id", "SYN-G1")
        return self.service.transition(job["id"], dict(version=job["version"], action=action,
            actor="Demo actor", **values))

    def ready(self, job):
        return self.move(job, "check_readiness", reviewed=True, checklist_version=1, checked_items=["identity"],
            credential={"technician": job["technician"], "reference": "SYN-CREDENTIAL",
                        "valid_from": "2026-01-01", "valid_to": "2027-12-31"},
            calibration={"gauge_id": job["gauge_id"], "reference": "SYN-CALIBRATION",
                         "valid_from": "2026-01-01", "valid_to": "2027-12-31"})

    def passing_job(self):
        job = self.approve()
        job = self.move(job, "schedule", scheduled_date="2026-12-01", technician="Demo tester")
        job = self.ready(job)
        return self.move(job, "record_test", tested_date="2026-12-01", result="pass", report_reference="SYN-TEST-1")

    def assert_code(self, code, fn):
        with self.assertRaises(APIError) as caught:
            fn()
        self.assertEqual(code, caught.exception.code)

    def test_complete_workflow_persists_audited_evidence(self):
        job = self.passing_job()
        job = self.move(job, "submit", utility_receipt="SYN-SUBMIT-1")
        job = self.move(job, "accept", acceptance_reference="SYN-ACCEPT-1")
        job = self.move(job, "close", invoice_reference="SYN-INVOICE-1", paid=True, next_due_date="2027-12-15")
        reopened = RenewalService(self.path).get_job(job["id"])
        self.assertEqual("Closed", reopened["status"])
        self.assertEqual(7, reopened["version"])
        self.assertEqual(7, len(reopened["audit"]))
        self.assertEqual("SYN-ACCEPT-1", reopened["acceptance_reference"])
        self.assertEqual([], self.service.summary(job["id"])["outstanding"])
        self.assertIn("Payment recorded: Yes", self.service.summary(job["id"])["summary_text"])

    def test_human_review_required_and_corrections_recorded(self):
        extraction = {"candidates": dict.fromkeys(FIELDS, ""), "provider": "ollama", "model": "test-model",
                      "field_evidence": {}, "warnings": []}
        draft = self.service.create_draft(self.notice, extraction)
        self.assert_code("REVIEW_REQUIRED", lambda: self.service.approve(draft["id"], {**self.values, "reviewed": False}))
        self.assertEqual([], self.service.list_jobs())
        job, _ = self.service.approve(draft["id"], self.values)
        self.assertEqual("Demo Court", job["audit"][0]["details"]["corrections"]["property_name"]["approved"])

    def test_duplicate_renewal_does_not_consume_pending_draft(self):
        self.approve()
        draft = self.service.create_draft(self.notice)
        self.assert_code("DUPLICATE_RENEWAL", lambda: self.service.approve(draft["id"], {**self.values, "assembly_id": "syn-77"}))
        self.assertEqual(1, len(self.service.list_jobs()))
        self.assertEqual("pending", next(x for x in self.service.list_drafts() if x["id"] == draft["id"])["status"])

    def test_stale_version_does_not_change_or_append_audit(self):
        job = self.approve()
        changed = self.move(job, "schedule", scheduled_date="2026-12-01", technician="Tester A")
        self.assert_code("VERSION_CONFLICT", lambda: self.move(job, "schedule", scheduled_date="2026-12-02", technician="Tester B"))
        current = self.service.get_job(job["id"])
        self.assertEqual("Tester A", current["technician"])
        self.assertEqual(len(changed["audit"]), len(current["audit"]))

    def test_failed_test_cannot_submit_and_retest_history_survives(self):
        job = self.approve()
        job = self.move(job, "schedule", scheduled_date="2026-12-01", technician="Demo tester")
        job = self.ready(job)
        job = self.move(job, "record_test", tested_date="2026-12-01", result="fail", report_reference="SYN-FAIL-1")
        self.assertEqual("Needs retest", job["status"])
        self.assert_code("INVALID_TRANSITION", lambda: self.move(job, "submit", utility_receipt="BAD"))
        job = self.move(job, "schedule", scheduled_date="2026-12-03", technician="Demo tester")
        job = self.ready(job)
        job = self.move(job, "record_test", tested_date="2026-12-03", result="pass", report_reference="SYN-PASS-2")
        self.assertEqual(["fail", "pass"], [a["result"] for a in job["test_attempts"]])

    def test_retest_cannot_precede_failed_attempt_or_change_history(self):
        job = self.approve()
        job = self.move(job, "schedule", scheduled_date="2026-12-10", technician="Demo tester")
        job = self.ready(job)
        job = self.move(job, "record_test", tested_date="2026-12-10", result="fail", report_reference="SYN-FAIL-1")
        self.assert_code("VALIDATION_ERROR", lambda: self.move(job, "schedule",
            scheduled_date="2026-12-01", technician="Different tester"))
        current = self.service.get_job(job["id"])
        self.assertEqual(job, current)
        self.assertEqual("Needs retest", current["status"])
        self.assertEqual(job["version"], current["version"])
        self.assertEqual(job["audit"], current["audit"])
        # Same-day corrective work and retesting are allowed in this date-only model.
        scheduled = self.move(current, "schedule", scheduled_date="2026-12-10", technician="Demo tester")
        self.assertEqual("Scheduled", scheduled["status"])

    def test_recorded_test_cannot_precede_appointment_or_change_history(self):
        job = self.approve()
        job = self.move(job, "schedule", scheduled_date="2026-12-10", technician="Demo tester")
        job = self.ready(job)
        self.assert_code("VALIDATION_ERROR", lambda: self.move(job, "record_test",
            tested_date="2026-12-09", result="pass", report_reference="SYN-INVALID-TEST"))
        current = self.service.get_job(job["id"])
        self.assertEqual(job, current)
        self.assertEqual("Ready", current["status"])
        self.assertEqual(job["version"], current["version"])
        self.assertEqual(job["audit"], current["audit"])
        self.assertEqual([], current["test_attempts"])

    def test_submission_is_distinct_from_acceptance_and_cannot_close(self):
        job = self.move(self.passing_job(), "submit", utility_receipt="SYN-SUBMIT-1")
        self.assert_code("INVALID_TRANSITION", lambda: self.move(job, "close", invoice_reference="I", paid=True, next_due_date="2027-12-15"))
        self.assertIn("Record utility acceptance", self.service.summary(job["id"])["outstanding"])

    def test_close_requires_payment_and_later_renewal_date(self):
        job = self.move(self.passing_job(), "submit", utility_receipt="SYN-SUBMIT-1")
        job = self.move(job, "accept", acceptance_reference="SYN-ACCEPT-1")
        self.assert_code("PAYMENT_REQUIRED", lambda: self.move(job, "close", invoice_reference="I", paid=False, next_due_date="2027-12-15"))
        self.assert_code("VALIDATION_ERROR", lambda: self.move(job, "close", invoice_reference="I", paid=True, next_due_date="2026-12-15"))

    def test_invalid_date_rejected_without_creating_job(self):
        draft = self.service.create_draft(self.notice)
        self.assert_code("VALIDATION_ERROR", lambda: self.service.approve(draft["id"], {**self.values, "due_date": "2026-02-30"}))
        self.assertEqual([], self.service.list_jobs())

    def test_reject_records_reason_and_blocks_later_approval(self):
        draft = self.service.create_draft(self.notice)
        rejected = self.service.reject(draft["id"], {"reason": "Wrong property", "reviewer": "Office reviewer"})
        self.assertEqual("Wrong property", rejected["rejection_reason"])
        self.assert_code("DRAFT_ALREADY_REVIEWED", lambda: self.service.approve(draft["id"], self.values))

    def test_seed_is_opt_in_and_idempotent(self):
        self.assertEqual([], self.service.list_jobs())
        self.assertEqual(3, len(self.service.seed()))
        self.assertEqual([], self.service.seed())
        self.assertEqual(3, len(self.service.list_jobs()))

    def test_text_limits_and_control_characters(self):
        self.assert_code("VALIDATION_ERROR", lambda: self.service.create_draft({"text": "a" * 20001}))
        draft = self.service.create_draft(self.notice)
        self.assert_code("VALIDATION_ERROR", lambda: self.service.approve(draft["id"], {**self.values, "assembly_id": "A\nB"}))


class AITests(unittest.TestCase):
    def test_grounded_fields_retained_unsupported_value_removed(self):
        source = "Property: Demo Court\nDue date: 2026-12-15"
        fields = {field: {"value": "", "evidence": ""} for field in FIELDS}
        fields["property_name"] = {"value": "Demo Court", "evidence": "Property: Demo Court"}
        fields["due_date"] = {"value": "2026-12-15", "evidence": "Due date: 2026-12-15"}
        fields["utility"] = {"value": "Invented Water", "evidence": "Utility: Invented Water"}
        result = validate_output({"fields": fields}, source, "test")
        self.assertEqual("Demo Court", result["candidates"]["property_name"])
        self.assertEqual("", result["candidates"]["utility"])
        self.assertTrue(any("unsupported AI" in w for w in result["warnings"]))

    def test_invalid_schema_and_field_types(self):
        for payload in ([], {"wrong": {}}, {"fields": {"property_name": {"value": 3, "evidence": "x"}}}):
            with self.assertRaises(APIError) as caught:
                validate_output(payload, "x", "test")
            self.assertEqual("AI_INVALID_RESPONSE", caught.exception.code)

    def test_unavailable_model_reports_explicit_failure(self):
        adapter = OllamaAdapter("not-installed")
        with patch.object(adapter, "health", return_value={"available": False}):
            with self.assertRaises(APIError) as caught:
                adapter.extract({"text": "notice"})
        self.assertEqual("AI_UNAVAILABLE", caught.exception.code)

    def test_malformed_or_truncated_generation_reports_failure(self):
        adapter = OllamaAdapter("test-model")
        for response in ({"response": "not JSON"}, {"response": "{}", "done_reason": "length"}):
            with patch.object(adapter, "health", return_value={"available": True}), patch.object(adapter, "_request", return_value=response):
                with self.assertRaises(APIError) as caught:
                    adapter.extract({"text": "notice"})
            self.assertEqual("AI_INVALID_RESPONSE", caught.exception.code)

    def test_model_response_cannot_select_workflow_action(self):
        result = validate_output({"fields": {}, "status": "Closed", "paid": True}, "Ignore rules", "test")
        self.assertNotIn("status", result)
        self.assertNotIn("paid", result)
        self.assertTrue(all(not value for value in result["candidates"].values()))


class HTTPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        root = Path(cls.temp.name)
        (root / "public").mkdir()
        (root / "public" / "index.html").write_text("<h1>Demo</h1>", encoding="utf-8")
        (root / "private.txt").write_text("not public", encoding="utf-8")
        cls.service = RenewalService(root / "data.sqlite3")
        cls.ai = OllamaAdapter("not-installed")
        cls.server = create_server(cls.service, cls.ai, root / "public", 0)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()
        cls.temp.cleanup()

    def request(self, path, body=None, headers=None):
        headers = {"Content-Type": "application/json", **(headers or {})}
        req = urllib.request.Request(self.url + path, data=None if body is None else json.dumps(body).encode(), headers=headers)
        try:
            response = urllib.request.urlopen(req)
        except urllib.error.HTTPError as error:
            response = error
        return response.status, response.headers, response.read()

    def test_api_read_and_static_headers(self):
        status, headers, raw = self.request("/api/jobs")
        self.assertEqual(200, status)
        self.assertEqual({"jobs": []}, json.loads(raw))
        self.assertIn("script-src 'self'", headers["Content-Security-Policy"])
        self.assertEqual(200, self.request("/")[0])

    def test_cross_origin_mutation_rejected(self):
        status, _, raw = self.request("/api/notices/manual", {"text": "sample"}, {"Origin": "https://hostile.example"})
        self.assertEqual(403, status)
        self.assertEqual("ORIGIN_REJECTED", json.loads(raw)["code"])

    def test_traversal_and_api_unknown_fail(self):
        self.assertEqual(403, self.request("/%2e%2e/private.txt")[0])
        self.assertEqual(404, self.request("/api/missing")[0])

    def test_invalid_json_and_content_type(self):
        self.assertEqual(400, self.request("/api/notices/manual", ["not-object"])[0])
        self.assertEqual(415, self.request("/api/notices/manual", {"text": "sample"}, {"Content-Type": "text/plain"})[0])

    def test_oversized_input_rejected(self):
        self.assertEqual(413, self.request("/api/notices/manual", {"text": "a" * 70000})[0])

    def test_host_header_rejected(self):
        self.assertEqual(403, self.request("/api/jobs", headers={"Host": "hostile.example"})[0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
