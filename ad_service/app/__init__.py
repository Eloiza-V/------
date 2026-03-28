import os
from flask import Flask, jsonify
from flask_cors import CORS
from shared.database import db
from app.config import config_map


def create_app():
    config_name = os.environ.get("FLASK_ENV", "development")
    app = Flask(__name__)
    app.config.from_object(config_map.get(config_name, config_map["default"]))
    CORS(app, origins="*",
         methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
         allow_headers=["Content-Type", "Authorization", "X-Requested-With", "Accept"])

    db.init_app(app)

    with app.app_context():
        try:
            from shared.models.ad_banner_model import AdBanner  # noqa: F401
            db.create_all()
        except Exception as e:
            import logging
            logging.getLogger(__name__).error("db.create_all() failed: %s", e)

    from app.routes.banners_api import banners_bp
    app.register_blueprint(banners_bp, url_prefix="/api/banners")

    @app.route("/health")
    def health():
        return jsonify({"status": "ok", "service": "ad_service"}), 200

    return app
