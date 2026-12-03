import json
from math import isfinite

import pandas as pd
from dash import Input, Output, State, html, no_update

from charts.boxplot import create_boxplot
from charts.histogram import DEFAULT_BIN_WIDTH, create_histogram
from charts.scatter import create_scatter, empty_scatter
from charts.style import style_chart
from data_utils import NUMERIC_COLUMNS, REQUIRED_COLUMNS, parse_uploaded_csv


def filter_students(records, school_type, motivation, brush_ranges=None):
    students = pd.DataFrame(records)
    if school_type is not None:
        students = students[students["School_Type"] == school_type]
    if motivation is not None:
        students = students[students["Motivation_Level"] == motivation]
    has_brush = False
    if isinstance(brush_ranges, dict):
        for column in NUMERIC_COLUMNS:
            bounds = brush_ranges.get(column)
            if not isinstance(bounds, list) or len(bounds) != 2:
                continue
            if not all(type(value) in (int, float) and isfinite(value) for value in bounds):
                continue
            low, high = bounds
            students = students[students[column].between(low, high)]
            has_brush = True
    if has_brush:
        students = students.dropna(subset=list(NUMERIC_COLUMNS))
    return students


def format_mean(values, suffix=""):
    mean = values.mean()
    return "—" if pd.isna(mean) else f"{mean:,.1f}{suffix}"


def register_callbacks(app):
    @app.callback(
        Output("student-data", "data"),
        Output("upload-status", "children"),
        Input("csv-upload", "contents"),
        State("csv-upload", "filename"),
        prevent_initial_call=True,
        running=[
            (Output("upload-progress", "hidden"), False, True),
            (Output("csv-upload", "disabled"), True, False),
        ],
    )
    def load_csv(contents, filename):
        if not contents:
            return no_update, no_update

        try:
            students = parse_uploaded_csv(contents, filename)
        except ValueError as error:
            return no_update, f"Upload failed. {error} The current dataset has not changed."

        chart_data = students.loc[:, list(REQUIRED_COLUMNS)]
        records = json.loads(chart_data.to_json(orient="records"))
        status = f"Loaded {filename} ({len(students):,} rows, {len(students.columns)} columns)."
        return records, status

    @app.callback(
        Output("school-type", "options"),
        Output("school-type", "value"),
        Output("school-type", "disabled"),
        Output("motivation-level", "options"),
        Output("motivation-level", "value"),
        Output("motivation-level", "disabled"),
        Output("score-bin-width", "value"),
        Output("reset-filters", "disabled"),
        Output("dashboard-body", "hidden"),
        Input("student-data", "data"),
        Input("reset-filters", "n_clicks"),
        prevent_initial_call=True,
    )
    def reset_filters(records, _reset_clicks):
        school_types = sorted({row["School_Type"] for row in records or [] if row["School_Type"]})
        motivations = {row["Motivation_Level"] for row in records or [] if row["Motivation_Level"]}
        levels = [level for level in ("Low", "Medium", "High") if level in motivations]
        levels.extend(sorted(motivations.difference(levels)))
        return (
            school_types, None, not school_types,
            levels, None, not levels,
            DEFAULT_BIN_WIDTH, not records, not records,
        )

    @app.callback(
        Output("brush-status", "children"),
        Input("parallel-coordinates", "ranges"),
        prevent_initial_call=True,
    )
    def show_active_brush(ranges):
        axes = [column.replace("_", " ") for column in NUMERIC_COLUMNS if column in (ranges or {})]
        if not axes:
            return None
        return [
            f"Active brush: {', '.join(axes)}. ",
            html.A("Review selection", href="#parallel-coordinates"),
        ]

    @app.callback(
        Output("parallel-coordinates", "rows"),
        Output("parallel-coordinates", "ranges"),
        Input("student-data", "data"),
        Input("school-type", "value"),
        Input("motivation-level", "value"),
        Input("reset-filters", "n_clicks"),
        prevent_initial_call=True,
    )
    def update_parallel_coordinates(records, school_type, motivation, _reset_clicks):
        if not records:
            return [], {}
        students = filter_students(records, school_type, motivation)
        coordinates = students.loc[:, list(NUMERIC_COLUMNS)]
        return json.loads(coordinates.to_json(orient="records")), {}

    @app.callback(
        Output("study-hours-scatter", "figure"),
        Output("family-income-boxplot", "figure"),
        Input("student-data", "data"),
        Input("school-type", "value"),
        Input("motivation-level", "value"),
        Input("parallel-coordinates", "ranges"),
        prevent_initial_call=True,
    )
    def update_charts(records, school_type, motivation, brush_ranges):
        if records:
            students = filter_students(records, school_type, motivation, brush_ranges)
            scatter = create_scatter(students)
            boxplot = create_boxplot(students)
        else:
            scatter = empty_scatter("Upload a CSV to view the scatter plot.")
            boxplot = create_boxplot()
        return style_chart(scatter, scatter=True), style_chart(boxplot)

    @app.callback(
        Output("exam-score-histogram", "figure"),
        Input("student-data", "data"),
        Input("school-type", "value"),
        Input("motivation-level", "value"),
        Input("score-bin-width", "value"),
        Input("parallel-coordinates", "ranges"),
        prevent_initial_call=True,
    )
    def update_histogram(records, school_type, motivation, bin_width, brush_ranges):
        if not records:
            return style_chart(create_histogram())
        students = filter_students(records, school_type, motivation, brush_ranges)
        return style_chart(create_histogram(students, bin_width))

    @app.callback(
        Output("summary-students", "children"),
        Output("summary-exam-score", "children"),
        Output("summary-study-hours", "children"),
        Output("summary-attendance", "children"),
        Input("student-data", "data"),
        Input("school-type", "value"),
        Input("motivation-level", "value"),
        Input("parallel-coordinates", "ranges"),
        prevent_initial_call=True,
    )
    def update_summary(records, school_type, motivation, brush_ranges):
        if not records:
            return "—", "—", "—", "—"
        students = filter_students(records, school_type, motivation, brush_ranges)
        return (
            f"{len(students):,}",
            format_mean(students["Exam_Score"]),
            format_mean(students["Hours_Studied"]),
            format_mean(students["Attendance"], "%"),
        )
