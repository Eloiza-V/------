from uuid import uuid4
from sqlalchemy.dialects.postgresql import UUID
from shared.database import db


class AdBanner(db.Model):
    __tablename__ = "ad_banner"

    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    image_object_name = db.Column(db.String(255), nullable=False)
    link_url = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)
    clicks_count = db.Column(db.Integer, default=0, nullable=False)
    show_count = db.Column(db.Integer, default=0, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    def increment_clicks(self) -> None:
        self.clicks_count += 1

    def __repr__(self) -> str:
        status = "active" if self.is_active else "inactive"
        return f"<AdBanner {self.id} {status} ({self.clicks_count} clicks)>"
