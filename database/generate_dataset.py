"""
Generate a synthetic dataset of 500 students (with marks and attendance)
and load it into the SAMS SQLite database.

Usage (from the SAMS project root, with the venv activated):

    python database/generate_dataset.py

Options:
    --count N     Number of students to generate (default: 500)
    --reset       Wipe existing students/courses/marks/attendance first
                   and start from a clean, empty database before loading
                   the generated dataset.

By default the script ADDS to whatever is already in the database
(skipping duplicate emails), so it's safe to re-run.
"""

import argparse
import random
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from database.connection import DATABASE_PATH
from database.init_db import initialize_database


FIRST_NAMES = [
    "Asha", "Rohan", "Meera", "Aditya", "Priya", "Karan", "Sneha", "Arjun",
    "Divya", "Vikram", "Ananya", "Rahul", "Pooja", "Siddharth", "Kavya",
    "Aman", "Ishita", "Nikhil", "Riya", "Varun", "Neha", "Aryan", "Tanvi",
    "Devansh", "Shreya", "Manish", "Aditi", "Rajesh", "Simran", "Harsh",
    "Nisha", "Yash", "Pallavi", "Sanjay", "Ritika", "Abhishek", "Swati",
    "Gaurav", "Anjali", "Kunal", "Deepika", "Rohit", "Kritika", "Vivek",
    "Sakshi", "Amit", "Bhavna", "Suresh", "Lakshmi", "Naveen", "Preeti",
    "Sameer", "Juhi", "Tarun", "Radhika", "Ashwin", "Meghna", "Om",
    "Vidya", "Zoya", "Farhan", "Ibrahim", "Ayesha", "Kabir", "Naina",
    "Dev", "Anushka", "Rachit", "Simran", "Parth", "Isha", "Mihir",
]

LAST_NAMES = [
    "Sharma", "Mehta", "Nair", "Verma", "Gupta", "Reddy", "Iyer", "Singh",
    "Patel", "Chopra", "Malhotra", "Kapoor", "Joshi", "Rao", "Bose",
    "Kulkarni", "Desai", "Bhatt", "Agarwal", "Menon", "Pillai", "Chatterjee",
    "Mukherjee", "Saxena", "Trivedi", "Bansal", "Dutta", "Ghosh", "Khan",
    "Ahmed", "Sinha", "Yadav", "Chauhan", "Rana", "Thakur", "Suri",
]

DEPARTMENTS = [
    "Computer Science",
    "Information Technology",
    "Electronics and Communication",
    "Mechanical Engineering",
    "Civil Engineering",
    "Data Analytics",
]

# (course_name, credits) - includes the 3 that already ship in seed_data.sql
COURSES = [
    ("Database Management Systems", 4),
    ("Python Programming", 3),
    ("Data Analytics", 4),
    ("Data Structures and Algorithms", 4),
    ("Operating Systems", 3),
    ("Computer Networks", 3),
    ("Web Development", 3),
    ("Machine Learning Fundamentals", 4),
]


def get_or_create_courses(connection):
    """Ensure all COURSES exist in the DB; return {course_name: course_id}."""
    for course_name, credits in COURSES:
        connection.execute(
            "INSERT OR IGNORE INTO courses (course_name, credits) VALUES (?, ?);",
            (course_name, credits),
        )
    connection.commit()

    rows = connection.execute("SELECT course_id, course_name FROM courses;").fetchall()
    return {name: course_id for course_id, name in rows}


def generate_students(count, existing_emails, rng):
    """Yield (name, email, phone, department, semester) tuples."""
    used_emails = set(existing_emails)
    generated = 0
    attempts = 0

    while generated < count and attempts < count * 20:
        attempts += 1
        first = rng.choice(FIRST_NAMES)
        last = rng.choice(LAST_NAMES)
        name = f"{first} {last}"

        base_email = f"{first.lower()}.{last.lower()}"
        email = f"{base_email}@example.com"
        suffix = 1
        while email in used_emails:
            suffix += 1
            email = f"{base_email}{suffix}@example.com"
        used_emails.add(email)

        phone = "9" + "".join(str(rng.randint(0, 9)) for _ in range(9))
        department = rng.choice(DEPARTMENTS)
        semester = rng.randint(1, 8)

        generated += 1
        yield name, email, phone, department, semester


