"""
Attendance routes for SAMS.

Routes are the controller layer for Attendance Management. They receive
browser requests, call model functions, and return HTML pages.
"""

import sqlite3

from flask import Blueprint, flash, redirect, render_template, request, url_for

from models.attendance_model import (
    create_attendance,
    delete_attendance,
    get_all_attendance,
    get_attendance_by_id,
    get_courses_for_dropdown,
    get_students_for_dropdown,
    update_attendance,
    validate_attendance_form,
)


attendance_bp = Blueprint("attendance", __name__, url_prefix="/attendance")


@attendance_bp.route("/")
def list_attendance():
    """Show all attendance records and support searching by student or course."""
    search_query = request.args.get("q", "").strip()
    attendance_records = get_all_attendance(search_query=search_query)
    return render_template(
        "attendance/list.html",
        attendance_records=attendance_records,
        search_query=search_query,
    )


@attendance_bp.route("/add", methods=["GET", "POST"])
def add_attendance():
    """Show the add form and save a new attendance record."""
    if request.method == "POST":
        attendance_data, errors = validate_attendance_form(request.form)

        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template(
                "attendance/form.html",
                form_title="Record Attendance",
                attendance=attendance_data,
                submit_label="Save Attendance",
                students=get_students_for_dropdown(),
                courses=get_courses_for_dropdown(),
            )

        try:
            create_attendance(attendance_data)
            flash("Attendance recorded successfully.", "success")
            return redirect(url_for("attendance.list_attendance"))
        except sqlite3.IntegrityError:
            flash("Attendance for this student and course is already recorded.", "danger")

    return render_template(
        "attendance/form.html",
        form_title="Record Attendance",
        attendance=None,
        submit_label="Save Attendance",
        students=get_students_for_dropdown(),
        courses=get_courses_for_dropdown(),
    )


@attendance_bp.route("/<int:attendance_id>/edit", methods=["GET", "POST"])
def edit_attendance(attendance_id):
    """Show the edit form and update an existing attendance record."""
    attendance = get_attendance_by_id(attendance_id)

    if attendance is None:
        flash("Attendance record not found.", "warning")
        return redirect(url_for("attendance.list_attendance"))

    if request.method == "POST":
        attendance_data, errors = validate_attendance_form(request.form)

        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template(
                "attendance/form.html",
                form_title="Edit Attendance",
                attendance=attendance_data,
                submit_label="Update Attendance",
                students=get_students_for_dropdown(),
                courses=get_courses_for_dropdown(),
            )

        try:
            update_attendance(attendance_id, attendance_data)
            flash("Attendance updated successfully.", "success")
            return redirect(url_for("attendance.list_attendance"))
        except sqlite3.IntegrityError:
            flash("Attendance for this student and course is already recorded.", "danger")

    return render_template(
        "attendance/form.html",
        form_title="Edit Attendance",
        attendance=attendance,
        submit_label="Update Attendance",
        students=get_students_for_dropdown(),
        courses=get_courses_for_dropdown(),
    )


@attendance_bp.route("/<int:attendance_id>/delete", methods=["POST"])
def remove_attendance(attendance_id):
    """Delete an attendance record and return to the list page."""
    attendance = get_attendance_by_id(attendance_id)

    if attendance is None:
        flash("Attendance record not found.", "warning")
    else:
        delete_attendance(attendance_id)
        flash("Attendance record deleted successfully.", "success")

    return redirect(url_for("attendance.list_attendance"))
