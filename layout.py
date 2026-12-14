from dash import dcc, html

from charts.boxplot import TITLE as BOX_PLOT_TITLE, create_boxplot
from charts.histogram import BIN_WIDTHS, DEFAULT_BIN_WIDTH, TITLE as HISTOGRAM_TITLE, create_histogram
from charts.scatter import TITLE as SCATTER_TITLE, empty_scatter
from charts.style import style_chart
from data_utils import MAX_CSV_BYTES
from interpretation import BOX_SUMMARY, HISTOGRAM_SUMMARY, SCATTER_SUMMARY
from student_dashboard_components import ParallelCoordinates


def summary_card(label, value_id, show_detail=False):
    metric = [
        html.Span("—", id=value_id),
        html.Span(id=f"{value_id}-comparison", className="summary-comparison"),
    ]
    if show_detail:
        metric.append(html.Span(id=f"{value_id}-detail", className="summary-comparison"))
    return html.Div(
        [html.Dt(label), html.Dd(metric)],
        className="summary-card",
    )


def dropdown_field(label, control_id, **dropdown_props):
    return html.Div(
        [
            html.Label(label, htmlFor=control_id),
            dcc.Dropdown(id=control_id, **dropdown_props),
        ],
        className="dashboard-filter",
    )


def plot_card(card_id, title, graph_id, figure, summary, guide, control=None):
    heading_id = f"{card_id}-heading"
    heading = html.Div(
        [
            html.H2(title, id=heading_id),
            html.P(summary, id=f"{card_id}-insight", className="chart-insight"),
            html.Details(
                [html.Summary("How to read"), html.P(guide)],
                className="chart-help",
            ),
        ],
        className="chart-card-intro",
    )
    return html.Section(
        [
            html.Div([heading, control], className="chart-card-header"),
            html.Div(
                dcc.Graph(
                    id=graph_id,
                    figure=style_chart(figure),
                    responsive=True,
                    config={
                        "displaylogo": False,
                        "responsive": True,
                        "showTips": True,
                    },
                ),
                className="chart-plot",
            ),
        ],
        id=card_id,
        className="dashboard-card chart-card",
        **{"aria-labelledby": heading_id},
    )


