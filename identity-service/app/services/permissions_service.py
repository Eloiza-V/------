from sqlalchemy import select
from shared.database import db
from shared.models.user_model import User
from shared.models.organization_model import Organization
from shared.models.enums import UserRole
from shared.models.permissions import (
    get_all_permissions_for_role,
    get_permission_display_name,
    validate_permissions,
)
from app.services.user_management_service import MANAGEABLE_ROLES


def get_user_permissions(user_id) -> tuple[dict | None, str]:
    """Возвращает права пользователя с человекочитаемыми названиями."""
    try:
        user = db.session.get(User, user_id)
        if not user or user.role not in MANAGEABLE_ROLES:
            return None, "Пользователь не найден"

        available = get_all_permissions_for_role(user.role)
        result = {
            perm: {
                "value": user.has_permission(perm),
                "display_name": get_permission_display_name(perm),
            }
            for perm in available
        }
        return result, ""
    except Exception:
        db.session.rollback()
        return None, "Ошибка при получении прав"


def update_user_permissions(user_id, permissions: dict) -> tuple[bool, str]:
    """Обновляет набор прав пользователя."""
    try:
        user = db.session.get(User, user_id)
        if not user or user.role not in MANAGEABLE_ROLES:
            return False, "Пользователь не найден"

        is_valid, error = validate_permissions(permissions, user.role)
        if not is_valid:
            return False, error

        user.set_permissions_from_dict(permissions)
        db.session.commit()
        return True, "Права обновлены"
    except Exception:
        db.session.rollback()
        return False, "Ошибка при обновлении прав"


def get_available_permissions_for_role(role: UserRole) -> list[dict]:
    """Возвращает список доступных прав для роли с названиями."""
    perms = get_all_permissions_for_role(role)
    return [{"key": p, "display_name": get_permission_display_name(p)} for p in perms]


def get_user_allowed_organizations(user_id) -> tuple[list | None, str]:
    """Возвращает организации, доступные партнёру."""
    try:
        user = db.session.get(User, user_id)
        if not user:
            return None, "Пользователь не найден"
        if user.role != UserRole.PARTNER:
            return None, "Операция доступна только для партнёров"

        org_ids = user.get_allowed_organizations()
        if not org_ids:
            return [], ""

        orgs = db.session.execute(
            select(Organization).where(Organization.id.in_(org_ids))
        ).scalars().all()
        return [_org_to_dict(o) for o in orgs], ""
    except Exception:
        db.session.rollback()
        return None, "Ошибка при получении организаций"


def get_all_active_organizations() -> list[dict]:
    """Возвращает все активные организации."""
    try:
        orgs = db.session.execute(
            select(Organization)
            .where(Organization.is_active == True)
            .order_by(Organization.name)
        ).scalars().all()
        return [_org_to_dict(o) for o in orgs]
    except Exception:
        db.session.rollback()
        return []


def update_user_allowed_organizations(user_id, org_ids: list[str]) -> tuple[bool, str]:
    """Устанавливает список организаций для партнёра."""
    try:
        user = db.session.get(User, user_id)
        if not user:
            return False, "Пользователь не найден"
        if user.role != UserRole.PARTNER:
            return False, "Операция доступна только для партнёров"

        user.set_allowed_organizations(org_ids)
        db.session.commit()
        return True, "Список организаций обновлён"
    except Exception:
        db.session.rollback()
        return False, "Ошибка при обновлении организаций"


def _org_to_dict(org: Organization) -> dict:
    return {
        "id": str(org.id),
        "name": org.name,
        "org_type": org.org_type.value,
        "address": org.address,
    }
