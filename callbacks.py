from math import isfinite

import pandas as pd
from dash import Input, Output, State, html, no_update

from charts.boxplot import create_boxplot
from charts.histogram import DEFAULT_BIN_WIDTH, create_histogram
from charts.scatter import create_scatter, empty_scatter
from charts.style import padded_range, style_chart
from data_utils import INVOLVEMENT_LEVELS, NUMERIC_COLUMNS, REQUIRED_COLUMNS, parse_uploaded_csv
from interpretation import (
    BOX_SUMMARY, SCATTER_SUMMARY, box_insight, describe_patterns, histogram_insight, scatter_insight,
)


def valid_brush_ranges(ranges):
    if not isinstance(ranges, dict):
        return {}
    return {
        column: bounds
        for column in NUMERIC_COLUMNS
        if isinstance(bounds := ranges.get(column), list)
        and len(bounds) == 2
        and all(type(value) in (int, float) and isfinite(value) for value in bounds)
        and bounds[0] <= bounds[1]
    }


def filter_students(students, school_type, motivation, involvement, brush_ranges=None):
    if school_type is not None:
        students = students[students["School_Type"] == school_type]
    if motivation is not None:
        students = students[students["Motivation_Level"] == motivation]
    if involvement:
        students = students[students["Parental_Involvement"] == involvement]
    ranges = valid_brush_ranges(brush_ranges)
    for column, (low, high) in ranges.items():
        students = students[students[column].between(low, high)]
    if ranges:
        students = students.dropna(subset=list(NUMERIC_COLUMNS))
    return students


def format_comparison(selected, full, decimals, unit, delta_unit):
    value = "—" if pd.isna(selected) else f"{selected:,.{decimals}f}{unit}"
    baseline = "—" if pd.isna(full) else f"{full:,.{decimals}f}{unit}"
    if pd.isna(selected) or pd.isna(full):
        return value, f"Full upload: {baseline} · Change: —"

    change = round(selected - full, decimals)
    delta = f"{change:+,.{decimals}f}" if change else f"{0:.{decimals}f}"
    return value, f"Full upload: {baseline} · Change: {delta}{delta_unit}"


def high_score_comparison(selected, full):
    scored = full.dropna()
    if scored.empty:
        return "—", "Full upload: — · Change: —", "Cutoff unavailable: no exam scores."

    cutoff = scored.quantile(0.75, interpolation="linear")
    selected_rate = selected.dropna().gt(cutoff).mean() * 100
    full_rate = scored.gt(cutoff).mean() * 100
    rate, comparison = format_comparison(selected_rate, full_rate, 1, "%", " pp")
    cutoff_label = str(float(cutoff)).removesuffix(".0")
    return rate, comparison, f"Score > {cutoff_label} (full-upload 75th percentile)"


def brush_description(ranges):
    if not ranges:
        return "D3 brush: None."
    parts = ["D3 brush (approx., all ranges apply): "]
    for column, (low, high) in ranges.items():
        if len(parts) > 1:
            parts.append(" · ")
        unit = "%" if column == "Attendance" else ""
        name = column.replace("_", " ")
        parts.append(html.Span(
            f"{name} {low:.4g}{unit}–{high:.4g}{unit}",
            title=f"{name}: {low}{unit} to {high}{unit}, inclusive",
        ))
    return [*parts, ". ", html.A("Review selection", href="#parallel-coordinates")]


