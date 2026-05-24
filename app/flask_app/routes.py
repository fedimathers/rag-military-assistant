# app/flask_app/routes.py
# Flask API endpoints — intentionally thin.
# All logic lives in pipeline.py.

from flask import Blueprint, request, jsonify
from app.pipeline import answer_question_pipeline
from app.flask_app.schemas import error_payload, validate_ask_payload

bp = Blueprint('main', __name__)

@bp.route('/ask', methods=['POST'])
def ask_question():
    data = request.get_json(silent=True)
    question, error = validate_ask_payload(data)
    if error:
        return jsonify(error_payload(error)), 400

    try:
        result = answer_question_pipeline(question)
        return jsonify(result)
    except Exception as exc:
        return jsonify(error_payload(f"Internal server error: {exc}")), 500

@bp.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "ok"})
