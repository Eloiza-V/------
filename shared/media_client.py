"""
HTTP-клиент для работы с miniodb-service.

Использование в любом сервисе:
    from shared.media_client import upload_file, get_url, get_urls, delete_file

Конфигурация:
    MINIODB_SERVICE_URL — URL miniodb-service (default: http://miniodb-service:5007)
"""
import os
import logging

import requests

logger = logging.getLogger(__name__)

_BASE_URL = os.environ.get("MINIODB_SERVICE_URL", "http://miniodb-service:5007")
_TIMEOUT = 30


def _base() -> str:
    return _BASE_URL.rstrip("/")


def upload_file(file_bytes: bytes, filename: str, prefix: str) -> dict | None:
    """
    Загрузить файл в MinIO через miniodb-service.

    Возвращает {"object_name": "...", "url": "..."} или None при ошибке.
    """
    try:
        resp = requests.post(
            f"{_base()}/api/media/upload",
            files={"file": (filename, file_bytes)},
            data={"prefix": prefix},
            timeout=_TIMEOUT,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        logger.error("[media_client] upload_file failed: %s", e)
        return None


def get_url(object_name: str) -> str | None:
    """
    Получить публичный URL для одного объекта.

    Возвращает URL-строку или None при ошибке.
    """
    if not object_name:
        return None
    try:
        resp = requests.get(
            f"{_base()}/api/media/url",
            params={"object_name": object_name},
            timeout=_TIMEOUT,
        )
        resp.raise_for_status()
        return resp.json()["url"]
    except Exception as e:
        logger.error("[media_client] get_url failed for %r: %s", object_name, e)
        return None


def get_urls(object_names: list[str]) -> dict[str, str | None]:
    """
    Batch-получить публичные URL для списка объектов.

    Возвращает {object_name: url_or_None}.
    """
    if not object_names:
        return {}
    try:
        resp = requests.post(
            f"{_base()}/api/media/urls",
            json={"object_names": object_names},
            timeout=_TIMEOUT,
        )
        resp.raise_for_status()
        return resp.json()["urls"]
    except Exception as e:
        logger.error("[media_client] get_urls failed: %s", e)
        return {name: None for name in object_names}


def delete_file(object_name: str) -> bool:
    """
    Удалить файл из MinIO через miniodb-service.

    Возвращает True при успехе, False при ошибке.
    """
    if not object_name:
        return False
    try:
        resp = requests.delete(
            f"{_base()}/api/media/delete",
            json={"object_name": object_name},
            timeout=_TIMEOUT,
        )
        resp.raise_for_status()
        return True
    except Exception as e:
        logger.error("[media_client] delete_file failed for %r: %s", object_name, e)
        return False
