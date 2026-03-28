from datetime import datetime, timezone
from uuid import uuid4
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.dialects.postgresql import UUID, JSONB
from shared.database import db
from shared.models.enums import UserRole


class User(UserMixin, db.Model):
    __tablename__ = "user"

    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    phone_number = db.Column(db.String(50), unique=True, nullable=True, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    last_name = db.Column(db.String(255), nullable=False)
    first_name = db.Column(db.String(255), nullable=False)
    patronymic = db.Column(db.String(255), nullable=True)

    role = db.Column(
        SQLAlchemyEnum(
            UserRole,
            name="user_role",
            create_type=False,
            values_callable=lambda obj: [e.value for e in obj],
        ),
        nullable=False,
        default=UserRole.USER,
    )
    permissions = db.Column(JSONB, default=dict, nullable=False)
    allowed_organizations = db.Column(JSONB, default=list, nullable=False)
    avatar_object_name = db.Column(db.String(255), nullable=True)

    is_2fa_enabled = db.Column(db.Boolean, default=False, nullable=False)
    current_login_code = db.Column(db.String(10), nullable=True)
    code_expires_at = db.Column(db.DateTime(timezone=True), nullable=True)
    code_attempts = db.Column(db.Integer, default=0, nullable=False)

    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    cart_templates = db.relationship(
        "CartTemplate", back_populates="creator", lazy="dynamic", cascade="all, delete-orphan"
    )
    reviews = db.relationship(
        "Review", back_populates="user", lazy="dynamic", cascade="all, delete-orphan"
    )
    favorites = db.relationship(
        "UserFavorite", back_populates="user", lazy="dynamic", cascade="all, delete-orphan"
    )

    # ---- Пароль ----

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    # ---- 2FA / коды ----

    CODE_MAX_ATTEMPTS = 3

    def set_login_code(self, code: str, expires_in_minutes: int = 10) -> None:
        from datetime import timedelta
        self.current_login_code = code
        self.code_expires_at = datetime.now(timezone.utc) + timedelta(minutes=expires_in_minutes)
        self.code_attempts = 0

    def verify_login_code(self, code: str) -> bool:
        """Проверяет код. При неверном вводе инкрементирует счётчик попыток.
        После CODE_MAX_ATTEMPTS неудач автоматически инвалидирует код.
        Вызывающий код обязан сделать db.session.commit() в обоих случаях (True/False).
        """
        if not self.current_login_code or not self.code_expires_at:
            return False
        expires_at = self.code_expires_at
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        if datetime.now(timezone.utc) > expires_at:
            return False
        if self.current_login_code == code:
            return True
        # Неверный код — считаем попытку
        self.code_attempts = (self.code_attempts or 0) + 1
        if self.code_attempts >= self.CODE_MAX_ATTEMPTS:
            self.clear_login_code()
        return False

    def clear_login_code(self) -> None:
        self.current_login_code = None
        self.code_expires_at = None
        self.code_attempts = 0

    # ---- Имя ----

    @property
    def full_name(self) -> str:
        parts = [self.last_name, self.first_name]
        if self.patronymic:
            parts.append(self.patronymic)
        return " ".join(parts)

    @property
    def short_name(self) -> str:
        name = f"{self.last_name} {self.first_name[0]}."
        if self.patronymic:
            name += f" {self.patronymic[0]}."
        return name

    # ---- Роль / права ----

    def has_role(self, *roles: UserRole) -> bool:
        return self.role in roles

    def has_permission(self, permission: str) -> bool:
        return bool((self.permissions or {}).get(permission, False))

    def set_permission(self, permission: str, value: bool) -> None:
        if self.permissions is None:
            self.permissions = {}
        self.permissions[permission] = value
        db.session.add(self)

    def get_permissions_dict(self) -> dict:
        return dict(self.permissions) if self.permissions else {}

    def set_permissions_from_dict(self, permissions_dict: dict) -> None:
        self.permissions = dict(permissions_dict)
        db.session.add(self)

    # ---- Организации (партнёры) ----

    def has_access_to_organization(self, org_id: str) -> bool:
        if not self.allowed_organizations:
            return False
        return str(org_id) in self.allowed_organizations

    def add_allowed_organization(self, org_id: str) -> None:
        if self.allowed_organizations is None:
            self.allowed_organizations = []
        if str(org_id) not in self.allowed_organizations:
            self.allowed_organizations.append(str(org_id))
            db.session.add(self)

    def remove_allowed_organization(self, org_id: str) -> None:
        if not self.allowed_organizations:
            return
        org_id_str = str(org_id)
        if org_id_str in self.allowed_organizations:
            self.allowed_organizations.remove(org_id_str)
            db.session.add(self)

    def set_allowed_organizations(self, org_ids: list) -> None:
        self.allowed_organizations = [str(oid) for oid in org_ids]
        db.session.add(self)

    def get_allowed_organizations(self) -> list:
        return list(self.allowed_organizations) if self.allowed_organizations else []

    # ---- Flask-Login ----

    def get_id(self) -> str:
        return str(self.id)

    def __repr__(self) -> str:
        return f"<User {self.email} ({self.role.value})>"
