import os
from flask import Flask, jsonify
from flask_cors import CORS
from app.config import config_map
from app import minio_client


def create_app(config_name: str | None = None) -> Flask:
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "development")

    app = Flask(__name__)
    app.config.from_object(config_map.get(config_name, config_map["default"]))
    CORS(app, origins="*",
         methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
         allow_headers=["Content-Type", "Authorization", "X-Requested-With", "Accept"])

    minio_client.init_minio(app)

    from app.routes.media_api import media_api_bp
    app.register_blueprint(media_api_bp, url_prefix="/api/media")

    @app.route("/health")
    def health():
        return jsonify({"status": "ok", "service": "miniodb-service"}), 200

    return app
