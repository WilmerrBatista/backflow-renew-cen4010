# Assignment 2 requirement disposition

Reviewed December 5, 2026 against the supplied Assignment 2 report, Tables 1-2, pages 7-8.

Each status applies to the complete original requirement. **Partial** retains a subset with original criteria unmet. **Deferred** is outside this slice. **Not validated** has no evidence that the original measurable acceptance target passed. FR-03 is implemented for recorded-input readiness; its issuer-verification limit is explicit. Other rows retain their stated gaps. P01-P11 define the implemented slice; scope refinement does not establish full A2 acceptance.

## Functional requirements

| Original ID | Status | Retained behavior | Original criteria still unmet | Rationale and evidence |
| --- | --- | --- | --- | --- |
| FR-01 | Partial | Reviewed source, assembly identifier and due date; unique cycle key. | Full customer/property registry and unknown-date review task are absent. Approval requires a date. | Keep one demonstrable cycle. P01-P03; duplicate and required-date tests. |
| FR-02 | Partial | Queue, status/due-date display, search and next-action forms. | No complete 0-30/31-60/61-90 acceptance set, outreach outcomes, follow-up owner or next-action date. | Keep workflow navigation. P04 and browser evidence; outreach management deferred. |
| FR-03 | Implemented (recorded inputs) | Inclusive credential/calibration validity, selected tester/gauge, service date and versioned office checklist gate Ready. Date/tester/gauge/rule changes rerun checks. | No external issuer verification is claimed; inputs and checklist sources require operator review. | P11; 11 readiness/API tests plus the observed expired-date, changed-rule and retest browser path. |
| FR-04 | Partial | Record test date, result and report reference; preserve failures and append retests. | No authenticated assigned/qualified tester rule or owned repair/retest task. | Retain test history without claiming qualification. P05-P06; failure/retest and chronology tests. |
| FR-05 | Partial | Separate submission and acceptance, references and event timestamps. | No independent correction-request lifecycle or immutable report-file versions. | Demonstrate the acceptance boundary. P07; premature closeout test. Correction cycle deferred. |
| FR-06 | Partial | Store invoice reference and paid flag at accepted-job closeout. | No independent invoice/payment lifecycle, completed-unbilled work list or manager nonbillable path. | Narrow to paid closeout. P08 tests; no accounting integration or revenue claim. |
| FR-07 | Partial | Guard accepted paid closeout, resolved retest and a later next due date. | No owned unresolved tasks, unknown-date task alternative, unpaid disposition or reopening after correction. | A stricter demo path replaces the broader administrative closeout. P05/P08; blockers and persistence tests. |
| FR-08 | Deferred | No business metrics export. | Handling minutes, elapsed-time analytics, revenue/direct-cost totals, margin exclusions and CSV/PDF metrics are absent. | Avoid uncollected or invented economics. A closeout summary does not satisfy this requirement. |
| FR-09 | Partial | Text source, five candidate fields including added property name, source quotes and human decisions. | No original PDF/image ingestion, page/region locator or calibrated confidence. No separate correction-reason field. | Text-only refinement adds property name to the A2 allowlist. P01-P02; source/schema tests and small live-model run. |
| FR-10 | Partial | Deterministic summary of source, cycle, attempts with readiness references, outstanding steps and history. | Missing report-file versions; no authenticated manager gate or prescribed Draft/Final review lifecycle. | Export implemented facts only. P10; retained example summary and lifecycle test. |

## Non-functional requirements

| Original ID | Status | Retained behavior | Original criteria still unmet | Rationale and evidence |
| --- | --- | --- | --- | --- |
| NFR-01 | Deferred | Actor names are self-entered labels. | No sign-in, server-enforced office/tester/manager roles or assigned-job permissions. | Local synthetic-data use only. Labels do not establish authenticated authority. |
| NFR-02 | Partial | Synthetic fixtures, loopback binding and local storage boundary. | Hosted TLS, authorized document access, recorded permission and retention/deletion policy are absent. | Defer live/hosted use until governance exists. Local controls do not satisfy hosted-pilot criteria. |
| NFR-03 | Partial | Atomic job/event writes, stale-version HTTP 409 and unique assembly/due-date key. | No general create idempotency keys or complete cycle/test/invoice concurrency fixture set. | P03/P09 tests cover the retained integrity rules; no claim of full concurrency acceptance. |
| NFR-04 | Partial | Events retain actor label, time and change evidence; approval retains corrections. | No authenticated ordinary-role protection or complete original field/reason/source coverage. | P09 and retained history show local traceability; direct database edits remain possible. |
| NFR-05 | Not validated | Small local automated and live-model timings are retained. | No 1,000-assembly/five-user/100-request test or one-second asynchronous extraction status check. | Tiny-case timings cannot establish the A2 latency target. Performance acceptance remains unmeasured. |
| NFR-06 | Not validated | Browser workflow and screenshots retained. | No five-reviewer/60-second study, completed keyboard-only acceptance or automated contrast evidence. | Browser operation is evidence of specific paths, not measured usability acceptance. |
| NFR-07 | Partial | Model errors are explicit; manual entry remains available and failed calls do not silently create jobs. | No notification adapter or restore exercise with entity counts, hashes, histories and recovery duration. | Failure tests cover the AI boundary only. Persistence reopening is not a backup-restore test. |
| NFR-08 | Partial | Allowlisted schema, untrusted-text prompt, quote checks and a retained three-notice model evaluation. | No PDF/JPEG/PNG scan pipeline or page locators; no broad precision/recall, abstention/correction study. | Text-only subset. Fifteen expected field matches demonstrate integration, not production accuracy. |
| NFR-09 | Partial | Pending draft cannot write a job; reviewed approval/correction or rejection is required. | No complete per-candidate status lifecycle or authenticated staff/tester/manager authority enforcement. | P02 and model-action rejection tests enforce the candidate boundary; roles remain deferred. |
| NFR-10 | Partial | HTTP, domain, readiness and AI modules are separate; immutable office-checklist versions are retained; retained workflow tests exercise allowed and denied paths. | No complete branch coverage proof or tagged acceptance release. | Keep the modular slice. Thirty-five passing tests do not establish all original branch criteria. |

## Interpretation

A2 labeled all FRs Must and defined broader NFR acceptance. The Final Project brief permits evidence-based refinement with rationale. This table records the narrower prototype rather than claiming the full original feature set passed or that the instructor waived those criteria.

No business interview, live-customer trial, measured office-time saving, product superiority, load/usability acceptance or backup restore is claimed. The current 35 automated checks, including the original 24 checks, are not the 24 business scenarios planned in A2. See [requirements traceability](requirements-traceability.md), [validation](validation.md) and [architecture](architecture.md).
