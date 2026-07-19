"""
Dashboard routes for SAMS.

This route renders the Phase 8 dashboard: bar, pie, line, histogram, and
scatter charts built with Plotly.
"""

from flask import Blueprint, render_template

from analytics.charts import (
    attendance_trend_line_chart,
    course_average_bar_chart,
    department_pie_chart,
    marks_histogram,
    marks_vs_attendance_scatter,
)


dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


@dashboard_bp.route("/")
def dashboard_home():
    """Show all dashboard charts on one page."""
    return render_template(
        "dashboard/index.html",
        bar_chart=course_average_bar_chart(),
        pie_chart=department_pie_chart(),
        line_chart=attendance_trend_line_chart(),
        histogram=marks_histogram(),
        scatter_chart=marks_vs_attendance_scatter(),
    )
