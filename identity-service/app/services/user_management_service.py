from sqlalchemy import select, func
from shared.database import db
from shared.models.user_model import User
from shared.models.enums import UserRole
from shared.models.permissions import get_default_permissions_for_role

MANAGEABLE_ROLES = [UserRole.MANAGER, UserRole.PARTNER, UserRole.MEDICAL_STAFF]


def get_user_stats() -> dict:
    """Возвращает счётчики по ролям: total, active, inactive."""
    stats = {}
    try:
        for role in MANAGEABLE_ROLES:
            total = db.session.execute(
                select(func.count(User.id)).where(User.role == role)
            ).scalar() or 0
            active = db.session.execute(
                select(func.count(User.id)).where(User.role == role, User.is_active == True)
            ).scalar() or 0
            stats[role.value] = {"total": total, "active": active, "inactive": total - active}
    except Exception:
        db.session.rollback()
        for role in MANAGEABLE_ROLES:
            stats.setdefault(role.value, {"total": 0, "active": 0, "inactive": 0})
    return stats


def get_manageable_users(
    role_filter: UserRole = None,
    search_query: str = None,
    is_active_filter: bool = None,
) -> list[User]:
    """Список управляемых пользователей с опциональными фильтрами."""
    try:
        query = select(User).where(User.role.in_(MANAGEABLE_ROLES))

        if role_filter is not None:
            query = query.where(User.role == role_filter)

        if is_active_filter is not None:
            query = query.where(User.is_active == is_active_filter)

        if search_query:
            pattern = f"%{search_query}%"
            query = query.where(
                User.email.ilike(pattern)
                | User.first_name.ilike(pattern)
                | User.last_name.ilike(pattern)
                | User.phone_number.ilike(pattern)
            )

        query = query.order_by(User.created_at.desc())
        return list(db.session.execute(query).scalars().all())
    except Exception:
        db.session.rollback()
        return []


def get_user_by_id(user_id) -> User | None:
    """Возвращает пользователя по ID, только если он в MANAGEABLE_ROLES."""
    try:
        user = db.session.get(User, user_id)
        if user and user.role in MANAGEABLE_ROLES:
            return user
        return None
    except Exception:
        db.session.rollback()
        return None


def create_user(
    email: str,
    password: str,
    role: UserRole,
    first_name: str,
    last_name: str,
    phone_number: str = None,
) -> tuple[User | None, str]:
    """Создаёт нового пользователя с заданной ролью."""
    if role not in MANAGEABLE_ROLES:
        return None, "Недопустимая роль для создания"

    if not first_name or not first_name.strip():
        return None, "Имя обязательно для заполнения"

    if not last_name or not last_name.strip():
        return None, "Фамилия обязательна для заполнения"

    phone_number = phone_number.strip() if phone_number else None

    if db.session.execute(select(User).where(User.email == email)).scalar_one_or_none():
        return None, "Пользователь с таким email уже существует"

    if phone_number and db.session.execute(
        select(User).where(User.phone_number == phone_number)
    ).scalar_one_or_none():
        return None, "Пользователь с таким телефоном уже существует"

    try:
        user = User(
            email=email,
            role=role,
            first_name=first_name.strip(),
            last_name=last_name.strip(),
            phone_number=phone_number,
            is_active=True,
            permissions=get_default_permissions_for_role(role),
            allowed_organizations=[],
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return user, "Учётная запись создана"
    except Exception as e:
        db.session.rollback()
        return None, "Ошибка при создании учётной записи"


def update_user(user_id, **fields) -> tuple[bool, str]:
    """Обновляет профильные данные пользователя."""
    user = get_user_by_id(user_id)
    if not user:
        return False, "Пользователь не найден"

    allowed = {"first_name", "last_name", "email", "phone_number"}
    update_data = {k: v for k, v in fields.items() if k in allowed}

    if "phone_number" in update_data:
        update_data["phone_number"] = update_data["phone_number"].strip() if update_data["phone_number"] else None

    if "email" in update_data and update_data["email"] != user.email:
        if db.session.execute(
            select(User).where(User.email == update_data["email"])
        ).scalar_one_or_none():
            return False, "Пользователь с таким email уже существует"

    phone = update_data.get("phone_number")
    if phone and phone != user.phone_number:
        if db.session.execute(
            select(User).where(User.phone_number == phone)
        ).scalar_one_or_none():
            return False, "Пользователь с таким телефоном уже существует"

    try:
        for key, value in update_data.items():
            setattr(user, key, value)
        db.session.commit()
        return True, "Данные обновлены"
    except Exception:
        db.session.rollback()
        return False, "Ошибка при обновлении данных"


def update_user_password(user_id, new_password: str) -> tuple[bool, str]:
    """Меняет пароль пользователя."""
    user = get_user_by_id(user_id)
    if not user:
        return False, "Пользователь не найден"

    try:
        user.set_password(new_password)
        db.session.commit()
        return True, "Пароль обновлён"
    except Exception:
        db.session.rollback()
        return False, "Ошибка при смене пароля"


def toggle_user_active(user_id) -> tuple[bool, str]:
    """Переключает is_active пользователя."""
    user = get_user_by_id(user_id)
    if not user:
        return False, "Пользователь не найден"

    try:
        user.is_active = not user.is_active
        db.session.commit()
        status = "активирован" if user.is_active else "деактивирован"
        return True, f"Пользователь {status}"
    except Exception:
        db.session.rollback()
        return False, "Ошибка при изменении статуса"


def delete_user(user_id) -> tuple[bool, str]:
    """Удаляет пользователя полностью."""
    user = get_user_by_id(user_id)
    if not user:
        return False, "Пользователь не найден"

    try:
        db.session.delete(user)
        db.session.commit()
        return True, "Пользователь удалён"
    except Exception:
        db.session.rollback()
        return False, "Ошибка при удалении пользователя"
