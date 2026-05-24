from dash import Input, Output, State, html, ALL
import dash_bootstrap_components as dbc
import time

from app.pipeline import answer_question_pipeline
from app.utils.constants import STATUS_COMPLETE, STATUS_PARTIAL, STATUS_FAILED

from app.dash_app.layout import user_message, bot_message


def typing_indicator():
    """Typing animation component"""
    return html.Div(
        html.Div([
            html.Span("●", style={"marginLeft": "4px", "animation": "bounce 1.4s infinite"}),
            html.Span("●", style={"marginLeft": "4px", "animation": "bounce 1.4s infinite 0.2s"}),
            html.Span("●", style={"marginLeft": "4px", "animation": "bounce 1.4s infinite 0.4s"})
        ], style={"display": "flex"}),
        style={
            "alignSelf": "flex-start",
            "background": "#f0f0f0",
            "color": "#999999",
            "padding": "12px 16px",
            "borderRadius": "18px",
            "marginBottom": "12px",
            "fontSize": "16px"
        }
    )


STATUS_COLORS = {
    STATUS_COMPLETE: "success",
    STATUS_PARTIAL:  "warning",
    STATUS_FAILED:   "danger"
}

STATUS_LABELS = {
    STATUS_COMPLETE: "✓ إجابة كاملة",
    STATUS_PARTIAL:  "⚠ إجابة جزئية",
    STATUS_FAILED:   "✗ لا توجد إجابة كافية"
}


def register_callbacks(app):

    @app.callback(
        Output('chat-container', 'children'),
        Output('chat-history', 'data'),
        Output('status-output', 'children'),
        Output('sources-output', 'children'),
        Output('question-input', 'value'),
        Input('submit-button', 'n_clicks'),
        State('question-input', 'value'),
        State('chat-history', 'data'),
        prevent_initial_call=True
    )
    def handle_question(n_clicks, question, history):

        if history is None:
            history = []

        if not question or not question.strip():
            return history, history, "", "", ""

        # 🔹 ADD USER MESSAGE IMMEDIATELY (UX FIX)
        history.append({"role": "user", "text": question})

        # 🔹 RENDER CHAT WITH TYPING INDICATOR
        rendered = []
        for msg in history:
            if msg["role"] == "user":
                rendered.append(user_message(msg["text"]))
            else:
                rendered.append(bot_message(msg["text"]))
        rendered.append(typing_indicator())

        try:
            result = answer_question_pipeline(question.strip())

            answer = result["answer"]
            status = result["status"]
            sources = result["sources"]

            history.append({"role": "assistant", "text": answer})

        except Exception as e:
            history.append({"role": "assistant", "text": f"خطأ: {str(e)}"})
            status = STATUS_FAILED
            sources = []

        # 🔹 RENDER CHAT (WITHOUT TYPING INDICATOR NOW - REPLY RECEIVED)
        rendered = []
        for msg in history:
            if msg["role"] == "user":
                rendered.append(user_message(msg["text"]))
            else:
                rendered.append(bot_message(msg["text"]))

        # 🔹 STATUS
        status_badge = dbc.Badge(
            STATUS_LABELS.get(status, status),
            color=STATUS_COLORS.get(status, "secondary"),
            className="p-3",
            style={
                "fontSize": "14px",
                "fontWeight": "600",
                "borderRadius": "12px",
                "width": "100%",
                "textAlign": "center",
                "direction": "rtl"
            }
        )

        # 🔹 SOURCES
        if sources:
            sources_items = []
            for i, s in enumerate(sources):
                sources_items.append(
                    html.Div([
                        html.Div([
                            html.Span(f"{i+1}.", style={"color": "#0066FF", "fontWeight": "700", "marginLeft": "8px"}),
                            html.Span(s.get('title', 'Unknown'), style={"fontWeight": "600", "color": "#333333"})
                        ], style={"display": "flex", "alignItems": "center", "marginBottom": "6px"}),
                        html.Div(
                            s.get('section', 'No section'),
                            style={
                                "direction": "rtl",
                                "color": "#888888",
                                "fontSize": "13px",
                                "marginRight": "24px"
                            }
                        )
                    ], style={
                        "direction": "rtl",
                        "marginBottom": "12px",
                        "paddingBottom": "12px",
                        "borderBottom": "1px solid rgba(0, 102, 255, 0.1)"
                    })
                )
            sources_display = html.Div(sources_items)
        else:
            sources_display = html.P(
                "📭 لا توجد مصادر",
                style={"color": "#999999", "direction": "rtl", "fontStyle": "italic", "textAlign": "center"}
            )

        return rendered, history, status_badge, sources_display, ""