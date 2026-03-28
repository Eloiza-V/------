from flask import jsonify
from flask_login import LoginManager
from shared.database import db  # noqa: F401

login_manager = LoginManager()


@login_manager.user_loader
def load_user(user_id: str):
    from shared.models.user_model import User
    from uuid import UUID
    try:
        return db.session.get(User, UUID(user_id))
    except (ValueError, AttributeError):
        return None


@login_manager.unauthorized_handler
def unauthorized():
    return jsonify({"error": "Требуется авторизация"}), 401
