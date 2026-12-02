import plotly.graph_objects as go

TITLE = "Exam Scores Across Family Income Levels"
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
            figure.add_box(
                x=scores["Family_Income"].tolist(),
                y=scores["Exam_Score"].tolist(),
                name="Exam Score",
                boxpoints="outliers",
                quartilemethod="linear",
                hoveron="boxes+points",
                line=dict(color="#1c6bae"),
            )
            return figure
        message = "No students with a family income group and exam score match this selection."

    figure.update_xaxes(visible=False)
    figure.update_yaxes(visible=False)
    figure.add_annotation(
        text=message, x=0.5, y=0.5, xref="paper", yref="paper", showarrow=False
    )
    return figure
