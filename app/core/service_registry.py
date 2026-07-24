from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ServiceDescriptor:
    name: str
    module: str
    status: str
    capabilities: tuple[str, ...]


class ServiceRegistry:
    def __init__(self) -> None:
        self._services: dict[str, ServiceDescriptor] = {}

    def register(self, descriptor: ServiceDescriptor) -> None:
        self._services[descriptor.name] = descriptor

    def all(self) -> list[dict[str, Any]]:
        return [
            {
                "name": service.name,
                "module": service.module,
                "status": service.status,
                "capabilities": list(service.capabilities),
            }
            for service in self._services.values()
        ]


service_registry = ServiceRegistry()

service_registry.register(
    ServiceDescriptor(
        "identity",
        "app.api.v1.routes.auth",
        "enabled",
        ("authentication", "authorization", "jwt", "refresh_tokens", "mfa", "sessions"),
    )
)
service_registry.register(
    ServiceDescriptor(
        "tenants",
        "app.api.v1.routes.tenants",
        "enabled",
        ("management", "configuration", "branding", "billing", "limits", "analytics", "backup"),
    )
)
service_registry.register(
    ServiceDescriptor(
        "workflows",
        "app.api.v1.routes.workflows",
        "enabled",
        ("crud", "validation", "publishing", "execution", "templates", "history", "rollback"),
    )
)
service_registry.register(
    ServiceDescriptor(
        "rules",
        "app.api.v1.routes.rules",
        "enabled",
        ("builder", "categories", "nested_conditions", "testing", "execution", "audit"),
    )
)
service_registry.register(
    ServiceDescriptor(
        "forms",
        "app.api.v1.routes.forms",
        "enabled",
        ("dynamic_forms", "components", "validation", "drafts", "templates", "analytics"),
    )
)
service_registry.register(
    ServiceDescriptor(
        "approvals",
        "app.api.v1.routes.approvals",
        "enabled",
        ("multi_level", "matrix", "escalation", "delegation", "sla", "notifications"),
    )
)
service_registry.register(
    ServiceDescriptor(
        "automations",
        "app.api.v1.routes.automations",
        "enabled",
        ("scheduled_jobs", "triggers", "retry", "monitoring", "dead_letter", "batch"),
    )
)
