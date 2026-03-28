"""
Prefix builder functions for MinIO object naming.

Convention: {prefix}/{uuid4}.{ext}
The entity_id is embedded in the prefix so objects are grouped by entity.

Usage:
    from shared.minio_config import drug_prefix
    prefix = drug_prefix(str(drug.id))  # "drugs/abc-uuid"
"""


def avatar_prefix(user_id: str) -> str:
    return f"avatars/{user_id}"


def drug_prefix(drug_id: str) -> str:
    return f"drugs/{drug_id}"


def article_cover_prefix(article_id: str) -> str:
    return f"articles/covers/{article_id}"


def article_content_prefix(article_id: str) -> str:
    """Для изображений, загружаемых через WYSIWYG-редактор в тело статьи."""
    return f"articles/content/{article_id}"


def review_prefix(review_id: str) -> str:
    return f"reviews/{review_id}"


def organization_logo_prefix(org_id: str) -> str:
    return f"organizations/{org_id}/logos"


def organization_photo_prefix(org_id: str) -> str:
    return f"organizations/{org_id}/photos"


def employee_prefix(employee_id: str) -> str:
    return f"employees/{employee_id}"


def ad_prefix(banner_id: str) -> str:
    return f"ads/{banner_id}"
