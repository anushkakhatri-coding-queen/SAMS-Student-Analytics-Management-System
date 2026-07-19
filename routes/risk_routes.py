"""
Academic Risk Prediction routes for SAMS (Phase 9).
"""

from flask import Blueprint, render_template

from analytics.risk_model import predict_risk_for_students


risk_bp = Blueprint("risk", __name__, url_prefix="/risk")


@risk_bp.route("/")
def risk_home():
    """Show predicted academic risk levels for every student."""
    predictions, accuracy = predict_risk_for_students()
    return render_template(
        "risk/index.html",
        predictions=predictions,
        accuracy=accuracy,
    )
