"""
Marks routes for SAMS.

Routes are the controller layer for Marks Management. They receive browser
requests, call model functions, and return HTML pages.
"""

import sqlite3

from flask import Blueprint, flash, redirect, render_template, request, url_for

from models.marks_model import (
    create_mark,
    delete_mark,
    get_all_marks,
    get_courses_for_dropdown,
    get_mark_by_id,
    get_students_for_dropdown,
    update_mark,
    validate_marks_form,
)


marks_bp = Blueprint("marks", __name__, url_prefix="/marks")


@marks_bp.route("/")
def list_marks():
    """Show all marks records and support searching by student or course."""
    search_query = request.args.get("q", "").strip()
    marks = get_all_marks(search_query=search_query)
    return render_template(
        "marks/list.html",
        marks=marks,
        search_query=search_query,
    )


@marks_bp.route("/add", methods=["GET", "POST"])
def add_mark():
    """Show the add form and save a new marks record."""
    if request.method == "POST":
        mark_data, errors = validate_marks_form(request.form)

        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template(
                "marks/form.html",
                form_title="Add Marks",
                mark=mark_data,
                submit_label="Save Marks",
                students=get_students_for_dropdown(),
                courses=get_courses_for_dropdown(),
            )

        try:
            create_mark(mark_data)
            flash("Marks added successfully.", "success")
            return redirect(url_for("marks.list_marks"))
        except sqlite3.IntegrityError:
            flash("This student already has marks recorded for that course.", "danger")

    return render_template(
        "marks/form.html",
        form_title="Add Marks",
        mark=None,
        submit_label="Save Marks",
        students=get_students_for_dropdown(),
        courses=get_courses_for_dropdown(),
    )


@marks_bp.route("/<int:mark_id>/edit", methods=["GET", "POST"])
def edit_mark(mark_id):
    """Show the edit form and update an existing marks record."""
    mark = get_mark_by_id(mark_id)

    if mark is None:
        flash("Marks record not found.", "warning")
        return redirect(url_for("marks.list_marks"))

    if request.method == "POST":
        mark_data, errors = validate_marks_form(request.form)

        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template(
                "marks/form.html",
                form_title="Edit Marks",
                mark=mark_data,
                submit_label="Update Marks",
                students=get_students_for_dropdown(),
                courses=get_courses_for_dropdown(),
            )

        try:
            update_mark(mark_id, mark_data)
            flash("Marks updated successfully.", "success")
            return redirect(url_for("marks.list_marks"))
        except sqlite3.IntegrityError:
            flash("This student already has marks recorded for that course.", "danger")

    return render_template(
        "marks/form.html",
        form_title="Edit Marks",
        mark=mark,
        submit_label="Update Marks",
        students=get_students_for_dropdown(),
        courses=get_courses_for_dropdown(),
    )


@marks_bp.route("/<int:mark_id>/delete", methods=["POST"])
def remove_mark(mark_id):
    """Delete a marks record and return to the list page."""
    mark = get_mark_by_id(mark_id)

    if mark is None:
        flash("Marks record not found.", "warning")
    else:
        delete_mark(mark_id)
        flash("Marks record deleted successfully.", "success")

    return redirect(url_for("marks.list_marks"))
