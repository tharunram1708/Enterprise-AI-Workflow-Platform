from fastapi import APIRouter

from app.api.dependencies import CurrentUser
from app.core.config import settings
from app.core.service_registry import service_registry

router = APIRouter()


@router.get("/services")
def services(_: CurrentUser) -> dict[str, object]:
    return {"services": service_registry.all()}


@router.get("/configuration")
def configuration(_: CurrentUser) -> dict[str, object]:
    return {
        "app_name": settings.app_name,
        "environment": settings.app_env,
        "api_v1_prefix": settings.api_v1_prefix,
        "feature_flags": sorted(settings.enabled_features),
    }
