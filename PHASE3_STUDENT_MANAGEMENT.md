# Phase 3: Student Management

## SECTION 1: Concept Explanation

Student Management is the first complete feature module in SAMS. It allows the
user to add, search, view, edit, and delete student records.

CRUD means:

- Create: add a new student.
- Read: view or search student records.
- Update: edit an existing student.
- Delete: remove a student record.

In this phase, Flask receives browser requests, validates form input, runs SQL
queries through Python functions, and renders HTML pages.

## SECTION 2: Real World Example

Imagine a college office maintaining student admission records.

- Add Student: a new student joins the college.
- View Student: staff checks a student's details.
- Edit Student: staff corrects a phone number or semester.
- Delete Student: a duplicate or incorrect record is removed.
- Search Student: staff finds a student by name, email, or department.

## SECTION 3: Implementation Plan

The feature is split into layers:

- `database/connection.py`: opens a SQLite connection.
- `models/student_model.py`: contains student SQL queries and validation.
- `routes/student_routes.py`: contains Flask route/controller functions.
- `templates/students/list.html`: shows all students and search results.
- `templates/students/form.html`: reusable add/edit form.
- `templates/students/detail.html`: shows one student.
- `templates/base.html`: common page layout and navigation.

## SECTION 4: Code

Main route example:

```python
@students_bp.route("/")
def list_students():
    search_query = request.args.get("q", "").strip()
    students = get_all_students(search_query=search_query)
    return render_template(
        "students/list.html",
        students=students,
        search_query=search_query,
    )
```

Main SQL insert example:

```python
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
```

## SECTION 5: Line-by-Line Explanation

`@students_bp.route("/")` tells Flask that `/students/` should run the function
below it.

`request.args.get("q", "")` reads the search text from the URL query string.

`.strip()` removes extra spaces from the beginning and end of the search text.

`get_all_students(...)` calls the model layer to fetch student rows from SQLite.

`render_template(...)` tells Flask which HTML file to display.

`INSERT INTO students (...)` is the SQL command that creates a student row.

`VALUES (?, ?, ?, ?, ?)` uses placeholders. This is safer than joining strings
because it helps prevent SQL injection.

`connection.commit()` saves the change permanently.

`connection.close()` closes the database connection after the work is done.

## SECTION 6: How to Run

From PowerShell:

```powershell
cd "C:\Users\Anushka\OneDrive\Documents\New project_1\SAMS"
.\.venv\Scripts\Activate.ps1
python database/init_db.py --seed
python app.py
```

Open:

```text
http://127.0.0.1:5000/students/
```

## SECTION 7: Expected Output

You should see a Students page with a table of sample student records. The page
should also include:

- Add Student button.
- Search box.
- View button.
- Edit button.
- Delete button on the student detail page.

## SECTION 8: Common Errors

`no such table: students` means the database was not initialized. Run
`python database/init_db.py --seed`.

`A student with this email already exists` means the email already exists in the
`students` table.

`Phone number should contain digits only` means letters or symbols were entered
in the phone field.

`Semester must be between 1 and 8` means the value does not pass validation.

## SECTION 9: Mini Assignment

Add a student with your own test data. Then search by department, edit the
semester, view the student details, and delete the student.

Bonus: try entering an invalid email and observe the validation message.

## SECTION 10: Interview Questions

1. What does CRUD mean?
2. Why should delete actions use POST instead of GET?
3. What is form validation?
4. Why do we use SQL placeholders like `?`?
5. What is the purpose of `connection.commit()`?
