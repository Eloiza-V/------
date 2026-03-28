from functools import wraps
from typing import List, Optional
from flask import jsonify
from flask_login import current_user
from shared.models.enums import UserRole


def require_auth():
    """Декоратор: проверяет аутентификацию, возвращает JSON 401."""
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if not current_user.is_authenticated:
                return jsonify({"error": "Требуется авторизация"}), 401
            if not current_user.is_active:
                return jsonify({"error": "Аккаунт деактивирован"}), 403
            return f(*args, **kwargs)
        return decorated
    return decorator


def require_roles(*allowed_roles: UserRole):
    """Декоратор: проверяет аутентификацию и роль, возвращает JSON 401/403."""
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if not current_user.is_authenticated:
                return jsonify({"error": "Требуется авторизация"}), 401
            if not current_user.is_active:
                return jsonify({"error": "Аккаунт деактивирован"}), 403
            if current_user.role not in allowed_roles:
                return jsonify({"error": "Недостаточно прав доступа"}), 403
            return f(*args, **kwargs)
        return decorated
    return decorator


def require_permission(permission_key: str):
    """Декоратор: проверяет конкретное право пользователя."""
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if not current_user.is_authenticated:
                return jsonify({"error": "Требуется авторизация"}), 401
            if not current_user.is_active:
                return jsonify({"error": "Аккаунт деактивирован"}), 403
            if not current_user.has_permission(permission_key):
                return jsonify({"error": "Недостаточно прав для выполнения операции"}), 403
            return f(*args, **kwargs)
        return decorated
    return decorator


def check_user_role(user, allowed_roles: List[UserRole]) -> tuple[bool, str]:
    """Вспомогательная функция для проверки роли в сервисах."""
    if user is None:
        return False, "Пользователь не найден"
    if not user.is_active:
        return False, "Аккаунт деактивирован"
    if user.role not in allowed_roles:
        return False, "Операция недоступна для вашего типа аккаунта"
    return True, ""
