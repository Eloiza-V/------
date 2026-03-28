import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key")
    IDENTITY_SERVICE_URL = os.environ.get("IDENTITY_SERVICE_URL", "http://localhost:5001")
    # Внутренние URL (Flask → сервисы внутри Docker)
    ORG_SERVICE_URL = os.environ.get("ORG_SERVICE_URL", "http://localhost:5003")
    MINIODB_SERVICE_URL = os.environ.get("MINIODB_SERVICE_URL", "http://localhost:5007")
    # Публичные URL (передаются в браузерный JS)
    ORG_SERVICE_PUBLIC_URL = os.environ.get("ORG_SERVICE_PUBLIC_URL", "http://localhost:5003")
    MINIODB_SERVICE_PUBLIC_URL = os.environ.get("MINIODB_SERVICE_PUBLIC_URL", "http://localhost:5007")
    YANDEX_MAPS_API_KEY = os.environ.get("YANDEX_MAPS_API_KEY", "")
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False
    SECRET_KEY = os.environ["SECRET_KEY"]
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_SAMESITE = "Strict"


config_map = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
