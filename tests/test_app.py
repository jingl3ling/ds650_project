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

    def update_charts(self, records, school_type, ranges=None, motivation=None):
        result = self.client.post(
            "/_dash-update-component",
            json={
                "output": "..study-hours-scatter.figure...family-income-boxplot.figure..",
                "outputs": [
                    {"id": "study-hours-scatter", "property": "figure"},
                    {"id": "family-income-boxplot", "property": "figure"},
                ],
                "inputs": [
                    {"id": "student-data", "property": "data", "value": records},
                    {"id": "school-type", "property": "value", "value": school_type},
                    {"id": "motivation-level", "property": "value", "value": motivation},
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
            "Motivation_Level,School_Type,Family_Income\n"
            "12,85,7,74,82,High,Public,Medium\n"
        )
        self.assertEqual(len(response["student-data"]["data"]), 1)
        self.assertEqual(response["student-data"]["data"][0]["Exam_Score"], 82)
        self.assertIn("Loaded students.csv", response["upload-status"]["children"])

    def test_invalid_upload_leaves_data_unchanged(self):
        response = self.upload_csv("Exam_Score\n82\n")
        self.assertNotIn("student-data", response)
        self.assertIn("Missing required columns", response["upload-status"]["children"])

    def test_scatter_recalculates_trend_for_selected_school_type(self):
        response = self.upload_csv(
            "Hours_Studied,Attendance,Sleep_Hours,Previous_Scores,Exam_Score,"
            "Motivation_Level,School_Type,Family_Income\n"
            "10,85,7,74,60,High,Public,Medium\n"
            "20,90,7,82,80,High,Public,Medium\n"
            "15,95,8,85,100,Low,Private,High\n"
        )
        records = response["student-data"]["data"]
        charts = self.update_charts(records, "Public")
        traces = charts["study-hours-scatter"]["figure"]["data"]
        self.assertEqual([trace["name"] for trace in traces], ["High", "Linear Trend"])
        self.assertEqual(traces[-1]["x"], [10, 20])
        self.assertEqual(traces[-1]["y"], [60, 80])

    def test_boxplot_groups_filtered_scores_by_family_income(self):
        response = self.upload_csv(
            "Hours_Studied,Attendance,Sleep_Hours,Previous_Scores,Exam_Score,"
            "Motivation_Level,School_Type,Family_Income\n"
            "20,90,7,82,85,High,Public,High\n"
            "10,85,7,74,60,High,Public,Low\n"
            "15,95,8,85,100,Low,Private,Medium\n"
            "12,88,7,81,75,Medium,Public,\n"
            "13,85,7,80,,Medium,Public,Low\n"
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

    def update_histogram(self, records, school_type, bin_width, ranges=None, motivation=None):
        result = self.client.post(
            "/_dash-update-component",
            json={
                "output": "exam-score-histogram.figure",
                "outputs": {"id": "exam-score-histogram", "property": "figure"},
                "inputs": [
                    {"id": "student-data", "property": "data", "value": records},
                    {"id": "school-type", "property": "value", "value": school_type},
                    {"id": "motivation-level", "property": "value", "value": motivation},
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
            "Motivation_Level,School_Type,Family_Income\n"
            "10,85,7,74,69,High,Public,Medium\n"
            "20,90,7,82,70,High,Public,Medium\n"
            "22,90,7,83,74,High,Public,Medium\n"
            "15,95,8,85,101,Low,Private,High\n"
            "13,85,7,80,,Medium,Public,Low\n"
        )
        records = response["student-data"]["data"]
        bars = self.update_histogram(records, "Public", 5)["data"][0]
        self.assertEqual(bars["customdata"], ["65 to <70", "70 to <75"])
        self.assertEqual(bars["y"], [1, 2])
        self.assertEqual(bars["width"], 5)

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
            "Motivation_Level,School_Type,Family_Income\n"
            "10,90,7,74,60,High,Public,Medium\n"
            "20,89,7,82,80,High,Public,Low\n"
            "24,92,8,85,101,Low,Private,High\n"
            "18,91,,82,82,High,Public,Low\n"
        )
        records = response["student-data"]["data"]
        ranges = {"Attendance": [89, 100], "Hours_Studied": [15, 30]}
        charts = self.update_charts(records, "Public", ranges)
        scatter = charts["study-hours-scatter"]["figure"]["data"]
        self.assertEqual([trace["name"] for trace in scatter], ["High"])
        self.assertEqual(charts["family-income-boxplot"]["figure"]["data"][0]["y"], [80])
        self.assertEqual(self.update_histogram(records, "Public", 5, ranges)["data"][0]["y"], [1])

    def update_summary(self, records, school_type, motivation, ranges=None):
        metrics = [
            "summary-students", "summary-exam-score",
            "summary-study-hours", "summary-attendance",
        ]
        result = self.client.post(
            "/_dash-update-component",
            json={
                "output": ".." + "...".join(f"{metric}.children" for metric in metrics) + "..",
                "outputs": [{"id": metric, "property": "children"} for metric in metrics],
                "inputs": [
                    {"id": "student-data", "property": "data", "value": records},
                    {"id": "school-type", "property": "value", "value": school_type},
                    {"id": "motivation-level", "property": "value", "value": motivation},
                    {"id": "parallel-coordinates", "property": "ranges", "value": ranges or {}},
                ],
                "changedPropIds": ["motivation-level.value"],
            },
        )
        self.assertEqual(result.status_code, 200)
        response = result.get_json()["response"]
        return [response[metric]["children"] for metric in metrics]

    def test_summary_matches_charts_and_skips_missing_values_in_averages(self):
        response = self.upload_csv(
            "Hours_Studied,Attendance,Sleep_Hours,Previous_Scores,Exam_Score,"
            "Motivation_Level,School_Type,Family_Income\n"
            "10,75,7,74,60,High,Public,Medium\n"
            "20,85,7,82,80,High,Public,Low\n"
            "22,80,7,83,,High,Public,Low\n"
            "14,90,7,78,90,Low,Public,Low\n"
            "24,95,8,85,101,High,Private,High\n"
        )
        records = response["student-data"]["data"]
        self.assertEqual(
            self.update_summary(records, "Public", "High"),
            ["3", "70.0", "17.3", "80.0%"],
        )
        ranges = {"Attendance": [80, 100]}
        self.assertEqual(
            self.update_summary(records, "Public", "High", ranges),
            ["1", "80.0", "20.0", "85.0%"],
        )
        charts = self.update_charts(records, "Public", ranges, motivation="High")
        self.assertEqual(charts["family-income-boxplot"]["figure"]["data"][0]["y"], [80])
        histogram = self.update_histogram(records, "Public", 5, ranges, motivation="High")
        self.assertEqual(histogram["data"][0]["customdata"], ["80 to <85"])
        self.assertEqual(self.update_summary(records, "Private", "Low"), ["0", "—", "—", "—"])
