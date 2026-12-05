# AI assistance and review record

## Development assistance

OpenAI Codex generated substantial initial implementation, automated tests, diagram sources, report prose and presentation material for this final project. It also read the supplied course documents, inspected the earlier design and executed technical checks. This is material assistance and must remain disclosed.

The student remains responsible for the submitted work and for explaining it. Automated agent checks do not establish that the student personally reviewed or understood every line. No independent student code review, business interview or stakeholder approval has been recorded by this process.

## Changes to AI-produced proposals

| Proposal or risk | Revision retained in the final slice | Reason |
| --- | --- | --- |
| Broad Assignment 2 feature set | Narrow to one local text-notice-to-paid-closeout workflow and list deferred requirements | Make the implemented behavior reviewable without claiming unfinished modules |
| First job status called Ready | Use Reviewed | No tester credential or gauge-readiness module exists |
| Close after report submission | Add separate Accepted state with acceptance reference before closure | Submission does not establish utility acceptance |
| One test result field | Retain append-only test attempts and a retest loop | A later pass must not erase a prior failure |
| Optional AI adapter without live evidence | Execute a real local model evaluation and save its exact results separately | A mocked provider does not prove live integration |
| Informal mixed-purpose diagrams | Separate UML component, class, sequence and state models, and map canonical roles explicitly | Address the instructor's architecture and behavior-model feedback |
| Treat successful extraction as operational truth | Retain pending candidates, quotes, warnings and required human review | Textual support and model output do not confer business authority |
| Allow a new test or retest before its relevant earlier date | Reject test dates before the appointment and retest appointments before retained attempts | Preserve chronological consistency without rewriting history |
| Reuse old suggestions after notice text changes | Clear the browser review when the source changes and reject oversized imports without truncation | Keep the review attached to the source actually extracted |
| Imply all A2 requirements passed | Use a revised prototype requirement set and mark original features deferred | Preserve traceability without overstating completion |

## Runtime AI assistance

The application uses a local Ollama model only for candidate extraction. Its default configured model is `qwen3-vl:8b`. The model proposes property name, address, utility, assembly identifier and due date, each with source evidence. It has no tools and cannot issue workflow commands.

The adapter checks types and textual support. An operator must review the source, correct or reject candidates and approve valid data before a job is created. Model failure produces an explicit error and manual entry remains available. The closeout summary uses deterministic application code, not generative AI.

The saved real-model evaluation is `docs/ai-evaluation.json`. Its tiny synthetic dataset is a connectivity/control demonstration, not a production accuracy estimate. One hostile-notice case does not establish resistance to all prompt injection.

## Student review before submission

On December 5, 2026, Codex reviewed the newly supplied Assignment 1/2 reports, grading criteria, canonical guide and instructor feedback against the existing final package. It added two canonical-role/status diagrams, the complete 20-row original-requirement disposition and an alternatives comparison, then revised the report source and presentation outline. These are documentation revisions. They do not add missing task ownership, GenAI next-step planning, authenticated roles, readiness or stakeholder validation. Original November 24 model and browser observations remain dated as such. A later saved automated rerun, when present, is a separate regression record.

Codex then built the matching 10-slide editable PowerPoint because the earlier saved Slides deck could not open an editing session. It rendered every slide, corrected diagram text spacing and verified the saved native notes, source sections, editable tables, font policy and successful re-import. These are authoring checks, not a claim that the student reviewed the deck or that it was executed in native PowerPoint. The slide diagrams simplify the full report views; speaker notes identify the complete figures and omitted alternative branches.

That slide-based handoff was subsequently rejected as a submission artifact. After the student restored FAU browser access, Codex read the live final-project document and Canvas assignment on December 5. The live document explicitly prohibits slide presentations, unlike the earlier PDF preparation baseline. Codex's earlier advice to upload a PowerPoint was incorrect. The current repository/package removes the slide file, replaces its notes with `DEMO_GUIDE.md`, follows the required written-report headings and moves the architecture diagrams immediately after the problem scenario. The earlier slide draft remains in the repository's preparation history. No slide presentation is part of the current submission.

At that stage, the following student review had not been recorded as completed by Codex:

- Run the full demo and inspect a failed test followed by a passing retest.
- Explain why human review separates draft candidates from a job.
- Explain why Reviewed does not imply tester readiness, and why Submitted does not imply Accepted.
- Explain the transaction/version checks and the limitations of self-entered actor labels.
- Check each figure and requirement against the running source.
- Review the retained test/model results, omitted A2 requirements and final course instructions.
- Replace any wording the student cannot explain with accurate wording they understand.

No business endorsement, field result, collected revenue, production integration or achieved saving is invented in this project.

## Plain-language report revision

On December 5, Codex edited the final report at the student's request for shorter sentences, familiar wording and a consistent first-person account of the project scope and AI assistance. The revision preserves required section headings, architecture mappings, requirement statuses, dated test results and limitations. It does not claim that the student performed a personal read-through or that stakeholder validation occurred. Raw validation records and application code were not changed. The PDF and HTML were regenerated from the revised JSON source and checked separately.

## Reported read-through and public course access

Before upload on December 5, the student stated that the read-through was complete and authorized uploading the report. This is a record of that statement, not an independent assessment of understanding, a new student test run or stakeholder feedback.

The student also authorized making the course project accessible to the professor. The live course instructions do not require a private repository. Codex inspected the current file set and six-commit history for credential patterns, environment files and local databases. No matches were found in the checked text/documents; diagrams and screenshots use synthetic project data. This check is not a guarantee that any scanner can find every possible secret. After the student completed GitHub email verification, Codex changed only this CEN4010 repository to public and verified anonymous access. The report and README were updated to match. The separate voice-bot challenge was not changed.

## Post-submission readiness revision, December 5

At the student's request, Codex preserved the submitted PDF/package/receipt and built readiness checks in a separate working copy. Codex wrote the pure rules, persistence/API/UI changes and 11 additional acceptance tests, ran the 35-test suite, and operated the synthetic browser walkthrough. Codex also revised the diagrams, report and traceability. These activities are AI assistance, not an independent stakeholder review or proof of student understanding.

A separate three-page packet contains the submitted workflow, real synthetic demo excerpts and blank feedback fields for a reviewer with renewal experience. Creating or sending it establishes no stakeholder finding. No completed response has been received. The earlier student-reported read-through does not certify this new revision; replacement submission remains pending the student's review and confirmation.

A returned sample feedback PDF identifies itself as a Claude-generated role-play. It is logged only as an AI design critique in `design-critique.md`. No reviewer identity, work experience, interview or stakeholder endorsement is inferred from it.

## Later attributed written review

The student later supplied a completed form naming M. Rivera and indicating PDF/source review and quote permission. The first two answers exactly reproduce the earlier AI sample. Codex asked whether the named reviewer personally reviewed the materials and confirmed that the answers reflect actual experience; the student answered yes. The report records that student-relayed confirmation and the AI draft reuse explicitly. Codex paraphrased the feedback and checked it against the code: appointment changes already exist, whereas no-access records, repairs, report corrections and flexible billing remain gaps. Codex did not contact the reviewer or claim an independently authored interview. The private original is unchanged and is not published wholesale.

## Concise disclosure and reviewer clarification

The student clarified that Rivera reviewed the prepared materials and added his own input. The report credits him as the human reviewer and separates that from AI-assisted preparation of the project and packet. Matching draft wording is retained in the provenance record without labeling the person or all his feedback as AI-generated. The report now uses one concise AI disclosure; this longer process history remains available for traceability.
