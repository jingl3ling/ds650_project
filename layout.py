from dash import dcc, html

from charts.boxplot import TITLE as BOX_PLOT_TITLE, create_boxplot
from charts.histogram import BIN_WIDTHS, DEFAULT_BIN_WIDTH, TITLE as HISTOGRAM_TITLE, create_histogram
from charts.scatter import TITLE as SCATTER_TITLE, empty_scatter
from charts.style import style_chart
from data_utils import MAX_CSV_BYTES
from student_dashboard_components import ParallelCoordinates


def summary_card(label, value_id):
    return html.Div(
        [html.Dt(label), html.Dd("—", id=value_id)],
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


def plot_card(card_id, title, graph_id, figure, control=None, description=None):
    heading_id = f"{card_id}-heading"
    heading = html.H2(title, id=heading_id)
    if description:
        heading = html.Div([heading, html.P(description)])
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
                            html.P(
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
                        ],
                        className="summary-grid",
                        **{"aria-label": "Selected student summary"},
                    ),
                    html.Div(
                        [
                            plot_card(
                                "scatter-card",
                                SCATTER_TITLE,
                                "study-hours-scatter",
                                empty_scatter("Upload a CSV to view the scatter plot."),
                                description=(
                                    "Color shows motivation. Students with the same study hours and score "
                                    "overlap. The linear trend uses all plotted students, even when "
                                    "legend items are hidden."
                                ),
                            ),
                            plot_card(
                                "boxplot-card",
                                BOX_PLOT_TITLE,
                                "family-income-boxplot",
                                create_boxplot(),
                                description=(
                                    "Boxes show the median and middle 50% of scores. Separate points are "
                                    "unusual within an income group."
                                ),
                            ),
                            plot_card(
                                "histogram-card",
                                HISTOGRAM_TITLE,
                                "exam-score-histogram",
                                create_histogram(),
                                control=bin_width,
                                description=(
                                    "Equal-width score intervals; bar height is the number of selected students."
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
                            html.H2("Interpreting the charts"),
                            html.P(
                                "Patterns describe the uploaded students. Associations do not "
                                "establish cause and may not generalize to other students."
                            ),
                            html.P(
                                "Charts use available values for their own fields. The explorer uses "
                                "complete five-axis profiles, and unusual scores are retained."
                            ),
                            html.P(
                                "Box-plot outliers are unusual within an income group, not assumed data "
                                "errors. Sampling and dataset provenance limit broader conclusions."
                            ),
                        ],
                        className="dashboard-card interpretation-card",
                    ),
                ],
                id="dashboard-body",
                hidden=True,
            ),
        ],
        className="dashboard-shell",
    )
