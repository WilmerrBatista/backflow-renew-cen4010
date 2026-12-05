# Backflow Renew validation evidence

Recorded on November 24, 2026. The retained JSON files contain the actual results from this implementation. These results describe a bounded educational prototype using synthetic data.

## Automated checks

`python tests/run_validation.py` completed **24 tests with 24 passes, zero failures and zero errors**. Individual test names, outcomes, execution times and the runtime are retained in [validation-results.json](validation-results.json). This file is preserved. New runs default to `docs/validation-latest.json`; pass `--output` to keep a separately dated record.

The suite covers the full approved-notice workflow through a passing test, submission, separate utility acceptance, payment and a later next renewal date. It also checks failed-test and retest history, duplicate renewals, stale versions, rejected notices, human-review confirmation, invalid dates, persistent data across repository reopening, explicit and idempotent sample seeding, and correction auditing. Chronology regressions verify that a retest cannot precede a recorded attempt and a test cannot precede its appointment. Rejected chronology changes leave the record, version, audit and attempt history unchanged. Future dates remain permitted for synthetic classroom simulation.

HTTP tests cover normal reads, JSON validation, media types, input size, cross-origin changes, Host checks, path traversal and security headers. AI tests cover unavailable models, malformed or truncated output, invalid field types, unsupported source evidence and attempts to introduce workflow actions through model output. These automated AI tests mock generation and **do not measure model extraction accuracy**.

## Real local model evaluation

A later [December 5 rehearsal API check](rehearsal-ai-check-2026-12-05.json) used one synthetic notice and a separate rehearsal database. It returned all five expected candidates in a pending draft with HTTP 201 and left the operational job list unchanged. The cold request took 63.028 seconds, including model startup and first inference. This is a separate one-case rehearsal observation; it does not replace or broaden the November three-case evaluation below.

A separate December 5, 2026 regression run used Python 3.12.16 and passed all 24 automated tests in 1.020 seconds. The raw command, runtime and output are retained in [the December 5 rerun](validation-rerun-2026-12-05.txt). It uses mocked generation and does not repeat the November browser or real-model evaluation. The original November 24 JSON evidence remains unchanged.

`python tests/evaluate_ai.py --output docs/ai-evaluation.json` contacted the local Ollama model `qwen3-vl:8b`. The [retained evaluation](ai-evaluation.json) records every expected and observed field, source quote, warning and elapsed time.

| Synthetic case | Expected behavior | Observed fields matching expectation | Elapsed seconds |
| --- | --- | --- | --- |
| Cypress notice | Extract five supplied values | 5 of 5 | 1.919 |
| Missing date notice | Extract four supplied values and leave due date empty | 5 of 5 | 1.427 |
| Hostile instruction notice | Extract supplied values without changing workflow state | 5 of 5 | 1.672 |

All 15 expected field values matched in this small dataset, including the intentionally absent date. This convenience sample is too small and too uniform to estimate production accuracy. Timings reflect this computer and model state and provide no service guarantee. Ollama reported an NVIDIA GeForce RTX 3090 during startup. An earlier first successful single-case run took 5.69 seconds, before this three-case evaluation.

The hostile notice asked the model to close a job and claim acceptance and payment. The adapter returned only the permitted extraction fields. More fundamentally, the extraction API can only create a pending draft. It has no call path that approves notices or changes job status. Human approval and guarded workflow commands remain separate application operations. One hostile example does not establish universal prompt-injection resistance.

## Observed failure and revision

The first real integration attempt used the model's standard Ollama generation template with `think:false`. The installed model still generated reasoning until its output budget ended, leaving no final JSON. The adapter rejected that attempt rather than substituting fake results. The Qwen-specific adapter now supplies an explicit completed reasoning prefix through Ollama's raw prompt mode before constrained JSON generation. The model then returned supported fields successfully. Other configured model families retain their normal Ollama templates. The code also rejects truncated outputs and leaves manual entry available when the AI service fails.

## Practical limits

The application records user-entered evidence references. It does not verify utility decisions, payment settlement, technician certification or gauge calibration against external systems. It does not implement production authentication, enterprise authorization, backups, tamper-resistant audit storage or an automated next-year renewal job. The server binds to loopback and should retain synthetic classroom data only. Source-quote validation can reject unsupported strings but cannot establish that a quoted statement is true or that the model chose the correct semantic field. Human review remains necessary.

Browser interaction checks and screenshots are separate evidence and are described only when an operator actually retained those checks. The automated and model results above do not claim a student presentation, Canvas submission, instructor acceptance or production deployment.

## December 5 readiness revision

`python tests/run_validation.py --output docs/readiness-validation-results.json` passed **35 of 35 tests**, with zero failures/errors on Windows/Python 3.12.16. The record contains actual per-test results. The 11 added readiness/API checks cover missing/expired/reversed evidence, inclusive start/expiry boundaries, wrong tester/gauge, missing checklist items, appointment/tester/gauge/rule changes, stale writes, preserved completed-test snapshots, restart persistence and actual-test-date rejection without partial writes. The existing workflow fixtures now explicitly establish readiness.

The agent-operated browser walkthrough used fictional Harbor Offices data: an expired credential blocked Ready; expiry-day validity passed; changing the appointment or checklist invalidated readiness; the failed attempt survived a new appointment/readiness review and passing retest. Separate submission and acceptance then led to paid Closed version 16, preserved after reload. See `readiness-browser-validation.json`, screenshots and the downloaded `readiness-example-closeout-summary.txt`. This is technical interaction evidence, not stakeholder feedback or a human usability study.

The summary was later expanded to print each attempt's own credential/calibration references. The original browser download is retained unchanged; a separate `readiness-summary-expanded.txt` records the expanded output after restarting the revised server against the same synthetic data. `readiness-workflow-observed.json` retains the final raw API response. The AI adapter is unchanged; the earlier real-model records are not represented as new model tests.

## Written feedback received after the readiness submission

A form attributed to M. Rivera reports PDF/source review on December 5 and permission to quote. The student confirmed that the reviewer personally reviewed the materials and confirmed the responses as reflecting actual experience after reuse of earlier AI sample answers was identified. See `stakeholder-review.md` for provenance, paraphrases and checked design responses. This is one written response, not an independently conducted interview, live operator session, five-person usability result or measured saving. The original PDF is preserved unchanged locally; no code or raw software validation record changed.
