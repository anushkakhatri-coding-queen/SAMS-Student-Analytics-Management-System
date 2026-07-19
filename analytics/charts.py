"""
Dashboard charts for SAMS.

This module builds Plotly figures from the analytics DataFrames and converts
them into HTML <div> snippets that templates can embed directly.
"""

import plotly.express as px
import plotly.io as pio

from analytics.reports import load_attendance_dataframe, load_combined_dataframe, load_marks_dataframe


def _figure_to_html(figure):
    """Convert a Plotly figure into an embeddable HTML snippet."""
    return pio.to_html(figure, full_html=False, include_plotlyjs=False)


def course_average_bar_chart():
    """Bar chart: average marks per course."""
    marks_df = load_marks_dataframe()
    if marks_df.empty:
        return None

    grouped = marks_df.groupby("course_name", as_index=False)["marks"].mean()
    figure = px.bar(
        grouped,
        x="course_name",
        y="marks",
        title="Average Marks per Course",
        labels={"course_name": "Course", "marks": "Average Marks"},
        color="marks",
        color_continuous_scale="Blues",
    )
    return _figure_to_html(figure)


def department_pie_chart():
    """Pie chart: number of students per department."""
    combined = load_combined_dataframe()
    if combined.empty:
        return None

    counts = combined.groupby("department", as_index=False)["student_id"].count()
    counts = counts.rename(columns={"student_id": "student_count"})
    figure = px.pie(
        counts,
        names="department",
        values="student_count",
        title="Students per Department",
    )
    return _figure_to_html(figure)


def attendance_trend_line_chart():
    """Line chart: average attendance percentage per course."""
    attendance_df = load_attendance_dataframe()
    if attendance_df.empty:
        return None

    grouped = attendance_df.groupby("course_name", as_index=False)["attendance_percentage"].mean()
    figure = px.line(
        grouped,
        x="course_name",
        y="attendance_percentage",
        markers=True,
        title="Average Attendance per Course",
        labels={"course_name": "Course", "attendance_percentage": "Average Attendance %"},
    )
    return _figure_to_html(figure)


def marks_histogram():
    """Histogram: distribution of all marks."""
    marks_df = load_marks_dataframe()
    if marks_df.empty:
        return None

    figure = px.histogram(
        marks_df,
        x="marks",
        nbins=10,
        title="Distribution of Marks",
        labels={"marks": "Marks"},
    )
    return _figure_to_html(figure)


def marks_vs_attendance_scatter():
    """Scatter plot: average marks vs. average attendance per student."""
    combined = load_combined_dataframe()
    if combined.empty:
        return None

    figure = px.scatter(
        combined,
        x="average_attendance",
        y="average_marks",
        color="department",
        hover_name="student_name",
        title="Marks vs. Attendance per Student",
        labels={"average_attendance": "Average Attendance %", "average_marks": "Average Marks"},
    )
    return _figure_to_html(figure)
