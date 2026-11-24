# Backflow Renew presentation notes

Prepared for Wilmer Batista's review. These are suggested notes, not a record that the student has reviewed, rehearsed or validated the work. Revise them in your own words before submission. The saved Spaces presentation has 10 slides: https://chatgpt.com/space/page_8a7913e52ce48191b0183ed07a271ac5.

## 1. Backflow Renew

Backflow Renew is a local prototype for the office work surrounding recurring backflow testing. The demonstration uses synthetic records and follows one renewal from a reviewed source to evidence-based closeout.

## 2. The proposed office workflow

The earlier reports selected Catoe & Son Plumbing as a proposed stakeholder using public information. The business has not supplied a validated internal workflow or confirmed demand. The workflow hypothesis is that an office needs to connect the renewal, appointment, test, report outcome and billing record. This prototype makes those handoffs visible in one place. Any savings remain an evaluation target.

## 3. Implemented scope and deferred work

The final prototype narrows Assignment 2 to source-text intake, review, one renewal cycle, explicit transitions, history and a closeout summary. It does not implement the complete earlier proposal. Production identity and roles, credential and gauge readiness, protected PDF/image upload, full utility correction handling and stakeholder evaluation remain deferred. The revised report records those scope changes rather than treating every planned requirement as passed.

## 4. Case and Workflow Intelligence

The primary canonical architecture is number 6, Case and Workflow Intelligence. The application registers a case, stores its state, applies permitted transitions and gives a person a workbench. Each important action contributes an audit record. The deadline/SLA and owned-task capabilities are partial or deferred. A failed test stays in history and requires retesting. Submission and acceptance remain distinct. Closing a job requires the implementation's documented evidence checklist.

## 5. UML component diagram

The browser calls the JSON HTTP API in a Python application. The controller delegates to intake, workflow and summary functions. The intake adapter calls the local Ollama model. SQLite keeps the source, candidates, approved job and audit. The modules share one process and database transaction boundary. The dashed UML arrows show dependencies. A local model provides candidate data and has no authority to perform an operational transition.

## 6. UML sequence for reviewed intake

Time moves downward through the lifelines. The user supplies a notice. The API sends the source and a fixed field schema to the model. The model returns candidates. An invalid or unavailable model exposes a manual path, which still creates a pending draft. The user then compares candidates with the source and submits reviewed values. The service validates them and commits the Reviewed job with its audit. The repository's full sequence also shows the duplicate-cycle 409 branch.

## 7. Document Intelligence with human review

Canonical number 1 supplies a supporting document-intake pattern. Local Ollama, configured with qwen3-vl:8b, proposes fields and supporting excerpts. The prompt treats the source as untrusted data. The adapter checks the field schema and supporting text. That validation cannot replace human source comparison. The model does not create readings, certify compliance, submit reports or approve closeout. The closeout summary uses deterministic composition rather than model generation.

## 8. Validation evidence

The recorded Windows run used Python 3.12.14 on November 24, 2026. All 24 automated checks passed with zero failures and zero errors. The recorded suite took 1.014 seconds. Those checks cover deterministic workflow, chronology, persistence, HTTP controls and mocked model-output cases. A separate real local Ollama run processed three synthetic notices. All 15 expected field outputs matched, including one deliberate blank due date. Calls took 1.427 to 1.919 seconds on this computer. The set includes one hostile instruction example. A small synthetic set does not establish universal extraction accuracy, production reliability, injection robustness or stakeholder usability. No human study or business improvement is claimed. See `docs/validation-results.json` and `docs/ai-evaluation.json` for exact evidence.

## 9. Limitations and AI assistance

Codex assisted with the initial code, tests, documentation and slides. Automated verification supports specific software claims. It does not establish that the student understands the implementation or that a stakeholder approves it. Before presenting, inspect the source, run the commands, compare the report with behavior and revise the explanation. Keep the synthetic-data and local-use boundary visible.

## 10. Demonstration and next steps

Repository: https://github.com/WilmerrBatista/backflow-renew-cen4010. It is private, so instructor access may be needed. Follow README setup instructions, then run `python server.py --seed` and open `http://127.0.0.1:8765`. Review a notice and inspect its original text. Approve or correct the draft. Schedule a synthetic job, record a failed test, and show that the original result remains during a retest. Record a passing retest, a utility submission receipt and separate utility acceptance. Attempt premature closeout to expose the blocker, then supply the invoice reference, paid evidence and next due date after the current due date. Show the audit and final summary. This closeout rule is stricter than the earlier administrative-closeout proposal and is a documented prototype simplification. Further work begins with student review and a stakeholder workflow discussion, followed by a decision about the deferred controls.

## Source material

- Supplied CEN4010 Final Project PDF, deliverables on pages 4–5.
- Supplied Assignment 1 revised PDF and latest Assignment 2 PDF, especially requirements, scope and evidence limitations.
- CEN4010 Guide to Canonical Architectures: https://docs.google.com/document/d/1YPvpd1zmoCBtUJF3rHOzhIo6IFO-DXEguBZGuORa8NY/edit
- UML diagram sources in `docs/diagrams/` and the actual implementation in `backflow/`.

The linked grading-criteria document was unavailable through Drive and the web during preparation. Do not imply this deck received a complete rubric review.
