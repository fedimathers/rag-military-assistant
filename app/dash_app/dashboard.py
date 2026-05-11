# app/dash_app/dashboard.py
# Creates the Dash app and attaches it to the Flask server.

import dash
import dash_bootstrap_components as dbc
from app.dash_app.layout    import build_layout
from app.dash_app.callbacks import register_callbacks

def create_dash_app(flask_server):
    app = dash.Dash(
        __name__,
        server=flask_server,
        url_base_pathname="/dashboard/",
        external_stylesheets=[dbc.themes.BOOTSTRAP]
    )
    app.layout = build_layout()
    register_callbacks(app)
    return app