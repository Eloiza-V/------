from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import ForeignKey, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from shared.database import db


class Review(db.Model):
    __tablename__ = "review"

    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = db.Column(
        UUID(as_uuid=True), ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True
    )
    organization_id = db.Column(
        UUID(as_uuid=True), ForeignKey("organization.id", ondelete="CASCADE"), nullable=False, index=True
    )
    rating = db.Column(db.SmallInteger, nullable=False)
    comment = db.Column(db.Text, nullable=True)
    photo_object_names = db.Column(ARRAY(db.String), nullable=True)
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )

    __table_args__ = (
        CheckConstraint("rating >= 1 AND rating <= 5", name="check_rating_range"),
    )

    user = db.relationship("User", back_populates="reviews")
    organization = db.relationship("Organization", back_populates="reviews")

    def add_photo(self, object_name: str) -> None:
        if self.photo_object_names is None:
            self.photo_object_names = []
        if object_name not in self.photo_object_names:
            self.photo_object_names = self.photo_object_names + [object_name]

    def remove_photo(self, object_name: str) -> None:
        if self.photo_object_names:
            self.photo_object_names = [n for n in self.photo_object_names if n != object_name]

    def __repr__(self) -> str:
        return f"<Review user={self.user_id} org={self.organization_id} rating={self.rating}>"
