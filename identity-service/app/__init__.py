from flask import Flask
from flask_cors import CORS
from app.config import config_map
from shared.database import db
from app.extensions import migrate, login_manager, mail


def create_app(config_name: str = "development") -> Flask:
    app = Flask(__name__, template_folder="../email_templates")
    app.config.from_object(config_map.get(config_name, config_map["default"]))
    CORS(app, origins=["http://localhost:8080"],
         methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
         allow_headers=["Content-Type", "Authorization", "X-Requested-With", "Accept"],
         supports_credentials=True)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    mail.init_app(app)

    from app.routes.auth_api import auth_api_bp
    from app.routes.admin_api import admin_api_bp

    app.register_blueprint(auth_api_bp, url_prefix="/api/auth")
    app.register_blueprint(admin_api_bp, url_prefix="/api/admin")

    return app
