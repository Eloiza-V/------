import uuid

from flask import Blueprint, request, jsonify
from app import minio_client

media_api_bp = Blueprint("media_api", __name__)

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "webp"}
MAX_SIZE_BYTES = 10 * 1024 * 1024


def _ext(filename: str) -> str | None:
    if "." not in filename:
        return None
    return filename.rsplit(".", 1)[1].lower()


def _allowed(filename: str) -> bool:
    ext = _ext(filename)
    return ext is not None and ext in ALLOWED_EXTENSIONS


@media_api_bp.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return jsonify({"error": "Поле 'file' обязательно"}), 400

    file = request.files["file"]
    prefix = (request.form.get("prefix") or "uploads").strip("/")

    if not file.filename:
        return jsonify({"error": "Имя файла пустое"}), 400

    if not _allowed(file.filename):
        return jsonify({"error": "Недопустимый тип файла. Разрешены: jpg, jpeg, png, gif, webp"}), 400

    data = file.read()
    if len(data) > MAX_SIZE_BYTES:
        return jsonify({"error": "Файл превышает 10 МБ"}), 400

    ext = _ext(file.filename)
    object_name = f"{prefix}/{uuid.uuid4()}.{ext}"
    content_type = file.content_type or f"image/{ext}"

    try:
        minio_client.upload_file(data, object_name, content_type)
    except Exception as e:
        return jsonify({"error": f"Ошибка загрузки: {e}"}), 500

    url = minio_client.get_public_url(object_name)
    return jsonify({"object_name": object_name, "url": url}), 201


@media_api_bp.route("/url", methods=["GET"])
def get_url():
    object_name = request.args.get("object_name", "").strip()
    if not object_name:
        return jsonify({"error": "Параметр 'object_name' обязателен"}), 400

    url = minio_client.get_public_url(object_name)
    return jsonify({"url": url}), 200


@media_api_bp.route("/urls", methods=["POST"])
def get_urls():
    data = request.get_json()
    if not data or not isinstance(data.get("object_names"), list):
        return jsonify({"error": "Поле 'object_names' (список) обязательно"}), 400

    urls = {
        name: minio_client.get_public_url(name)
        for name in data["object_names"]
        if name
    }
    return jsonify({"urls": urls}), 200


@media_api_bp.route("/delete", methods=["DELETE"])
def delete():
    data = request.get_json()
    if not data or not data.get("object_name"):
        return jsonify({"error": "Поле 'object_name' обязательно"}), 400

    try:
        minio_client.delete_object(data["object_name"])
    except Exception as e:
        return jsonify({"error": f"Ошибка удаления: {e}"}), 500

    return jsonify({"message": "Файл удалён"}), 200
