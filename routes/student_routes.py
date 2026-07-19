"""
Student routes for SAMS.

Routes are the controller layer. They receive browser requests, call model
functions, and return HTML pages.
"""

import sqlite3

from flask import Blueprint, flash, redirect, render_template, request, url_for

from models.student_model import (
    create_student,
    delete_student,
    get_all_students,
    get_student_by_id,
    update_student,
    validate_student_form,
)


students_bp = Blueprint("students", __name__, url_prefix="/students")


@students_bp.route("/")
def list_students():
    """Show all students and support searching."""
    search_query = request.args.get("q", "").strip()
    students = get_all_students(search_query=search_query)
    return render_template(
        "students/list.html",
        students=students,
        search_query=search_query,
    )


@students_bp.route("/add", methods=["GET", "POST"])
def add_student():
    """Show the add form and save a new student."""
    if request.method == "POST":
        student_data, errors = validate_student_form(request.form)

        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template(
                "students/form.html",
                form_title="Add Student",
                student=student_data,
                submit_label="Save Student",
            )

        try:
            create_student(student_data)
            flash("Student added successfully.", "success")
            return redirect(url_for("students.list_students"))
        except sqlite3.IntegrityError:
            flash("A student with this email already exists.", "danger")

    return render_template(
        "students/form.html",
        form_title="Add Student",
        student=None,
        submit_label="Save Student",
    )


@students_bp.route("/<int:student_id>")
def view_student(student_id):
    """Show the details of one student."""
    student = get_student_by_id(student_id)

    if student is None:
        flash("Student not found.", "warning")
        return redirect(url_for("students.list_students"))

    return render_template("students/detail.html", student=student)


@students_bp.route("/<int:student_id>/edit", methods=["GET", "POST"])
def edit_student(student_id):
    """Show the edit form and update an existing student."""
    student = get_student_by_id(student_id)

    if student is None:
        flash("Student not found.", "warning")
        return redirect(url_for("students.list_students"))

    if request.method == "POST":
        student_data, errors = validate_student_form(request.form)

        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template(
                "students/form.html",
                form_title="Edit Student",
                student=student_data,
                submit_label="Update Student",
            )

        try:
            update_student(student_id, student_data)
            flash("Student updated successfully.", "success")
            return redirect(url_for("students.view_student", student_id=student_id))
        except sqlite3.IntegrityError:
            flash("Another student already uses this email.", "danger")

    return render_template(
        "students/form.html",
        form_title="Edit Student",
        student=student,
        submit_label="Update Student",
    )


@students_bp.route("/<int:student_id>/delete", methods=["POST"])
def remove_student(student_id):
    """Delete a student and return to the list page."""
    student = get_student_by_id(student_id)

    if student is None:
        flash("Student not found.", "warning")
    else:
        delete_student(student_id)
        flash("Student deleted successfully.", "success")

    return redirect(url_for("students.list_students"))
