"""
Attendance database operations.

The functions in this file perform CRUD operations for the attendance table,
plus small helper queries used to populate student/course dropdowns in forms.
"""

from database.connection import get_db_connection


def validate_attendance_form(form_data):
    """Validate attendance form input and return cleaned data plus errors."""
    errors = []

    student_id_text = form_data.get("student_id", "").strip()
    course_id_text = form_data.get("course_id", "").strip()
    percentage_text = form_data.get("attendance_percentage", "").strip()

    try:
        student_id = int(student_id_text)
    except ValueError:
        student_id = None
        errors.append("Please select a student.")

    try:
        course_id = int(course_id_text)
    except ValueError:
        course_id = None
        errors.append("Please select a course.")

    try:
        attendance_percentage = float(percentage_text)
    except ValueError:
        attendance_percentage = None
        errors.append("Attendance percentage must be a number.")

    if attendance_percentage is not None and not 0 <= attendance_percentage <= 100:
        errors.append("Attendance percentage must be between 0 and 100.")

    cleaned_data = {
        "student_id": student_id,
        "course_id": course_id,
        "attendance_percentage": attendance_percentage,
    }

    return cleaned_data, errors


def get_all_attendance(search_query=None):
    """Return all attendance records joined with student and course names."""
    connection = get_db_connection()

    base_query = """
        SELECT
            attendance.attendance_id,
            attendance.student_id,
            attendance.course_id,
            attendance.attendance_percentage,
            students.name AS student_name,
            courses.course_name AS course_name
        FROM attendance
        JOIN students ON students.student_id = attendance.student_id
        JOIN courses ON courses.course_id = attendance.course_id
    """

    if search_query:
        search_value = f"%{search_query.strip()}%"
        rows = connection.execute(
            base_query
            + """
            WHERE students.name LIKE ? OR courses.course_name LIKE ?
            ORDER BY attendance.attendance_id DESC;
            """,
            (search_value, search_value),
        ).fetchall()
    else:
        rows = connection.execute(
            base_query + " ORDER BY attendance.attendance_id DESC;"
        ).fetchall()

    connection.close()
    return rows


def get_attendance_by_id(attendance_id):
    """Return one attendance record by ID, or None if it does not exist."""
    connection = get_db_connection()
    row = connection.execute(
        """
        SELECT attendance_id, student_id, course_id, attendance_percentage
        FROM attendance
        WHERE attendance_id = ?;
        """,
        (attendance_id,),
    ).fetchone()
    connection.close()
    return row


def create_attendance(attendance_data):
    """Insert a new attendance record into the database."""
    connection = get_db_connection()
    connection.execute(
        """
        INSERT INTO attendance (student_id, course_id, attendance_percentage)
        VALUES (?, ?, ?);
        """,
        (
            attendance_data["student_id"],
            attendance_data["course_id"],
            attendance_data["attendance_percentage"],
        ),
    )
    connection.commit()
    connection.close()


def update_attendance(attendance_id, attendance_data):
    """Update an existing attendance record."""
    connection = get_db_connection()
    connection.execute(
        """
        UPDATE attendance
        SET student_id = ?, course_id = ?, attendance_percentage = ?
        WHERE attendance_id = ?;
        """,
        (
            attendance_data["student_id"],
            attendance_data["course_id"],
            attendance_data["attendance_percentage"],
            attendance_id,
        ),
    )
    connection.commit()
    connection.close()


def delete_attendance(attendance_id):
    """Delete one attendance record from the database."""
    connection = get_db_connection()
    connection.execute(
        """
        DELETE FROM attendance
        WHERE attendance_id = ?;
        """,
        (attendance_id,),
    )
    connection.commit()
    connection.close()


def get_students_for_dropdown():
    """Return a small list of students used to fill a form dropdown."""
    connection = get_db_connection()
    rows = connection.execute(
        "SELECT student_id, name FROM students ORDER BY name;"
    ).fetchall()
    connection.close()
    return rows


def get_courses_for_dropdown():
    """Return a small list of courses used to fill a form dropdown."""
    connection = get_db_connection()
    rows = connection.execute(
        "SELECT course_id, course_name FROM courses ORDER BY course_name;"
    ).fetchall()
    connection.close()
    return rows
