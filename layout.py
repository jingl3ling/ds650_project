from dash import dcc, html

from data_utils import MAX_CSV_BYTES


def create_layout():
    return html.Main(
        [
            html.H1("Student Performance Dashboard"),
            html.P("Upload a Student Performance Factors CSV to get started."),
            dcc.Upload(
                id="csv-upload",
                children=html.Button("Select CSV file", type="button"),
                accept=".csv",
                multiple=False,
                max_size=MAX_CSV_BYTES,
            ),
            html.P("No dataset loaded.", id="upload-status", role="status"),
            dcc.Store(id="student-data", storage_type="memory"),
        ]
    )