def serialize_records(frame):
    return frame.astype(object).where(frame.notna(), None).to_dict("records")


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
        records = serialize_records(chart_data)
        status = f"Loaded {filename} ({len(students):,} rows, {len(students.columns)} columns)."
        return records, status

    @app.callback(
        Output("school-type", "options"),
        Output("school-type", "value"),
        Output("school-type", "disabled"),
        Output("motivation-level", "options"),
        Output("motivation-level", "value"),
        Output("motivation-level", "disabled"),
        Output("parental-involvement", "options"),
        Output("parental-involvement", "value"),
        Output("parental-involvement", "disabled"),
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
        involvement_values = {row["Parental_Involvement"] for row in records or []}
        involvement_options = [{"label": "All involvement levels", "value": ""}]
        involvement_options.extend(
            {"label": level, "value": level}
            for level in INVOLVEMENT_LEVELS if level in involvement_values
        )
        return (
            school_types, None, not school_types,
            levels, None, not levels,
            involvement_options, "", len(involvement_options) == 1,
            DEFAULT_BIN_WIDTH, not records, not records,
        )

    @app.callback(
        Output("upload-interpretation", "children"),
        Input("student-data", "data"),
        prevent_initial_call=True,
    )
    def update_interpretation(records):
        return [html.P(pattern) for pattern in describe_patterns(pd.DataFrame(records))] if records else []

    @app.callback(
        Output("parallel-coordinates", "rows"),
        Output("parallel-coordinates", "ranges"),
        Output("parallel-coordinates", "domains"),
        Input("student-data", "data"),
        Input("school-type", "value"),
        Input("motivation-level", "value"),
        Input("parental-involvement", "value"),
        Input("reset-filters", "n_clicks"),
        prevent_initial_call=True,
    )
    def update_parallel_coordinates(records, school_type, motivation, involvement, _reset_clicks):
        if not records:
            return [], {}, {}
        full = pd.DataFrame(records)
        students = filter_students(full, school_type, motivation, involvement)
        coordinates = students.loc[:, list(NUMERIC_COLUMNS)]
        complete = full.dropna(subset=list(NUMERIC_COLUMNS))
        domains = {
            column: [float(complete[column].min()), float(complete[column].max())]
            for column in NUMERIC_COLUMNS
        } if not complete.empty else {}
        return serialize_records(coordinates), {}, domains

    @app.callback(
        Output("study-hours-scatter", "figure"),
        Output("family-income-boxplot", "figure"),
        Output("scatter-card-insight", "children"),
        Output("boxplot-card-insight", "children"),
        Input("student-data", "data"),
        Input("school-type", "value"),
        Input("motivation-level", "value"),
        Input("parental-involvement", "value"),
        Input("parallel-coordinates", "ranges"),
        prevent_initial_call=True,
    )
    def update_charts(records, school_type, motivation, involvement, brush_ranges):
        if records:
            full = pd.DataFrame(records)
            students = filter_students(full, school_type, motivation, involvement, brush_ranges)
            scatter = create_scatter(students)
            boxplot = create_boxplot(students)
            score_range = padded_range(full["Exam_Score"])
            if scatter.data:
                scatter.update_xaxes(range=padded_range(full["Hours_Studied"]))
                scatter.update_yaxes(range=score_range)
            if boxplot.data:
                boxplot.update_yaxes(range=score_range)
            scatter_note, box_note = scatter_insight(students), box_insight(students)
        else:
            scatter = empty_scatter("Upload a CSV to view the scatter plot.")
            boxplot = create_boxplot()
            scatter_note, box_note = SCATTER_SUMMARY, BOX_SUMMARY
        return style_chart(scatter, scatter=True), style_chart(boxplot), scatter_note, box_note

    @app.callback(
        Output("exam-score-histogram", "figure"),
        Output("histogram-card-insight", "children"),
        Input("student-data", "data"),
        Input("school-type", "value"),
        Input("motivation-level", "value"),
        Input("parental-involvement", "value"),
        Input("score-bin-width", "value"),
        Input("parallel-coordinates", "ranges"),
        prevent_initial_call=True,
    )
    def update_histogram(records, school_type, motivation, involvement, bin_width, brush_ranges):
        if records:
            full = pd.DataFrame(records)
            students = filter_students(full, school_type, motivation, involvement, brush_ranges)
            histogram = create_histogram(students, bin_width, full["Exam_Score"])
        else:
            histogram = create_histogram()
        return style_chart(histogram), histogram_insight(histogram)

    @app.callback(
        Output("summary-students", "children"),
        Output("summary-exam-score", "children"),
        Output("summary-study-hours", "children"),
        Output("summary-attendance", "children"),
        Output("summary-students-comparison", "children"),
        Output("summary-exam-score-comparison", "children"),
        Output("summary-study-hours-comparison", "children"),
        Output("summary-attendance-comparison", "children"),
        Output("summary-high-score-rate", "children"),
        Output("summary-high-score-rate-comparison", "children"),
        Output("summary-high-score-rate-detail", "children"),
        Output("brush-status", "children"),
        Input("student-data", "data"),
        Input("school-type", "value"),
        Input("motivation-level", "value"),
        Input("parental-involvement", "value"),
        Input("parallel-coordinates", "ranges"),
        prevent_initial_call=True,
    )
    def update_summary(records, school_type, motivation, involvement, brush_ranges):
        if not records:
            return ("—",) * 4 + (None,) * 4 + ("—", None, None, None)
        full = pd.DataFrame(records)
        ranges = valid_brush_ranges(brush_ranges)
        students = filter_students(full, school_type, motivation, involvement, ranges)
        selected_count = len(students)
        count_change = selected_count - len(full)
        score, score_comparison = format_comparison(students.Exam_Score.mean(), full.Exam_Score.mean(), 2, "", " pts")
        hours, hours_comparison = format_comparison(students.Hours_Studied.mean(), full.Hours_Studied.mean(), 1, "", " h")
        attendance, attendance_comparison = format_comparison(students.Attendance.mean(), full.Attendance.mean(), 1, "%", " pp")
        high_rate, high_comparison, cutoff = high_score_comparison(students.Exam_Score, full.Exam_Score)
        criteria = html.Div(
            f"School Type: {school_type or 'All'} · Motivation Level: {motivation or 'All'}"
            f" · Parental Involvement: {involvement or 'All'}"
            f" · Selected: {selected_count:,} of {len(full):,} students"
        )
        return (
            f"{selected_count:,}", score, hours, attendance,
            f"Full upload: {len(full):,} · Change: {count_change:,}",
            score_comparison, hours_comparison, attendance_comparison,
            high_rate, high_comparison, cutoff,
            [criteria, html.Div(brush_description(ranges))],
        )
