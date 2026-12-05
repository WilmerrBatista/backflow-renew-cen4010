# Backflow Renew architecture

This repository implements a single-operator local classroom prototype. It follows one renewal notice through human review, scheduling, testing, utility submission, utility acceptance and paid closeout. Use synthetic records. It does not verify external references or replace a qualified tester, utility, accounting system or business manager.

## Scope revision

The earlier Assignment 2 design described a wider business system. The final slice keeps the core notice-to-closeout path and its evidence controls. It deliberately defers a customer/property registry, authenticated staff roles, PDF/image OCR, report correction versions, automated reminders, owned exception tasks, unpaid/nonbillable closeout, closed-job reopening, accounting metrics and business integrations. It does not claim all original FR-01 through FR-10 and NFR-01 through NFR-10 passed.

The first operational state is **Reviewed**. After scheduling, **Ready** means the recorded tester credential, gauge calibration, service date and current office checklist pass deterministic checks and source-review confirmation. It does not mean an issuer verified those documents. Submission, acceptance and payment remain distinct milestones.

## Course canonical architecture

The primary pattern is **Architecture 6 Case and Workflow Intelligence** from the CEN4010 canonical guide. **Architecture 1 Document Intelligence** supports optional notice intake. The code adapts selected responsibilities; it does not implement every element of either full pipeline.

| Canonical responsibility | Prototype implementation | Limit |
| --- | --- | --- |
| Case Intake Service | Pending notice draft and approved job creation | Text notices only |
| Case Record + State Store | SQLite drafts, jobs, events and versioned checklists | One company, local storage |
| Workflow Orchestrator | Guarded transition commands in RenewalService | Rules determine permitted actions; no GenAI next-step engine |
| Task + Queue Service | Browser queue and action forms | No independent owned task records |
| Deadline + SLA Monitor | Due-date display and computed indicators | No scheduled monitor, alerts or SLA escalation |
| Human Workbench | Source comparison, corrections, approval/rejection and explicit evidence forms | Self-entered actor labels, no authenticated roles |
| Outcome + Audit Record | Test attempts, external references, event history and deterministic summary | Local history, no tamper-evident storage |

The Document Intelligence subset registers source text, requests source-linked candidate fields, holds those candidates in a pending draft, and requires a human decision. It has no reusable knowledge index and no GenAI Report Service. Summary output composes approved stored data deterministically.

