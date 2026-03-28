"""
HTTP-слой: приём, валидация, вызов org_service, отдача JSON.
Никакой бизнес-логики здесь нет.
"""
from functools import wraps

from flask import Blueprint, jsonify, request
from flask_login import current_user

from shared.models.enums import UserRole
from app.services import org_service

orgs_bp = Blueprint("orgs", __name__)

# Роли с полным доступом (без проверки конкретной org_id)
_FULL_ACCESS = (UserRole.ADMIN, UserRole.MANAGER)
_WRITE_ACCESS = (UserRole.ADMIN, UserRole.MANAGER, UserRole.PARTNER)


# ---------------------------------------------------------------------------
# Декораторы авторизации
# ---------------------------------------------------------------------------

def _auth_error(msg: str, code: int):
    return jsonify({"error": msg}), code


def require_write_access(f):
    """admin/manager — пропускаем; partner — проверяем доступ к org_id из URL."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated:
            return _auth_error("Требуется авторизация", 401)
        if not current_user.is_active:
            return _auth_error("Аккаунт деактивирован", 403)
        if current_user.role not in _WRITE_ACCESS:
            return _auth_error("Недостаточно прав доступа", 403)
        if current_user.role == UserRole.PARTNER:
            org_id = kwargs.get("org_id") or kwargs.get("id")
            if not org_id or not current_user.has_access_to_organization(org_id):
                return _auth_error("Нет доступа к этой организации", 403)
        return f(*args, **kwargs)
    return decorated


def require_full_access(f):
    """Только admin и manager."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated:
            return _auth_error("Требуется авторизация", 401)
        if not current_user.is_active:
            return _auth_error("Аккаунт деактивирован", 403)
        if current_user.role not in _FULL_ACCESS:
            return _auth_error("Недостаточно прав доступа", 403)
        return f(*args, **kwargs)
    return decorated


# ---------------------------------------------------------------------------
# Organizations
# ---------------------------------------------------------------------------

@orgs_bp.route("/", methods=["GET"])
def list_orgs():
    org_type = request.args.get("org_type")
    search = request.args.get("search", "").strip() or None
    is_active_raw = request.args.get("is_active")
    is_active = None
    if is_active_raw == "true":
        is_active = True
    elif is_active_raw == "false":
        is_active = False
    return jsonify(org_service.list_orgs(org_type, search, is_active)), 200


@orgs_bp.route("/", methods=["POST"])
@require_full_access
def create_org():
    data = request.get_json(silent=True) or {}
    required = ("org_type", "name", "address")
    missing = [f for f in required if not data.get(f)]
    if missing:
        return jsonify({"error": f"Обязательные поля: {', '.join(missing)}"}), 400
    try:
        result = org_service.create_org(data)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    return jsonify(result), 201


@orgs_bp.route("/<org_id>", methods=["GET"])
def get_org(org_id):
    result = org_service.get_org(org_id)
    if result is None:
        return jsonify({"error": "Организация не найдена"}), 404
    return jsonify(result), 200


@orgs_bp.route("/<org_id>", methods=["PUT"])
@require_write_access
def update_org(org_id):
    data = request.get_json(silent=True) or {}
    result = org_service.update_org(org_id, data)
    if result is None:
        return jsonify({"error": "Организация не найдена"}), 404
    return jsonify(result), 200


@orgs_bp.route("/<org_id>", methods=["DELETE"])
@require_write_access
def delete_org(org_id):
    ok = org_service.delete_org(org_id)
    if not ok:
        return jsonify({"error": "Организация не найдена"}), 404
    return jsonify({"ok": True}), 200


@orgs_bp.route("/<org_id>/toggle-active", methods=["PATCH"])
@require_full_access
def toggle_active(org_id):
    result = org_service.toggle_active(org_id)
    if result is None:
        return jsonify({"error": "Организация не найдена"}), 404
    return jsonify(result), 200


# ---------------------------------------------------------------------------
# Logo
# ---------------------------------------------------------------------------

@orgs_bp.route("/<org_id>/logo", methods=["PUT"])
@require_write_access
def set_logo(org_id):
    data = request.get_json(silent=True) or {}
    object_name = data.get("object_name", "").strip()
    if not object_name:
        return jsonify({"error": "object_name обязателен"}), 400
    result = org_service.set_logo(org_id, object_name)
    if result is None:
        return jsonify({"error": "Организация не найдена"}), 404
    return jsonify(result), 200


@orgs_bp.route("/<org_id>/logo", methods=["DELETE"])
@require_write_access
def delete_logo(org_id):
    ok = org_service.delete_logo(org_id)
    if not ok:
        return jsonify({"error": "Организация не найдена"}), 404
    return jsonify({"ok": True}), 200


# ---------------------------------------------------------------------------
# Gallery photos
# ---------------------------------------------------------------------------

