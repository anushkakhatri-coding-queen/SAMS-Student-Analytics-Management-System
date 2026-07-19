"""Unit tests for models/student_model.py."""

from models.student_model import (
    create_student,
    delete_student,
    get_all_students,
    get_student_by_id,
    update_student,
    validate_student_form,
)


VALID_STUDENT = {
    "name": "Test Student",
    "email": "test.student@example.com",
    "phone": "9999999999",
    "department": "Computer Science",
    "semester": 3,
}


def test_validate_student_form_accepts_valid_data():
    cleaned, errors = validate_student_form(
        {
            "name": "Asha",
            "email": "asha@example.com",
            "phone": "9876543210",
            "department": "CS",
            "semester": "4",
        }
    )
    assert errors == []
    assert cleaned["semester"] == 4


def test_validate_student_form_rejects_missing_name():
    _, errors = validate_student_form(
        {"name": "", "email": "a@example.com", "department": "CS", "semester": "1"}
    )
    assert "Student name is required." in errors


def test_validate_student_form_rejects_bad_email():
    _, errors = validate_student_form(
        {"name": "Asha", "email": "not-an-email", "department": "CS", "semester": "1"}
    )
    assert any("valid format" in error for error in errors)


def test_validate_student_form_rejects_semester_out_of_range():
    _, errors = validate_student_form(
        {"name": "Asha", "email": "a@example.com", "department": "CS", "semester": "9"}
    )
    assert any("between 1 and 8" in error for error in errors)


def test_create_and_get_student(temp_db):
    create_student(VALID_STUDENT)
    students = get_all_students()
    assert len(students) == 1
    assert students[0]["name"] == "Test Student"


def test_get_student_by_id_returns_none_when_missing(temp_db):
    assert get_student_by_id(999) is None


def test_update_student(temp_db):
    create_student(VALID_STUDENT)
    student_id = get_all_students()[0]["student_id"]

    updated_data = dict(VALID_STUDENT, name="Updated Name", semester=5)
    update_student(student_id, updated_data)

    student = get_student_by_id(student_id)
    assert student["name"] == "Updated Name"
    assert student["semester"] == 5


def test_delete_student(temp_db):
    create_student(VALID_STUDENT)
    student_id = get_all_students()[0]["student_id"]

    delete_student(student_id)

    assert get_student_by_id(student_id) is None


def test_search_students_by_department(temp_db):
    create_student(VALID_STUDENT)
    create_student(dict(VALID_STUDENT, name="Other", email="other@example.com", department="Physics"))

    results = get_all_students(search_query="Computer")
    assert len(results) == 1
    assert results[0]["department"] == "Computer Science"
