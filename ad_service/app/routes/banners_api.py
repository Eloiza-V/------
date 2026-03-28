from flask import Blueprint, request, jsonify
from sqlalchemy import func
from shared.database import db
from shared.models.ad_banner_model import AdBanner
import shared.media_client as media_client

banners_bp = Blueprint("banners", __name__)


def _serialize(b: AdBanner) -> dict:
    return {
        "id": str(b.id),
        "image_object_name": b.image_object_name,
        "image_url": media_client.get_url(b.image_object_name),
        "link_url": b.link_url,
        "description": b.description,
        "clicks_count": b.clicks_count,
        "show_count": b.show_count,
        "is_active": b.is_active,
    }


@banners_bp.route("/next", methods=["GET"])
def next_banner():
    banner = (
        AdBanner.query.filter_by(is_active=True)
        .order_by(AdBanner.show_count.asc(), AdBanner.id.asc())
        .first()
    )
    if not banner:
        return jsonify({"id": None}), 200
    banner.show_count += 1
    db.session.commit()
    return jsonify({
        "id": str(banner.id),
        "image_url": media_client.get_url(banner.image_object_name),
        "link_url": banner.link_url,
        "description": banner.description,
        "clicks_count": banner.clicks_count,
    })


@banners_bp.route("/stats", methods=["GET"])
def stats():
    total = AdBanner.query.count()
    active = AdBanner.query.filter_by(is_active=True).count()
    total_clicks = db.session.query(func.sum(AdBanner.clicks_count)).scalar() or 0
    return jsonify({
        "total": total,
        "active": active,
        "inactive": total - active,
        "total_clicks": int(total_clicks),
    })


@banners_bp.route("/", methods=["GET"])
def list_banners():
    banners = AdBanner.query.order_by(AdBanner.id).all()
    return jsonify({"banners": [_serialize(b) for b in banners]})


@banners_bp.route("/", methods=["POST"])
def create_banner():
    data = request.get_json() or {}
    image_object_name = data.get("image_object_name")
    link_url = data.get("link_url")
    if not image_object_name or not link_url:
        return jsonify({"error": "image_object_name и link_url обязательны"}), 400
    banner = AdBanner(
        image_object_name=image_object_name,
        link_url=link_url,
        description=data.get("description"),
    )
    db.session.add(banner)
    db.session.commit()
    return jsonify({"banner": _serialize(banner)}), 201


@banners_bp.route("/<uuid:banner_id>", methods=["PUT"])
def update_banner(banner_id):
    banner = db.get_or_404(AdBanner, banner_id)
    data = request.get_json() or {}
    new_image = data.get("image_object_name")
    if new_image and new_image != banner.image_object_name:
        media_client.delete_file(banner.image_object_name)
        banner.image_object_name = new_image
    if "link_url" in data:
        banner.link_url = data["link_url"]
    if "description" in data:
        banner.description = data.get("description")
    db.session.commit()
    return jsonify({"banner": _serialize(banner)})


@banners_bp.route("/<uuid:banner_id>", methods=["DELETE"])
def delete_banner(banner_id):
    banner = db.get_or_404(AdBanner, banner_id)
    media_client.delete_file(banner.image_object_name)
    db.session.delete(banner)
    db.session.commit()
    return jsonify({"message": "Баннер удалён"})


@banners_bp.route("/<uuid:banner_id>/toggle", methods=["PATCH"])
def toggle_banner(banner_id):
    banner = db.get_or_404(AdBanner, banner_id)
    banner.is_active = not banner.is_active
    db.session.commit()
    return jsonify({"id": str(banner.id), "is_active": banner.is_active})


@banners_bp.route("/<uuid:banner_id>/click", methods=["POST"])
def click_banner(banner_id):
    banner = db.get_or_404(AdBanner, banner_id)
    banner.increment_clicks()
    db.session.commit()
    return jsonify({"clicks_count": banner.clicks_count})
