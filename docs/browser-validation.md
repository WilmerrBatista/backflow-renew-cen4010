# Browser validation

Recorded November 24, 2026, using the local application at `http://127.0.0.1:8765` in the in-app browser. These interactions used synthetic data and the actor label `Demo operator`. They were performed by Codex and do not represent an independent student or stakeholder evaluation.

| Check | Observed result |
| --- | --- |
| AI intake | A real local `qwen3-vl:8b` call produced the five Cypress Grove Plaza notice fields with supporting source quotes. The fields matched the displayed synthetic source. |
| Human approval | Reviewing the candidates and checking the confirmation created a Reviewed job. |
| Test failure | A scheduled failed test moved the record to Needs retest and retained its report reference. |
| Passing retest | A later appointment and passing test moved the record to Tested. Both attempts remained visible. |
| Submission and acceptance | A submission receipt produced Submitted. A separate acceptance action and reference produced Accepted. |
| Closeout | An invoice, recorded-payment assertion and later next due date produced Closed at version 8. |
| Export | The Download closeout summary button downloaded a text file. Its contents retain both attempts, utility receipt, acceptance, invoice and next due date. The checked-in example is `example-closeout-summary.txt`. |
| Persistence | Reloading the browser retained the Closed status and evidence. The server was also restarted during validation without losing records. |
| Source editing regression | After displaying a saved manual draft, changing the source text cleared the old review form and selected draft, preventing approval against a different displayed source. |
| Long file regression | A 20,001-character synthetic `.txt` file produced an explicit rejection and left the existing source unchanged. It did not silently truncate the notice. |
| Manual rejection | Resuming the manual fixture and rejecting it with a reason succeeded. |
| Queue filtering | Combining a Cypress search with Closed status returned the one completed example. Clearing filters restored all four local records. |
| Layout | The initial narrow panel and desktop layout were inspected. The queue uses a horizontal table scroll area at narrow widths. No claim of comprehensive device or accessibility testing is made. |

Screenshots are retained in `screenshots/intake.jpg`, `screenshots/closeout.jpg` and `screenshots/queue.jpg`. The event dates in this sample intentionally demonstrate future classroom scheduling. They are fictional assertions rather than real field events. No utility submission, payment, certification check or customer communication occurred.

This browser walkthrough supplements the 24 automated checks and three real-model cases. It does not establish production readiness, universal extraction accuracy, regulatory compliance or course acceptance.
