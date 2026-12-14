# Student Performance Dashboard | Design Specification

## Design priority

**Audience:** School academic advisors.  
**Research question:** How do study habits, attendance, and socioeconomic factors relate to student exam performance?

This graduate-level data visualization project prioritizes **effectiveness, expressiveness, and interpretability**. A design decision earns its place when it helps a viewer read a value, compare groups, understand a distribution, or trace the effect of a selection. Use the restrained visual language of a professional academic dashboard. Reserve screen space for evidence, labels, and controls, and omit promotional copy and decorative graphics.

## Course framework

| Principle | What it means for this dashboard |
|---|---|
| **Data Abstraction (What)** | The validated CSV is a table with one student record per row. Study hours, attendance percentage, sleep hours, previous scores, and exam score are quantitative. Family income and motivation are ordered categories. School type is a nominal category. A filtered cohort, histogram counts, box summaries, trend line, and KPIs are derived from those records. |
| **Task Abstraction (Why)** | Academic advisors examine the relationship between two measurements, compare score distributions across income groups, find concentrations and extremes in scores, and select multivariate profiles for follow-up exploration. |
| **Visual Idioms (How)** | Use the four confirmed idioms: scatter plot, box plot, histogram, and a custom React/D3 parallel coordinates chart exposed as a Dash component. Position, length, and aligned numeric scales carry the quantitative comparisons. Color identifies categories or selection state. |
| **Effectiveness** | Choose channels and interactions that make the intended task easy and accurate. Judge success on whether viewers can read values, compare groups, and see the effect of filtering at presentation size. |
| **Expressiveness** | Encode only distinctions supported by the data. Preserve units, categorical order, bin limits, and the meaning of counts. Keep descriptive associations, fitted trends, and statistical outliers distinct from causal conclusions or data errors. |

Design references: [Munzner, *Visualization Analysis and Design*](https://www.cs.ubc.ca/~tmm/vadbook/) and [Mackinlay, *Automating the Design of Graphical Presentations of Relational Information*](https://doi.org/10.1145/22949.22950).

## Dashboard layout and visual language

Start with the title, research context, dataset source link, and CSV upload. Show shared filters and the KPI row once an upload passes validation. Keep the active brush indicator beside the shared controls and link it to the explorer. End with a compact **Data Notes & Limitations** card that separates full-upload interpretation, missing data, outliers, and generalizability.

### Dashboard Chart Layout

1. **First row:** Place Chart 1 (scatter plot) and Chart 2 (box plot) side by side.
2. **Second row:** Give Chart 3 (histogram) its own row, with a compact height and room for the bin-width control and axes.
3. **Third row:** Give Chart 4 (custom D3 parallel coordinates) the full available dashboard width on desktop so its five axes can be read and brushed comfortably.

Center the dashboard at 96% of the viewport width, capped at 1,600 px. Stack the charts in the same order in a single column on narrow screens. Allow axis headings and legends to wrap. Keep cards within the viewport, with consistent spacing, padding, and type. Give each chart the height its labels and marks require.

- Put one concise insight or neutral summary directly under each chart title. Let it wrap naturally on narrow screens. Use the chart's eligible selection: paired study hours and scores for the scatter's linear association, eligible group medians for the box plot, the most populated interval at the current width for the histogram, and medians of study hours and attendance among charted or highlighted profiles for the explorer. Use neutral summaries for empty, sparse, or undefined comparisons.
- Put encoding details and secondary instructions in a keyboard- and touch-operable **How to read** disclosure. Keep the explorer's primary drag instruction visible and separate from the insight. Retain chart legends, axes, hover values, and plot interactions.

- Use white chart surfaces, a light neutral background, dark text, and low-emphasis gridlines. Use the current Inter/Arial font stack without requiring a font download.
- Retain the scatter's motivation mapping: Low `#A23A69`, Medium `#1C6BAE`, High `#11816E`, Unknown `#747B85`. Keep the mapping and legend order stable after filtering. Use category names in the legend and tooltips. Hue distinguishes groups; position communicates the numerical values.
- Use a single restrained color for boxes and histogram bars, where axis labels and position already encode the grouping. In the explorer, use stroke emphasis, brush outlines, active-axis names, and a count alongside color to identify selection.
- Keep axis names, units, tick labels, legends, and controls readable at desktop and narrow widths. Format attendance as a percentage and exam scores as scores. Use consistent precision and make key information available outside hover.

## Chart specifications

### Chart 1: Study Hours vs. Exam Scores (Plotly scatter)

- **What and why:** Use paired `Hours_Studied` and `Exam_Score` values to examine the direction, spread, and exceptions in their association. Use `Motivation_Level` as context.
- **How:** One point per eligible record. Horizontal and vertical position encode the original measurements. Hue encodes motivation level. A distinct linear fit summarizes all plotted students in the current global and brush selection. The disclosure explains that Plotly legend toggles change visibility only and describes coincident points. A time-series line would imply an ordering the records do not have.
- **Effectiveness:** Start with the implemented small, semi-transparent marks. Check the full upload and a small filtered cohort to balance overlap and point visibility. Keep exact coordinates, and explain that coincident points may represent multiple students. The trend line should remain distinguishable and use the full eligible selection.
- **Reading values:** Show study hours, exam score, attendance, motivation, and school type on hover. Check that every legend item fits at narrow widths and that the line is omitted when the selected study hours have no variation.

### Chart 2: Exam Scores Across Family Income Levels (Plotly box plot)

- **What and why:** Use income group and exam score to compare median, spread, and unusual observations across Low, Medium, and High. A chart of group means would conceal within-group variation.
- **How:** Fix the income group order on the horizontal axis and use one shared score scale vertically. The box spans Q1–Q3 with a distinct median line. Use the current linear quartile calculation and the default Plotly 1.5×IQR outlier rule. Whiskers reach the most extreme observed values within the fences, with more distant observations shown as separate points. [Plotly box trace reference](https://plotly.com/python/reference/box/)
- **Effectiveness:** Keep the median, box edges, whiskers, and outlier points visually distinct. Hover should identify Q1, median, and Q3, and report the actual score for an outlier. Include group counts with the income labels and explain whiskers and outliers in the disclosure.
- **Expressiveness:** Describe outliers as unusual within a group. Keep source scores visible, including values above 100 when the uploaded data contains them. Disclose when records are omitted because income or score is missing.

### Chart 3: Exam Score Distribution (Plotly histogram)

- **What and why:** Use the available exam scores in the selected cohort to identify where scores cluster, how broadly they spread, and where the tails lie.
- **How:** Use a numeric score axis with equal-width bins and a count axis that starts at zero. Bar height represents student count. Keep the current default of 5 score points and options of 1, 2, 5, and 10. Bin boundaries stay aligned to the same score multiples at a given width. The lower edge is included and the upper edge excluded, such as `65 to <70`.
- **Effectiveness:** Start at 5 points for the demo to show the overall distribution. Use finer bins to inspect concentrations and wider bins to summarize more broadly. At a fixed bin width, keep the score axis stable across selections from the same upload. Set the count axis from zero to just above the tallest bar in the current selection so small cohorts remain legible. Compare counts across selections using axis labels or hover values. Check that the sum of bin counts equals the selected records with valid exam scores.

### Chart 4: Student Performance Explorer (custom React/D3 parallel coordinates)

- **What and why:** Use complete profiles of study hours, attendance, sleep hours, previous scores, and exam score to find combinations of values and see how a selected cohort differs across the dashboard.
- **How:** Draw one polyline per complete record through five independently scaled numerical axes in this order: Hours Studied, Attendance (%), Sleep Hours, Previous Scores, Exam Score. Vertical position has meaning within its own axis. Read magnitudes from the axis ticks. Profiles and range intersections are the main task here; Chart 1 provides the more precise pairwise comparison.
- **Effectiveness:** The current component reduces base line opacity as the number of profiles grows. Keep the five axes and tick labels visible through dense areas. Emphasize hovered and selected lines and mute the remaining lines so the view retains context. Show brush bands, the selected count out of charted students, and a top-of-page indicator of the brushed axes. Check that an empty brush result reads as zero selected and can be cleared.
- **Expressiveness:** D3 publishes inclusive numeric ranges by dimension. A record must satisfy all active ranges and have values on all five axes. Keep these rules identical in the explorer and Dash callbacks. Show readable range labels and disclose which profiles are highlighted or omitted. If display-only sampling is introduced later, disclose it and compute selection and summaries from the full eligible cohort. A keyboard-operable range alternative is an accessibility follow-up.

## Cross-chart interaction and data states

- School Type, Motivation Level, and Parental Involvement apply together to define the shared cohort. Show the involvement dropdown alongside the existing controls and list only the available Low, Medium, and High levels in ordinal order. **All involvement levels** includes rows with missing or other involvement values. Show all three filters and the selected count in the active status. The explorer renders the cohort's complete profiles. A D3 brush narrows the cohort for Charts 1–3 and the KPIs while retaining the wider context in the explorer. The scatter refits its line, the box plot recomputes group summaries, and the histogram recounts its bins. Changing histogram bin width updates only the histogram.
- **Clear Brushes** restores the globally filtered cohort. **Reset Filters** restores all records in the active upload and five-point bins. A valid replacement upload resets the dashboard. Changing a global filter clears the previous brush so its ranges cannot silently apply to the new cohort.
- Before any valid upload, show the upload prompt. Show a status while validating. If a replacement fails, report the problem and keep the last valid dataset. For a zero-match selection, show zero students, display unavailable averages as em dashes, and leave a clear way to reset.
- Without a brush, individual charts use the records with the fields they need, and each KPI average uses available values for its metric. The student count includes all rows in the current selection. Use the complete-profile count in the explorer to make any denominator difference visible. Preserve unusual scores and document any future exclusion or axis-range adjustment.
- The KPI reference is the full valid upload. Show the selected value and its difference from that reference, using percentage points for attendance differences. Use a shared exam-score range for the scatter and box plot, aligned histogram bins with a selection-scaled count axis, and full complete-profile extents on the explorer axes.
- High Score Rate counts the share of students with valid exam scores strictly above the full upload’s 75th percentile (linear interpolation). Display the cutoff, the full-upload rate, and the change in percentage points. The cutoff stays fixed during filtering and brushing. Scores tied at the cutoff are excluded, so the baseline rate may differ from 25%. With no eligible scores, show an em dash.
- Describe findings as associations in the uploaded records and discuss sampling and provenance before generalizing. Verify the publisher's license before public redistribution.
- In Data Notes & Limitations, show mean exam scores and sample sizes for each supported parental involvement level with valid scores in the full upload. Report the spread between the highest and lowest unrounded means when at least two groups can be compared.

## Acceptance for the 6–8 minute presentation

1. On a laptop/projector and on a narrow screen, check that each title, insight, axis label, tick label, legend item, control, and chart-specific tooltip is legible. Verify keyboard access and visible focus for upload, selectors, bin width, reset, brush clearing, and the chart disclosures. Check color contrast and use labels, outlines, or counts to communicate selection. Track any browser or accessibility gaps as open items.
2. Upload the sample CSV from a fresh session. Read the student count and show one finding each about association, group spread, and overall distribution. Distinguish a median from an average and a bin count from a percentage.
3. Brush a documented range in the explorer, state which filters and profile requirements define the cohort, then show a specific change in another chart and a KPI. Clear the brush and reset filters so the audience can see the difference. Rehearse an empty-selection recovery and verify the full sequence fits the allotted time.

## Final report and change control

For each chart, record the What, Why, and How; the marks and channels; how the design supports effectiveness and expressiveness; and one rejected alternative. Document the filter and brush rules, data source and license, missing values and outlier treatment, limitations, changes from Tableau, and the presentation checks performed. Keep the four confirmed chart types and analytical purposes. Bring major chart or architecture changes to the team for approval.
