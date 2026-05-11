# app/main.py
# Entry point of the entire application.
# Run this file to start the server.

from app.flask_app          import create_flask_app
from app.dash_app.dashboard import create_dash_app
from app.rag.vector_store   import initialize_vector_store

def main():
    flask_app = create_flask_app()
    initialize_vector_store()
    create_dash_app(flask_app)
    flask_app.run(host="0.0.0.0", port=5000, debug=True)

if __name__ == "__main__":
    main()