"""Unit tests for analytics/reports.py and analytics/risk_model.py."""

from analytics.reports import at_risk_students, department_report, statistical_summary, top_performers
from analytics.risk_model import predict_risk_for_students
from models.attendance_model import create_attendance
from models.course_model import create_course
from models.marks_model import create_mark
from models.student_model import create_student


def _seed_full_dataset():
    create_student(
        {"name": "High Scorer", "email": "high@example.com", "phone": "1", "department": "CS", "semester": 3}
    )
    create_student(
        {"name": "Struggler", "email": "low@example.com", "phone": "2", "department": "CS", "semester": 3}
    )
    create_course({"course_name": "Data Structures", "credits": 4})

    create_mark({"student_id": 1, "course_id": 1, "marks": 95})
    create_mark({"student_id": 2, "course_id": 1, "marks": 30})

    create_attendance({"student_id": 1, "course_id": 1, "attendance_percentage": 92})
    create_attendance({"student_id": 2, "course_id": 1, "attendance_percentage": 55})


def test_statistical_summary_basic_values():
    summary = statistical_summary([10, 20, 30, 40])
    assert summary["mean"] == 25
    assert summary["highest"] == 40
    assert summary["lowest"] == 10


def test_statistical_summary_handles_empty_input():
    summary = statistical_summary([])
    assert summary["mean"] is None


def test_top_performers_orders_by_average_marks(temp_db):
    _seed_full_dataset()
    top = top_performers(limit=1)
    assert top[0]["student_name"] == "High Scorer"


def test_at_risk_students_flags_low_marks_and_attendance(temp_db):
    _seed_full_dataset()
    at_risk = at_risk_students()
    names = [row["student_name"] for row in at_risk]
    assert "Struggler" in names
    assert "High Scorer" not in names


def test_department_report_groups_correctly(temp_db):
    _seed_full_dataset()
    report = department_report()
    assert report[0]["department"] == "CS"
    assert report[0]["student_count"] == 2


def test_predict_risk_for_students_returns_labels(temp_db):
    _seed_full_dataset()
    predictions, accuracy = predict_risk_for_students()

    assert accuracy is not None
    labels = {row["student_name"]: row["risk_level"] for row in predictions}
    assert labels["Struggler"] == "High"
    assert labels["High Scorer"] == "Low"
