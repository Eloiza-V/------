import os

import requests
from flask import Blueprint, render_template, abort, current_app

main_bp = Blueprint("main", __name__)

_ORG_TYPE_MAP = {
    "pharmacies": "pharmacy",
    "hospitals": "hospital",
    "medical-centers": "med_center",
}

_ORG_TITLE_MAP = {
    "pharmacy": "Аптеки",
    "hospital": "Больницы",
    "med_center": "Медицинские центры",
}

_ORG_DETAIL_ROUTE = {
    "pharmacy": "main.pharmacy_detail",
    "hospital": "main.hospital_detail",
    "med_center": "main.med_center_detail",
}


def _org_service_url() -> str:
    """Внутренний URL для server-side запросов Flask→org-service (Docker)."""
    return current_app.config.get("ORG_SERVICE_URL", "http://localhost:5003")


def _org_service_public_url() -> str:
    """Публичный URL для браузерного JS (localhost)."""
    return current_app.config.get("ORG_SERVICE_PUBLIC_URL", "http://localhost:5003")


# ---------------------------------------------------------------------------
# Главная
# ---------------------------------------------------------------------------

@main_bp.route("/")
def index():
    return render_template("index.html")


# ---------------------------------------------------------------------------
# Публичные списки организаций
# ---------------------------------------------------------------------------

@main_bp.route("/pharmacies")
def pharmacies():
    return render_template(
        "organizations/list.html",
        org_type="pharmacy",
        page_title="Аптеки",
        detail_route="main.pharmacy_detail",
        org_service_url=_org_service_public_url(),
    )


@main_bp.route("/hospitals")
def hospitals():
    return render_template(
        "organizations/list.html",
        org_type="hospital",
        page_title="Больницы",
        detail_route="main.hospital_detail",
        org_service_url=_org_service_public_url(),
    )


@main_bp.route("/medical-centers")
def med_centers():
    return render_template(
        "organizations/list.html",
        org_type="med_center",
        page_title="Медицинские центры",
        detail_route="main.med_center_detail",
        org_service_url=_org_service_public_url(),
    )


# ---------------------------------------------------------------------------
# Публичные детальные страницы
# ---------------------------------------------------------------------------

def _fetch_org(org_id: str) -> dict | None:
    try:
        resp = requests.get(
            f"{_org_service_url()}/api/orgs/{org_id}",
            timeout=5,
        )
        if resp.status_code == 404:
            return None
        resp.raise_for_status()
        return resp.json()
    except Exception:
        return None


def _render_detail(org_id: str, back_route: str, template_name: str = "organizations/detail.html"):
    org = _fetch_org(org_id)
    if org is None:
        abort(404)
    return render_template(
        template_name,
        org=org,
        back_route=back_route,
        yandex_key=current_app.config.get("YANDEX_MAPS_API_KEY", ""),
        org_service_url=_org_service_public_url(),
    )


@main_bp.route("/pharmacies/<org_id>")
def pharmacy_detail(org_id):
    return _render_detail(org_id, back_route="main.pharmacies")


@main_bp.route("/hospitals/<org_id>")
def hospital_detail(org_id):
    return _render_detail(org_id, back_route="main.hospitals")


@main_bp.route("/medical-centers/<org_id>")
def med_center_detail(org_id):
    return _render_detail(org_id, back_route="main.med_centers")
