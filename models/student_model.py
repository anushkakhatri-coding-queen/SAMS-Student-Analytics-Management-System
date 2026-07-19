"""
Student database operations.

The functions in this file perform CRUD operations for the students table:
Create, Read, Update, and Delete.
"""

import re

from database.connection import get_db_connection


EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_student_form(form_data):
    """Validate student form input and return cleaned data plus errors."""
    errors = []

    name = form_data.get("name", "").strip()
    email = form_data.get("email", "").strip().lower()
    phone = form_data.get("phone", "").strip()
    department = form_data.get("department", "").strip()
    semester_text = form_data.get("semester", "").strip()

    if not name:
        errors.append("Student name is required.")

    if not email:
        errors.append("Email is required.")
    elif not EMAIL_PATTERN.match(email):
        errors.append("Email must be in a valid format, such as name@example.com.")

    if phone and not phone.isdigit():
        errors.append("Phone number should contain digits only.")

    if not department:
        errors.append("Department is required.")

    try:
        semester = int(semester_text)
    except ValueError:
        semester = None
        errors.append("Semester must be a number.")

    if semester is not None and not 1 <= semester <= 8:
        errors.append("Semester must be between 1 and 8.")

    cleaned_data = {
        "name": name,
        "email": email,
        "phone": phone,
        "department": department,
        "semester": semester,
    }

    return cleaned_data, errors


def get_all_students(search_query=None):
    """Return all students, optionally filtered by name, email, or department."""
    connection = get_db_connection()

    if search_query:
        search_value = f"%{search_query.strip()}%"
        students = connection.execute(
            """
            SELECT student_id, name, email, phone, department, semester
            FROM students
            WHERE name LIKE ? OR email LIKE ? OR department LIKE ?
            ORDER BY student_id DESC;
            """,
            (search_value, search_value, search_value),
        ).fetchall()
    else:
        students = connection.execute(
            """
            SELECT student_id, name, email, phone, department, semester
            FROM students
            ORDER BY student_id DESC;
            """
        ).fetchall()

    connection.close()
    return students


def get_student_by_id(student_id):
    """Return one student by ID, or None if the student does not exist."""
    connection = get_db_connection()
    student = connection.execute(
        """
        SELECT student_id, name, email, phone, department, semester
        FROM students
        WHERE student_id = ?;
        """,
        (student_id,),
    ).fetchone()
    connection.close()
    return student


def create_student(student_data):
    """Insert a new student into the database."""
    connection = get_db_connection()
    connection.execute(
        """
        INSERT INTO students (name, email, phone, department, semester)
        VALUES (?, ?, ?, ?, ?);
        """,
        (
            student_data["name"],
            student_data["email"],
            student_data["phone"],
            student_data["department"],
            student_data["semester"],
        ),
    )
    connection.commit()
    connection.close()


def update_student(student_id, student_data):
    """Update an existing student's information."""
    connection = get_db_connection()
    connection.execute(
        """
        UPDATE students
        SET name = ?, email = ?, phone = ?, department = ?, semester = ?
        WHERE student_id = ?;
        """,
        (
            student_data["name"],
            student_data["email"],
            student_data["phone"],
            student_data["department"],
            student_data["semester"],
            student_id,
        ),
    )
    connection.commit()
    connection.close()


def delete_student(student_id):
    """Delete one student from the database."""
    connection = get_db_connection()
    connection.execute(
        """
        DELETE FROM students
        WHERE student_id = ?;
        """,
        (student_id,),
    )
    connection.commit()
    connection.close()
