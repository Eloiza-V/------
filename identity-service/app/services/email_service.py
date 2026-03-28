from typing import Optional
from flask import render_template, current_app
from flask_mail import Message
from app.extensions import mail


def _send_email(to: str, subject: str, template: str, **kwargs) -> bool:
    try:
        msg = Message(
            subject=subject,
            recipients=[to],
            sender=current_app.config["MAIL_DEFAULT_SENDER"],
        )
        msg.html = render_template(f"{template}.html", **kwargs)
        mail.send(msg)
        current_app.logger.info(f"Email sent to {to}: {subject}")
        return True
    except Exception as e:
        current_app.logger.error(f"Failed to send email to {to}: {str(e)}")
        return False


def send_verification_code(email: str, code: str, user_name: Optional[str] = None) -> bool:
    return _send_email(
        to=email,
        subject="Код подтверждения регистрации",
        template="verification_code",
        code=code,
        user_name=user_name or "Пользователь",
    )


def send_password_reset_code(email: str, code: str, user_name: Optional[str] = None) -> bool:
    return _send_email(
        to=email,
        subject="Восстановление пароля",
        template="password_reset_code",
        code=code,
        user_name=user_name or "Пользователь",
    )


def send_2fa_code(email: str, code: str, user_name: Optional[str] = None) -> bool:
    return _send_email(
        to=email,
        subject="Код подтверждения входа",
        template="2fa_code",
        code=code,
        user_name=user_name or "Пользователь",
    )


def send_welcome_email(email: str, user_name: str) -> bool:
    return _send_email(
        to=email,
        subject="Добро пожаловать!",
        template="welcome",
        user_name=user_name,
    )
