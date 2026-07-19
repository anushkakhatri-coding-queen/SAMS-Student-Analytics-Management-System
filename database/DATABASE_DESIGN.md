# SAMS Phase 2: Database Design

This document explains the first database design for the Student Analytics
Management System (SAMS).

## Files In This Folder

- `DATABASE_DESIGN.md`: explains the database design in beginner-friendly words.
- `schema.sql`: creates the database tables, rules, and indexes.
- `seed_data.sql`: adds a few sample records for practice and testing.
- `init_db.py`: runs the SQL scripts and creates the local SQLite database file.
- `sams.db`: generated local SQLite database file. This file is ignored by Git.

## Entity Relationship Diagram

```mermaid
erDiagram
    STUDENTS ||--o{ MARKS : receives
    COURSES ||--o{ MARKS : has
    STUDENTS ||--o{ ATTENDANCE : records
    COURSES ||--o{ ATTENDANCE : tracks

    STUDENTS {
        INTEGER student_id PK
        TEXT name
        TEXT email
        TEXT phone
        TEXT department
        INTEGER semester
    }

    COURSES {
        INTEGER course_id PK
        TEXT course_name
        INTEGER credits
    }

    MARKS {
        INTEGER mark_id PK
        INTEGER student_id FK
        INTEGER course_id FK
        REAL marks
    }

    ATTENDANCE {
        INTEGER attendance_id PK
        INTEGER student_id FK
        INTEGER course_id FK
        REAL attendance_percentage
    }
```

## Entities

### Student

A student is a learner registered in the system.

Fields:

- `student_id`: unique ID for each student.
- `name`: student's full name.
- `email`: student's unique email address.
- `phone`: student's phone number.
- `department`: academic department.
- `semester`: current semester number.

### Course

A course is a subject or paper that students can study.

Fields:

- `course_id`: unique ID for each course.
- `course_name`: unique course name.
- `credits`: credit value of the course.

### Marks

Marks store a student's score in a course.

Fields:

- `mark_id`: unique ID for each mark record.
- `student_id`: links the record to a student.
- `course_id`: links the record to a course.
- `marks`: score from 0 to 100.

### Attendance

Attendance stores a student's attendance percentage in a course.

Fields:

- `attendance_id`: unique ID for each attendance record.
- `student_id`: links the record to a student.
- `course_id`: links the record to a course.
- `attendance_percentage`: attendance from 0 to 100.

## Relationships

- One student can have many marks records.
- One course can have many marks records.
- One student can have many attendance records.
- One course can have many attendance records.
- Each marks record belongs to exactly one student and one course.
- Each attendance record belongs to exactly one student and one course.

## Keys

### Primary Key

A primary key uniquely identifies one row in a table.

Examples:

- `students.student_id`
- `courses.course_id`
- `marks.mark_id`
- `attendance.attendance_id`

### Foreign Key

A foreign key connects one table to another table.

Examples:

- `marks.student_id` references `students.student_id`
- `marks.course_id` references `courses.course_id`
- `attendance.student_id` references `students.student_id`
- `attendance.course_id` references `courses.course_id`

## Normalization

Normalization means organizing data to avoid unnecessary duplication.

### First Normal Form

Each column stores one simple value.

Good:

```text
name = "Asha Sharma"
department = "Computer Science"
```

Bad:

```text
student_details = "Asha Sharma, Computer Science, Semester 3"
```

### Second Normal Form

Each table stores data about one main idea.

Students are stored in `students`. Courses are stored in `courses`. Marks are
stored in `marks`.

### Third Normal Form

Non-key fields should depend only on the primary key.

For example, `course_name` is stored in `courses`, not repeated inside `marks`.
The `marks` table stores only `course_id` to connect back to the course.

## Design Decisions

- Email is unique because two students should not share the same institutional
  email in this system.
- Course name is unique to prevent duplicate course records.
- Marks must be between 0 and 100.
- Attendance percentage must be between 0 and 100.
- Semester must be between 1 and 8.
- Foreign keys use `ON DELETE CASCADE` so when a student or course is deleted,
  related marks and attendance records are also deleted.
- Indexes are added to common lookup columns to make searches faster later.
