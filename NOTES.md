# Iteration record

## December 5: preserve the submitted baseline

- Canvas recorded the original final report as Submitted at 4:31 PM. Its downloaded PDF matches the local final report byte for byte.
- The public main branch at the recorded submission commit and the 60-file package remain the submitted baseline. The current work is isolated in this separate folder.
- The user requested additional previously deferred features. The first implementation target is A2 FR-03: recorded tester credentials, gauge calibration, planned service dates and versioned office checklists.
- Planned checks include expiry boundaries; date/tester/gauge/checklist changes; stale writes; and denial of test recording until readiness passes. No completed test result is claimed yet for this extension.
- A separate reviewer packet describes the submitted version and contains blank feedback fields. Stakeholder evidence is still pending an actual response.
- No grade is guaranteed. Additional functionality does not establish business demand, professional qualification, external utility acceptance or measured savings.

## Readiness implementation and checks

- Added `backflow/readiness.py` for deterministic recorded-input checks. Missing identities/references/dates, expiry, unchecked current items or absent review produce named blockers. Validity dates are inclusive.
- Added immutable office-checklist versions and expected-version publication. Publishing rules rechecks pending work in the same transaction. Appointment/tester/gauge changes require review again. Actual test dates are rechecked before any write.
- Preserved every test attempt's own source snapshot. Expanded summary output so a later credential cannot be mistaken for the evidence on an earlier failed test. Avoided copying the entire growing readiness history into each audit event.
- The 11 added readiness/API tests and the existing 24 regression tests passed: 35/35, no failures/errors. Raw results are retained separately from the historical November evidence.
- Port 8767 returned an unrelated connector response; the managed preview was moved to 8768 without changing another service. The app then served its own HTML/API normally.
- Agent-operated browser checks blocked an expired credential, passed the expiry day, invalidated Ready on date and checklist changes, retained a failure through a freshly checked passing retest, separated submission/acceptance, and reached paid Closed version 16. Reload preserved both attempts. Actual observations, screenshots, raw API data and downloaded summary are retained. This is not stakeholder usability evidence.
- Updated the state/component/data views and report so Ready is a recorded-input result rather than an approval label. External credential validation, identity roles and the remaining A2 gaps stay explicit. No actual stakeholder response or new student read-through is claimed.

## Returned sample feedback

- The returned PDF explicitly labels its reviewer as an AI simulation. Kept stakeholder evidence pending. Recorded its exception-path ideas as unverified design questions; no fictional persona or workflow is represented as a real participant.

## Attributed written response and design reconciliation

- A later completed form names M. Rivera, records a December 5 PDF/source review and grants quote permission. After the earlier AI-answer overlap was raised explicitly, the student confirmed personal review and experiential accuracy. Preserved the original unchanged and recorded that provenance.
- Changed the report from no response to one attributed written response with disclosed draft reuse. Kept the lack of live workflow observation, target-company validation, timed usability evidence and measured savings explicit.
- Checked feedback against code instead of automatically accepting every gap: changing an appointment already exists and invalidates readiness; a separate no-access outcome does not. Report corrections, repair records, multi-assembly intake and independent billing remain priorities, not completed features.
- Documentation only. Application code and raw 35-test/model/browser evidence remain unchanged.

## Assignment-source audit and disclosure wording

- Re-read the complete supplied A1 (9 pages), A2 (20 pages), Final Project brief and grading criteria. A1 and A2 are student reports, distinct from the final instructor brief. Added `assignment-source-map.md` and the A1-to-A2 NFR mapping.
- The five-reviewer target occurs in A1 NFR-05 and A2 NFR-06; the final brief states no fixed participant count. Kept the earlier target unmeasured rather than turning it into a final submission prerequisite or claiming it was waived.
- Kept A1/A2's 24-cycle plan distinct from 24 historical or 35 current automated tests. Prior feature gaps remain traceable and can affect grading even with a justified bounded final scope.
- Reduced the report's AI disclosure to one short paragraph and credited Rivera separately for his confirmed human feedback. Preserved the original returned PDF and the detailed assistance/provenance history. No code or raw test record changed.
