"""
Academic Risk Prediction for SAMS (Phase 9).

This module trains a simple Logistic Regression classifier that predicts a
student's academic Risk Level (Low, Medium, High) from two inputs:
attendance percentage and marks.

Because SAMS does not store a historical "risk label" for real students, the
model is trained on a synthetic dataset built from a clear, explainable rule:

    - High risk:   marks < 50  OR attendance < 60
    - Medium risk: marks < 65  OR attendance < 75
    - Low risk:    everything else

This mirrors how many real academic-risk systems start: domain experts define
the rule first, and a model is trained to approximate/generalize it, learning
smooth probability boundaries instead of hard cutoffs. Random noise is added
so the model learns a boundary rather than memorizing the rule exactly.
"""

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

from analytics.reports import load_combined_dataframe


RISK_LEVELS = ["Low", "Medium", "High"]
RANDOM_SEED = 42


def _rule_based_label(marks, attendance):
    """Assign a risk label using explainable domain rules."""
    if marks < 50 or attendance < 60:
        return "High"
    if marks < 65 or attendance < 75:
        return "Medium"
    return "Low"


def _build_synthetic_training_data(sample_size=600):
    """Create a synthetic (marks, attendance) -> risk_level training dataset."""
    rng = np.random.default_rng(RANDOM_SEED)

    marks = rng.uniform(0, 100, sample_size)
    attendance = rng.uniform(0, 100, sample_size)

    # Add small random noise so labels are not a perfectly clean rule; this
    # gives the model a realistic decision boundary to learn instead of
    # memorizing exact thresholds.
    noisy_marks = np.clip(marks + rng.normal(0, 3, sample_size), 0, 100)
    noisy_attendance = np.clip(attendance + rng.normal(0, 3, sample_size), 0, 100)

    labels = [
        _rule_based_label(m, a) for m, a in zip(noisy_marks, noisy_attendance)
    ]

    features = np.column_stack([marks, attendance])
    return features, np.array(labels)


def train_risk_model():
    """Train and return a Logistic Regression model plus a test accuracy score."""
    features, labels = _build_synthetic_training_data()

    x_train, x_test, y_train, y_test = train_test_split(
        features, labels, test_size=0.2, random_state=RANDOM_SEED, stratify=labels
    )

    # Newer scikit-learn versions auto-select a multinomial solver for
    # multi-class problems, so no multi_class argument is needed here.
    model = LogisticRegression(max_iter=1000)
    model.fit(x_train, y_train)
    accuracy = round(model.score(x_test, y_test) * 100, 2)

    return model, accuracy


def predict_risk_for_students():
    """Predict a risk level for every student who has both marks and attendance."""
    combined = load_combined_dataframe()

    if combined.empty:
        return [], None

    model, accuracy = train_risk_model()

    features = combined[["average_marks", "average_attendance"]].to_numpy()
    predictions = model.predict(features)
    probabilities = model.predict_proba(features)

    class_index = {label: index for index, label in enumerate(model.classes_)}

    results = []
    for row, prediction, probability_row in zip(
        combined.to_dict(orient="records"), predictions, probabilities
    ):
        confidence = probability_row[class_index[prediction]]
        results.append(
            {
                "student_name": row["student_name"],
                "department": row["department"],
                "average_marks": round(row["average_marks"], 2),
                "average_attendance": round(row["average_attendance"], 2),
                "risk_level": prediction,
                "confidence": round(float(confidence) * 100, 1),
            }
        )

    risk_order = {"High": 0, "Medium": 1, "Low": 2}
    results.sort(key=lambda item: risk_order[item["risk_level"]])

    return results, accuracy
