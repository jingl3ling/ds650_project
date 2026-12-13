from collections import Counter
from math import floor

import plotly.graph_objects as go

TITLE = "School type has little effect on student exam score distribution"
BIN_WIDTHS = (1, 2, 5, 10)
DEFAULT_BIN_WIDTH = 5


def bin_counts(scores, width):
    # Intervals include the lower edge and exclude the upper edge.
    return Counter(floor(score / width) * width for score in scores.dropna())


def create_histogram(students=None, bin_width=DEFAULT_BIN_WIDTH, full_scores=None):
    figure = go.Figure()
    figure.update_layout(
        title=TITLE,
        xaxis_title="Exam Score",
        yaxis_title="Number of Students",
        yaxis_rangemode="tozero",
    )

    if students is None:
        message = "Upload a CSV to view the histogram."
    else:
        if bin_width not in BIN_WIDTHS:
            bin_width = DEFAULT_BIN_WIDTH
        counts = bin_counts(students["Exam_Score"], bin_width)
        if counts:
            starts = sorted(counts)
            figure.add_bar(
                x=[start + bin_width / 2 for start in starts],
                y=[counts[start] for start in starts],
                width=bin_width,
                customdata=[f"{start} to <{start + bin_width}" for start in starts],
                hovertemplate="Score range: %{customdata}<br>Students: %{y:,}<extra></extra>",
                marker=dict(color="#1c6bae", line=dict(color="#ffffff", width=1)),
            )
            if full_scores is not None:
                full_counts = bin_counts(full_scores, bin_width)
                figure.update_xaxes(range=[min(full_counts), max(full_counts) + bin_width])
            peak = max(counts.values())
            figure.update_yaxes(range=[0, peak * 1.05], dtick=1 if peak < 5 else None)
            return figure
        message = "No exam scores match this selection."

    figure.update_xaxes(visible=False)
    figure.update_yaxes(visible=False)
    figure.add_annotation(
        text=message, x=0.5, y=0.5, xref="paper", yref="paper", showarrow=False
    )
    return figure
