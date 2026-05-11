# app/flask_app/routes.py
# Flask API endpoints — intentionally thin.
# All logic lives in pipeline.py.

from flask import Blueprint, request, jsonify
from app.pipeline import answer_question_pipeline

bp = Blueprint('main', __name__)

@bp.route('/ask', methods=['POST'])
def ask_question():
    data     = request.get_json()
    if not data or 'question' not in data:
        return jsonify({"error": "Request body must contain a 'question' field"}), 400
    question = data.get('question', '').strip()
    if not question:
        return jsonify({"error": "Question cannot be empty"}), 400
    result = answer_question_pipeline(question)
    return jsonify(result)

@bp.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "ok"})