from flask import jsonify
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_mail import Mail

# db живёт в shared/database.py — импортируем оттуда
from shared.database import db  # noqa: F401 (реэкспорт для удобства внутри сервиса)

migrate = Migrate()
login_manager = LoginManager()
mail = Mail()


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
