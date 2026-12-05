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

The current rehearsal on this computer is http://127.0.0.1:8766/#intake. `--seed` adds fictional examples only to an empty database and does not reset existing work.

AI intake additionally requires local Ollama with `qwen3-vl:8b` or another configured compatible model. The first December 5 cold request took 63.028 seconds. Start the model and try a synthetic notice before a timed demonstration. Manual entry remains available if the provider fails. The automated tests use mocked generation and do not require Ollama.

## Normal and exception paths

1. Load a sample notice and request candidate extraction. Compare all five values and source excerpts with the original text. Extraction creates a pending draft, with no new operational job.
2. Correct any inaccurate fields, enter a reviewer name, confirm review and approve. The first job status is **Reviewed**. Explain why that does not establish tester or gauge readiness.
3. Show duplicate prevention for an existing assembly/due-date pair. To demonstrate another fictional cycle, change the synthetic source assembly identifier and the reviewed value together, or use a fresh demonstration database.
4. Schedule the job, record a failure, schedule again and record a passing retest. Show that both attempts remain in history. Invalid backward dates are rejected.
5. Record a submission receipt. The job stays **Submitted** until a separate acceptance reference is entered. Submission alone cannot close the job.
6. After acceptance, demonstrate a missing-evidence closeout blocker. Supply an invoice reference, recorded payment and a next due date later than the current due date, then close the job.
7. Download the summary and inspect the source, attempt history, external references and events. These are entered records, not independent verification of a utility decision or payment.

## Explain the code in your own words

| Location | Responsibility and reason |
| --- | --- |
| `server.py` | Selects the local port/database, optionally seeds synthetic data and starts the loopback server. |
| `backflow/http.py` | Handles routes, JSON boundaries and local host/origin/path checks. It delegates business rules. |
| `backflow/domain.py` | Owns approval, unique cycles, state guards, persistence and deterministic summaries. One transaction retains a change with its event. |
| `backflow/ai.py` | Calls Ollama for five candidates and checks source quotes. The model has no workflow tools. |
| `public/` | Presents source review, the queue, evidence forms and summary export. Server rules remain authoritative. |
| `tests/` | Checks normal and denied paths in isolated databases. The real-model evaluation is a separate script and evidence record. |

Before submission, review the report and source yourself. Be able to explain the two canonical-role mappings, the sequence/state diagrams, the difference between Submitted and Accepted, stale-version HTTP 409, the candidate-review boundary, and the deferred A2 requirements. Codex assistance does not establish that this student review happened.

## Evidence limits

The report and raw records distinguish November 24 tests/model/browser observations, the December 5 regression rerun, and one later real-model rehearsal check. No stakeholder interview, operating saving, role-based production security or complete original A2 acceptance is claimed. Keep these limits in any written explanation or demonstration.
