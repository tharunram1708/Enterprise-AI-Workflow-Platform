from app.core.config import settings


def feature_enabled(name: str) -> bool:
    return name in settings.enabled_features
