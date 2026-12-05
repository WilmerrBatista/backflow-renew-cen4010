# Local demonstration and student review

The course submission is a written PDF report plus the GitHub source. The live instructions exclude slide presentations. A recording may help the student organize evidence, but the instructions permit reliable local run instructions and do not make a slide deck a deliverable.

## Run the prototype

From the repository root with Python 3.11 or later:

```powershell
python server.py --seed
python -m unittest discover -s tests -v
```

Open http://127.0.0.1:8765. If that port is occupied, use a separate port and synthetic database:

```powershell
python server.py --seed --port 8766 --db data/rehearsal.sqlite3
```

The isolated readiness revision on this computer uses http://127.0.0.1:8768. The submitted baseline remains separate. `--seed` adds fictional examples only to an empty database and does not reset existing work.

AI intake additionally requires local Ollama with `qwen3-vl:8b` or another configured compatible model. The first December 5 cold request took 63.028 seconds. Start the model and try a synthetic notice before a timed demonstration. Manual entry remains available if the provider fails. The automated tests use mocked generation and do not require Ollama.

## Normal and exception paths

1. Load a sample notice and request candidate extraction. Compare all five values and source excerpts with the original text. Extraction creates a pending draft, with no new operational job.
2. Correct any inaccurate fields, enter a reviewer name, confirm review and approve. The first job status is **Reviewed**. Explain that approval creates a job; a separate readiness check is still required before testing.
3. Show duplicate prevention for an existing assembly/due-date pair. To demonstrate another fictional cycle, change the synthetic source assembly identifier and the reviewed value together, or use a fresh demonstration database.
4. Schedule the tester/date/gauge. Create an office checklist matching the job utility if needed. Enter credential/calibration identities, references and validity dates; check every current item and confirm comparison with sources. Demonstrate an expired credential blocking Ready, then correct the synthetic evidence and recheck. Record a failure, reschedule, repeat readiness and record a passing retest. Show that both attempts remain in history. Invalid backward dates are rejected.
5. Record a submission receipt. The job stays **Submitted** until a separate acceptance reference is entered. Submission alone cannot close the job.
6. After acceptance, demonstrate a missing-evidence closeout blocker. Supply an invoice reference, recorded payment and a next due date later than the current due date, then close the job.
7. Download the summary and inspect the source, attempt history, external references and events. These are entered records, not independent verification of a utility decision or payment.

## Explain the code in your own words

| Location | Responsibility and reason |
| --- | --- |
| `server.py` | Selects the local port/database, optionally seeds synthetic data and starts the loopback server. |
| `backflow/http.py` | Handles routes, JSON boundaries and local host/origin/path checks. It delegates business rules. |
| `backflow/domain.py` | Owns approval, unique cycles, state guards, persistence and deterministic summaries. One transaction retains a change with its event. |
| `backflow/readiness.py` | Evaluates recorded documents, inclusive dates and the current checklist without database or AI calls. |
| `backflow/ai.py` | Calls Ollama for five candidates and checks source quotes. The model has no workflow tools. |
| `public/` | Presents source review, the queue, evidence forms and summary export. Server rules remain authoritative. |
| `tests/` | Checks normal and denied paths in isolated databases. The real-model evaluation is a separate script and evidence record. |

Before submission, review the report and source yourself. Be able to explain the two canonical-role mappings, the sequence/state diagrams, the difference between Submitted and Accepted, stale-version HTTP 409, the candidate-review boundary, and the deferred A2 requirements. Codex assistance does not establish that this student review happened.

## Evidence limits

The report and raw records distinguish November 24 tests/model/browser observations, the December 5 regression rerun, and one later real-model rehearsal check. No stakeholder interview, operating saving, role-based production security or complete original A2 acceptance is claimed. Keep these limits in any written explanation or demonstration.

## Checklist-change demonstration

With a synthetic job Ready, open Office checklists and publish a new version for its utility with one added required item, a source reference and reason. The job returns to Scheduled; older checklist versions remain. Reopen the job and confirm the new list before testing. Changing appointment date, tester or gauge has the same fresh-review boundary. Synthetic references must remain clearly fictional; a passing recorded check is not an issuer's verification.

The student-reported review applied to the earlier submitted report. This technical revision requires another personal read-through before replacing that submission. An outside review packet has been prepared, but no reply has been recorded.

A later attributed written response is now recorded in `stakeholder-review.md`; earlier no-reply statements above describe the prior handoff. PDF/source review is not a live demo or the five-person usability target.
