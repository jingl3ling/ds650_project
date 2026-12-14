import base64
import unittest

from app import server


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.client = server.test_client()

    def upload_csv(self, csv_text):
        payload = base64.b64encode(csv_text.encode("utf-8")).decode("ascii")
        result = self.client.post(
            "/_dash-update-component",
            json={
                "output": "..student-data.data...upload-status.children..",
                "outputs": [
                    {"id": "student-data", "property": "data"},
                    {"id": "upload-status", "property": "children"},
                ],
                "inputs": [
                    {
                        "id": "csv-upload",
                        "property": "contents",
                        "value": f"data:text/csv;base64,{payload}",
                    }
                ],
                "state": [
                    {"id": "csv-upload", "property": "filename", "value": "students.csv"}
                ],
                "changedPropIds": ["csv-upload.contents"],
            },
        )
        self.assertEqual(result.status_code, 200)
        return result.get_json()["response"]

    def update_charts(self, records, school_type, ranges=None, motivation=None, involvement=None):
        result = self.client.post(
            "/_dash-update-component",
            json={
                "output": "..study-hours-scatter.figure...family-income-boxplot.figure"
                          "...scatter-card-insight.children...boxplot-card-insight.children..",
                "outputs": [
                    {"id": "study-hours-scatter", "property": "figure"},
                    {"id": "family-income-boxplot", "property": "figure"},
                    {"id": "scatter-card-insight", "property": "children"},
                    {"id": "boxplot-card-insight", "property": "children"},
                ],
                "inputs": [
                    {"id": "student-data", "property": "data", "value": records},
                    {"id": "school-type", "property": "value", "value": school_type},
                    {"id": "motivation-level", "property": "value", "value": motivation},
                    {"id": "parental-involvement", "property": "value", "value": involvement},
                    {"id": "parallel-coordinates", "property": "ranges", "value": ranges or {}},
                ],
                "changedPropIds": ["school-type.value"],
            },
        )
        self.assertEqual(result.status_code, 200)
        return result.get_json()["response"]

    def test_dashboard_loads(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        layout = self.client.get("/_dash-layout")
        self.assertEqual(layout.status_code, 200)
        self.assertIn(b"csv-upload", layout.data)

    def test_valid_upload_updates_data(self):
        response = self.upload_csv(
            "Hours_Studied,Attendance,Sleep_Hours,Previous_Scores,Exam_Score,"
            "Motivation_Level,School_Type,Family_Income,Parental_Involvement\n"
            "12,85,7,74,82,High,Public,Medium,Medium\n"
        )
        self.assertEqual(len(response["student-data"]["data"]), 1)
        self.assertEqual(response["student-data"]["data"][0]["Exam_Score"], 82)
        self.assertEqual(response["student-data"]["data"][0]["Parental_Involvement"], "Medium")
        self.assertIn("Loaded students.csv", response["upload-status"]["children"])

    def test_invalid_upload_leaves_data_unchanged(self):
        response = self.upload_csv("Exam_Score\n82\n")
        self.assertNotIn("student-data", response)
        self.assertIn("Missing required columns", response["upload-status"]["children"])

    def test_parental_involvement_combines_with_global_filters_and_brush(self):
        records = self.upload_csv(
            "Hours_Studied,Attendance,Sleep_Hours,Previous_Scores,Exam_Score,"
            "Motivation_Level,School_Type,Family_Income,Parental_Involvement\n"
            "10,75,7,74,60,High,Public,Medium,Low\n"
            "20,85,7,82,80,High,Public,Low,High\n"
            "24,95,8,85,100,High,Public,High,High\n"
            "15,90,7,85,90,High,Private,High,High\n"
            "12,90,7,85,70,Low,Public,Low,High\n"
            "22,90,7,85,85,High,Public,Low,\n"
        )["student-data"]["data"]
        self.assertIsNone(records[-1]["Parental_Involvement"])
        self.assertEqual(self.update_summary(records, None, None)[0], "6")
        self.assertEqual(self.update_summary(records, None, None, involvement="High")[0], "4")
        ranges = {"Attendance": [90, 100]}
        args = (records, "Public", "High", ranges)
        self.assertEqual(
            self.update_summary(*args, involvement="High"), ["1", "100.00", "24.0", "95.0%"],
        )
        self.assertEqual(self.update_summary(*args, involvement="High", high_scores=True), [
            "100.0%", "Full upload: 33.3% · Change: +66.7 pp",
            "Score > 88.75 (full-upload 75th percentile)",
        ])
        self.assertEqual(self.update_summary(*args, involvement="Low"), ["0", "—", "—", "—"])
        charts = self.update_charts(records, "Public", ranges, motivation="High", involvement="High")
        self.assertEqual(charts["study-hours-scatter"]["figure"]["data"][0]["customdata"], [[95, "Public"]])
        self.assertEqual(charts["family-income-boxplot"]["figure"]["data"][0]["y"], [100])
        histogram = self.update_histogram(records, "Public", 5, ranges, motivation="High", involvement="High")
        self.assertEqual(histogram["data"][0]["y"], [1])
        self.assertEqual(histogram["layout"]["xaxis"]["range"], [60, 105])

    def test_scatter_recalculates_trend_for_selected_school_type(self):
        response = self.upload_csv(
            "Hours_Studied,Attendance,Sleep_Hours,Previous_Scores,Exam_Score,"
            "Motivation_Level,School_Type,Family_Income,Parental_Involvement\n"
            "10,85,7,74,60,High,Public,Medium,Medium\n"
            "20,90,7,82,80,High,Public,Medium,Medium\n"
            "15,95,8,85,100,Low,Private,High,Medium\n"
        )
        records = response["student-data"]["data"]
        charts = self.update_charts(records, "Public")
        traces = charts["study-hours-scatter"]["figure"]["data"]
        self.assertEqual([trace["name"] for trace in traces], ["High", "Linear Trend"])
        self.assertEqual(traces[-1]["x"], [10, 20])
        self.assertEqual(traces[-1]["y"], [60, 80])
        unfiltered = self.update_charts(records, None)
        for chart_id in ("study-hours-scatter", "family-income-boxplot"):
            self.assertEqual(
                charts[chart_id]["figure"]["layout"]["yaxis"]["range"],
                unfiltered[chart_id]["figure"]["layout"]["yaxis"]["range"],
            )
        self.assertIn("across 3 students", unfiltered["scatter-card-insight"]["children"])
        self.assertIn("students with both values", charts["scatter-card-insight"]["children"])

    def test_boxplot_groups_filtered_scores_by_family_income(self):
        response = self.upload_csv(
            "Hours_Studied,Attendance,Sleep_Hours,Previous_Scores,Exam_Score,"
            "Motivation_Level,School_Type,Family_Income,Parental_Involvement\n"
            "20,90,7,82,85,High,Public,High,Medium\n"
            "10,85,7,74,60,High,Public,Low,Medium\n"
            "15,95,8,85,100,Low,Private,Medium,Medium\n"
            "12,88,7,81,75,Medium,Public,,Medium\n"
            "13,85,7,80,,Medium,Public,Low,Medium\n"
        )
        records = response["student-data"]["data"]
        charts = self.update_charts(records, "Public")
        figure = charts["family-income-boxplot"]["figure"]
        box = figure["data"][0]
        self.assertEqual(figure["layout"]["xaxis"]["categoryarray"], ["Low", "Medium", "High"])
        self.assertEqual(box["x"], ["High", "Low"])
        self.assertEqual(box["y"], [85, 60])
        self.assertEqual(box["boxpoints"], "outliers")

        charts = self.update_charts(records, "Other")
        self.assertEqual(charts["family-income-boxplot"]["figure"]["data"], [])

    def update_histogram(self, records, school_type, bin_width, ranges=None, motivation=None, involvement=None):
        result = self.client.post(
            "/_dash-update-component",
            json={
                "output": "..exam-score-histogram.figure...histogram-card-insight.children..",
                "outputs": [
                    {"id": "exam-score-histogram", "property": "figure"},
                    {"id": "histogram-card-insight", "property": "children"},
                ],
                "inputs": [
                    {"id": "student-data", "property": "data", "value": records},
                    {"id": "school-type", "property": "value", "value": school_type},
                    {"id": "motivation-level", "property": "value", "value": motivation},
                    {"id": "parental-involvement", "property": "value", "value": involvement},
                    {"id": "score-bin-width", "property": "value", "value": bin_width},
                    {"id": "parallel-coordinates", "property": "ranges", "value": ranges or {}},
                ],
                "changedPropIds": ["score-bin-width.value"],
            },
        )
        self.assertEqual(result.status_code, 200)
        return result.get_json()["response"]["exam-score-histogram"]["figure"]

    def test_histogram_bins_filtered_scores(self):
        response = self.upload_csv(
            "Hours_Studied,Attendance,Sleep_Hours,Previous_Scores,Exam_Score,"
            "Motivation_Level,School_Type,Family_Income,Parental_Involvement\n"
            "10,85,7,74,69,High,Public,Medium,Medium\n"
            "20,90,7,82,70,High,Public,Medium,Medium\n"
            "22,90,7,83,74,High,Public,Medium,Medium\n"
            "15,95,8,85,101,Low,Private,High,Medium\n"
            "13,85,7,80,,Medium,Public,Low,Medium\n"
        )
        records = response["student-data"]["data"]
        histogram = self.update_histogram(records, "Public", 5)
        bars = histogram["data"][0]
        self.assertEqual(bars["customdata"], ["65 to <70", "70 to <75"])
        self.assertEqual(bars["y"], [1, 2])
        self.assertEqual(bars["width"], 5)
        self.assertEqual(histogram["layout"]["xaxis"]["range"], [65, 105])
        self.assertEqual(histogram["layout"]["yaxis"]["range"], [0, 2.1])

        brushed = self.update_histogram(records, "Public", 5, {"Exam_Score": [69, 69]})
        self.assertEqual(brushed["data"][0]["y"], [1])
        self.assertEqual(brushed["layout"]["xaxis"]["range"], [65, 105])
        self.assertEqual(brushed["layout"]["yaxis"]["range"], [0, 1.05])
        self.assertEqual(brushed["layout"]["yaxis"]["dtick"], 1)

        bars = self.update_histogram(records, "Public", 10)["data"][0]
        self.assertEqual(bars["customdata"], ["60 to <70", "70 to <80"])
        self.assertEqual(bars["y"], [1, 2])
        self.assertEqual(bars["width"], 10)

        bars = self.update_histogram(records, None, 5)["data"][0]
        self.assertEqual(bars["customdata"][-1], "100 to <105")
        self.assertEqual(sum(bars["y"]), 4)
        self.assertEqual(self.update_histogram(records, "Other", 5)["data"], [])

    def test_parallel_brush_filters_all_three_charts(self):
        response = self.upload_csv(
            "Hours_Studied,Attendance,Sleep_Hours,Previous_Scores,Exam_Score,"
            "Motivation_Level,School_Type,Family_Income,Parental_Involvement\n"
            "10,90,7,74,60,High,Public,Medium,Medium\n"
            "20,89,7,82,80,High,Public,Low,Medium\n"
            "24,92,8,85,101,Low,Private,High,Medium\n"
            "18,91,,82,82,High,Public,Low,Medium\n"
        )
        records = response["student-data"]["data"]
        ranges = {"Attendance": [89, 100], "Hours_Studied": [15, 30]}
        charts = self.update_charts(records, "Public", ranges)
        scatter = charts["study-hours-scatter"]["figure"]["data"]
        self.assertEqual([trace["name"] for trace in scatter], ["High"])
        self.assertEqual(charts["family-income-boxplot"]["figure"]["data"][0]["y"], [80])
        self.assertEqual(self.update_histogram(records, "Public", 5, ranges)["data"][0]["y"], [1])

    def update_summary(self, records, school_type, motivation, ranges=None, comparisons=False,
                       high_scores=False, involvement=None):
        metrics = [
            "summary-students", "summary-exam-score",
            "summary-study-hours", "summary-attendance",
        ]
        comparison_ids = [f"{metric}-comparison" for metric in metrics]
        high_score_ids = [
            "summary-high-score-rate", "summary-high-score-rate-comparison",
            "summary-high-score-rate-detail",
        ]
        outputs = metrics + comparison_ids + high_score_ids + ["brush-status"]
        result = self.client.post(
            "/_dash-update-component",
            json={
                "output": ".." + "...".join(f"{metric}.children" for metric in outputs) + "..",
                "outputs": [{"id": metric, "property": "children"} for metric in outputs],
                "inputs": [
                    {"id": "student-data", "property": "data", "value": records},
                    {"id": "school-type", "property": "value", "value": school_type},
                    {"id": "motivation-level", "property": "value", "value": motivation},
                    {"id": "parental-involvement", "property": "value", "value": involvement},
                    {"id": "parallel-coordinates", "property": "ranges", "value": ranges or {}},
                ],
                "changedPropIds": ["motivation-level.value"],
            },
        )
        self.assertEqual(result.status_code, 200)
        response = result.get_json()["response"]
        if high_scores:
            return [response[metric]["children"] for metric in high_score_ids]
        return [response[metric]["children"] for metric in (comparison_ids if comparisons else metrics)]

    def test_summary_matches_charts_and_skips_missing_values_in_averages(self):
        response = self.upload_csv(
            "Hours_Studied,Attendance,Sleep_Hours,Previous_Scores,Exam_Score,"
            "Motivation_Level,School_Type,Family_Income,Parental_Involvement\n"
            "10,75,7,74,60,High,Public,Medium,Medium\n"
            "20,85,7,82,80,High,Public,Low,Medium\n"
            "22,80,7,83,,High,Public,Low,Medium\n"
            "14,90,7,78,90,Low,Public,Low,Medium\n"
            "24,95,8,85,101,High,Private,High,Medium\n"
        )
        records = response["student-data"]["data"]
        self.assertEqual(
            self.update_summary(records, "Public", "High"),
            ["3", "70.00", "17.3", "80.0%"],
        )
        ranges = {"Attendance": [80, 100]}
        self.assertEqual(
            self.update_summary(records, "Public", "High", ranges),
            ["1", "80.00", "20.0", "85.0%"],
        )
        self.assertEqual(self.update_summary(records, "Public", "High", comparisons=True), [
            "Full upload: 5 · Change: -2",
            "Full upload: 82.75 · Change: -12.75 pts",
            "Full upload: 18.0 · Change: -0.7 h",
            "Full upload: 85.0% · Change: -5.0 pp",
        ])
        self.assertEqual(self.update_summary(records, "Public", "High", ranges, comparisons=True), [
            "Full upload: 5 · Change: -4",
            "Full upload: 82.75 · Change: -2.75 pts",
            "Full upload: 18.0 · Change: +2.0 h",
            "Full upload: 85.0% · Change: 0.0 pp",
        ])
        charts = self.update_charts(records, "Public", ranges, motivation="High")
        self.assertEqual(charts["family-income-boxplot"]["figure"]["data"][0]["y"], [80])
        histogram = self.update_histogram(records, "Public", 5, ranges, motivation="High")
        self.assertEqual(histogram["data"][0]["customdata"], ["80 to <85"])
        self.assertEqual(self.update_summary(records, "Private", "Low"), ["0", "—", "—", "—"])
        self.assertEqual(
            self.update_summary(records, "Private", "Low", comparisons=True)[1],
            "Full upload: 82.75 · Change: —",
        )
        replacement = self.upload_csv(
            "Hours_Studied,Attendance,Sleep_Hours,Previous_Scores,Exam_Score,"
            "Motivation_Level,School_Type,Family_Income,Parental_Involvement\n"
            "12,85,7,74,95,High,Public,Medium,Medium\n"
        )["student-data"]["data"]
        self.assertEqual(
            self.update_summary(replacement, None, None, comparisons=True)[1],
            "Full upload: 95.00 · Change: 0.00 pts",
        )

    def test_high_score_rate_uses_fixed_cutoff_and_excludes_ties_and_missing_scores(self):
        records = self.upload_csv(
            "Hours_Studied,Attendance,Sleep_Hours,Previous_Scores,Exam_Score,"
            "Motivation_Level,School_Type,Family_Income,Parental_Involvement\n"
            "10,75,7,74,60,Low,Public,Medium,Medium\n"
            "12,80,7,74,69,High,Public,Medium,Medium\n"
            "14,82,7,74,69,Low,Private,Medium,Medium\n"
            "16,85,7,74,69,Low,Private,Medium,Medium\n"
            "24,95,8,85,80,High,Public,High,Medium\n"
            "20,90,8,85,,High,Public,High,Medium\n"
        )["student-data"]["data"]
        cutoff = "Score > 69 (full-upload 75th percentile)"
        self.assertEqual(self.update_summary(records, "Public", "High", high_scores=True), [
            "50.0%", "Full upload: 20.0% · Change: +30.0 pp", cutoff,
        ])
        self.assertEqual(self.update_summary(
            records, "Public", "High", {"Attendance": [90, 100]}, high_scores=True,
        ), ["100.0%", "Full upload: 20.0% · Change: +80.0 pp", cutoff])
        self.assertEqual(self.update_summary(records, "Private", "High", high_scores=True), [
            "—", "Full upload: 20.0% · Change: —", cutoff,
        ])
        self.assertEqual(self.update_summary(
            [dict(records[0], Exam_Score=None)], None, None, high_scores=True,
        ), ["—", "Full upload: — · Change: —", "Cutoff unavailable: no exam scores."])
