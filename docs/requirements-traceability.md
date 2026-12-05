# Prototype requirements traceability

These P identifiers define the final implemented slice. They are narrower than Assignment 2's FR and NFR baseline. Test names refer to `tests/test_workflow.py` and `tests/test_readiness.py`. Current actual results are retained in `docs/readiness-validation-results.json`; `docs/validation-results.json` preserves the historical run rather than inferred from the existence of a test.

| ID | Implementation | Automated or observed evidence | Related earlier requirement |
| --- | --- | --- | --- |
| P01 Retain source and pending draft | `RenewalService.create_draft`; manual/AI intake routes | `test_human_review_required_and_corrections_recorded`; real model evaluation; browser intake | FR-01 and FR-09 subset |
| P02 Human review before a job | `RenewalService.approve` and `reject` | `test_human_review_required_and_corrections_recorded`; `test_invalid_date_rejected_without_creating_job`; `test_reject_records_reason_and_blocks_later_approval` | FR-09 subset |
| P03 Unique assembly and due date | Case-folded `assembly_key`, SQL UNIQUE constraint, approval transaction | `test_duplicate_renewal_does_not_consume_pending_draft` | FR-01 subset |
| P04 Queue and next action | `GET /api/jobs`; browser queue, filters and detail action forms | Browser interaction review; `test_api_read_and_static_headers` only tests the API/static boundary, not visual usability | FR-02 subset |
| P05 Guarded lifecycle | `RenewalService.transition` | `test_complete_workflow_persists_audited_evidence`; `test_retest_cannot_precede_failed_attempt_or_change_history`; `test_recorded_test_cannot_precede_appointment_or_change_history`; other negative transition tests | FR-04 through FR-07 subset |
| P06 Retain failed attempts and retests | Append-only `test_attempts` within job payload and events | `test_failed_test_cannot_submit_and_retest_history_survives` | FR-04 subset |
| P07 Separate submission and acceptance | `submit` and `accept` commands with different references | `test_submission_is_distinct_from_acceptance_and_cannot_close` | FR-05 subset |
| P08 Strict paid closeout | Accepted-state guard, invoice reference, paid flag, later next due date | `test_close_requires_payment_and_later_renewal_date`; normal lifecycle | FR-06 and FR-07 subset |
| P09 Version and audit integrity | `BEGIN IMMEDIATE`, version check, state/event transaction | `test_stale_version_does_not_change_or_append_audit`; `test_complete_workflow_persists_audited_evidence` reopens the database | NFR-03 and NFR-04 subset |
| P10 Evidence summary | `RenewalService.summary`; summary API; browser export | Normal lifecycle checks outstanding work and payment summary; browser export review | FR-10 subset |

| P11 Recorded readiness before testing | Pure `evaluate`, `check_readiness`, versioned checklist publication and test-date recheck | 11 readiness/API tests cover expiry boundaries, changed appointment/tester/gauge/checklist, missing evidence, restart and rejected-write integrity; retained browser walkthrough | FR-03 recorded-input acceptance |

## AI boundary evidence

The [complete Assignment 2 disposition](a2-disposition.md) accounts for all ten original FRs and all ten NFRs. Its statuses apply to each full original requirement. The P identifiers above remain the narrower implemented slice. FR-03 is supported for its recorded-input criteria. This does not establish issuer verification, professional qualification or full acceptance of other FR/NFR rows.

- Grounded candidates and removal of unsupported text: `test_grounded_fields_retained_unsupported_value_removed`.
- Unexpected response types: `test_invalid_schema_and_field_types`.
- Missing local model: `test_unavailable_model_reports_explicit_failure`.
- Invalid/truncated generation response: `test_malformed_or_truncated_generation_reports_failure`.
- Model output cannot choose a job state or payment: `test_model_response_cannot_select_workflow_action`.
- Real model integration is separately measured by `tests/evaluate_ai.py` and recorded in `docs/ai-evaluation.json`.

## Scope not evaluated as complete

The implementation does not claim authenticated staff roles, external credential verification, unknown-date task management, full 30/60/90-day owned follow-up, report correction versions, unpaid/nonbillable closure, closed-job reopening, cost/contribution metrics, PDF/image OCR or production integrations. The A2 five-user load, restore, five-person usability and office-time improvement targets remain unmeasured.

The HTTP suite exercises headers, host/origin rejection, invalid JSON/types, oversized requests, path confinement and unknown endpoints. Those tests do not constitute a penetration test or production security certification.
