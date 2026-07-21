# Student Analytics Management System (SAMS)

A full-stack Flask + SQLite application for managing students, courses,
marks, and attendance, with a pandas/numpy analytics module, Plotly
dashboards, and a scikit-learn academic risk prediction model.

## Features

| Module | What it does |
|---|---|
| Students | Add, search, view, edit, delete student records |
| Courses | Add, search, view, edit, delete course records |
| Marks | Record and manage marks per student/course |
| Attendance | Record and manage attendance % per student/course |
| Analytics | Mean/median/mode/variance/std-dev, department & course reports, top performers, at-risk students |
| Dashboard | Bar, pie, line, histogram, and scatter charts (Plotly) |
| Risk Prediction | Logistic Regression model predicts Low/Medium/High academic risk |

## Tech Stack

- **Backend:** Python, Flask
- **Database:** SQLite
- **Frontend:** HTML, Bootstrap 5, vanilla JavaScript
- **Analytics:** pandas, numpy
- **Visualization:** Plotly
- **Machine Learning:** scikit-learn (Logistic Regression)
- **Testing:** pytest

## Project Structure

```
SAMS/
├── app.py                  # Flask app factory, blueprint registration
├── database/
│   ├── schema.sql           # Table definitions
│   ├── seed_data.sql        # Sample data
│   ├── init_db.py           # Creates/seeds the SQLite database
│   └── connection.py        # Shared DB connection helper
├── models/                  # Data access layer (CRUD + validation)
├── routes/                  # Flask blueprints (controller layer)
├── analytics/                # reports.py, charts.py, risk_model.py
├── templates/                # Jinja2 + Bootstrap templates
├── static/                   # CSS and JS
├── tests/                    # pytest test suite
└── requirements.txt
```

## Local Setup

1. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Initialize the database (add `--seed` for sample data):
   ```bash
   python database/init_db.py --seed
   ```

4. Copy `.env.example` to `.env` and set a real `SECRET_KEY`:
   ```bash
   cp .env.example .env
   ```

5. Run the app:
   ```bash
   python app.py
   ```

6. Open `http://127.0.0.1:5000` in your browser.

## Running Tests

```bash
python -m pytest tests/ -v
```

## Deployment (Render or Railway)

https://sams-lkb1.onrender.com/

This repo includes a `Procfile` (`web: gunicorn app:app`) and a `render.yaml`
blueprint, so it deploys with almost no configuration:

1. Push this repository to GitHub.
2. On Render: **New > Blueprint**, point it at the repo — `render.yaml` sets
   the build/start commands and generates `SECRET_KEY` automatically.
   On Railway: **New Project > Deploy from GitHub**, set the start command to
   `gunicorn app:app`, and add a `SECRET_KEY` environment variable.
3. The app creates its SQLite schema automatically on first boot if
   `sams.db` doesn't exist yet (see `create_app()` in `app.py`).

**Note:** SQLite on Render/Railway's free tiers resets on redeploy because
the filesystem is ephemeral. For a persistent production database, attach a
persistent disk (Render) or switch to a managed Postgres database.

## Risk Prediction Model

The risk model is trained on a synthetic dataset built from an explainable
rule (marks < 50 or attendance < 60 → High risk, etc.) with random noise
added, so it learns a smooth decision boundary rather than memorizing exact
thresholds. It then scores real students by their average marks and average
attendance. See `analytics/risk_model.py` for the full explanation.
