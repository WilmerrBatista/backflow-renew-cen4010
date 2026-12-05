# Backflow Renew

Backflow Renew is a local CEN4010 final-project prototype by Wilmer Batista. It turns a plain-text renewal notice into a human-reviewed job and retains evidence through testing, utility acceptance, and billing closeout.

The implemented workflow is:

`Notice draft -> human approval -> Reviewed -> Scheduled -> Ready -> Tested -> Submitted -> Accepted -> Closed`

A failed test moves the job to `Needs retest`. A passing retest is required before submission. Every test attempt remains in the record. Utility submission and utility acceptance are separate events.

The readiness revision was submitted in Canvas on December 5 at 5:54 PM. A later documentation update records one attributed written review, including its provenance and AI draft reuse. Earlier submissions remain preserved. It does not claim that every deferred A2 feature is now built.

## Start the prototype

Requirements: Python 3.11 or later. The application server, database, and test suite use only Python's standard library. There are no pip or npm packages to install.

```powershell
git clone --branch readiness-review https://github.com/WilmerrBatista/backflow-renew-cen4010.git
cd backflow-renew-cen4010
python server.py --seed
```

Open **http://127.0.0.1:8765**. On Windows you can also double-click `Start Backflow Renew.cmd` after installing Python. The launcher prints any errors and leaves them visible.

`--seed` adds three fictional examples only when the database contains no jobs or drafts. It never resets an existing database. To use a separate demonstration database:

```powershell
python server.py --seed --db data/second-demo.sqlite3 --port 8766
```

Stop the server with Ctrl+C. SQLite persists records in `data/backflow.sqlite3`. Back up the database only after stopping the server so its SQLite WAL journal is fully checkpointed.

## AI extraction

