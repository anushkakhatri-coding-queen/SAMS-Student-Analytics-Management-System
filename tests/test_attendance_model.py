"""Unit tests for models/attendance_model.py."""

from models.attendance_model import (
    create_attendance,
    delete_attendance,
    get_all_attendance,
    get_attendance_by_id,
    update_attendance,
    validate_attendance_form,
)
from models.course_model import create_course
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


def test_validate_attendance_form_accepts_valid_data():
    cleaned, errors = validate_attendance_form(
        {"student_id": "1", "course_id": "1", "attendance_percentage": "82.5"}
    )
    assert errors == []
    assert cleaned["attendance_percentage"] == 82.5


def test_validate_attendance_form_rejects_out_of_range_percentage():
    _, errors = validate_attendance_form(
        {"student_id": "1", "course_id": "1", "attendance_percentage": "150"}
    )
    assert any("between 0 and 100" in error for error in errors)


def test_create_and_get_attendance(temp_db):
    _seed_student_and_course()
    create_attendance({"student_id": 1, "course_id": 1, "attendance_percentage": 88})

    records = get_all_attendance()
    assert len(records) == 1
    assert records[0]["attendance_percentage"] == 88
    assert records[0]["student_name"] == "Test Student"


def test_update_attendance(temp_db):
    _seed_student_and_course()
    create_attendance({"student_id": 1, "course_id": 1, "attendance_percentage": 60})
    attendance_id = get_all_attendance()[0]["attendance_id"]

    update_attendance(attendance_id, {"student_id": 1, "course_id": 1, "attendance_percentage": 95})

    assert get_attendance_by_id(attendance_id)["attendance_percentage"] == 95


def test_delete_attendance(temp_db):
    _seed_student_and_course()
    create_attendance({"student_id": 1, "course_id": 1, "attendance_percentage": 60})
    attendance_id = get_all_attendance()[0]["attendance_id"]

    delete_attendance(attendance_id)

    assert get_attendance_by_id(attendance_id) is None
