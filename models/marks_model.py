"""
Marks database operations.

The functions in this file perform CRUD operations for the marks table, plus
small helper queries used to populate student/course dropdowns in forms.
"""

from database.connection import get_db_connection


def validate_marks_form(form_data):
    """Validate marks form input and return cleaned data plus errors."""
    errors = []

    student_id_text = form_data.get("student_id", "").strip()
    course_id_text = form_data.get("course_id", "").strip()
    marks_text = form_data.get("marks", "").strip()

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
        marks = float(marks_text)
    except ValueError:
        marks = None
        errors.append("Marks must be a number.")

    if marks is not None and not 0 <= marks <= 100:
        errors.append("Marks must be between 0 and 100.")

    cleaned_data = {
        "student_id": student_id,
        "course_id": course_id,
        "marks": marks,
    }

    return cleaned_data, errors


def get_all_marks(search_query=None):
    """Return all marks records joined with student and course names."""
    connection = get_db_connection()

    base_query = """
        SELECT
            marks.mark_id,
            marks.student_id,
            marks.course_id,
            marks.marks,
            students.name AS student_name,
            courses.course_name AS course_name
        FROM marks
        JOIN students ON students.student_id = marks.student_id
        JOIN courses ON courses.course_id = marks.course_id
    """

    if search_query:
        search_value = f"%{search_query.strip()}%"
        rows = connection.execute(
            base_query
            + """
            WHERE students.name LIKE ? OR courses.course_name LIKE ?
            ORDER BY marks.mark_id DESC;
            """,
            (search_value, search_value),
        ).fetchall()
    else:
        rows = connection.execute(
            base_query + " ORDER BY marks.mark_id DESC;"
        ).fetchall()

    connection.close()
    return rows


def get_mark_by_id(mark_id):
    """Return one marks record by ID, or None if it does not exist."""
    connection = get_db_connection()
    row = connection.execute(
        """
        SELECT mark_id, student_id, course_id, marks
        FROM marks
        WHERE mark_id = ?;
        """,
        (mark_id,),
    ).fetchone()
    connection.close()
    return row


def create_mark(mark_data):
    """Insert a new marks record into the database."""
    connection = get_db_connection()
    connection.execute(
        """
        INSERT INTO marks (student_id, course_id, marks)
        VALUES (?, ?, ?);
        """,
        (
            mark_data["student_id"],
            mark_data["course_id"],
            mark_data["marks"],
        ),
    )
    connection.commit()
    connection.close()


def update_mark(mark_id, mark_data):
    """Update an existing marks record."""
    connection = get_db_connection()
    connection.execute(
        """
        UPDATE marks
        SET student_id = ?, course_id = ?, marks = ?
        WHERE mark_id = ?;
        """,
        (
            mark_data["student_id"],
            mark_data["course_id"],
            mark_data["marks"],
            mark_id,
        ),
    )
    connection.commit()
    connection.close()


def delete_mark(mark_id):
    """Delete one marks record from the database."""
    connection = get_db_connection()
    connection.execute(
        """
        DELETE FROM marks
        WHERE mark_id = ?;
        """,
        (mark_id,),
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
