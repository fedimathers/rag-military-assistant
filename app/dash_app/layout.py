from dash import html, dcc
import dash_bootstrap_components as dbc


# ================= MESSAGE COMPONENTS =================

def user_message(text):
    return html.Div(
        text,
        style={
            "alignSelf": "flex-end",
            "background": "#0066FF",
            "color": "white",
            "padding": "12px 18px",
            "borderRadius": "20px",
            "marginBottom": "12px",
            "maxWidth": "70%",
            "direction": "rtl",
            "textAlign": "right",
            "fontSize": "15px",
            "lineHeight": "1.5",
            "boxShadow": "0 2px 8px rgba(0, 102, 255, 0.2)"
        }
    )


def bot_message(text):
    return html.Div(
        html.Div([
            html.Span("🤖", style={"marginLeft": "8px", "fontSize": "16px"}),
            html.Span(text)
        ], style={"display": "flex", "alignItems": "flex-start"}),
        style={
            "alignSelf": "flex-start",
            "background": "#f0f0f0",
            "color": "#333333",
            "padding": "12px 16px",
            "borderRadius": "18px",
            "marginBottom": "12px",
            "maxWidth": "70%",
            "direction": "rtl",
            "textAlign": "right",
            "fontSize": "15px",
            "lineHeight": "1.5",
            "boxShadow": "0 2px 8px rgba(0, 0, 0, 0.08)"
        }
    )


# ================= LAYOUT =================

def build_layout():
    return dbc.Container([

        # 🔹 STORE (CRITICAL → fixes disappearing messages)
        dcc.Store(id='chat-history', data=[]),

        # 🔹 CSS FOR TYPING ANIMATION
        dcc.Markdown("""
<style>
@keyframes bounce {
    0%, 80%, 100% {
        opacity: 0.3;
        transform: translateY(0);
    }
    40% {
        opacity: 1;
        transform: translateY(-10px);
    }
}
</style>
""", dangerously_allow_html=True),

        # 🔹 BACKGROUND
        html.Div(style={
            "position": "fixed",
            "top": 0,
            "left": 0,
            "width": "100%",
            "height": "100%",
            "zIndex": -1,
            "background": "linear-gradient(135deg, #f5f7fa 0%, #e8ecf1 100%)"
        }),

        # 🔹 TITLE
        html.Div([
            html.H2(
                "المساعد الذكي",
                style={
                    "textAlign": "center",
                    "direction": "rtl",
                    "marginBottom": "8px",
                    "color": "#0066FF",
                    "fontSize": "28px",
                    "fontWeight": "700"
                }
            ),
            html.P(
                "مؤسسات التعليم العالي العسكري",
                style={
                    "textAlign": "center",
                    "direction": "rtl",
                    "color": "#666666",
                    "fontSize": "14px",
                    "marginBottom": "0"
                }
            )
        ], style={
            "marginTop": "25px",
            "marginBottom": "30px"
        }),

        # 🔹 MAIN LAYOUT
        dbc.Row([

            # ================= CHAT =================
            dbc.Col([

                html.Div(
                    id='chat-container',
                    children=[],
                    style={
                        "display": "flex",
                        "flexDirection": "column",
                        "height": "65vh",
                        "overflowY": "auto",
                        "padding": "20px",
                        "borderRadius": "16px",
                        "background": "#ffffff",
                        "boxShadow": "0 4px 12px rgba(0, 102, 255, 0.1)",
                        "border": "1px solid rgba(0, 102, 255, 0.15)"
                    }
                ),

                html.Br(),

                # 🔹 INPUT BAR
                html.Div([

                    dcc.Input(
                        id='question-input',
                        type='text',
                        placeholder='اكتب سؤالك هنا...',
                        style={
                            "flex": "1",
                            "background": "transparent",
                            "border": "none",
                            "outline": "none",
                            "color": "#333333",
                            "direction": "rtl",
                            "fontSize": "15px",
                            "paddingRight": "10px"
                        }
                    ),

                    dbc.Button(
                        "➤",
                        id='submit-button',
                        n_clicks=0,
                        style={
                            "marginLeft": "10px",
                            "background": "#0066FF",
                            "border": "none",
                            "borderRadius": "50%",
                            "width": "40px",
                            "height": "40px",
                            "padding": "0",
                            "fontSize": "18px",
                            "display": "flex",
                            "alignItems": "center",
                            "justifyContent": "center",
                            "cursor": "pointer",
                            "boxShadow": "0 2px 8px rgba(0, 102, 255, 0.3)",
                            "transition": "all 0.2s ease"
                        }
                    )

                ], style={
                    "display": "flex",
                    "alignItems": "center",
                    "padding": "12px 16px",
                    "borderRadius": "24px",
                    "background": "#f5f7fa",
                    "border": "1px solid rgba(0, 102, 255, 0.2)",
                    "boxShadow": "0 2px 6px rgba(0, 0, 0, 0.05)"
                }),

            ], width=8),

            # ================= SIDE =================
            dbc.Col([

                html.Div([
                    html.Div(id='status-output', style={"marginBottom": "15px"}),
                    html.H6("🔗 المصادر", style={"direction": "rtl", "color": "#0066FF", "marginBottom": "12px", "fontWeight": "700", "fontSize": "16px"}),
                    html.Div(id='sources-output', style={"color": "#555555", "lineHeight": "1.8", "fontSize": "14px"})
                ], style={
                    "padding": "16px",
                    "borderRadius": "16px",
                    "background": "#ffffff",
                    "border": "1px solid rgba(0, 102, 255, 0.15)",
                    "maxHeight": "350px",
                    "overflowY": "auto",
                    "boxShadow": "0 4px 12px rgba(0, 102, 255, 0.1)"
                })

            ], width=4)

        ])

    ], fluid=True)