# Student Performance Dashboard | Design Specification

## Experience goal

An academic advisor should quickly understand student performance patterns and then explore how study hours, attendance, family income, and prior scores relate to exam outcomes. The experience should be clear, academic, responsive, and visually consistent.

**Audience:** School academic advisors.  
**Primary story:** Study hours and attendance are associated with exam results, but students with similar habits can still have different outcomes. Explore variation rather than making causal or deterministic claims.

## Layout proposal

1. **Header:** Project title, short explanation, dataset/source link.
2. **Upload and controls:** Upload CSV, school type, motivation level, reset. Display any active brush selection.
3. **KPI row:** Student count, mean exam score, mean hours studied, mean attendance.
4. **Charts grid (working proposal):** Show all four charts on the same page after a successful upload. Place the full-width parallel coordinates chart directly above the full-width scatter plot so linked changes are easy to see. Put the box plot and histogram side by side on wide screens. Stack all charts on narrower screens. A 2×2 grid with Charts 1–2 above Charts 3–4 is an alternative for the team to evaluate once the custom chart works.
5. **Interpretation / limitations:** Short dynamic observations where justified; note association vs causation, sample limits, and missing/outlier treatment.

## Visual language

- Use a light, clean academic theme with ample whitespace and subtle card borders.
- Suggested semantic palette: primary blue `#2563EB`, teal `#0F766E`, secondary slate `#475569`, background `#F8FAFC`, surface `#FFFFFF`, main text `#0F172A`, border `#E2E8F0`.
- Current scatter colors for `Motivation_Level`: Low `#A23A69`, Medium `#1C6BAE`, High `#11816E`, Unknown `#747B85`. Use a consistent mapping whenever motivation is colored. Confirm the final palette during dashboard integration.
- Prefer accessible font stacks (`Inter`, `Arial`, `sans-serif`); do not require custom font downloads.
- Maintain consistent titles, axis labeling, decimal formatting, and tooltip structure. Explain whether `Attendance` is a percent.
- Charts must not imply ranking/causation simply through color or layout.

## Chart specifications

### Chart 1: Study Hours vs. Exam Scores (Plotly scatter)

- **Question:** How are hours studied associated with exam scores?
- **Marks/channels:** Points; horizontal position = hours studied; vertical position = exam score; hue = motivation level.
- **Interactions:** Hover, school-type filter, optional selection, linear trend line based on filtered data.
- **Tooltip:** Hours studied, exam score, attendance, motivation level, school type.
- **Design reason:** Scatter directly supports quantitative relationship analysis. Avoid line charts because these are not time-ordered observations.

### Chart 2: Exam Scores Across Family Income Levels (Plotly box plot)

- **Question:** How do distributions compare among Low, Medium, and High income groups?
- **Marks/channels:** Box/whiskers; x = ordered income category; y = exam score.
- **Interactions:** Hover for quartiles/median, common filters.
- **Design reason:** Distribution and outliers matter; bars showing means alone obscure within-group variation.

### Chart 3: Exam Score Distribution (Plotly histogram)

- **Question:** Where do exam scores cluster and how broad is the distribution?
- **Marks/channels:** Binned bars; x = score ranges; y = students in bin.
- **Interactions:** Hover, shared filters, and adjustable bin widths of 1, 2, 5, or 10 points.
- **Design reason:** A histogram communicates quantitative frequency more clearly than a pie chart.

### Chart 4: Student Performance Explorer (custom React + D3 parallel coordinates)

- **Question:** Which combinations of attendance, study time, sleep, prior scores, and exam results occur in the data?
- **Marks/channels:** One polyline per record; vertical axes for `Hours_Studied`, `Attendance`, `Sleep_Hours`, `Previous_Scores`, `Exam_Score`.
- **Interactions:** Brushable value intervals, linked selection, highlight hovered records, clear brush.
- **Design reason:** Shows multivariate individual profiles that pairwise charts cannot. Use transparency or sampling *for display only* when overlaps cause clutter; preserve the full active data for computations.
- **Dash integration:** Brush publishes ranges or stable row keys as a Dash component prop. Dash callbacks filter other charts and KPI values. Clearly distinguish incoming global filters from local brush selection.

## Data and interaction states

- **Default:** Show the upload control and an empty state until a CSV is successfully uploaded. The bundled CSV is available as a sample upload.
- **Loading:** State that CSV is being validated/processed.
- **Invalid upload:** Explain the error and retain the last valid dataset, clearly identifying that the failed upload did not replace it.
- **Empty filter result:** Say no matching students and provide a reset option.
- **Outliers:** Preserve source values and describe any exclusion or axis-range adjustment visibly.
- **Filter behavior:** Keep all view summaries and charts synchronized. Clearly show active filters.

## Mobile, performance, and accessibility

- Desktop first, but usable on smaller widths. Avoid sideways page scrolling.
- Render Plotly charts from filtered data; consider density/opacity for overplotted points.
- For D3 parallel coordinates, use efficient rendering for thousands of lines and avoid blocking interactions.
- All controls must have descriptive labels; tooltips are not the only way to convey meaning.
- Avoid low-contrast legend text and color-only distinctions.

## What the team should document in the final report

For each chart, explain the question, marks, visual channels, task abstraction, rejected alternative, and interactions. For the custom chart, describe Dash/React/D3 integration and how brushing propagates across views. Include the source and license, data-cleaning decisions, limitations, and what changed from the Tableau draft.

## Change control

The four chart types are confirmed. The final dashboard layout and palette are pending team review. Propose any major chart replacement or architectural change for a team decision before implementation.
