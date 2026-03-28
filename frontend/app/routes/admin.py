from flask import Blueprint, render_template, session, redirect, url_for, current_app

admin_bp = Blueprint("admin", __name__)

_ORG_ROLES = ("admin", "manager", "partner")


def _role():
    return session.get("user", {}).get("role", "guest")


def _user_org_ids():
    return session.get("user", {}).get("allowed_organizations", [])


def _org_urls():
    # Публичные URL — передаются в браузерный JS (не внутренние Docker-имена)
    return {
        "org_service_url":   current_app.config.get("ORG_SERVICE_PUBLIC_URL",   "http://localhost:5003"),
        "media_service_url": current_app.config.get("MINIODB_SERVICE_PUBLIC_URL", "http://localhost:5007"),
    }


# ---------------------------------------------------------------------------
# Существующие страницы
# ---------------------------------------------------------------------------

@admin_bp.route("/accounts")
def accounts():
    if _role() != "admin":
        return redirect(url_for("main.index"))
    return render_template("admin/accounts.html")


@admin_bp.route("/banners")
def banners():
    if _role() != "admin":
        return redirect(url_for("main.index"))
    return render_template("admin/banners.html")


# ---------------------------------------------------------------------------
# Организации: три отдельных раздела
# ---------------------------------------------------------------------------

@admin_bp.route("/pharmacies")
def pharmacies():
    if _role() not in _ORG_ROLES:
        return redirect(url_for("main.index"))
    return render_template(
        "admin/pharmacies.html",
        role=_role(),
        user_org_ids=_user_org_ids(),
        **_org_urls(),
    )


@admin_bp.route("/hospitals")
def hospitals():
    if _role() not in _ORG_ROLES:
        return redirect(url_for("main.index"))
    return render_template(
        "admin/hospitals.html",
        role=_role(),
        user_org_ids=_user_org_ids(),
        **_org_urls(),
    )


@admin_bp.route("/medical-centers")
def medical_centers():
    if _role() not in _ORG_ROLES:
        return redirect(url_for("main.index"))
    return render_template(
        "admin/medical_centers.html",
        role=_role(),
        user_org_ids=_user_org_ids(),
        **_org_urls(),
    )
