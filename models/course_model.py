"""
Course database operations.

The functions in this file perform CRUD operations for the courses table:
Create, Read, Update, and Delete.
"""

from database.connection import get_db_connection


def validate_course_form(form_data):
    """Validate course form input and return cleaned data plus errors."""
    errors = []

    course_name = form_data.get("course_name", "").strip()
    credits_text = form_data.get("credits", "").strip()

    if not course_name:
        errors.append("Course name is required.")

    try:
        credits = int(credits_text)
    except ValueError:
        credits = None
        errors.append("Credits must be a number.")

    if credits is not None and credits <= 0:
        errors.append("Credits must be greater than 0.")

    cleaned_data = {
        "course_name": course_name,
        "credits": credits,
    }

    return cleaned_data, errors


def get_all_courses(search_query=None):
    """Return all courses, optionally filtered by course name."""
    connection = get_db_connection()

    if search_query:
        search_value = f"%{search_query.strip()}%"
        courses = connection.execute(
            """
            SELECT course_id, course_name, credits
            FROM courses
            WHERE course_name LIKE ?
            ORDER BY course_id DESC;
            """,
            (search_value,),
        ).fetchall()
    else:
        courses = connection.execute(
            """
            SELECT course_id, course_name, credits
            FROM courses
            ORDER BY course_id DESC;
            """
        ).fetchall()

    connection.close()
    return courses


def get_course_by_id(course_id):
    """Return one course by ID, or None if the course does not exist."""
    connection = get_db_connection()
    course = connection.execute(
        """
        SELECT course_id, course_name, credits
        FROM courses
        WHERE course_id = ?;
        """,
        (course_id,),
    ).fetchone()
    connection.close()
    return course


def create_course(course_data):
    """Insert a new course into the database."""
    connection = get_db_connection()
    connection.execute(
        """
        INSERT INTO courses (course_name, credits)
        VALUES (?, ?);
        """,
        (
            course_data["course_name"],
            course_data["credits"],
        ),
    )
    connection.commit()
    connection.close()


def update_course(course_id, course_data):
    """Update an existing course."""
    connection = get_db_connection()
    connection.execute(
        """
        UPDATE courses
        SET course_name = ?, credits = ?
        WHERE course_id = ?;
        """,
        (
            course_data["course_name"],
            course_data["credits"],
            course_id,
        ),
    )
    connection.commit()
    connection.close()


def delete_course(course_id):
    """Delete one course from the database."""
    connection = get_db_connection()
    connection.execute(
        """
        DELETE FROM courses
        WHERE course_id = ?;
        """,
        (course_id,),
    )
    connection.commit()
    connection.close()
