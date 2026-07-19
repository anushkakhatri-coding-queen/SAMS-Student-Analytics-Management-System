"""Unit tests for models/marks_model.py."""

import sqlite3

import pytest

from models.course_model import create_course
from models.marks_model import (
    create_mark,
    delete_mark,
    get_all_marks,
    get_mark_by_id,
    update_mark,
    validate_marks_form,
)
from models.student_model import create_student


STUDENT = {
    "name": "Test Student",
    "email": "student@example.com",
    "phone": "9999999999",
    "department": "CS",
    "semester": 3,
}
COURSE = {"course_name": "Python Programming", "credits": 3}


def _seed_student_and_course():
    create_student(STUDENT)
    create_course(COURSE)


def test_validate_marks_form_accepts_valid_data():
    cleaned, errors = validate_marks_form(
        {"student_id": "1", "course_id": "1", "marks": "88.5"}
    )
    assert errors == []
    assert cleaned["marks"] == 88.5


def test_validate_marks_form_rejects_out_of_range_marks():
    _, errors = validate_marks_form({"student_id": "1", "course_id": "1", "marks": "150"})
    assert any("between 0 and 100" in error for error in errors)


def test_create_and_get_mark(temp_db):
    _seed_student_and_course()
    create_mark({"student_id": 1, "course_id": 1, "marks": 91})

    marks = get_all_marks()
    assert len(marks) == 1
    assert marks[0]["marks"] == 91
    assert marks[0]["student_name"] == "Test Student"
    assert marks[0]["course_name"] == "Python Programming"


def test_duplicate_student_course_mark_raises_integrity_error(temp_db):
    _seed_student_and_course()
    create_mark({"student_id": 1, "course_id": 1, "marks": 70})
    with pytest.raises(sqlite3.IntegrityError):
        create_mark({"student_id": 1, "course_id": 1, "marks": 80})


def test_update_mark(temp_db):
    _seed_student_and_course()
    create_mark({"student_id": 1, "course_id": 1, "marks": 60})
    mark_id = get_all_marks()[0]["mark_id"]

    update_mark(mark_id, {"student_id": 1, "course_id": 1, "marks": 95})

    assert get_mark_by_id(mark_id)["marks"] == 95


def test_delete_mark(temp_db):
    _seed_student_and_course()
    create_mark({"student_id": 1, "course_id": 1, "marks": 60})
    mark_id = get_all_marks()[0]["mark_id"]

    delete_mark(mark_id)

    assert get_mark_by_id(mark_id) is None
