from uuid import uuid4
from typing import Optional
from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY
from shared.database import db
from shared.models.enums import OrganizationType


class Organization(db.Model):
    __tablename__ = "organization"

    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    org_type = db.Column(
        SQLAlchemyEnum(
            OrganizationType,
            name="organization_type",
            create_type=False,
            values_callable=lambda obj: [e.value for e in obj],
        ),
        nullable=False,
    )
    name = db.Column(db.String(255), nullable=False, index=True)
    address = db.Column(db.String(500), nullable=False)
    latitude = db.Column(db.Numeric(9, 6), nullable=True)
    longitude = db.Column(db.Numeric(9, 6), nullable=True)

    logo_object_name = db.Column(db.String(255), nullable=True)
    photo_object_names = db.Column(ARRAY(db.String), nullable=True)

    working_hours = db.Column(JSONB, nullable=True)
    services = db.Column(JSONB, nullable=True)
    additional_data = db.Column(JSONB, nullable=True)

    is_active = db.Column(db.Boolean, default=True, nullable=False)

    pharmacy_offers = db.relationship(
        "PharmacyOffer", back_populates="organization", lazy="dynamic", cascade="all, delete-orphan"
    )
    employees = db.relationship(
        "Employee", back_populates="organization", lazy="dynamic", cascade="all, delete-orphan"
    )
    reviews = db.relationship(
        "Review", back_populates="organization", lazy="dynamic", cascade="all, delete-orphan"
    )

    @property
    def coordinates(self) -> Optional[tuple[float, float]]:
        if self.latitude is not None and self.longitude is not None:
            return (float(self.latitude), float(self.longitude))
        return None

    def add_photo(self, object_name: str) -> None:
        if self.photo_object_names is None:
            self.photo_object_names = []
        if object_name not in self.photo_object_names:
            self.photo_object_names = self.photo_object_names + [object_name]

    def remove_photo(self, object_name: str) -> None:
        if self.photo_object_names:
            self.photo_object_names = [n for n in self.photo_object_names if n != object_name]

    def __repr__(self) -> str:
        return f"<Organization {self.name} ({self.org_type.value})>"
