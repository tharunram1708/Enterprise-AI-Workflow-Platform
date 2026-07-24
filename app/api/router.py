from fastapi import APIRouter

from app.api.v1.routes import approvals, automations, auth, forms, platform, rules, tenants, workflows

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(tenants.router, prefix="/tenants", tags=["tenants"])
api_router.include_router(workflows.router, prefix="/workflows", tags=["workflows"])
api_router.include_router(rules.router, prefix="/rules", tags=["rules"])
api_router.include_router(forms.router, prefix="/forms", tags=["forms"])
api_router.include_router(approvals.router, prefix="/approvals", tags=["approvals"])
api_router.include_router(automations.router, prefix="/automations", tags=["automations"])
api_router.include_router(platform.router, prefix="/platform", tags=["platform"])
