from uuid import UUID
from flask import Blueprint, request, jsonify
from shared.utils.decorators import require_roles
from shared.models.enums import UserRole
from app.services import user_management_service as ums
from app.services import permissions_service as ps

admin_api_bp = Blueprint("admin_api", __name__)


def _parse_uuid(value: str) -> UUID | None:
    try:
        return UUID(value)
    except (ValueError, AttributeError):
        return None


def _require_uuid(user_id: str):
    """Возвращает (uuid, None) или (None, error_response)."""
    uid = _parse_uuid(user_id)
    if not uid:
        return None, (jsonify({"error": "Некорректный ID пользователя"}), 400)
    return uid, None


# ── Статистика ────────────────────────────────────────────────────────────────

@admin_api_bp.route("/stats", methods=["GET"])
@require_roles(UserRole.ADMIN)
def get_stats():
    return jsonify({"stats": ums.get_user_stats()}), 200


# ── Список и создание пользователей ──────────────────────────────────────────

@admin_api_bp.route("/users", methods=["GET"])
@require_roles(UserRole.ADMIN)
def get_users():
    role_filter = request.args.get("role")
    search_query = request.args.get("search")
    is_active_str = request.args.get("is_active")

    is_active_filter = None
    if is_active_str is not None:
        is_active_filter = is_active_str.lower() == "true"

    if role_filter:
        try:
            role_filter = UserRole(role_filter)
        except ValueError:
            return jsonify({"error": "Некорректная роль"}), 400

    users = ums.get_manageable_users(
        role_filter=role_filter,
        search_query=search_query,
        is_active_filter=is_active_filter,
    )
    return jsonify({
        "users": [_user_to_dict(u) for u in users],
        "count": len(users),
    }), 200


@admin_api_bp.route("/users", methods=["POST"])
@require_roles(UserRole.ADMIN)
def create_user():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Отсутствуют данные"}), 400

    required = ["email", "password", "role", "first_name", "last_name"]
    missing = [f for f in required if not data.get(f)]
    if missing:
        return jsonify({"error": f"Отсутствуют обязательные поля: {', '.join(missing)}"}), 400

    try:
        role = UserRole(data["role"])
    except ValueError:
        return jsonify({"error": "Некорректная роль"}), 400

    user, message = ums.create_user(
        email=data["email"],
        password=data["password"],
        role=role,
        first_name=data["first_name"],
        last_name=data["last_name"],
        phone_number=data.get("phone_number"),
    )
    if not user:
        return jsonify({"error": message}), 400

    return jsonify({
        "message": message,
        "user": {
            "id": str(user.id),
            "email": user.email,
            "role": user.role.value,
            "is_active": user.is_active,
        },
    }), 201


# ── Отдельный пользователь ────────────────────────────────────────────────────

@admin_api_bp.route("/users/<user_id>", methods=["GET"])
@require_roles(UserRole.ADMIN)
def get_user(user_id):
    uid, err = _require_uuid(user_id)
    if err:
        return err

    user = ums.get_user_by_id(uid)
    if not user:
        return jsonify({"error": "Пользователь не найден"}), 404

    return jsonify({"user": _user_to_dict(user)}), 200


@admin_api_bp.route("/users/<user_id>", methods=["PUT"])
@require_roles(UserRole.ADMIN)
def update_user(user_id):
    uid, err = _require_uuid(user_id)
    if err:
        return err

    data = request.get_json()
    if not data:
        return jsonify({"error": "Отсутствуют данные"}), 400

    success, message = ums.update_user(uid, **data)
    if not success:
        return jsonify({"error": message}), 400

    return jsonify({"message": message}), 200


@admin_api_bp.route("/users/<user_id>", methods=["DELETE"])
@require_roles(UserRole.ADMIN)
def delete_user(user_id):
    uid, err = _require_uuid(user_id)
    if err:
        return err

    success, message = ums.delete_user(uid)
    if not success:
        return jsonify({"error": message}), 400

    return jsonify({"message": message}), 200


