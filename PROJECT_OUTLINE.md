# Student Performance Dashboard | Project Outline

## Project identity

**Title:** Understanding Student Academic Performance Through Interactive Data Visualization  
**Course:** NJIT Graduate Data Visualization, Group Final Project  
**Dataset:** Student Performance Factors (`StudentPerformanceFactors.csv`)  
**Source:** https://www.kaggle.com/datasets/ayeshaseherr/student-performance  
**Audience:** School academic advisors  
**Research question:** How do study habits, attendance, and socioeconomic factors relate to student exam performance?

## Non-negotiable course requirements

- Use a dataset with **at least 1,000 rows, 12 columns, 4 categorical attributes, and 4 numerical attributes**.
- Identify and cite the original data source **and license**. Document missing values, type corrections, and derived variables.
- Implement **exactly four primary interactive visualizations** with at least two chart types.
- At least one chart must show a relationship between two or more quantitative variables.
- At least one chart must show a distribution, temporal trend, or geographic pattern. A map is **not required**.
- Implement at least one **original custom chart as a Dash custom component** using JavaScript/React/D3 (not a Plotly replacement).
- Every chart needs at least one interaction; provide at least two Dash callback-driven controls and at least one cross-chart interaction.
- Provide **CSV upload**, with charts generated from the uploaded dataset rather than hard-coded examples.
- Host a publicly accessible Dash application and keep it available until final grades are posted. Maintain a GitHub repository and README, and submit the required dataset and dependency file.
- Submit the Tableau draft milestone, then the final **3–5 page IEEE double-column PDF** and **6–8 minute presentation**.
- All three members should contribute across design, implementation, testing, writing, and presentation. Track contributions honestly.

## Confirmed visualizations

| # | Visualization | Main question | Core mapping | Implementation |
|---|---|---|---|---|
| 1 | Study Hours vs. Exam Scores | Are study hours associated with exam scores? | X: `Hours_Studied`, Y: `Exam_Score`, color: `Motivation_Level` | Dash + Plotly scatter, linear trend line |
| 2 | Exam Scores Across Family Income Levels | How do score distributions compare across income groups? | X: `Family_Income`, Y: `Exam_Score` | Dash + Plotly box plot |
| 3 | Exam Score Distribution | Where do exam scores concentrate? | X: `Exam_Score` bins, Y: count | Dash + Plotly histogram |
| 4 | Student Performance Explorer | What combinations of academic and lifestyle factors appear together? | `Hours_Studied`, `Attendance`, `Sleep_Hours`, `Previous_Scores`, `Exam_Score` | **Custom Dash component with React + D3 parallel coordinates**, brushing and cross-filtering |

**Do not replace Chart 4 with a heatmap without an explicit team decision.** Shared filters and chart interactions may reuse attributes, but each chart should answer a distinct question.

## Expected dashboard functionality

- Upload a compatible CSV and validate the expected schema and data types; present actionable errors for malformed files.
- Global controls: school type, motivation level, and parental involvement. The histogram bin-width control applies only to Chart 3.
- Summary KPIs: filtered student count, average exam score, average study hours, average attendance, and high score rate.
- Helpful hover tooltips, explicit missing-data handling, reset filters, and a visible active-filter state.
- Brush on the custom parallel coordinates chart to update other visualizations via Dash callbacks.
- Use one consistent filtered dataset across KPI cards and charts.
- Avoid implying correlation is causation or generalizing beyond this dataset.

## Dataset validation notes

The initial audit of the checked-in CSV verified 6,607 rows, 20 columns, 7 numerical fields, 13 categorical fields, and zero exact duplicate rows. Missing values occur in `Teacher_Quality` (78), `Parental_Education_Level` (90), and `Distance_from_Home` (67). The source contains one `Exam_Score` of 101, which is retained. Verify the publisher's license and provenance, and rerun the audit against the final report dataset.

## Milestones and status

- [x] Select Student Performance Factors dataset.
- [x] Confirm four-chart concept.
- [x] Tableau Chart 1 prototype: scatter, motivation color, school type filter, linear trend line, tooltip.
- [ ] Tableau Charts 2–4 and combined dashboard.
- [x] Audit original CSV dimensions, types, missingness, duplicates, and outliers.
- [ ] Verify dataset license and provenance on the source record.
- [x] Establish runnable Dash app and repository structure with basic GitHub CI.
- [x] Implement validated CSV upload and shared school-type filtering.
- [x] Implement three Plotly charts.
- [x] Add global motivation filtering, dynamic KPIs, and dashboard-wide reset.
- [x] Add global parental involvement filtering and full-upload exam-score comparisons by involvement level.
- [x] Implement the React/D3 custom Dash component and link brushing to the three Plotly charts.
- [x] Implement the responsive three-row dashboard layout.
- [ ] Complete the final accessibility review.
- [ ] Obtain repository-owner authorization for the Render connection, then deploy and test a fresh-session upload.
- [ ] IEEE report with what/why/how, visual channels, rejected alternatives, and limitations.
- [ ] Presentation and documented member contributions.

## Completion criteria

Project is ready only when a fresh user can open the public URL, upload a valid CSV, see all four charts, interact with each chart, brush Chart 4 to update another chart, reset filters, and obtain correct updated KPI values. All course deliverables and repository instructions must also be complete.
