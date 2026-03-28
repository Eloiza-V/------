from uuid import uuid4
from sqlalchemy import ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from shared.database import db


class Employee(db.Model):
    __tablename__ = "employee"

    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    organization_id = db.Column(
        UUID(as_uuid=True), ForeignKey("organization.id", ondelete="CASCADE"), nullable=False, index=True
    )
    last_name = db.Column(db.String(255), nullable=False)
    first_name = db.Column(db.String(255), nullable=False)
    patronymic = db.Column(db.String(255), nullable=True)
    specialization = db.Column(db.String(255), nullable=False)
    experience_years = db.Column(db.Integer, nullable=True)
    photo_object_name = db.Column(db.String(255), nullable=True)

    organization = db.relationship("Organization", back_populates="employees")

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

    def __repr__(self) -> str:
        return f"<Employee {self.full_name} - {self.specialization}>"
