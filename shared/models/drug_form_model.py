from uuid import uuid4
from typing import Optional
from sqlalchemy import Enum as SQLAlchemyEnum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from shared.database import db
from shared.models.enums import DosageUnitType, VolumeUnitType


class DrugForm(db.Model):
    __tablename__ = "drug_form"

    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    drug_id = db.Column(
        UUID(as_uuid=True), ForeignKey("drug.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name = db.Column(db.String(255), nullable=False)

    dosage_value = db.Column(db.Numeric(10, 2), nullable=True)
    dosage_unit = db.Column(
        SQLAlchemyEnum(
            DosageUnitType,
            name="dosage_unit_type",
            create_type=False,
            values_callable=lambda obj: [e.value for e in obj],
        ),
        nullable=True,
    )

    volume_value = db.Column(db.Numeric(10, 2), nullable=True)
    volume_unit = db.Column(
        SQLAlchemyEnum(
            VolumeUnitType,
            name="volume_unit_type",
            create_type=False,
            values_callable=lambda obj: [e.value for e in obj],
        ),
        nullable=True,
    )

    drug = db.relationship("Drug", back_populates="forms")
    pharmacy_offers = db.relationship("PharmacyOffer", back_populates="drug_form", lazy="dynamic")
    cart_items = db.relationship(
        "CartTemplateItem", back_populates="drug_form", lazy="dynamic", cascade="all, delete-orphan"
    )

    @property
    def full_name(self) -> str:
        parts = [self.name]
        if self.dosage_value and self.dosage_unit:
            parts.append(f"{self.dosage_value} {self.dosage_unit.value}")
        if self.volume_value and self.volume_unit:
            if self.volume_unit == VolumeUnitType.PIECES:
                parts.append(f"№{int(self.volume_value)}")
            else:
                parts.append(f"{self.volume_value} {self.volume_unit.value}")
        return " ".join(parts)

    @property
    def dosage_display(self) -> Optional[str]:
        if self.dosage_value and self.dosage_unit:
            return f"{self.dosage_value} {self.dosage_unit.value}"
        return None

    @property
    def volume_display(self) -> Optional[str]:
        if self.volume_value and self.volume_unit:
            if self.volume_unit == VolumeUnitType.PIECES:
                return f"№{int(self.volume_value)}"
            return f"{self.volume_value} {self.volume_unit.value}"
        return None

    def __repr__(self) -> str:
        return f"<DrugForm {self.full_name}>"
