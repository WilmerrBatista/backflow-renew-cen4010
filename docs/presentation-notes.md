# Backflow Renew presentation outline and speaking notes

Revised December 5, 2026 against the supplied Assignment 1/2 reports, grading criteria, canonical guide and instructor feedback. These are suggested explanations for Wilmer Batista's own review and rehearsal. They do not establish student understanding or stakeholder validation.

Current presentation: [Backflow_Renew_Final_Presentation.pptx](Backflow_Renew_Final_Presentation.pptx), 10 slides with editable diagrams/tables and native speaker notes. It implements the outline below. The saved Slides deck at https://chatgpt.com/space/page_8a7913e52ce48191b0183ed07a271ac5 is an earlier version; its editing connector was unavailable, so use the PowerPoint for this revision. Review the slides and explanations before presenting.

## 1. Backflow Renew

Visible copy: Backflow Renew. CEN4010 Final Project. Wilmer Batista. Revised December 5, 2026. Local prototype using synthetic records.

Speaking cue: Explain the office workflow from a reviewed notice to paid closeout. A qualified tester and the utility retain external authority. This application records entered evidence.

## 2. Problem and alternatives

Visible copy:

- Proposed stakeholder: Catoe & Son Plumbing, selected in Assignments 1 and 2.
- Compare an improved spreadsheet, configuring an existing tool, and a custom companion.
- Stakeholder demand and operating savings remain unvalidated.

Speaking cue: Public facts support the domain and recurring-work hypothesis. They do not show this business's internal process. A1/A2 identify Syncta and SwiftComply as alternatives, without a current feature/price trial here. Explain why a custom slice helps demonstrate the controls in coursework and why a business might still choose configuration. Do not claim a new algorithm or unique commercial advantage. The earlier 20% office-time target remains unmeasured.

Sources: Revised report, Problem and revised scope and Alternatives and contribution; supplied A1/A2.

## 3. Implemented scope and original requirements

Visible copy: P01-P10 define the implemented slice. All 20 original A2 requirements have dispositions. Readiness, staff roles, correction versions and business metrics remain deferred.

Speaking cue: A2 marked the FRs Must. Refining scope does not establish that unfinished criteria passed. FR-04 retains failed tests and retests, while assigned qualified-tester enforcement and an owned repair task remain absent. FR-03 readiness is deferred, so the first state is Reviewed. Paid closeout is stricter than the earlier administrative-closeout proposal. Explain Partial, Deferred and Not validated.

Sources: Report, four Assignment 2 disposition sections; `docs/a2-disposition.md`; `docs/requirements-traceability.md`.

## 4. Case and Workflow Intelligence

Visible copy: Architecture 6 is the primary reference. Fixed rules control transitions. Owned tasks, GenAI candidate next steps and the scheduled SLA monitor remain absent.

Speaking cue: Use report Figure 1. Point to Case Intake Service, Case Record + State Store, Workflow Orchestrator, Task + Queue Service, Deadline + SLA Monitor, Human Workbench and Outcome + Audit Record. The full canonical orchestrator uses GenAI to prepare candidate next steps. This prototype uses fixed state guards. Due-date visibility is not an automated monitor. Dotted paths mark deferred reference capabilities. A role view describes responsibilities, not separately deployed services.

Sources: Supplied canonical guide, pages 12-13; report Figure 1; `docs/architecture.md`.

## 5. UML component model

Visible copy: Browser workbench, JSON HTTP controller, domain service, local model adapter and SQLite. One process keeps operational writes with audit events.

Speaking cue: Use report Figure 3. `backflow/http.py` delegates to `RenewalService` in `backflow/domain.py`. `backflow/ai.py` handles local generation and source checks. `server.py` starts the loopback server. Intake, workflow and summary share one service and transaction boundary. Explain why this scope does not justify microservices.

Sources: Report Figure 3; `server.py`; `backflow/`.

## 6. UML intake sequence

Visible copy: Source text produces pending candidates. Human review precedes a Reviewed job and event. Invalid output and duplicate cycles use explicit alternative paths.