@orgs_bp.route("/<org_id>/photos", methods=["POST"])
@require_write_access
def add_photo(org_id):
    data = request.get_json(silent=True) or {}
    object_name = data.get("object_name", "").strip()
    if not object_name:
        return jsonify({"error": "object_name обязателен"}), 400
    result = org_service.add_photo(org_id, object_name)
    if result is None:
        return jsonify({"error": "Организация не найдена"}), 404
    return jsonify(result), 201


@orgs_bp.route("/<org_id>/photos", methods=["DELETE"])
@require_write_access
def remove_photo(org_id):
    data = request.get_json(silent=True) or {}
    object_name = data.get("object_name", "").strip()
    if not object_name:
        return jsonify({"error": "object_name обязателен"}), 400
    ok = org_service.remove_photo(org_id, object_name)
    if not ok:
        return jsonify({"error": "Организация не найдена"}), 404
    return jsonify({"ok": True}), 200


# ---------------------------------------------------------------------------
# Employees
# ---------------------------------------------------------------------------

@orgs_bp.route("/<org_id>/employees", methods=["GET"])
def list_employees(org_id):
    result = org_service.list_employees(org_id)
    if result is None:
        return jsonify({"error": "Организация не найдена"}), 404
    return jsonify(result), 200


@orgs_bp.route("/<org_id>/employees", methods=["POST"])
@require_write_access
def add_employee(org_id):
    data = request.get_json(silent=True) or {}
    required = ("last_name", "first_name", "specialization")
    missing = [f for f in required if not data.get(f)]
    if missing:
        return jsonify({"error": f"Обязательные поля: {', '.join(missing)}"}), 400
    result = org_service.add_employee(org_id, data)
    if result is None:
        return jsonify({"error": "Организация не найдена"}), 404
    return jsonify(result), 201


@orgs_bp.route("/<org_id>/employees/<emp_id>", methods=["PUT"])
@require_write_access
def update_employee(org_id, emp_id):
    data = request.get_json(silent=True) or {}
    result = org_service.update_employee(org_id, emp_id, data)
    if result is None:
        return jsonify({"error": "Сотрудник не найден"}), 404
    return jsonify(result), 200


@orgs_bp.route("/<org_id>/employees/<emp_id>", methods=["DELETE"])
@require_write_access
def delete_employee(org_id, emp_id):
    ok = org_service.delete_employee(org_id, emp_id)
    if not ok:
        return jsonify({"error": "Сотрудник не найден"}), 404
    return jsonify({"ok": True}), 200


@orgs_bp.route("/<org_id>/employees/<emp_id>/photo", methods=["PUT"])
@require_write_access
def set_employee_photo(org_id, emp_id):
    data = request.get_json(silent=True) or {}
    object_name = data.get("object_name", "").strip()
    if not object_name:
        return jsonify({"error": "object_name обязателен"}), 400
    result = org_service.set_employee_photo(org_id, emp_id, object_name)
    if result is None:
        return jsonify({"error": "Сотрудник не найден"}), 404
    return jsonify(result), 200


@orgs_bp.route("/<org_id>/employees/<emp_id>/photo", methods=["DELETE"])
@require_write_access
def delete_employee_photo(org_id, emp_id):
    ok = org_service.delete_employee_photo(org_id, emp_id)
    if not ok:
        return jsonify({"error": "Сотрудник не найден"}), 404
    return jsonify({"ok": True}), 200


# ---------------------------------------------------------------------------
# Content
# ---------------------------------------------------------------------------

@orgs_bp.route("/<org_id>/working-hours", methods=["PATCH"])
@require_write_access
def set_working_hours(org_id):
    data = request.get_json(silent=True) or {}
    hours = data.get("working_hours")
    if not isinstance(hours, dict):
        return jsonify({"error": "working_hours должен быть объектом"}), 400
    result = org_service.set_working_hours(org_id, hours)
    if result is None:
        return jsonify({"error": "Организация не найдена"}), 404
    return jsonify(result), 200


@orgs_bp.route("/<org_id>/services", methods=["PATCH"])
@require_write_access
def set_services(org_id):
    data = request.get_json(silent=True) or {}
    services = data.get("services", [])
    paid_services = data.get("paid_services", [])
    result = org_service.set_services(org_id, services, paid_services)
    if result is None:
        return jsonify({"error": "Организация не найдена"}), 404
    return jsonify(result), 200


@orgs_bp.route("/<org_id>/description", methods=["PATCH"])
@require_write_access
def set_description(org_id):
    data = request.get_json(silent=True) or {}
    description = data.get("description", "")
    result = org_service.set_description(org_id, description)
    if result is None:
        return jsonify({"error": "Организация не найдена"}), 404
    return jsonify(result), 200


# ---------------------------------------------------------------------------
# Reviews (read-only)
# ---------------------------------------------------------------------------

@orgs_bp.route("/<org_id>/reviews", methods=["GET"])
def list_reviews(org_id):
    result = org_service.list_reviews(org_id)
    if result is None:
        return jsonify({"error": "Организация не найдена"}), 404
    return jsonify(result), 200
