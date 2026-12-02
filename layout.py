from dash import dcc, html

from charts.boxplot import create_boxplot
from charts.scatter import empty_scatter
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
            html.Div(
                [
                    html.Label("School Type", htmlFor="school-type"),
                    dcc.Dropdown(
                        id="school-type",
                        options=[],
                        placeholder="All school types",
                        disabled=True,
                    ),
                ],
                style={"maxWidth": "20rem"},
            ),
            dcc.Graph(
                id="study-hours-scatter",
                figure=empty_scatter("Upload a CSV to view the scatter plot."),
            ),
            dcc.Graph(id="family-income-boxplot", figure=create_boxplot()),
        ]
    )