Course source: [Guide to Canonical Architectures for Agentic AI Pipelines](https://docs.google.com/document/d/1YPvpd1zmoCBtUJF3rHOzhIo6IFO-DXEguBZGuORa8NY/edit).

The canonical views use the exact course role names and explicitly mark the implemented subset:

- [Architecture 6 role/status view](diagrams/canonical-workflow.svg), [editable source](diagrams/canonical-workflow.puml)
- [Architecture 1 role/status view](diagrams/canonical-document.svg), [editable source](diagrams/canonical-document.puml)

Architecture 6's full reference includes GenAI preparation of candidate next steps. `RenewalService.transition` instead uses fixed rules. The state store has no complete ownership model, the queue has no independent task assignments, and the due-date display is not a scheduled SLA monitor. Dotted diagram paths indicate reference capabilities absent from the running application.

For Architecture 1, retained text substitutes for an original-document repository, and pending draft candidates supply only part of the fact-store responsibility. There is no reusable knowledge index or GenAI Report Service. A separate deterministic export reads approved job history. The role view does not claim authenticated reviewer authority or complete canonical conformance.

The supplied guide was reviewed again on December 5, 2026, including Architecture 1 on pages 2-3 and Architecture 6 on pages 12-13. See [the complete A2 requirement disposition](a2-disposition.md) for the wider baseline gaps.

## Deployment and code boundaries

One Python process serves the browser and JSON HTTP API. One SQLite database retains application state. Ollama runs as a separate local process on its fixed loopback endpoint. The application needs no third-party Python packages. Its local language model has its own installation and resource requirements.

| File | Responsibility |
| --- | --- |
| `server.py` | Command-line entry point, database location, optional synthetic seed, loopback server |
| `backflow/http.py` | API routing, JSON boundaries, host/origin/path controls, static content and response headers |
| `backflow/domain.py` | Notice decisions, uniqueness, workflow guards, transactions, history and summary |
| `backflow/readiness.py` | Pure recorded-evidence rules; inclusive validity dates, selected tester/gauge and current checklist |
| `backflow/ai.py` | Ollama availability, extraction schema/prompt and source-excerpt validation |
| `public/` | Browser workbench, forms, queue, evidence review and summary download |
| `tests/` | Isolated domain/HTTP/model-response tests and separate real-model evaluation script |

Intake, workflow and summary are logical responsibilities within `RenewalService`, not separate deployed microservices. Keeping them in one process makes the job/audit transaction simple. An external model failure cannot silently become a successful extraction.

## Structural and behavior models

- [UML component diagram](diagrams/component.svg), [editable source](diagrams/component.puml)
- [UML class model](diagrams/domain.svg), [editable source](diagrams/domain.puml)
- [UML intake sequence](diagrams/intake-sequence.svg), [editable source](diagrams/intake-sequence.puml)
- [UML state model](diagrams/job-state.svg), [editable source](diagrams/job-state.puml)

The component model shows dependencies, the class model shows logical records and multiplicities, the sequence shows messages and alternative responses, and the state model shows guarded lifecycle changes. These separate views replace the earlier mixed-purpose diagrams.

## Alternatives and the scope decision

Assignments 1 and 2 considered improving a shared spreadsheet, configuring existing software and building a narrow companion. A spreadsheet remains a useful discovery baseline. The earlier reports identified Syncta and SwiftComply as domain alternatives; their current features, prices and fit were not re-evaluated for this revision. A business decision needs the same routine/retest/correction/billing cases tested across those options, an inventory of the business's current systems and actual cost quotations.

The custom slice makes the source-review boundary, distinct submission/acceptance states, retained failed attempts and paid-closeout guards inspectable for coursework. It establishes no novel AI algorithm or unique commercial advantage. If configuration meets the confirmed need, configure rather than build. No target-business response, comparative trial, measured office-time reduction or willingness to pay is recorded.

## Invariants

1. A candidate extraction creates no job. Approval requires `reviewed: true`, valid fields and a reviewer label.
2. A draft receives one review decision. Rejection retains its reason and creates no job.
3. A case-folded assembly identifier plus due date identifies a unique cycle. Duplicate approval returns `409` and leaves the second draft pending.
4. Each transition requires a current integer version and actor. Stale state returns `409` without appending an audit event.
5. A test attempt appends. A failed result survives a later retest. A failed case cannot submit until another scheduled attempt passes.
6. Submission requires a receipt. Acceptance is a separate action with a separate reference. Submitted work cannot close.
7. This slice closes only accepted jobs with an invoice reference, recorded payment and a next due date later than the current due date.
8. State and its audit event commit in the same SQLite transaction. Actor labels are not authenticated identities.
9. The model can propose five fields only. Unsupported text evidence is removed. The model cannot call workflow actions.
10. A summary lists stored evidence, per-attempt readiness references and outstanding steps. It does not validate an external utility or payment record.

## Model boundary

The runtime model receives an untrusted notice as data, an allowlist of five fields and a structured output schema. It must copy values and exact supporting quotations. The adapter checks types, that a quotation occurs in the source and that the value occurs within the quotation. It clears unsupported candidates and shows warnings. This is a source-support check, not a proof of semantic truth or general prompt-injection resistance.

Manual intake is an explicitly labeled alternative when Ollama is missing, unavailable or unsuitable. It never masquerades as AI. Human review still applies to model output. The system does not produce test readings, authorize a utility decision or infer payment.

## Security and operational boundary

The HTTP server binds to `127.0.0.1`. Host and origin checks, bounded JSON input, static path confinement, parameterized SQL and a restrictive content-security policy reduce accidental local exposure. They do not establish production security. No sign-in or staff permission model exists, so this version must not be exposed as a shared business service or use live customer records.

Before a real pilot, confirm stakeholder needs and existing tools, then add identity/roles, readiness policies, correction handling, retention/access controls, backup restore validation and representative user/notice evaluation.

## Readiness revision: A2 FR-03

`backflow/readiness.py` has no database or model calls. It returns named blockers from the supplied appointment, recorded document identities/references/validity dates and current office checklist. Validity start and expiry dates are inclusive. `RenewalService` captures that result, evidence, actor and time in the job transaction.

Scheduling or changing the date, tester or gauge requires a fresh review. Publishing a new checklist version atomically rechecks Scheduled/Ready jobs for that utility and returns them to Scheduled. Older checklist versions and completed test snapshots remain unchanged. Recording a test re-evaluates readiness on the actual test date; expired evidence rejects the command without a partial write. A retest needs a new appointment and readiness review.

The `checklists` table has an immutable `(utility_key, version)` key. Checklist publication uses the expected current version; stale publication and stale job commands return HTTP 409. The local UI exposes the current list and retained versions. These office-entered rules and references are not official utility rules, issuer verification or authenticated permissions.
