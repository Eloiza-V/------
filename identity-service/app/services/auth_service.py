import secrets
from typing import Optional, Tuple
from shared.database import db
from shared.models.user_model import User
from shared.models.enums import UserRole
from shared.utils.decorators import check_user_role
from app.services import email_service


def _generate_code(length: int = 6) -> str:
    return "".join([str(secrets.randbelow(10)) for _ in range(length)])


def register_user(
    email: str,
    password: str,
    first_name: str,
    last_name: str,
    patronymic: Optional[str] = None,
    phone_number: Optional[str] = None,
) -> Tuple[Optional[User], str]:
    existing = User.query.filter_by(email=email.lower()).first()
    if existing:
        return None, "Пользователь с таким email уже зарегистрирован"
    if phone_number:
        if User.query.filter_by(phone_number=phone_number).first():
            return None, "Пользователь с таким номером телефона уже зарегистрирован"

    user = User(
        email=email.lower(),
        first_name=first_name,
        last_name=last_name,
        patronymic=patronymic,
        phone_number=phone_number,
        role=UserRole.USER,
        is_active=False,
    )
    user.set_password(password)
    code = _generate_code()
    user.set_login_code(code, expires_in_minutes=10)

    # Сначала проверяем, что письмо уходит — только потом коммитим в БД
    db.session.add(user)
    db.session.flush()  # назначает id, но не фиксирует транзакцию

    if not email_service.send_verification_code(email=user.email, code=code, user_name=user.first_name):
        db.session.rollback()
        return None, "Не удалось отправить код подтверждения. Попробуйте позже."

    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return None, f"Ошибка при сохранении: {str(e)}"

    return user, "success"


def verify_registration_code(email: str, code: str) -> Tuple[bool, str]:
    user = User.query.filter_by(email=email.lower()).first()
    if not user:
        return False, "Пользователь не найден"
    if user.is_active:
        return False, "Аккаунт уже активирован"
    if not user.verify_login_code(code):
        # Сохраняем счётчик попыток (или сброс кода при исчерпании)
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
        if not user.current_login_code:
            return False, "Превышено число попыток. Запросите новый код."
        return False, "Неверный или истекший код"

    user.is_active = True
    user.clear_login_code()
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return False, f"Ошибка при активации: {str(e)}"

    email_service.send_welcome_email(email=user.email, user_name=user.first_name)
    return True, "Регистрация успешно завершена"


def resend_verification_code(email: str) -> Tuple[bool, str]:
    user = User.query.filter_by(email=email.lower()).first()
    if not user:
        return False, "Пользователь не найден"
    if user.is_active:
        return False, "Аккаунт уже активирован"

    code = _generate_code()
    user.set_login_code(code, expires_in_minutes=10)
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return False, f"Ошибка: {str(e)}"

    if not email_service.send_verification_code(email=user.email, code=code, user_name=user.first_name):
        return False, "Не удалось отправить код"
    return True, "Код отправлен повторно"


def login_user(email: str, password: str) -> Tuple[Optional[User], str]:
    user = User.query.filter_by(email=email.lower()).first()
    if not user:
        return None, "Неверный email или пароль"
    if not user.is_active:
        return None, "Аккаунт не активирован. Проверьте email."
    if not user.check_password(password):
        return None, "Неверный email или пароль"

    if user.is_2fa_enabled:
        code = _generate_code()
        user.set_login_code(code, expires_in_minutes=5)
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            return None, f"Ошибка: {str(e)}"
        if not email_service.send_2fa_code(email=user.email, code=code, user_name=user.first_name):
            return None, "Не удалось отправить код подтверждения"
        return None, "2fa_required"

    return user, "success"


def verify_2fa_code(email: str, code: str) -> Tuple[Optional[User], str]:
    user = User.query.filter_by(email=email.lower()).first()
    if not user:
        return None, "Пользователь не найден"
    if not user.is_active:
        return None, "Аккаунт не активирован. Проверьте email."
    if not user.is_2fa_enabled:
        return None, "2FA не включён для этого пользователя"
    if not user.verify_login_code(code):
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
        if not user.current_login_code:
            return None, "Превышено число попыток. Войдите заново."
        return None, "Неверный или истекший код"

    user.clear_login_code()
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return None, f"Ошибка: {str(e)}"
    return user, "success"


def request_password_reset(email: str) -> Tuple[bool, str]:
    _ok_msg = "Если указанный email зарегистрирован, код будет отправлен на почту"
    user = User.query.filter_by(email=email.lower()).first()
    if not user or not user.is_active:
        return True, _ok_msg
    is_allowed, _ = check_user_role(user, [UserRole.USER])
    if not is_allowed:
        return True, _ok_msg

    code = _generate_code()
    user.set_login_code(code, expires_in_minutes=10)
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return True, _ok_msg

    email_service.send_password_reset_code(email=user.email, code=code, user_name=user.first_name)
    return True, _ok_msg


def verify_reset_code(email: str, code: str) -> Tuple[bool, str]:
    user = User.query.filter_by(email=email.lower()).first()
    is_allowed, error = check_user_role(user, [UserRole.USER])
    if not is_allowed:
        return False, error
    if not user.verify_login_code(code):
        return False, "Неверный или истекший код"
    return True, "Код подтверждён"


def reset_password(email: str, code: str, new_password: str) -> Tuple[bool, str]:
    user = User.query.filter_by(email=email.lower()).first()
    is_allowed, error = check_user_role(user, [UserRole.USER])
    if not is_allowed:
        return False, error
    if not user.verify_login_code(code):
        return False, "Неверный или истекший код"

    user.set_password(new_password)
    user.clear_login_code()
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return False, f"Ошибка: {str(e)}"
    return True, "Пароль успешно изменён"
