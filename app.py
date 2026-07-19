"""Main Flask application for the Student Analytics Management System."""

import os

from dotenv import load_dotenv
from flask import Flask, render_template

from database.connection import DATABASE_PATH
from database.generate_dataset import generate_dataset
from database.init_db import initialize_database
from routes.analytics_routes import analytics_bp

load_dotenv()
from routes.attendance_routes import attendance_bp
from routes.course_routes import courses_bp
from routes.dashboard_routes import dashboard_bp
from routes.marks_routes import marks_bp
from routes.risk_routes import risk_bp
from routes.student_routes import students_bp


def create_app():
    """Create and configure the Flask application."""
    # On a fresh cloud deployment there is no sams.db file yet, so create the
    # schema automatically the first time the app starts, and populate it
    # with a demo dataset so the live site is never empty (cloud filesystems
    # like Render's free tier are wiped on every redeploy).
    is_fresh_database = not DATABASE_PATH.exists()
    if is_fresh_database:
        initialize_database(include_seed_data=False)
        try:
            generate_dataset(count=500, reset=False, seed=42)
        except Exception as exc:  # pragma: no cover - defensive, should not block startup
            print(f"Warning: could not auto-generate demo dataset: {exc}")

    app = Flask(__name__)
    app.secret_key = os.environ.get("SECRET_KEY", "sams-development-secret-key")
    app.register_blueprint(courses_bp)
    app.register_blueprint(students_bp)
    app.register_blueprint(marks_bp)
    app.register_blueprint(attendance_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(risk_bp)

    @app.route("/")
    def home():
        """Display the SAMS home page."""
        return render_template(
            "index.html",
            app_name="Student Analytics Management System",
        )

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
