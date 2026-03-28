from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import Enum as SQLAlchemyEnum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from shared.database import db
from shared.models.enums import AvailabilityStatus


class PharmacyOffer(db.Model):
    __tablename__ = "pharmacy_offer"

    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    organization_id = db.Column(
        UUID(as_uuid=True), ForeignKey("organization.id", ondelete="CASCADE"), nullable=False, index=True
    )
    drug_form_id = db.Column(
        UUID(as_uuid=True), ForeignKey("drug_form.id", ondelete="SET NULL"), nullable=True, index=True
    )
    raw_name = db.Column(db.String(500), nullable=False)
    current_price = db.Column(db.Numeric(10, 2), nullable=False)
    quantity_in_stock = db.Column(db.Integer, nullable=True)
    availability_status = db.Column(
        SQLAlchemyEnum(
            AvailabilityStatus,
            name="availability_status",
            create_type=False,
            values_callable=lambda obj: [e.value for e in obj],
        ),
        nullable=False,
        default=AvailabilityStatus.IN_STOCK,
    )
    recorded_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )

    organization = db.relationship("Organization", back_populates="pharmacy_offers")
    drug_form = db.relationship("DrugForm", back_populates="pharmacy_offers")

    @property
    def is_available(self) -> bool:
        return self.availability_status in [AvailabilityStatus.IN_STOCK, AvailabilityStatus.ON_ORDER]

    @property
    def price_display(self) -> str:
        return f"{self.current_price:.2f} ₽"

    def __repr__(self) -> str:
        return f"<PharmacyOffer {self.raw_name} - {self.price_display}>"
