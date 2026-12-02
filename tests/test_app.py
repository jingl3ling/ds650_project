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
