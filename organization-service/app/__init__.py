import os

from flask import Flask, jsonify
from flask_cors import CORS

from app.config import config_map
from shared.database import db
from app.extensions import login_manager


def create_app(config_name: str = None) -> Flask:
    if config_name is None:
        config_name = os.getenv("FLASK_ENV", "development")

    app = Flask(__name__)
    app.config.from_object(config_map.get(config_name, config_map["default"]))

    CORS(
        app,
        origins=["http://localhost:8080"],
        methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
        allow_headers=["Content-Type", "Authorization", "X-Requested-With", "Accept"],
        supports_credentials=True,
    )

    db.init_app(app)
    login_manager.init_app(app)

    from app.routes.orgs_api import orgs_bp
    app.register_blueprint(orgs_bp, url_prefix="/api/orgs")

    @app.route("/health")
    def health():
        return jsonify({"status": "ok", "service": "organization-service"}), 200

    return app
