"""
MediCare Pro — main.py
Flask application entry point.
Registers all feature blueprints and starts the server.

HOW TO ADD A NEW FEATURE:
  1. Create a new file in /backend/, e.g. mood.py
  2. Define a Blueprint in it:
       mood_bp = Blueprint('mood', __name__)
  3. Import and register it here:
       from mood import mood_bp
       app.register_blueprint(mood_bp, url_prefix='/api/mood')
  4. Add the corresponding Excel sheet in db.py
"""

from flask import Flask, send_from_directory
from flask_cors import CORS
from config import Config

# ── Feature blueprint imports ──────────────────────────────────────────────────
# Add new feature imports here as you build them
from auth import auth_bp
from medications import medications_bp
from doctor import doctor_bp
from appointments import appointments_bp

def create_app(config: Config = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config or Config)

    # Allow frontend to call the API (CORS)
    CORS(app, origins=app.config['CORS_ORIGINS'])

    # ── Register feature blueprints ────────────────────────────────────────────
    # Each feature lives at /api/<feature-name>/
    app.register_blueprint(auth_bp,       url_prefix='/api/auth')
    app.register_blueprint(medications_bp,url_prefix='/api/medications')
    app.register_blueprint(doctor_bp,     url_prefix='/api/doctor')
    app.register_blueprint(appointments_bp, url_prefix='/api/appointments')

    # ── Frontend Routes ────────────────────────────────────────────────────────
    # Serves the static frontend files
    @app.route('/')
    def serve_index():
        return send_from_directory('../frontend', 'index.html')

    @app.route('/<path:path>')
    def serve_static(path):
        return send_from_directory('../frontend', path)

    # ── Health-check endpoint ──────────────────────────────────────────────────
    @app.get('/api/health')
    def health():
        return {'status': 'ok', 'app': 'MediCare Pro'}

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(
        host=app.config['HOST'],
        port=app.config['PORT'],
        debug=app.config['DEBUG'],
    )
