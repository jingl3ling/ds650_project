from dash import dcc, html

from charts.boxplot import create_boxplot
from charts.histogram import BIN_WIDTHS, DEFAULT_BIN_WIDTH, create_histogram
from charts.scatter import empty_scatter
from data_utils import MAX_CSV_BYTES
from student_dashboard_components import ParallelCoordinates


def summary_card(label, value_id):
    return html.Div(
        [html.Dt(label), html.Dd("—", id=value_id)],
        className="summary-card",
    )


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
                        className="dashboard-filter",
                    ),
                    html.Div(
                        [
                            html.Label("Motivation Level", htmlFor="motivation-level"),
                            dcc.Dropdown(
                                id="motivation-level",
                                options=[],
                                placeholder="All motivation levels",
                                disabled=True,
                            ),
                        ],
                        className="dashboard-filter",
                    ),
                    html.Button(
                        "Reset Filters",
                        id="reset-filters",
                        n_clicks=0,
                        type="button",
                        disabled=True,
                    ),
                ],
                className="dashboard-controls",
            ),
            html.Dl(
                [
                    summary_card("Total Students", "summary-students"),
                    summary_card("Average Exam Score", "summary-exam-score"),
                    summary_card("Average Study Hours", "summary-study-hours"),
                    summary_card("Average Attendance", "summary-attendance"),
                ],
                className="summary-grid",
                **{"aria-label": "Selected student summary"},
            ),
            ParallelCoordinates(id="parallel-coordinates"),
            dcc.Graph(
                id="study-hours-scatter",
                figure=empty_scatter("Upload a CSV to view the scatter plot."),
            ),
            dcc.Graph(id="family-income-boxplot", figure=create_boxplot()),
            html.Div(
                [
                    html.Label("Score Bin Width", htmlFor="score-bin-width"),
                    dcc.Dropdown(
                        id="score-bin-width",
                        options=[
                            {"label": f"{width} {'point' if width == 1 else 'points'}", "value": width}
                            for width in BIN_WIDTHS
                        ],
                        value=DEFAULT_BIN_WIDTH,
                        clearable=False,
                        searchable=False,
                    ),
                ],
                style={"maxWidth": "20rem"},
            ),
            dcc.Graph(id="exam-score-histogram", figure=create_histogram()),
        ]
    )
