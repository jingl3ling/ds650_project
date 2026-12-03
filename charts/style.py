"""Shared presentation for the dashboard's Plotly charts."""


def padded_range(values):
    low, high = float(values.min()), float(values.max())
    padding = max((high - low) * 0.05, 0.5)
    return [low - padding, high + padding]


def style_chart(figure, scatter=False):
    figure.update_layout(
        title=None,
        font=dict(family="Inter, Arial, sans-serif", size=14, color="#475569"),
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        margin=dict(l=54, r=16, t=12, b=52),
        hoverlabel=dict(
            bgcolor="#0f172a",
            bordercolor="#0f172a",
            font=dict(family="Inter, Arial, sans-serif", size=13, color="#ffffff"),
        ),
    )
    axis_style = dict(
        automargin=True,
        gridcolor="#edf1f5",
        linecolor="#cbd5e1",
        tickcolor="#94a3b8",
        title_font=dict(size=14, color="#334155"),
        zeroline=False,
    )
    figure.update_xaxes(**axis_style)
    figure.update_yaxes(**axis_style)
    if scatter and figure.data:
        figure.update_layout(
            margin_t=70,
            legend=dict(
                orientation="h",
                x=0,
                y=1.04,
                yanchor="bottom",
                traceorder="normal",
                title_text="Motivation",
            ),
        )
    return figure
