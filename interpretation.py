"""Descriptive comparisons for the dashboard and its current selections."""

from math import isfinite

from data_utils import INVOLVEMENT_LEVELS

SCATTER_SUMMARY = "Study hours and exam scores for students with both values."
BOX_SUMMARY = "Exam score distributions by family income group."
HISTOGRAM_SUMMARY = "Student counts across equal-width exam score intervals."


def scatter_insight(students):
    pairs = students[["Hours_Studied", "Exam_Score"]].dropna()
    if len(pairs) < 3 or (pairs.nunique() < 2).any():
        return SCATTER_SUMMARY
    correlation = pairs.Hours_Studied.corr(pairs.Exam_Score)
    if not isfinite(correlation):
        return SCATTER_SUMMARY
    return f"Study hours and exam scores have a Pearson r of {correlation:.2f} across {len(pairs):,} students."


def box_insight(students):
    scores = students.dropna(subset=["Family_Income", "Exam_Score"])
    groups = scores.groupby("Family_Income").Exam_Score.agg(["median", "count"])
    # A single observation gives no within-group comparison.
    medians = groups.loc[groups["count"] >= 2, "median"]
    if len(medians) < 2:
        return BOX_SUMMARY
    low, high = medians.min(), medians.max()
    if low == high:
        return f"Median exam scores are {low:.4g} in each of {len(medians):,} groups with at least two scores."
    return f"Median exam scores range from {low:.4g} to {high:.4g} across {len(medians):,} groups with at least two scores."


def histogram_insight(figure):
    if not figure.data:
        return HISTOGRAM_SUMMARY
    bars = figure.data[0]
    peak = max(bars.y)
    if peak < 2:
        return HISTOGRAM_SUMMARY
    intervals = [interval for interval, count in zip(bars.customdata, bars.y) if count == peak]
    if len(intervals) > 1:
        return f"{len(intervals):,} score intervals tie for the most students, at {peak:,} each."
    return f"The most populated score interval is {intervals[0]}, with {peak:,} students."


def describe_patterns(students):
    comparisons = []
    for column in ("School_Type", "Motivation_Level"):
        groups = students.groupby(column)["Exam_Score"].agg(["mean", "count"])
        groups = groups[groups["count"] > 0].sort_values("mean")
        if len(groups) < 2:
            continue
        label = column.replace("_", " ")
        low, high = groups.iloc[0], groups.iloc[-1]
        comparisons.append(
            f"By {label}, group mean scores ranged from {low['mean']:.2f} "
            f"({groups.index[0]}, n={int(low['count']):,}) to {high['mean']:.2f} "
            f"({groups.index[-1]}, n={int(high['count']):,}), "
            f"a spread of {high['mean'] - low['mean']:.2f} points using unrounded means."
        )

    involvement = students[students["Parental_Involvement"].isin(INVOLVEMENT_LEVELS)]
    groups = involvement.groupby("Parental_Involvement")["Exam_Score"].agg(["mean", "count"])
    groups = groups.reindex(INVOLVEMENT_LEVELS).dropna(subset=["mean"])
    if not groups.empty:
        means = ", ".join(
            f"{level} {mean:.2f} (n={int(count):,})"
            for level, mean, count in groups.itertuples()
        )
        spread = groups["mean"].max() - groups["mean"].min()
        difference = (
            f"The highest and lowest means differ by {spread:.2f} points using unrounded means."
            if len(groups) > 1 else "Only one level has exam scores, so a between-group spread is unavailable."
        )
        comparisons.append(
            f"Mean exam scores by parental involvement: {means}. {difference} "
            "These comparisons describe associations in the full upload."
        )

    scored = students.dropna(subset=["Attendance", "Exam_Score"])
    if len(scored) >= 4:
        lower, upper = scored.Attendance.quantile([0.25, 0.75])
        low = scored.loc[scored.Attendance <= lower, "Exam_Score"]
        high = scored.loc[scored.Attendance > upper, "Exam_Score"]
        if lower < upper and not low.empty and not high.empty:
            comparisons.append(
                f"At the lower attendance quartile (≤{lower:.4g}%, n={len(low):,}), "
                f"the mean exam score was {low.mean():.2f}. Above the upper attendance quartile"
                f" (>{upper:.4g}%, n={len(high):,}), it was {high.mean():.2f}. "
                "Brush Attendance in the explorer to see how score distributions change."
            )
    return comparisons or ["This upload has too few comparable groups for these summaries."]
