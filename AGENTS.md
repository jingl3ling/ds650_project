# Codex / AI Agent Instructions

These instructions apply to all work in this repository. Read `PROJECT_OUTLINE.md` and `DESIGN.md` before editing code.

## Mission and constraints

Build a graduate-level, understandable, maintainable **Python Dash application** for the Student Performance Factors dataset. Use Plotly for charts 1–3 and an **actual custom Dash component implemented with JavaScript/React/D3** for chart 4. A standalone React dashboard, a static D3 embed, or Plotly `parcoords` alone does **not** satisfy the custom-component requirement.

Preserve the four agreed chart topics and the target audience. Do not swap chart types, add machine-learning prediction, databases, authentication, or unnecessary dependencies without approval.

## Work approach

1. Inspect the repository and read the existing files before planning changes.
2. State a small implementation plan, then change only the files relevant to the task.
3. Prefer incremental, testable changes over large rewrites.
4. Reuse existing project conventions. Do not overwrite a teammate's work or rewrite working charts to change the style.
5. Explain important architectural decisions and how to verify them locally.
6. Run available checks; report what passed and what you could not test. Never claim tests passed without running them.
7. Keep Git commits logically scoped. Do not push, deploy, or edit remote infrastructure unless asked.

## Dash and D3 integration

- Dash owns the app layout, upload state, control callbacks, and cross-chart coordination.
- The custom chart must expose component properties that Dash can send data to and receive brush selection from. Implement the React/D3 interaction in a proper Dash custom component package or documented equivalent supported by Dash.
- Make brush-selection payloads deterministic and compact (stable row identifiers or documented range filters).
- Avoid callback loops and stale selections when the uploaded dataset changes.
- Do not hard-code chart data or chart outputs; all chart data comes from the active validated upload. The bundled CSV is a sample file to upload.
- Preserve a single source of truth for filtering, and ensure filter controls, KPIs, Plotly charts, and D3 chart remain synchronized.

## Data integrity

- Expected columns include: `Hours_Studied`, `Exam_Score`, `Motivation_Level`, `School_Type`, `Family_Income`, `Attendance`, `Sleep_Hours`, `Previous_Scores`.
- Validate required column names and numerical values before drawing figures. Document any future column-name normalization.
- Handle missing values explicitly and document the choice; do not invent replacements or silently delete large groups of records.
- Do not treat extreme `Exam_Score` values as errors without evidence. Explain the handling.
- Verify any numerical claim using the actual CSV, not assumptions or old notes.
- Use association language, not causal claims. Note possible sampling and provenance limitations.
- For uploaded data, reject unsupported file types, malformed CSV, or schema mismatches with a useful message; avoid leaking stack traces to users.

## UI / visualization standards

- Use `DESIGN.md` for typography, layout, colors, tooltips, interactions, and accessibility.
- Each of the four charts answers a distinct question and has a meaningful narrative title.
- Make hover/focus feedback, legends, units, and chart instructions easy to understand.
- Keep filters visible and avoid overwhelming the screen with controls.
- Use accessible contrast; do not encode categorical meaning with color alone when a legend or label can help.
- Provide empty/error/loading states. Preserve usability on a typical laptop screen.

## Testing checklist

- CSV upload changes all relevant chart data and KPIs.
- Filters update the correct subset and the reset control clears them.
- The scatter trend line is based on the current subset.
- Box-plot category labels appear in a consistent order (Low, Medium, High).
- Histogram bins and counts are correct after filtering.
- D3 brushing updates another chart through Dash and can be cleared.
- Sparse, filtered-to-zero, invalid, and missing-value inputs do not crash the app.
- App starts locally using the documented commands and can run with a production WSGI server when deployed.

## Deliverables

Keep README setup instructions, dependency lock/requirements, source code, dataset credit/license, and a meaningful `.gitignore`. Do not commit API keys, credentials, virtual environments, or temporary generated data. Prepare documentation that the three team members can explain in the presentation.