Speaking cue: Use report Figure 5 and follow time downward. The adapter checks model output before retaining candidates. The user compares fields and quotes, then submits reviewed values. A duplicate approval returns HTTP 409 without a second cycle. An unavailable model produces an explicit error. Manual entry is an operator-selected alternative and still creates a pending draft.

Sources: Report Figure 5; `docs/diagrams/intake-sequence.puml`; P01-P03 tests.

## 7. Document Intelligence and human authority

Visible copy: Architecture 1 supports intake. Five fields and quotes remain candidates until review. Fixed code composes the summary.

Speaking cue: Use report Figure 2. Explain API/CLI Ingestion, Document Store, GenAI Extraction Service, Knowledge/Fact Store, Human Review Workbench, GenAI Report Service and Authorized Reviewer/Decision Maker. Text and drafts supply only part of the storage roles. There is no PDF/image repository, reusable knowledge index, authenticated reviewer role or GenAI report generator. Ollama with `qwen3-vl:8b` proposes fields. A copied quote establishes textual support, not semantic correctness. The model has no workflow tools and cannot infer acceptance, test results or payment.

Sources: Canonical guide, pages 2-3; report Figure 2; `backflow/ai.py`; retained model evaluation.

## 8. Validation evidence

Visible copy:

- November 24: 24/24 automated tests passed.
- December 5: a separate 24/24 regression rerun passed in 1.020 seconds.
- November 24 real model: 15/15 expected field outcomes across three synthetic notices.
- Original load, usability and restore targets remain unvalidated.

Speaking cue: The original automated run used Python 3.12.14 and took 1.014 seconds. The later rerun used Python 3.12.16. Automated generation uses mocks. The separate real Ollama run matched 15 expected outcomes, including one intentional blank due date, across only three synthetic cases. Model calls took 1.427-1.919 seconds. This tiny set establishes no production accuracy or general injection resistance. The 24 automated tests differ from the 24 business scenarios planned in A2. Keep the run dates and scopes separate.

Sources: `docs/validation-results.json`; `docs/validation-rerun-2026-12-05.txt`; `docs/ai-evaluation.json`; retained November browser evidence.

## 9. Rubric evidence and AI assistance

Visible copy: Problem Reality 20. Originality 20. Documentation 30. Technical 30. Retain the assistance disclosure and identify unproven claims.

Speaking cue: Codex produced substantial code, tests and documentation. Agent-run checks do not establish student understanding. The report maps evidence and gaps to the rubric without predicting a score. Stakeholder discovery remains the largest business-evidence gap. Synthetic technical success does not replace it. Review the source and use explanations you can defend yourself.

Sources: Supplied Grading Criteria; report, Rubric alignment and remaining evidence; `docs/ai-assistance.md`.

## 10. Demonstration and next steps

Visible copy: Run `python server.py --seed`. Open `http://127.0.0.1:8765`. Show reviewed intake, failed test/retest, separate submission and acceptance, paid closeout and history.

Speaking cue: Show the original source and quotes. Correct and approve a draft, then demonstrate duplicate prevention. Schedule a synthetic job, record a failure, and retain that attempt after a passing retest. Record submission and separate acceptance. Attempt premature closure to expose a blocker. Supply invoice reference, paid evidence and a later next due date, then export the summary. Entered references do not independently verify external events. A real pilot begins with stakeholder discovery and an existing-tool comparison.

Repository: https://github.com/WilmerrBatista/backflow-renew-cen4010. The repository remains private; instructor access must be checked. No student rehearsal or Canvas submission is recorded.

## Final review

The PowerPoint follows this outline and was rendered for visual review. Native slide/notes structure, editable tables, fonts and re-import passed automated checks. These checks do not establish native PowerPoint execution, a student rehearsal or understanding. Review the deck in your presentation software and explain the material yourself. Confirm the current Canvas deadline and required format. The supplied grading criteria were reviewed December 5, replacing the earlier preparation note that they were inaccessible. The supplied final-project brief does not state a deadline. No grade is predicted.
