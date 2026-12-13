from statistics import linear_regression

import plotly.express as px
import plotly.graph_objects as go

TITLE = "Motivation level mediates the positive relationship between hours studied and exam score"
LABELS = {
    "Hours_Studied": "Hours Studied",
    "Exam_Score": "Exam Score",
    "Motivation_Level": "Motivation Level",
    "Attendance": "Attendance",
    "School_Type": "School Type",
    "Parental_Involvement": "Parental Involvement",
}
MOTIVATION_COLORS = {
    "Low": "#a23a69",
    "Medium": "#1c6bae",
    "High": "#11816e",
    "Unknown": "#747b85",
}


def empty_scatter(message):
    figure = go.Figure()
    figure.update_layout(
        title=TITLE,
        xaxis_title=LABELS["Hours_Studied"],
        yaxis_title=LABELS["Exam_Score"],
        xaxis_visible=False,
        yaxis_visible=False,
    )
    figure.add_annotation(
        text=message, x=0.5, y=0.5, xref="paper", yref="paper", showarrow=False
    )
    return figure


def create_scatter(students):
    points = students.dropna(subset=["Hours_Studied", "Exam_Score"]).copy()
    if points.empty:
        return empty_scatter("No students with study hours and exam scores match this selection.")

    points["Motivation_Level"] = points["Motivation_Level"].fillna("Unknown")
    points["School_Type"] = points["School_Type"].fillna("Unknown")
    points["Parental_Involvement"] = points["Parental_Involvement"].fillna("Unknown")
    figure = px.scatter(
        points,
        x="Hours_Studied",
        y="Exam_Score",
        color="Motivation_Level",
        hover_data=["Attendance", "School_Type", "Parental_Involvement"],
        labels=LABELS,
        title=TITLE,
        category_orders={"Motivation_Level": list(MOTIVATION_COLORS)},
        color_discrete_map=MOTIVATION_COLORS,
    )
    figure.update_traces(
        selector=dict(mode="markers"),
        marker=dict(
            size=7 if len(points) <= 250 else 6,
            opacity=0.68 if len(points) <= 250 else 0.46,
        ),
        hovertemplate=(
            "Hours studied: %{x:.1f}<br>"
            "Exam score: %{y:.1f}<br>"
            "Attendance: %{customdata[0]:.1f}%<br>"
            "School type: %{customdata[1]}"
            "Parental involvement: %{customdata[2]}"
            "<extra>Motivation: %{fullData.name}</extra>"
        ),
    )

    hours = points["Hours_Studied"]
    low, high = hours.min(), hours.max()
    if low < high:
        slope, intercept = linear_regression(hours, points["Exam_Score"])
        figure.add_scatter(
            x=[low, high],
            y=[slope * low + intercept, slope * high + intercept],
            mode="lines",
            name="Linear Trend",
            line=dict(color="#262b33", width=3),
            hovertemplate=(
                "Hours studied: %{x:.1f}<br>Fitted exam score: %{y:.1f}"
                "<extra>Linear trend for selected cohort</extra>"
            ),
        )

    return figure
