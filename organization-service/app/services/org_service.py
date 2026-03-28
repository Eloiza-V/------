"""
Бизнес-логика организаций (аптеки, больницы, медцентры).
API-слой только вызывает функции отсюда.
"""
from uuid import UUID

from sqlalchemy import func

from shared.database import db
from shared.models.organization_model import Organization
from shared.models.employee_model import Employee
from shared.models.review_model import Review
from shared.models.user_model import User
from shared.models.enums import OrganizationType
from shared import media_client


# ---------------------------------------------------------------------------
# Вспомогательные сериализаторы
# ---------------------------------------------------------------------------

def _org_to_dict_full(org: Organization) -> dict:
    """Полный словарь с разрешёнными URL — для детальной карточки."""
    logo_url = media_client.get_url(org.logo_object_name) if org.logo_object_name else None

    photo_urls = []
    if org.photo_object_names:
        url_map = media_client.get_urls(org.photo_object_names)
        photo_urls = [url_map.get(n) for n in org.photo_object_names if url_map.get(n)]

    row = (
        db.session.query(
            func.avg(Review.rating).label("avg"),
            func.count(Review.id).label("cnt"),
        )
        .filter(Review.organization_id == org.id)
        .one()
    )
    avg_rating = round(float(row.avg), 1) if row.avg else None
    review_count = row.cnt or 0

    return {
        "id": str(org.id),
        "org_type": org.org_type.value,
        "name": org.name,
        "address": org.address,
        "latitude": float(org.latitude) if org.latitude is not None else None,
        "longitude": float(org.longitude) if org.longitude is not None else None,
        "logo_object_name": org.logo_object_name,
        "logo_url": logo_url,
        "photo_object_names": org.photo_object_names or [],
        "photo_urls": photo_urls,
        "working_hours": org.working_hours or {},
        "services": org.services or [],
        "additional_data": org.additional_data or {},
        "is_active": org.is_active,
        "avg_rating": avg_rating,
        "review_count": review_count,
    }


def _org_to_dict_list(org: Organization, url_cache: dict, rating_cache: dict) -> dict:
    """Облегчённый словарь для списков — URL и рейтинги из кэша."""
    avg, cnt = rating_cache.get(str(org.id), (None, 0))
    return {
        "id": str(org.id),
        "org_type": org.org_type.value,
        "name": org.name,
        "address": org.address,
        "latitude": float(org.latitude) if org.latitude is not None else None,
        "longitude": float(org.longitude) if org.longitude is not None else None,
        "logo_url": url_cache.get(org.logo_object_name) if org.logo_object_name else None,
        "is_active": org.is_active,
        "avg_rating": avg,
        "review_count": cnt,
    }


def _get_org_or_404(org_id: str) -> Organization:
    try:
        uid = UUID(org_id)
    except ValueError:
        return None
    return db.session.get(Organization, uid)


def _employee_to_dict(emp: Employee, url_cache: dict | None = None) -> dict:
    if url_cache is not None:
        photo_url = url_cache.get(emp.photo_object_name) if emp.photo_object_name else None
    else:
        photo_url = media_client.get_url(emp.photo_object_name) if emp.photo_object_name else None
    return {
        "id": str(emp.id),
        "organization_id": str(emp.organization_id),
        "last_name": emp.last_name,
        "first_name": emp.first_name,
        "patronymic": emp.patronymic,
        "full_name": emp.full_name,
        "short_name": emp.short_name,
        "specialization": emp.specialization,
        "experience_years": emp.experience_years,
        "photo_object_name": emp.photo_object_name,
        "photo_url": photo_url,
    }


# ---------------------------------------------------------------------------
# Organizations CRUD
# ---------------------------------------------------------------------------

def list_orgs(org_type: str = None, search: str = None, is_active=None) -> list[dict]:
    q = Organization.query
    if org_type:
        try:
            ot = OrganizationType(org_type)
            q = q.filter(Organization.org_type == ot)
        except ValueError:
            pass
    if search:
        term = f"%{search}%"
        q = q.filter(
            db.or_(
                Organization.name.ilike(term),
                Organization.address.ilike(term),
            )
        )
    if is_active is not None:
        q = q.filter(Organization.is_active == is_active)

    orgs = q.order_by(Organization.name).all()
    if not orgs:
        return []

    org_ids = [o.id for o in orgs]

    # Батч-рейтинги
    rating_rows = (
        db.session.query(
            Review.organization_id,
            func.avg(Review.rating).label("avg"),
            func.count(Review.id).label("cnt"),
        )
        .filter(Review.organization_id.in_(org_ids))
        .group_by(Review.organization_id)
        .all()
    )
    rating_cache = {
        str(r.organization_id): (round(float(r.avg), 1) if r.avg else None, r.cnt)
        for r in rating_rows
    }

    # Батч-URL логотипов
    logo_names = [o.logo_object_name for o in orgs if o.logo_object_name]
    url_cache = media_client.get_urls(logo_names) if logo_names else {}

    return [_org_to_dict_list(o, url_cache, rating_cache) for o in orgs]


