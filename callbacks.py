import json
from math import isfinite

import pandas as pd
from dash import Input, Output, State, no_update

from charts.boxplot import create_boxplot
from charts.histogram import create_histogram
from charts.scatter import create_scatter, empty_scatter
from data_utils import NUMERIC_COLUMNS, REQUIRED_COLUMNS, parse_uploaded_csv


def filter_students(records, school_type, brush_ranges=None):
    students = pd.DataFrame(records)
    if school_type is not None:
        students = students[students["School_Type"] == school_type]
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


def register_callbacks(app):
    @app.callback(
        Output("student-data", "data"),
        Output("upload-status", "children"),
        Input("csv-upload", "contents"),
        State("csv-upload", "filename"),
        prevent_initial_call=True,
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
        Input("student-data", "data"),
        prevent_initial_call=True,
    )
    def update_school_types(records):
        school_types = sorted({row["School_Type"] for row in records or [] if row["School_Type"]})
        return school_types, None, not school_types

    @app.callback(
        Output("parallel-coordinates", "rows"),
        Output("parallel-coordinates", "ranges"),
        Input("student-data", "data"),
        Input("school-type", "value"),
        prevent_initial_call=True,
    )
    def update_parallel_coordinates(records, school_type):
        if not records:
            return [], {}
        students = filter_students(records, school_type)
        coordinates = students.loc[:, list(NUMERIC_COLUMNS)]
        return json.loads(coordinates.to_json(orient="records")), {}

    @app.callback(
        Output("study-hours-scatter", "figure"),
        Output("family-income-boxplot", "figure"),
        Input("student-data", "data"),
        Input("school-type", "value"),
        Input("parallel-coordinates", "ranges"),
        prevent_initial_call=True,
    )
    def update_charts(records, school_type, brush_ranges):
        if not records:
            return empty_scatter("Upload a CSV to view the scatter plot."), create_boxplot()

        students = filter_students(records, school_type, brush_ranges)
        return create_scatter(students), create_boxplot(students)

    @app.callback(
        Output("exam-score-histogram", "figure"),
        Input("student-data", "data"),
        Input("school-type", "value"),
        Input("score-bin-width", "value"),
        Input("parallel-coordinates", "ranges"),
        prevent_initial_call=True,
    )
    def update_histogram(records, school_type, bin_width, brush_ranges):
        if not records:
            return create_histogram()
        students = filter_students(records, school_type, brush_ranges)
        return create_histogram(students, bin_width)
