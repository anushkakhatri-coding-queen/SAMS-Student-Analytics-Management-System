"""Unit tests for models/course_model.py."""

import sqlite3

import pytest

from models.course_model import (
    create_course,
    delete_course,
    get_all_courses,
    get_course_by_id,
    update_course,
    validate_course_form,
)


VALID_COURSE = {"course_name": "Operating Systems", "credits": 4}


def test_validate_course_form_accepts_valid_data():
    cleaned, errors = validate_course_form({"course_name": "DBMS", "credits": "4"})
    assert errors == []
    assert cleaned["credits"] == 4


def test_validate_course_form_rejects_zero_credits():
    _, errors = validate_course_form({"course_name": "DBMS", "credits": "0"})
    assert any("greater than 0" in error for error in errors)


def test_validate_course_form_rejects_non_numeric_credits():
    _, errors = validate_course_form({"course_name": "DBMS", "credits": "four"})
    assert "Credits must be a number." in errors


def test_create_and_get_course(temp_db):
    create_course(VALID_COURSE)
    courses = get_all_courses()
    assert len(courses) == 1
    assert courses[0]["course_name"] == "Operating Systems"


def test_duplicate_course_name_raises_integrity_error(temp_db):
    create_course(VALID_COURSE)
    with pytest.raises(sqlite3.IntegrityError):
        create_course(VALID_COURSE)


def test_update_course(temp_db):
    create_course(VALID_COURSE)
    course_id = get_all_courses()[0]["course_id"]

    update_course(course_id, {"course_name": "OS Updated", "credits": 5})

    course = get_course_by_id(course_id)
    assert course["course_name"] == "OS Updated"
    assert course["credits"] == 5


def test_delete_course(temp_db):
    create_course(VALID_COURSE)
    course_id = get_all_courses()[0]["course_id"]

    delete_course(course_id)

    assert get_course_by_id(course_id) is None
