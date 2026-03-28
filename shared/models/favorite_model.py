from datetime import datetime, timezone
from sqlalchemy import Enum as SQLAlchemyEnum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from shared.database import db
from shared.models.enums import FavoriteTargetType


class UserFavorite(db.Model):
    __tablename__ = "user_favorite"

    user_id = db.Column(
        UUID(as_uuid=True), ForeignKey("user.id", ondelete="CASCADE"), primary_key=True
    )
    target_id = db.Column(UUID(as_uuid=True), primary_key=True)
    target_type = db.Column(
        SQLAlchemyEnum(
            FavoriteTargetType,
            name="favorite_target_type",
            create_type=False,
            values_callable=lambda obj: [e.value for e in obj],
        ),
        primary_key=True,
    )
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    user = db.relationship("User", back_populates="favorites")

    def __repr__(self) -> str:
        return f"<UserFavorite user={self.user_id} {self.target_type.value}={self.target_id}>"