AI is optional for entering a job, and real for the AI extraction path. Install [Ollama](https://ollama.com/download), start its local service, and install a supported model:

```powershell
ollama pull qwen3-vl:8b
ollama serve
```

The default model is `qwen3-vl:8b`. An already-running Ollama service does not need a second `serve` command. The model is a separate download and needs suitable memory and disk space. It is not bundled in this repository.

To use another installed model, set `BACKFLOW_MODEL` before starting the server:

```powershell
$env:BACKFLOW_MODEL = "your-installed-model-tag"
python server.py --seed
```

The adapter calls only `http://127.0.0.1:11434`. It requests five fields as structured JSON and requires each retained value to occur within a supporting source quote. Unsupported suggestions become blank fields with warnings. This text check does not establish semantic correctness. The reviewer must compare all values with the original notice.

If the model is absent, unavailable, or returns invalid JSON, the AI endpoint reports an error. **Enter fields manually** remains available. Manual entry is labeled `manual` and is never represented as AI extraction. No API key or cloud account is required.

## Demonstration

1. Choose **Notice intake**, then **Load sample notice**.
2. Choose **Suggest fields with AI**. Review the five candidates and their source quotes. Alternatively choose **Enter fields manually** and enter them from the source.
3. Enter a reviewer name, confirm comparison with the source, and approve. A duplicate assembly ID and due date is rejected.
4. Schedule a tester and gauge. Open **Office checklists** and create a checklist for that utility if none exists. Record credential and calibration references with valid dates, complete the current checklist and confirm source review. Only a passing readiness check makes the job **Ready**. Record a failure, reschedule, repeat readiness and record a passing retest. Both attempts retain their own evidence.
5. Record a utility submission receipt. Record a separate utility acceptance reference.
6. Record an invoice reference, payment evidence, and a next due date later than the current due date. Close the renewal.
7. Download the closeout summary and inspect the audit history. Reload the browser to verify persistence.

Use the clearly fictional notices in `samples/`. Existing sample renewals can be advanced without using AI. To repeat notice approval in the same database, change both the source assembly ID and its reviewed value, or use a separate database. Do not pretend the duplicate is a different renewal without changing the source.

## Architecture

The implementation adapts the course's **Case and Workflow Intelligence** architecture for the queue, state store, guarded workflow, workbench, due-date indicators, and outcome/audit record. The intake implements part of **Document Intelligence** through source registration, AI candidates, evidence quotes, and human approval. The prototype does not implement autonomous workflow planning or a GenAI report-generation service.

- `public/`: accessible browser UI, safe text rendering, filtering, intake and evidence forms.
- `backflow/http.py`: bounded JSON API and static serving, loopback Host/origin checks.
- `backflow/domain.py`: application service, workflow guards, SQLite persistence and append-only audit events.
- `backflow/readiness.py`: pure date, identity, evidence and office-checklist rules.
- `backflow/ai.py`: local model adapter and source-evidence validation.
- `tests/`: domain, HTTP and model-output failure tests.
- `docs/`: final report, UML source and rendered diagrams, traceability, validation and AI assistance record.

The UI has no direct database access. A model response cannot approve a notice or change a job state. Server-side rules require evidence, enforce duplicate prevention and reject stale versions. SQLite transactions store each transition together with its audit event.

## Tests and recorded evidence

```powershell
python -m unittest discover -s tests -v
```

The automated suite runs without Ollama or network access. It uses test adapters for success and failure paths. Actual model extraction is evaluated separately in the recorded validation evidence. The current 35-test run is retained in `docs/readiness-validation-results.json`; the original 24-test record remains historical. See `docs/validation.md` for the observed environment, outcomes and limits. Test counts and synthetic examples are not a production accuracy estimate or a stakeholder usability study.

## Scope and limits

This is a single-operator synthetic-data prototype that binds to loopback. Actor names are audit labels, not authenticated identities. Do not expose this server to a network or use real customer data.

Implemented: plain-text notice intake, review and rejection, source-linked AI candidates, duplicate detection, persistent jobs, guarded state transitions, test/retest history, separate utility acceptance, billing and next-date evidence, version checks, audit trail, queue filters, deterministic closeout summaries, recorded tester/gauge readiness, immutable office-checklist versions and change-triggered rechecks.

Deferred from Assignment 2: production authentication and roles, external credential/calibration verification, report-file versioning, OCR/PDF ingestion, utility APIs, payment processing, automated reminders, multi-company tenancy, formal backup recovery, role enforcement, production monitoring and broader stakeholder/usability evaluation. Dates, references and payment assertions require human verification. A record of a reference does not prove the external event occurred.

The student must review the written report and running prototype and be able to explain the code and diagrams before submission. Most initial code, documentation, diagrams and agent-run tests were created with Codex assistance. See `docs/ai-assistance.md` for the contribution and review record.

## Project materials

Revised December 5, 2026 against the supplied Assignment 1/2 reports, canonical architecture guide and grading criteria. The report now includes exact canonical-role views, all 20 original-requirement dispositions and a spreadsheet/configure/custom comparison. The readiness revision adds A2 FR-03 checks. The original November 24 evidence remains unchanged and is distinguished from the new December 5 tests and browser observations.

- `docs/Backflow_Renew_Final_Report.pdf`: implemented solution design and validation evidence.
- `docs/diagrams/`: editable PlantUML sources plus SVG and PNG exports.
- `docs/a2-disposition.md`: status, remaining acceptance gaps and rationale for every original FR and NFR.
- `docs/DEMO_GUIDE.md`: normal and exception demonstration paths, file responsibilities and student review prompts.
- `docs/SUBMISSION_CHECKLIST.md`: final handoff checks and links.
- `CONTRIBUTING.md`: how to propose changes and run checks.
- `LICENSE`: MIT license for this repository's original code and documentation. Model software and weights have their own licenses.

The prototype is demonstrated locally. A running local application is not a publicly hosted production service.

## Verified submission format

The [live final-project instructions](https://docs.google.com/document/d/1ebZ1NEFpfzSrfttllNwwwBEoKR1Xn9xQQelDL-CLuzA/edit), checked with the FAU account on December 5, explicitly exclude slide presentations. Submit the written report PDF, which contains the GitHub link and documented local run path. Slide artifacts from an earlier preparation draft are excluded from this package. Canvas accepts PDF/MP4 and directs submission as a PDF. The repository is public so the instructor can open the report link without an invitation. Reliable local run instructions provide prototype access; a localhost link alone does not give another computer access to the running server.

## Written stakeholder review

One returned PDF/source review is recorded in `docs/stakeholder-review.md`. The student reports the named reviewer personally confirmed the answers after AI sample overlap was raised. The record discloses that reuse and distinguishes document/source review from hands-on usability testing. The respondent identifies exception handling and flexible billing as gaps and does not endorse deployment. Application code and dated test evidence are unchanged.
