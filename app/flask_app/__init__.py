# app/flask_app/__init__.py
# Flask app factory — creates the Flask app and registers routes.

from flask import Flask
from app.flask_app.routes import bp

def create_flask_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object('app.flask_app.config')
    app.register_blueprint(bp)
    return app