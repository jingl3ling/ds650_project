# Student Performance Dashboard

NJIT DS650 final project for school academic advisors. The dashboard explores how study habits, attendance, and socioeconomic factors relate to exam performance.

## Run locally

```powershell
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:8050` and upload `data/StudentPerformanceFactors.csv`. The upload accepts a UTF-8, comma-separated CSV with the columns needed for the planned charts (up to 2 MB). A successful upload shows its row and column counts. The app keeps the chart fields in browser memory for the current page.

After upload, the scatter and box plots sit side by side on desktop. The histogram has its own row, and the parallel coordinates explorer spans the full width below. On narrow screens the four charts stack in the same order.

Use **School Type**, **Motivation Level**, and **Parental Involvement** together to filter all four charts and the summary cards. The CSV must include `Parental_Involvement`. Its dropdown lists the Low, Medium, and High levels present in the upload, in that order. Blank or other values remain included under **All involvement levels**. The student count includes every student in the current selection. Each average uses the students with a value for that metric, and attendance is displayed as a percentage.

Each KPI shows the full-upload baseline and the difference (selection minus baseline). Attendance differences are in percentage points (pp). The baseline and the descriptive comparisons at the bottom use the full valid upload and refresh on replacement. The scatter and box plot share the full upload's score range. At a fixed bin width, the histogram keeps its score range and adapts its zero-based count axis to the selection. The explorer axes use the full upload's complete profiles.

**Data Notes & Limitations** reports the mean exam score and number of valid scores for each available involvement level, plus the spread between the highest and lowest unrounded means when at least two groups have scores. These comparisons describe associations within the full upload.

**High Score Rate** is the share of students with a valid exam score strictly above the full upload's 75th percentile. The card shows the cutoff and the difference from the full-upload rate in percentage points. Ties at the cutoff can make the baseline differ from 25%.

The scatter plot colors students by motivation level and refits its trend line for the selection. The box plot compares exam score distributions by family income. Hover over a box to see its median and quartiles, or hover over an outlier to see its score. The box plot uses rows with both an income group and an exam score.

The histogram counts students in each score interval. Use **Score Bin Width** to choose intervals of 1, 2, 5, or 10 points. Hover over a bar to see its interval and student count.

In **Student Performance Explorer**, drag along one or more axes to filter the three Plotly charts and the summary to students who match every brushed range. The explorer uses rows with all five axis values. The Plotly charts can still use incomplete rows when there is no brush and their own required values are present. **Clear Brushes** removes only the brush selection. Changing any global filter clears the brush. **Reset Filters** restores all students in the current upload and resets the histogram to five-point bins.

## Develop the Dash component

Dash serves the built component from `student_dashboard_components/`, so running the app only requires Python. After changing the React or D3 source, use Node.js 24 to rebuild the component and include the updated bundle and license file with the source change.

```text
cd components
npm ci
npm run check
npm run build
npx playwright install chromium
npm run test:e2e
```

The browser test starts Dash on port 8061. Run the Python callback tests from the repository root with `python -m unittest discover -s tests -v`.

## Data

Source: Ayesha Saher, [Student Performance Factors Dataset](https://www.kaggle.com/datasets/ayeshaseherr/student-performance). The license on the publisher's dataset card still needs to be verified before public redistribution.

The included CSV has 6,607 rows, 20 columns, 7 numerical fields, 13 categorical fields, and no exact duplicate rows. Missing values occur in Teacher Quality (78), Parental Education Level (90), and Distance from Home (67). One Exam Score is 101. The source CSV is unchanged. The upload parser preserves missing values and the score of 101, checks the required columns and numeric values, and derives no attributes at this stage.