def get_org(org_id: str) -> dict | None:
    org = _get_org_or_404(org_id)
    if not org:
        return None
    return _org_to_dict_full(org)


def create_org(data: dict) -> dict:
    try:
        org_type = OrganizationType(data["org_type"])
    except (KeyError, ValueError):
        raise ValueError("Неверный тип организации")

    org = Organization(
        org_type=org_type,
        name=data["name"].strip(),
        address=data["address"].strip(),
        latitude=data.get("latitude"),
        longitude=data.get("longitude"),
        is_active=data.get("is_active", True),
    )
    db.session.add(org)
    db.session.commit()
    return _org_to_dict_full(org)


def update_org(org_id: str, data: dict) -> dict | None:
    org = _get_org_or_404(org_id)
    if not org:
        return None
    if "name" in data:
        org.name = data["name"].strip()
    if "address" in data:
        org.address = data["address"].strip()
    if "latitude" in data:
        org.latitude = data["latitude"]
    if "longitude" in data:
        org.longitude = data["longitude"]
    db.session.commit()
    return _org_to_dict_full(org)


def delete_org(org_id: str) -> bool:
    org = _get_org_or_404(org_id)
    if not org:
        return False
    # Удаляем медиа
    if org.logo_object_name:
        media_client.delete_file(org.logo_object_name)
    for name in (org.photo_object_names or []):
        media_client.delete_file(name)
    for emp in org.employees.all():
        if emp.photo_object_name:
            media_client.delete_file(emp.photo_object_name)
    db.session.delete(org)
    db.session.commit()
    return True


def toggle_active(org_id: str) -> dict | None:
    org = _get_org_or_404(org_id)
    if not org:
        return None
    org.is_active = not org.is_active
    db.session.commit()
    return {"id": str(org.id), "is_active": org.is_active}


# ---------------------------------------------------------------------------
# Media
# ---------------------------------------------------------------------------

def set_logo(org_id: str, object_name: str) -> dict | None:
    org = _get_org_or_404(org_id)
    if not org:
        return None
    if org.logo_object_name and org.logo_object_name != object_name:
        media_client.delete_file(org.logo_object_name)
    org.logo_object_name = object_name
    db.session.commit()
    return {"logo_url": media_client.get_url(object_name)}


def delete_logo(org_id: str) -> bool:
    org = _get_org_or_404(org_id)
    if not org:
        return False
    if org.logo_object_name:
        media_client.delete_file(org.logo_object_name)
        org.logo_object_name = None
        db.session.commit()
    return True


def add_photo(org_id: str, object_name: str) -> dict | None:
    org = _get_org_or_404(org_id)
    if not org:
        return None
    org.add_photo(object_name)
    db.session.commit()
    url = media_client.get_url(object_name)
    return {"object_name": object_name, "url": url}


def remove_photo(org_id: str, object_name: str) -> bool:
    org = _get_org_or_404(org_id)
    if not org:
        return False
    org.remove_photo(object_name)
    db.session.commit()
    media_client.delete_file(object_name)
    return True


# ---------------------------------------------------------------------------
# Employees
# ---------------------------------------------------------------------------

def list_employees(org_id: str) -> list[dict] | None:
    org = _get_org_or_404(org_id)
    if not org:
        return None
    employees = org.employees.order_by(Employee.last_name).all()
    photo_names = [e.photo_object_name for e in employees if e.photo_object_name]
    url_cache = media_client.get_urls(photo_names) if photo_names else {}
    return [_employee_to_dict(e, url_cache) for e in employees]


def add_employee(org_id: str, data: dict) -> dict | None:
    org = _get_org_or_404(org_id)
    if not org:
        return None
    emp = Employee(
        organization_id=org.id,
        last_name=data["last_name"].strip(),
        first_name=data["first_name"].strip(),
        patronymic=data.get("patronymic", "").strip() or None,
        specialization=data["specialization"].strip(),
        experience_years=data.get("experience_years"),
    )
    db.session.add(emp)
    db.session.commit()
    return _employee_to_dict(emp)