# ── Пароль и активность ───────────────────────────────────────────────────────

@admin_api_bp.route("/users/<user_id>/password", methods=["PUT"])
@require_roles(UserRole.ADMIN)
def update_password(user_id):
    uid, err = _require_uuid(user_id)
    if err:
        return err

    data = request.get_json()
    if not data or not data.get("new_password"):
        return jsonify({"error": "Отсутствует новый пароль"}), 400

    success, message = ums.update_user_password(uid, data["new_password"])
    if not success:
        return jsonify({"error": message}), 400

    return jsonify({"message": message}), 200


@admin_api_bp.route("/users/<user_id>/toggle-active", methods=["PUT"])
@require_roles(UserRole.ADMIN)
def toggle_active(user_id):
    uid, err = _require_uuid(user_id)
    if err:
        return err

    success, message = ums.toggle_user_active(uid)
    if not success:
        return jsonify({"error": message}), 400

    return jsonify({"message": message}), 200


# ── Права доступа ─────────────────────────────────────────────────────────────

@admin_api_bp.route("/users/<user_id>/permissions", methods=["GET"])
@require_roles(UserRole.ADMIN)
def get_permissions(user_id):
    uid, err = _require_uuid(user_id)
    if err:
        return err

    permissions, message = ps.get_user_permissions(uid)
    if permissions is None:
        return jsonify({"error": message}), 404

    return jsonify({"permissions": permissions}), 200


@admin_api_bp.route("/users/<user_id>/permissions", methods=["PUT"])
@require_roles(UserRole.ADMIN)
def update_permissions(user_id):
    uid, err = _require_uuid(user_id)
    if err:
        return err

    data = request.get_json()
    if data is None:
        return jsonify({"error": "Отсутствуют данные"}), 400

    success, message = ps.update_user_permissions(uid, data)
    if not success:
        return jsonify({"error": message}), 400

    return jsonify({"message": message}), 200


# ── Организации (партнёры) ────────────────────────────────────────────────────

@admin_api_bp.route("/users/<user_id>/organizations", methods=["GET"])
@require_roles(UserRole.ADMIN)
def get_user_organizations(user_id):
    uid, err = _require_uuid(user_id)
    if err:
        return err

    organizations, message = ps.get_user_allowed_organizations(uid)
    if organizations is None:
        return jsonify({"error": message}), 400

    return jsonify({"organizations": organizations, "count": len(organizations)}), 200


@admin_api_bp.route("/users/<user_id>/organizations", methods=["PUT"])
@require_roles(UserRole.ADMIN)
def update_user_organizations(user_id):
    uid, err = _require_uuid(user_id)
    if err:
        return err

    data = request.get_json()
    if not data or "organization_ids" not in data:
        return jsonify({"error": "Отсутствует список организаций"}), 400

    if not isinstance(data["organization_ids"], list):
        return jsonify({"error": "organization_ids должен быть списком"}), 400

    success, message = ps.update_user_allowed_organizations(uid, data["organization_ids"])
    if not success:
        return jsonify({"error": message}), 400

    return jsonify({"message": message}), 200


@admin_api_bp.route("/organizations", methods=["GET"])
@require_roles(UserRole.ADMIN)
def get_organizations():
    return jsonify({"organizations": ps.get_all_active_organizations()}), 200


# ── Доступные права для роли ──────────────────────────────────────────────────

@admin_api_bp.route("/roles/<string:role>/permissions", methods=["GET"])
@require_roles(UserRole.ADMIN)
def get_role_permissions(role):
    try:
        role_enum = UserRole(role)
    except ValueError:
        return jsonify({"error": "Некорректная роль"}), 400

    return jsonify({"permissions": ps.get_available_permissions_for_role(role_enum)}), 200


# ── Вспомогательные функции ───────────────────────────────────────────────────

def _user_to_dict(user) -> dict:
    return {
        "id": str(user.id),
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "patronymic": user.patronymic,
        "phone_number": user.phone_number,
        "role": user.role.value,
        "is_active": user.is_active,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }