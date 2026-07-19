"""
Analytics reports for SAMS.

This module uses pandas and numpy to turn raw database rows into summary
reports: performance statistics, department/course breakdowns, attendance
trends, top performers, and at-risk students.
"""

import numpy as np
import pandas as pd

from database.connection import get_db_connection


def _load_dataframe(query):
    """Run a SQL query and return the result as a pandas DataFrame."""
    connection = get_db_connection()
    dataframe = pd.read_sql_query(query, connection)
    connection.close()
    return dataframe


def load_marks_dataframe():
    """Return a DataFrame with one row per marks record, joined with names."""
    query = """
        SELECT
            students.student_id,
            students.name AS student_name,
            students.department,
            students.semester,
            courses.course_id,
            courses.course_name,
            marks.marks
        FROM marks
        JOIN students ON students.student_id = marks.student_id
        JOIN courses ON courses.course_id = marks.course_id;
    """
    return _load_dataframe(query)


def load_attendance_dataframe():
    """Return a DataFrame with one row per attendance record, joined with names."""
    query = """
        SELECT
            students.student_id,
            students.name AS student_name,
            students.department,
            students.semester,
            courses.course_id,
            courses.course_name,
            attendance.attendance_percentage
        FROM attendance
        JOIN students ON students.student_id = attendance.student_id
        JOIN courses ON courses.course_id = attendance.course_id;
    """
    return _load_dataframe(query)


def load_combined_dataframe():
    """Return one row per student with average marks and average attendance."""
    marks_df = load_marks_dataframe()
    attendance_df = load_attendance_dataframe()

    marks_summary = (
        marks_df.groupby(["student_id", "student_name", "department", "semester"])["marks"]
        .mean()
        .reset_index()
        .rename(columns={"marks": "average_marks"})
    )

    attendance_summary = (
        attendance_df.groupby(["student_id"])["attendance_percentage"]
        .mean()
        .reset_index()
        .rename(columns={"attendance_percentage": "average_attendance"})
    )

    combined = marks_summary.merge(attendance_summary, on="student_id", how="inner")
    return combined


def statistical_summary(values):
    """Return mean, median, mode, variance, and standard deviation for a series."""
    if len(values) == 0:
        return {
            "mean": None,
            "median": None,
            "mode": None,
            "variance": None,
            "std_dev": None,
            "highest": None,
            "lowest": None,
        }

    array = np.array(values, dtype=float)
    mode_result = pd.Series(array).mode()
    mode_value = float(mode_result.iloc[0]) if not mode_result.empty else None

    return {
        "mean": round(float(np.mean(array)), 2),
        "median": round(float(np.median(array)), 2),
        "mode": round(mode_value, 2) if mode_value is not None else None,
        "variance": round(float(np.var(array)), 2),
        "std_dev": round(float(np.std(array)), 2),
        "highest": round(float(np.max(array)), 2),
        "lowest": round(float(np.min(array)), 2),
    }


def student_performance_report():
    """Return overall marks statistics across all students and courses."""
    marks_df = load_marks_dataframe()
    return statistical_summary(marks_df["marks"].tolist())


def department_report():
    """Return average marks and attendance grouped by department."""
    combined = load_combined_dataframe()

    if combined.empty:
        return []

    grouped = (
        combined.groupby("department")
        .agg(
            average_marks=("average_marks", "mean"),
            average_attendance=("average_attendance", "mean"),
            student_count=("student_id", "count"),
        )
        .round(2)
        .reset_index()
        .sort_values("average_marks", ascending=False)
    )
    return grouped.to_dict(orient="records")


def course_report():
    """Return average, highest, and lowest marks grouped by course."""
    marks_df = load_marks_dataframe()

    if marks_df.empty:
        return []

    grouped = (
        marks_df.groupby("course_name")["marks"]
        .agg(average_marks="mean", highest_marks="max", lowest_marks="min", student_count="count")
        .round(2)
        .reset_index()
        .sort_values("average_marks", ascending=False)
    )
    return grouped.to_dict(orient="records")


def attendance_report():
    """Return average attendance grouped by course."""
    attendance_df = load_attendance_dataframe()

    if attendance_df.empty:
        return []

    grouped = (
        attendance_df.groupby("course_name")["attendance_percentage"]
        .agg(average_attendance="mean", lowest_attendance="min")
        .round(2)
        .reset_index()
        .sort_values("average_attendance", ascending=False)
    )
    return grouped.to_dict(orient="records")


def top_performers(limit=5):
    """Return the students with the highest average marks."""
    combined = load_combined_dataframe()

    if combined.empty:
        return []

    top = combined.sort_values("average_marks", ascending=False).head(limit)
    return top.round(2).to_dict(orient="records")


def at_risk_students(marks_threshold=50, attendance_threshold=75):
    """Return students whose average marks or attendance fall below thresholds."""
    combined = load_combined_dataframe()

    if combined.empty:
        return []

    at_risk = combined[
        (combined["average_marks"] < marks_threshold)
        | (combined["average_attendance"] < attendance_threshold)
    ]
    return at_risk.round(2).sort_values("average_marks").to_dict(orient="records")