def update_employee(org_id: str, emp_id: str, data: dict) -> dict | None:
    try:
        emp = db.session.get(Employee, UUID(emp_id))
    except ValueError:
        return None
    if not emp or str(emp.organization_id) != org_id:
        return None
    if "last_name" in data:
        emp.last_name = data["last_name"].strip()
    if "first_name" in data:
        emp.first_name = data["first_name"].strip()
    if "patronymic" in data:
        emp.patronymic = data["patronymic"].strip() or None
    if "specialization" in data:
        emp.specialization = data["specialization"].strip()
    if "experience_years" in data:
        emp.experience_years = data["experience_years"]
    db.session.commit()
    return _employee_to_dict(emp)


def delete_employee(org_id: str, emp_id: str) -> bool:
    try:
        emp = db.session.get(Employee, UUID(emp_id))
    except ValueError:
        return False
    if not emp or str(emp.organization_id) != org_id:
        return False
    if emp.photo_object_name:
        media_client.delete_file(emp.photo_object_name)
    db.session.delete(emp)
    db.session.commit()
    return True


def set_employee_photo(org_id: str, emp_id: str, object_name: str) -> dict | None:
    try:
        emp = db.session.get(Employee, UUID(emp_id))
    except ValueError:
        return None
    if not emp or str(emp.organization_id) != org_id:
        return None
    if emp.photo_object_name and emp.photo_object_name != object_name:
        media_client.delete_file(emp.photo_object_name)
    emp.photo_object_name = object_name
    db.session.commit()
    return {"photo_url": media_client.get_url(object_name)}


def delete_employee_photo(org_id: str, emp_id: str) -> bool:
    try:
        emp = db.session.get(Employee, UUID(emp_id))
    except ValueError:
        return False
    if not emp or str(emp.organization_id) != org_id:
        return False
    if emp.photo_object_name:
        media_client.delete_file(emp.photo_object_name)
        emp.photo_object_name = None
        db.session.commit()
    return True


# ---------------------------------------------------------------------------
# Content
# ---------------------------------------------------------------------------

def set_working_hours(org_id: str, hours: dict) -> dict | None:
    org = _get_org_or_404(org_id)
    if not org:
        return None
    org.working_hours = hours
    db.session.commit()
    return {"working_hours": org.working_hours}


def set_services(org_id: str, services: list, paid_services: list) -> dict | None:
    org = _get_org_or_404(org_id)
    if not org:
        return None

    # Для аптек услуги не сохраняем, только описание.
    if org.org_type == OrganizationType.PHARMACY:
        org.services = []
        additional = dict(org.additional_data or {})
        additional["paid_services"] = []
        org.additional_data = additional
        db.session.commit()
        return {
            "services": [],
            "additional_data": org.additional_data,
        }

    org.services = services
    additional = dict(org.additional_data or {})
    additional["paid_services"] = paid_services
    org.additional_data = additional
    db.session.commit()
    return {
        "services": org.services,
        "additional_data": org.additional_data,
    }


def set_description(org_id: str, description: str) -> dict | None:
    org = _get_org_or_404(org_id)
    if not org:
        return None
    additional = dict(org.additional_data or {})
    additional["description"] = description
    org.additional_data = additional
    db.session.commit()
    return {"additional_data": org.additional_data}


# ---------------------------------------------------------------------------
# Reviews
# ---------------------------------------------------------------------------

def list_reviews(org_id: str) -> dict | None:
    org = _get_org_or_404(org_id)
    if not org:
        return None

    reviews = (
        org.reviews.order_by(Review.created_at.desc()).all()
    )

    # Батч-получение пользователей
    user_ids = list({r.user_id for r in reviews})
    users = {}
    if user_ids:
        user_rows = db.session.query(User).filter(User.id.in_(user_ids)).all()
        users = {u.id: u for u in user_rows}

    # Avg rating
    row = (
        db.session.query(
            func.avg(Review.rating).label("avg"),
            func.count(Review.id).label("cnt"),
        )
        .filter(Review.organization_id == org.id)
        .one()
    )

    items = []
    for r in reviews:
        user = users.get(r.user_id)
        items.append({
            "id": str(r.id),
            "user_id": str(r.user_id),
            "user_name": user.short_name if user else "—",
            "rating": r.rating,
            "comment": r.comment,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        })

    return {
        "avg_rating": round(float(row.avg), 1) if row.avg else None,
        "count": row.cnt or 0,
        "items": items,
    }
