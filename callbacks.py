import json

import pandas as pd
from dash import Input, Output, State, no_update

from charts.boxplot import create_boxplot
from charts.histogram import create_histogram
from charts.scatter import create_scatter, empty_scatter
from data_utils import REQUIRED_COLUMNS, parse_uploaded_csv


def students_for_school(records, school_type):
    students = pd.DataFrame(records)
    if school_type is not None:
        students = students[students["School_Type"] == school_type]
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
        Output("study-hours-scatter", "figure"),
        Output("family-income-boxplot", "figure"),
        Input("student-data", "data"),
        Input("school-type", "value"),
        prevent_initial_call=True,
    )
    def update_charts(records, school_type):
        if not records:
            return empty_scatter("Upload a CSV to view the scatter plot."), create_boxplot()

        students = students_for_school(records, school_type)
        return create_scatter(students), create_boxplot(students)

    @app.callback(
        Output("exam-score-histogram", "figure"),
        Input("student-data", "data"),
        Input("school-type", "value"),
        Input("score-bin-width", "value"),
        prevent_initial_call=True,
    )
    def update_histogram(records, school_type, bin_width):
        if not records:
            return create_histogram()
        students = students_for_school(records, school_type)
        return create_histogram(students, bin_width)
