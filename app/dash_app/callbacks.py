# app/dash_app/callbacks.py
# Dash callbacks — runs when the user clicks the submit button.
# Calls pipeline.py — no logic duplicated here.

from dash import Input, Output, State, html
import dash_bootstrap_components as dbc
from app.pipeline import answer_question_pipeline
from app.utils.constants import STATUS_COMPLETE, STATUS_PARTIAL, STATUS_FAILED

STATUS_COLORS = {STATUS_COMPLETE: "success",
                 STATUS_PARTIAL:  "warning",
                 STATUS_FAILED:   "danger"}

STATUS_LABELS = {STATUS_COMPLETE: "✓ إجابة كاملة",
                 STATUS_PARTIAL:  "⚠ إجابة جزئية",
                 STATUS_FAILED:   "✗ لا توجد إجابة كافية"}

def register_callbacks(app):
    @app.callback(
        Output('answer-output',  'children'),
        Output('status-output',  'children'),
        Output('sources-output', 'children'),
        Input('submit-button',   'n_clicks'),
        State('question-input',  'value'),
        prevent_initial_call=True
    )
    def handle_question(n_clicks, question):
        if not question or not question.strip():
            return html.P("الرجاء كتابة سؤال.",
                          style={"color": "gray", "direction": "rtl"}), "", ""
        try:
            result  = answer_question_pipeline(question.strip())
            answer  = result["answer"]
            status  = result["status"]
            sources = result["sources"]

            answer_display = html.P(answer,
                style={"direction": "rtl", "textAlign": "right", "lineHeight": "1.8"})

            status_badge = dbc.Badge(
                STATUS_LABELS.get(status, status),
                color=STATUS_COLORS.get(status, "secondary"),
                className="mb-2 p-2", style={"fontSize": "14px"})

            sources_display = html.Ul([
                html.Li(f"{s.get('title')} — {s.get('section', '')} ({s.get('year', '')})",
                        style={"direction": "rtl", "marginBottom": "4px"})
                for s in sources
            ]) if sources else html.P("لم يتم تحديد مصادر.",
                                      style={"color": "gray", "direction": "rtl"})

            return answer_display, status_badge, sources_display

        except Exception as e:
            return html.P(f"خطأ في النظام: {str(e)}",
                          style={"color": "red", "direction": "rtl"}), "", ""