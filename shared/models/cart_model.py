from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from shared.database import db


class CartTemplate(db.Model):
    __tablename__ = "cart_template"

    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    creator_id = db.Column(
        UUID(as_uuid=True), ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)
    is_public = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    creator = db.relationship("User", back_populates="cart_templates")
    items = db.relationship(
        "CartTemplateItem", back_populates="template", lazy="dynamic", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<CartTemplate {self.name}>"


class CartTemplateItem(db.Model):
    __tablename__ = "cart_template_item"

    template_id = db.Column(
        UUID(as_uuid=True), ForeignKey("cart_template.id", ondelete="CASCADE"), primary_key=True
    )
    drug_form_id = db.Column(
        UUID(as_uuid=True), ForeignKey("drug_form.id", ondelete="CASCADE"), primary_key=True
    )
    quantity = db.Column(db.Integer, default=1, nullable=False)

    template = db.relationship("CartTemplate", back_populates="items")
    drug_form = db.relationship("DrugForm", back_populates="cart_items")

    def __repr__(self) -> str:
        return f"<CartTemplateItem template={self.template_id} form={self.drug_form_id} qty={self.quantity}>"
