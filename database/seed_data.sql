-- SAMS Phase 2 Sample Data
-- This script inserts a small amount of practice data.

PRAGMA foreign_keys = ON;

INSERT OR IGNORE INTO students
    (student_id, name, email, phone, department, semester)
VALUES
    (1, 'Asha Sharma', 'asha.sharma@example.com', '9876543210', 'Computer Science', 3),
    (2, 'Rohan Mehta', 'rohan.mehta@example.com', '9876543211', 'Information Technology', 3),
    (3, 'Meera Nair', 'meera.nair@example.com', '9876543212', 'Computer Science', 5);

INSERT OR IGNORE INTO courses
    (course_id, course_name, credits)
VALUES
    (1, 'Database Management Systems', 4),
    (2, 'Python Programming', 3),
    (3, 'Data Analytics', 4);

INSERT OR IGNORE INTO marks
    (mark_id, student_id, course_id, marks)
VALUES
    (1, 1, 1, 86),
    (2, 1, 2, 91),
    (3, 2, 1, 72),
    (4, 3, 3, 88);

INSERT OR IGNORE INTO attendance
    (attendance_id, student_id, course_id, attendance_percentage)
VALUES
    (1, 1, 1, 94),
    (2, 1, 2, 89),
    (3, 2, 1, 76),
    (4, 3, 3, 82);
