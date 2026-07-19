"""
Course routes for SAMS.

Routes are the controller layer for Course Management. They receive browser
requests, call model functions, and return HTML pages.
"""

import sqlite3

from flask import Blueprint, flash, redirect, render_template, request, url_for

from models.course_model import (
    create_course,
    delete_course,
    get_all_courses,
    get_course_by_id,
    update_course,
    validate_course_form,
)


courses_bp = Blueprint("courses", __name__, url_prefix="/courses")


@courses_bp.route("/")
def list_courses():
    """Show all courses and support searching."""
    search_query = request.args.get("q", "").strip()
    courses = get_all_courses(search_query=search_query)
    return render_template(
        "courses/list.html",
        courses=courses,
        search_query=search_query,
    )


@courses_bp.route("/add", methods=["GET", "POST"])
def add_course():
    """Show the add form and save a new course."""
    if request.method == "POST":
        course_data, errors = validate_course_form(request.form)

        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template(
                "courses/form.html",
                form_title="Add Course",
                course=course_data,
                submit_label="Save Course",
            )

        try:
            create_course(course_data)
            flash("Course added successfully.", "success")
            return redirect(url_for("courses.list_courses"))
        except sqlite3.IntegrityError:
            flash("A course with this name already exists.", "danger")

    return render_template(
        "courses/form.html",
        form_title="Add Course",
        course=None,
        submit_label="Save Course",
    )


@courses_bp.route("/<int:course_id>")
def view_course(course_id):
    """Show the details of one course."""
    course = get_course_by_id(course_id)

    if course is None:
        flash("Course not found.", "warning")
        return redirect(url_for("courses.list_courses"))

    return render_template("courses/detail.html", course=course)


@courses_bp.route("/<int:course_id>/edit", methods=["GET", "POST"])
def edit_course(course_id):
    """Show the edit form and update an existing course."""
    course = get_course_by_id(course_id)

    if course is None:
        flash("Course not found.", "warning")
        return redirect(url_for("courses.list_courses"))

    if request.method == "POST":
        course_data, errors = validate_course_form(request.form)

        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template(
                "courses/form.html",
                form_title="Edit Course",
                course=course_data,
                submit_label="Update Course",
            )

        try:
            update_course(course_id, course_data)
            flash("Course updated successfully.", "success")
            return redirect(url_for("courses.view_course", course_id=course_id))
        except sqlite3.IntegrityError:
            flash("Another course already uses this name.", "danger")

    return render_template(
        "courses/form.html",
        form_title="Edit Course",
        course=course,
        submit_label="Update Course",
    )


@courses_bp.route("/<int:course_id>/delete", methods=["POST"])
def remove_course(course_id):
    """Delete a course and return to the list page."""
    course = get_course_by_id(course_id)

    if course is None:
        flash("Course not found.", "warning")
    else:
        delete_course(course_id)
        flash("Course deleted successfully.", "success")

    return redirect(url_for("courses.list_courses"))