def create_layout():
    bin_width = dropdown_field(
        "Score Bin Width",
        "score-bin-width",
        options=[
            {"label": f"{width} {'point' if width == 1 else 'points'}", "value": width}
            for width in BIN_WIDTHS
        ],
        value=DEFAULT_BIN_WIDTH,
        clearable=False,
        searchable=False,
    )
    return html.Main(
        [
            html.Header(
                [
                    html.H1("Student Performance Dashboard"),
                    html.P(
                        "Explore how study habits, attendance, and family income relate to exam scores."
                    ),
                    html.A(
                        "Student Performance Factors dataset",
                        href="https://www.kaggle.com/datasets/ayeshaseherr/student-performance",
                        target="_blank",
                        rel="noopener noreferrer",
                        className="dataset-link",
                    ),
                ],
                className="dashboard-header",
            ),
            html.Section(
                [
                    html.Div(
                        [
                            html.H2("Upload student data", id="upload-heading"),
                            html.P(
                                "Choose a Student Performance Factors CSV (up to 2 MB).",
                                id="upload-hint",
                            ),
                        ],
                        className="upload-info",
                    ),
                    dcc.Upload(
                        id="csv-upload",
                        children=html.Button(
                            "Select CSV file",
                            type="button",
                            className="button-primary",
                            **{"aria-describedby": "upload-hint"},
                        ),
                        accept=".csv",
                        multiple=False,
                        max_size=MAX_CSV_BYTES,
                        className="upload-action",
                    ),
                    html.P("No dataset loaded.", id="upload-status", role="status"),
                    html.P("Validating CSV…", id="upload-progress", role="status", hidden=True),
                ],
                className="dashboard-card upload-card",
                **{"aria-labelledby": "upload-heading"},
            ),
            dcc.Store(id="student-data", storage_type="memory"),
            html.Div(
                [
                    html.Section(
                        [
                            html.Div(
                                [
                                    dropdown_field(
                                        "School Type",
                                        "school-type",
                                        options=[],
                                        placeholder="All school types",
                                        disabled=True,
                                    ),
                                    dropdown_field(
                                        "Motivation Level",
                                        "motivation-level",
                                        options=[],
                                        placeholder="All motivation levels",
                                        disabled=True,
                                    ),
                                    dropdown_field(
                                        "Parental Involvement",
                                        "parental-involvement",
                                        options=[],
                                        placeholder="All involvement levels",
                                        clearable=False,
                                        disabled=True,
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
                            html.Div(
                                id="brush-status",
                                className="brush-status",
                                role="status",
                                **{"aria-live": "polite"},
                            ),
                        ],
                        className="dashboard-card filters-card",
                        **{"aria-label": "Dashboard filters"},
                    ),
                    html.Dl(
                        [
                            summary_card("Students in Selection", "summary-students"),
                            summary_card("Average Exam Score", "summary-exam-score"),
                            summary_card("Average Study Hours", "summary-study-hours"),
                            summary_card("Average Attendance", "summary-attendance"),
                            summary_card("High Score Rate", "summary-high-score-rate", show_detail=True),
                        ],
                        className="summary-grid",
                        **{"aria-label": "Selected student summary"},
                    ),
                    html.P(
                        "The first three chart titles summarize the full sample CSV at the default "
                        "bin width. The insights below the titles reflect your current selection.",
                        className="chart-insight",
                    ),
                    html.Div(
                        [
                            plot_card(
                                "scatter-card",
                                SCATTER_TITLE,
                                "study-hours-scatter",
                                empty_scatter("Upload a CSV to view the scatter plot."),
                                SCATTER_SUMMARY,
                                guide=(
                                    "Each dot is a student. Color shows motivation, and students with the "
                                    "same hours and score overlap. The linear fit and Pearson correlation "
                                    "use all plotted students. Legend toggles only change visibility."
                                ),
                            ),
                            plot_card(
                                "boxplot-card",
                                BOX_PLOT_TITLE,
                                "family-income-boxplot",
                                create_boxplot(),
                                BOX_SUMMARY,
                                guide=(
                                    "Each box shows the middle 50% of scores and the line marks the median. "
                                    "Whiskers reach the furthest scores within 1.5 times the box height from "
                                    "its edges. Points beyond the whiskers are unusual within their income group."
                                ),
                            ),
                            plot_card(
                                "histogram-card",
                                HISTOGRAM_TITLE,
                                "exam-score-histogram",
                                create_histogram(),
                                HISTOGRAM_SUMMARY,
                                control=bin_width,
                                guide=(
                                    "Bar heights count students. An interval includes its lower endpoint and "
                                    "excludes its upper endpoint. Use Score Bin Width to adjust detail. "
                                    "Keep the width fixed to compare the same intervals. The count axis "
                                    "starts at zero and adjusts to the current selection, so read the axis "
                                    "or hover counts when comparing selections."
                                ),
                            ),
                            html.Div(
                                ParallelCoordinates(id="parallel-coordinates"),
                                id="explorer-card",
                                className="dashboard-card chart-card",
                            ),
                        ],
                        className="chart-grid",
                    ),
                    html.Aside(
                        [
                            html.H2("Data Notes & Limitations", id="data-notes-heading"),
                            html.Dl(
                                [
                                    html.Div([
                                        html.Dt("Interpretation · Full upload"),
                                        html.Dd(html.Div(id="upload-interpretation")),
                                    ], className="data-notes-full"),
                                    html.Div([
                                        html.Dt("Missing data"),
                                        html.Dd("Charts use available values for their fields. The explorer "
                                                "and active brushes require all five axis values."),
                                    ]),
                                    html.Div([
                                        html.Dt("Outliers"),
                                        html.Dd("Box-plot outliers are unusual within their income group. "
                                                "The score axes retain unusual values."),
                                    ]),
                                    html.Div([
                                        html.Dt("Generalizability"),
                                        html.Dd("Patterns describe the uploaded students. Sampling and "
                                                "provenance limit broader conclusions and causal inference."),
                                    ]),
                                ],
                                className="data-notes-grid",
                            ),
                        ],
                        className="dashboard-card",
                        **{"aria-labelledby": "data-notes-heading"},
                    ),
                ],
                id="dashboard-body",
                hidden=True,
            ),
        ],
        className="dashboard-shell",
    )
