import plotly.graph_objects as go

TITLE = "Family income and parental involvement are not strong predictors of academic performance"
INCOME_ORDER = ["Low", "Medium", "High"]


def create_boxplot(students=None):
    figure = go.Figure()
    figure.update_layout(
        title=TITLE,
        xaxis_title="Family Income",
        yaxis_title="Exam Score",
        xaxis=dict(type="category", categoryorder="array", categoryarray=INCOME_ORDER),
        showlegend=False,
    )

    if students is None:
        message = "Upload a CSV to view the box plot."
    else:
        scores = students.dropna(subset=["Family_Income", "Exam_Score"])
        if not scores.empty:
            group_counts = scores["Family_Income"].value_counts()
            figure.add_box(
                x=scores["Family_Income"].tolist(),
                y=scores["Exam_Score"].tolist(),
                name="Exam Score",
                boxpoints="outliers",
                quartilemethod="linear",
                hoveron="boxes+points",
                line=dict(color="#1c6bae"),
                fillcolor="#dceaf5",
                marker=dict(color="#1c6bae", size=6, opacity=0.72),
            )
            figure.update_xaxes(
                tickmode="array",
                tickvals=INCOME_ORDER,
                ticktext=[
                    f"{level}<br>n={group_counts.get(level, 0):,}"
                    for level in INCOME_ORDER
                ],
            )
            return figure
        message = "No students with a family income group and exam score match this selection."

    figure.update_xaxes(visible=False)
    figure.update_yaxes(visible=False)
    figure.add_annotation(
        text=message, x=0.5, y=0.5, xref="paper", yref="paper", showarrow=False
    )
    return figure
