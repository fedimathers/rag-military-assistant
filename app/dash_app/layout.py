# app/dash_app/layout.py
# Defines the visual structure of the Dash interface.

from dash import html, dcc
import dash_bootstrap_components as dbc

def build_layout():
    return dbc.Container([
        html.H2(
            "المساعد الذكي لمؤسسات التعليم العالي العسكري",
            style={"textAlign": "right", "direction": "rtl",
                   "marginTop": "30px", "marginBottom": "20px"}
        ),
        html.Hr(),
        dbc.Row([dbc.Col([
            dcc.Textarea(
                id='question-input',
                placeholder='اكتب سؤالك هنا...',
                style={'width': '100%', 'height': '100px',
                       'direction': 'rtl', 'textAlign': 'right',
                       'fontSize': '16px', 'padding': '10px'}
            ),
            html.Br(),
            dbc.Button('إرسال', id='submit-button',
                       color='primary', n_clicks=0,
                       style={"float": "right"}),
        ], width=12)]),
        html.Br(),
        html.Hr(),
        dbc.Row([dbc.Col([
            html.Div(id='status-output', style={"marginBottom": "10px"}),
            html.Div(id='answer-output',
                     style={"direction": "rtl", "textAlign": "right",
                            "border": "1px solid #ccc", "padding": "15px",
                            "borderRadius": "5px", "minHeight": "80px",
                            "fontSize": "16px", "lineHeight": "1.8"}),
            html.Hr(),
            html.H5("المصادر:", style={"direction": "rtl"}),
            html.Div(id='sources-output')
        ], width=12)])
    ], fluid=True)