# Report source

`report-content.json` is the single editable content source for the final PDF and HTML. `Final_Report.html` provides a readable companion. Figures 1-2 map the course's canonical roles and implementation status. Figures 3-6 are the separate UML component, class, sequence and state views. All six have PlantUML sources, SVGs and PNGs under `diagrams/`. Figure 7 is the retained synthetic-data browser screenshot under `screenshots/`.

The application has no third-party Python dependencies. Rebuilding the report is a separate optional authoring step:

```text
python -m pip install reportlab Pillow
python docs/render_report.py
```

This regenerates `docs/Final_Report.html` and `docs/Backflow_Renew_Final_Report.pdf` using the same content and figure assets. Fonts can vary by operating system. Review the regenerated PDF visually before submission, especially after editing tables or replacing figures. Editing HTML alone does not update the JSON or PDF.

The December 5 revision adds the full original-requirement disposition and an alternatives comparison. It preserves the original November 24 test/model/browser evidence and labels any later regression run separately. See `a2-disposition.md` for the original baseline status, rather than inferring full acceptance from the narrower P01-P11 requirements.

The report records substantial Codex assistance and distinguishes technical test evidence from student review, stakeholder validation and operational performance. Preserve those distinctions when revising it.

The live Google Doc and Canvas assignment were verified with the FAU account on December 5. The current PDF follows the specified written-report sections, places canonical architecture diagrams immediately after the problem scenario, and excludes slide presentations. The complete A2 disposition remains in an appendix so it does not delay the main architecture and implementation explanation.

The later readiness revision adds P11/FR-03, the Ready state, a pure rules module, versioned checklists, current test evidence and a clearly labeled synthetic screenshot excerpt. It preserves the submitted baseline outside this working copy and does not record a new student read-through or stakeholder reply.

The later evidence revision adds one written stakeholder-review page, updates the Problem Reality discussion and preserves the respondent's criticism. Attribution, student-relayed confirmation and reuse of AI draft text are explicit. It adds no software capability or new student read-through claim.

The source audit separates A1/A2 student proposals, the final instructor brief and the rubric. The report labels earlier NFR targets and uses a concise AI disclosure without removing the detailed assistance record.
