"""
Analytics routes for SAMS.

This route renders the Phase 7 analytics reports: overall performance
statistics, department/course breakdowns, attendance trends, top performers,
and at-risk students.
"""

from flask import Blueprint, render_template

from analytics.reports import (
    at_risk_students,
    attendance_report,
    course_report,
    department_report,
    student_performance_report,
    top_performers,
)


analytics_bp = Blueprint("analytics", __name__, url_prefix="/analytics")


@analytics_bp.route("/")
def analytics_home():
    """Show all analytics reports on one page."""
    return render_template(
        "analytics/index.html",
        performance_summary=student_performance_report(),
        departments=department_report(),
        courses=course_report(),
        attendance=attendance_report(),
        top_students=top_performers(limit=5),
        at_risk=at_risk_students(),
    )
