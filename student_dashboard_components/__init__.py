"""Dash bindings for the dashboard's React components."""

from dash.development.base_component import Component

__version__ = "0.1.0"
_js_dist = [
    {
        "relative_package_path": "parallel-coordinates.js",
        "namespace": "student_dashboard_components",
    }
]


class ParallelCoordinates(Component):
    """Draw student profiles and publish inclusive brush ranges by column name."""

    _namespace = "student_dashboard_components"
    _type = "ParallelCoordinates"
    _prop_names = ["id", "rows", "ranges", "domains"]
    _valid_wildcard_attributes = []
    available_properties = _prop_names
    available_wildcard_properties = []

    def __init__(self, id, rows=None, ranges=None, domains=None):
        super().__init__(
            id=id,
            rows=[] if rows is None else rows,
            ranges={} if ranges is None else ranges,
            domains={} if domains is None else domains,
        )
