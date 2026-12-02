# Student Performance Dashboard

NJIT DS650 final project for school academic advisors. The dashboard explores how study habits, attendance, and socioeconomic factors relate to exam performance.

## Run locally

```powershell
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:8050` and upload `data/StudentPerformanceFactors.csv`. The upload accepts a UTF-8, comma-separated CSV with the columns needed for the planned charts (up to 2 MB). A successful upload shows its row and column counts. The app keeps the chart fields in browser memory for the current page.

The scatter plot colors students by motivation level. Use **School Type** to filter the points and recalculate the overall linear trend for the selection.

## Data

Source: Ayesha Saher, [Student Performance Factors Dataset](https://www.kaggle.com/datasets/ayeshaseherr/student-performance). The license on the publisher's dataset card still needs to be verified before public redistribution.

The included CSV has 6,607 rows, 20 columns, 7 numerical fields, 13 categorical fields, and no exact duplicate rows. Missing values occur in Teacher Quality (78), Parental Education Level (90), and Distance from Home (67). One Exam Score is 101. The source CSV is unchanged. The upload parser preserves missing values and the score of 101, checks the required columns and numeric values, and derives no attributes at this stage.
