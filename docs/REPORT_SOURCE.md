# Report source

`report-content.json` is the editable content source for the final PDF. `Final_Report.html` provides a readable editable companion. Figures 1-4 have PlantUML sources, SVGs and PNGs under `diagrams/`. Screenshot files, when used, are under `screenshots/`.

The application has no third-party Python dependencies. Rebuilding the report is a separate optional authoring step:

```text
python -m pip install reportlab Pillow
python docs/render_report.py
```

This writes `docs/Backflow_Renew_Final_Report.pdf` using the same page structure and figure assets. Fonts can vary by operating system. Review the regenerated PDF visually before submission, especially after editing tables or replacing figures. Editing HTML alone does not update the JSON or PDF.

The report records substantial Codex assistance and distinguishes technical test evidence from student review, stakeholder validation and operational performance. Preserve those distinctions when revising it.
