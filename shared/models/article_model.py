from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from shared.database import db


class Article(db.Model):
    """Статья медицинского блога."""

    __tablename__ = "article"

    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    author_id = db.Column(
        UUID(as_uuid=True), ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title = db.Column(db.String(255), nullable=False)
    content = db.Column(db.Text, nullable=False)
    cover_image_object_name = db.Column(db.String(255), nullable=True)
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=True,
    )

    author = db.relationship("User", foreign_keys=[author_id])

    def __repr__(self) -> str:
        return f"<Article {self.title!r}>"