def generate_performance_records(student_id, course_ids, rng):
    """
    Generate correlated marks + attendance rows for one student across a
    random subset of courses. Each student gets a random "baseline"
    performance level so the dataset has a realistic spread (including
    some genuinely at-risk students), rather than everyone clustering
    around the same average.
    """
    baseline = max(5, min(98, rng.gauss(68, 18)))  # student's overall ability
    num_courses = rng.randint(3, min(6, len(course_ids)))
    chosen_courses = rng.sample(course_ids, num_courses)

    marks_rows = []
    attendance_rows = []
    for course_id in chosen_courses:
        marks = max(0, min(100, round(rng.gauss(baseline, 10), 1)))
        attendance = max(0, min(100, round(rng.gauss(baseline * 0.95, 12), 1)))
        marks_rows.append((student_id, course_id, marks))
        attendance_rows.append((student_id, course_id, attendance))

    return marks_rows, attendance_rows


def generate_dataset(count=500, reset=False, seed=42):
    """
    Callable entry point (used by app.py on first startup, and by the CLI
    below). Generates `count` students with marks/attendance and loads them
    into the database. Returns a summary dict.
    """
    rng = random.Random(seed)

    if not DATABASE_PATH.exists():
        initialize_database(include_seed_data=False)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.execute("PRAGMA foreign_keys = ON;")

    if reset:
        connection.execute("DELETE FROM marks;")
        connection.execute("DELETE FROM attendance;")
        connection.execute("DELETE FROM students;")
        connection.execute("DELETE FROM courses;")
        connection.execute("DELETE FROM sqlite_sequence WHERE name IN ('students','courses','marks','attendance');")
        connection.commit()
        print("Existing students/courses/marks/attendance cleared.")

    course_map = get_or_create_courses(connection)
    course_ids = list(course_map.values())

    existing_emails = {
        row[0] for row in connection.execute("SELECT email FROM students;").fetchall()
    }

    students = list(generate_students(count, existing_emails, rng))

    connection.executemany(
        """
        INSERT INTO students (name, email, phone, department, semester)
        VALUES (?, ?, ?, ?, ?);
        """,
        students,
    )
    connection.commit()

    # Map the emails we just inserted back to their new student_ids.
    inserted_emails = [s[1] for s in students]
    placeholders = ",".join("?" for _ in inserted_emails)
    rows = connection.execute(
        f"SELECT student_id, email FROM students WHERE email IN ({placeholders});",
        inserted_emails,
    ).fetchall()

    all_marks = []
    all_attendance = []
    for student_id, _email in rows:
        marks_rows, attendance_rows = generate_performance_records(student_id, course_ids, rng)
        all_marks.extend(marks_rows)
        all_attendance.extend(attendance_rows)

    connection.executemany(
        "INSERT INTO marks (student_id, course_id, marks) VALUES (?, ?, ?);",
        all_marks,
    )
    connection.executemany(
        "INSERT INTO attendance (student_id, course_id, attendance_percentage) VALUES (?, ?, ?);",
        all_attendance,
    )
    connection.commit()

    total_students = connection.execute("SELECT COUNT(*) FROM students;").fetchone()[0]
    total_courses = connection.execute("SELECT COUNT(*) FROM courses;").fetchone()[0]
    total_marks = connection.execute("SELECT COUNT(*) FROM marks;").fetchone()[0]
    total_attendance = connection.execute("SELECT COUNT(*) FROM attendance;").fetchone()[0]
    connection.close()

    summary = {
        "inserted_students": len(students),
        "total_students": total_students,
        "total_courses": total_courses,
        "total_marks": total_marks,
        "total_attendance": total_attendance,
    }
    print(f"Inserted {len(students)} new students.")
    print(f"Database now has: {total_students} students, {total_courses} courses, "
          f"{total_marks} marks records, {total_attendance} attendance records.")
    return summary


def main():
    """Command-line entry point: python database/generate_dataset.py [--count N] [--reset]"""
    parser = argparse.ArgumentParser(description="Generate synthetic SAMS student data.")
    parser.add_argument("--count", type=int, default=500, help="Number of students to generate.")
    parser.add_argument("--reset", action="store_true", help="Wipe students/courses/marks/attendance first.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducibility.")
    args = parser.parse_args()
    generate_dataset(count=args.count, reset=args.reset, seed=args.seed)


if __name__ == "__main__":
    main()
