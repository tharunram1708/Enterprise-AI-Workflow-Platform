from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.approval import ApprovalRequest
from app.models.automation import AutomationJob
from app.models.form import FormDefinition
from app.models.rule import Rule
from app.models.session import AuthSession
from app.models.tenant import Tenant
from app.models.user import User
from app.models.workflow import Workflow, WorkflowRun

DEMO_TENANT_SLUG = "kaveri-retail-group"
DEMO_PASSWORD = "DemoPass!2026"


def _delete_existing_seed_data(db: Session, tenant_id: int) -> None:
    child_tables = (
        AutomationJob,
        ApprovalRequest,
        WorkflowRun,
        Rule,
        FormDefinition,
        Workflow,
        AuthSession,
        User,
    )
    for model in child_tables:
        db.execute(delete(model).where(model.tenant_id == tenant_id))


def seed_realistic_demo_data(db: Session) -> dict[str, int]:
    tenant = db.scalar(select(Tenant).where(Tenant.slug == DEMO_TENANT_SLUG))
    if tenant is None:
        tenant = Tenant(
            name="Kaveri Retail Group",
            slug=DEMO_TENANT_SLUG,
            status="active",
            billing_plan="enterprise",
        )
        db.add(tenant)
    else:
        _delete_existing_seed_data(db, tenant.id)

    tenant.name = "Kaveri Retail Group"
    tenant.status = "active"
    tenant.billing_plan = "enterprise"
    tenant.config = {
        "timezone": "Asia/Kolkata",
        "currency": "INR",
        "fiscal_year_start": "April",
        "business_units": ["Stores", "Procurement", "Finance", "Supply Chain", "Facilities"],
        "ai_review_mode": "assistive",
    }
    tenant.branding = {
        "primary_color": "#0f766e",
        "logo_alt": "Kaveri Retail Group",
        "support_email": "platform-support@kaveri.example.com",
    }
    tenant.limits = {
        "monthly_workflow_runs": 75000,
        "active_workflows": 120,
        "approval_levels": 5,
        "retention_days": 365,
    }
    db.flush()

    users = _create_users(db, tenant.id)
    workflows = _create_workflows(db, tenant.id)
    _create_rules(db, tenant.id, users)
    _create_forms(db, tenant.id)
    _create_workflow_runs(db, tenant.id, workflows)
    _create_approval_requests(db, tenant.id, users, workflows)
    _create_automation_jobs(db, tenant.id, workflows)

    db.commit()
    return {
        "tenants": 1,
        "users": len(users),
        "workflows": len(workflows),
        "workflow_runs": 5,
        "rules": 5,
        "forms": 3,
        "approval_requests": 4,
        "automation_jobs": 4,
    }


def _create_users(db: Session, tenant_id: int) -> dict[str, User]:
    user_specs = [
        {
            "key": "owner",
            "email": "ananya.iyer@kaveri.example.com",
            "full_name": "Ananya Iyer",
            "role": "owner",
            "mfa_enabled": True,
            "last_login_at": datetime(2026, 7, 23, 8, 45, tzinfo=timezone.utc),
        },
        {
            "key": "procurement",
            "email": "rohan.mehta@kaveri.example.com",
            "full_name": "Rohan Mehta",
            "role": "procurement_manager",
            "mfa_enabled": True,
            "last_login_at": datetime(2026, 7, 22, 15, 20, tzinfo=timezone.utc),
        },
        {
            "key": "finance",
            "email": "priya.nair@kaveri.example.com",
            "full_name": "Priya Nair",
            "role": "finance_approver",
            "mfa_enabled": True,
            "last_login_at": datetime(2026, 7, 23, 5, 10, tzinfo=timezone.utc),
        },
        {
            "key": "operations",
            "email": "vikram.singh@kaveri.example.com",
            "full_name": "Vikram Singh",
            "role": "operations_lead",
            "mfa_enabled": False,
            "last_login_at": datetime(2026, 7, 21, 12, 5, tzinfo=timezone.utc),
        },
        {
            "key": "store",
            "email": "meera.krishnan@kaveri.example.com",
            "full_name": "Meera Krishnan",
            "role": "store_manager",
            "mfa_enabled": False,
            "last_login_at": datetime(2026, 7, 20, 10, 30, tzinfo=timezone.utc),
        },
    ]
    users: dict[str, User] = {}
    for spec in user_specs:
        user = User(
            tenant_id=tenant_id,
            email=spec["email"],
            full_name=spec["full_name"],
            role=spec["role"],
            password_hash=hash_password(DEMO_PASSWORD),
            is_active=True,
            mfa_enabled=spec["mfa_enabled"],
            last_login_at=spec["last_login_at"],
        )
        db.add(user)
        users[spec["key"]] = user

    db.flush()
    return users


def _create_workflows(db: Session, tenant_id: int) -> dict[str, Workflow]:
    workflow_specs = [
        {
            "key": "vendor-onboarding",
            "name": "Vendor Onboarding and Compliance Review",
            "description": "Collect vendor documentation, score risk, collect approvals, and create the supplier record.",
            "definition": {
                "trigger": {"type": "form_submitted", "form_key": "vendor-intake"},
                "nodes": [
                    {"id": "validate_gstin", "type": "integration", "label": "Validate GSTIN"},
                    {"id": "risk_scoring", "type": "ai_review", "label": "Risk Scoring"},
                    {"id": "procurement_review", "type": "approval", "label": "Procurement Review"},
                    {"id": "finance_review", "type": "approval", "label": "Finance Review"},
                    {"id": "create_supplier", "type": "integration", "label": "Create Supplier"},
                ],
                "edges": [
                    {"from": "validate_gstin", "to": "risk_scoring"},
                    {"from": "risk_scoring", "to": "procurement_review"},
                    {"from": "procurement_review", "to": "finance_review"},
                    {"from": "finance_review", "to": "create_supplier"},
                ],
                "steps": [
                    {"id": "validate_gstin", "type": "integration", "system": "gstin_registry"},
                    {"id": "risk_scoring", "type": "ai_review", "model": "supplier-risk-v2"},
                    {"id": "procurement_review", "type": "approval", "role": "procurement_manager"},
                    {"id": "finance_review", "type": "approval", "role": "finance_approver"},
                    {"id": "create_supplier", "type": "integration", "system": "erp_supplier_master"},
                ],
                "sla_hours": 48,
            },
        },
        {
            "key": "purchase-request-approval",
            "name": "Purchase Request Approval",
            "description": "Route purchase requests by value, department, budget code, and supplier risk.",
            "definition": {
                "trigger": {"type": "form_submitted", "form_key": "purchase-request"},
                "nodes": [
                    {"id": "budget_check", "type": "rule", "label": "Budget Check"},
                    {"id": "manager_approval", "type": "approval", "label": "Manager Approval"},
                    {"id": "finance_approval", "type": "approval", "label": "Finance Approval"},
                    {"id": "po_creation", "type": "integration", "label": "PO Creation"},
                ],
                "edges": [
                    {"from": "budget_check", "to": "manager_approval"},
                    {"from": "manager_approval", "to": "finance_approval"},
                    {"from": "finance_approval", "to": "po_creation"},
                ],
                "steps": [
                    {"id": "budget_check", "type": "rule", "category": "spend_control"},
                    {"id": "manager_approval", "type": "approval", "role": "operations_lead"},
                    {"id": "finance_approval", "type": "approval", "role": "finance_approver"},
                    {"id": "po_creation", "type": "integration", "system": "sap_business_one"},
                ],
                "sla_hours": 24,
            },
        },
        {
            "key": "inventory-reorder-monitor",
            "name": "Inventory Reorder Monitor",
            "description": "Watch store inventory levels and create replenishment requests before stockouts.",
            "definition": {
                "trigger": {"type": "schedule", "cron": "0 */2 * * *"},
                "nodes": [
                    {"id": "pull_inventory", "type": "integration", "label": "Pull Inventory"},
                    {"id": "forecast_demand", "type": "ai_forecast", "label": "Forecast Demand"},
                    {"id": "create_reorder", "type": "workflow", "label": "Create Reorder"},
                ],
                "edges": [
                    {"from": "pull_inventory", "to": "forecast_demand"},
                    {"from": "forecast_demand", "to": "create_reorder"},
                ],
                "steps": [
                    {"id": "pull_inventory", "type": "integration", "system": "store_pos"},
                    {"id": "forecast_demand", "type": "ai_forecast", "horizon_days": 14},
                    {"id": "create_reorder", "type": "workflow", "workflow_key": "purchase-request-approval"},
                ],
                "sla_hours": 2,
            },
        },
    ]
    workflows: dict[str, Workflow] = {}
    published_at = datetime(2026, 7, 18, 6, 0, tzinfo=timezone.utc)
    for spec in workflow_specs:
        workflow = Workflow(
            tenant_id=tenant_id,
            key=spec["key"],
            name=spec["name"],
            description=spec["description"],
            status="published",
            version=1,
            definition=spec["definition"],
            is_published=True,
            published_at=published_at,
        )
        db.add(workflow)
        workflows[spec["key"]] = workflow

    db.flush()
    return workflows


def _create_rules(db: Session, tenant_id: int, users: dict[str, User]) -> None:
    rule_specs: list[dict[str, Any]] = [
        {
            "category": "spend_control",
            "name": "Finance approval required above INR 250,000",
            "priority": 10,
            "expression": {
                "field": "purchase.total_amount",
                "operator": "gt",
                "value": 250000,
                "then": {"approval_role": "finance_approver", "approver_user_id": users["finance"].id},
            },
        },
        {
            "category": "vendor_risk",
            "name": "High-risk vendors require compliance review",
            "priority": 20,
            "expression": {
                "field": "vendor.risk_score",
                "operator": "gte",
                "value": 70,
                "then": {"add_step": "compliance_review", "sla_hours": 16},
            },
        },
        {
            "category": "inventory",
            "name": "Reorder when projected stock falls below seven days",
            "priority": 30,
            "expression": {
                "field": "inventory.days_of_cover",
                "operator": "lt",
                "value": 7,
                "then": {"create_purchase_request": True, "urgency": "high"},
            },
        },
        {
            "category": "facilities",
            "name": "Escalate critical store maintenance within four hours",
            "priority": 40,
            "expression": {
                "all": [{"field": "ticket.priority", "operator": "eq", "value": "critical"}],
                "then": {"approval_role": "operations_lead", "sla_hours": 4},
            },
        },
        {
            "category": "data_quality",
            "name": "Reject vendor submissions missing bank verification",
            "priority": 50,
            "expression": {
                "field": "vendor.bank_verification_status",
                "operator": "ne",
                "value": "verified",
                "then": {"status": "needs_information", "message": "Bank verification must be completed."},
            },
        },
    ]
    for spec in rule_specs:
        db.add(
            Rule(
                tenant_id=tenant_id,
                category=spec["category"],
                name=spec["name"],
                status="active",
                version=1,
                priority=spec["priority"],
                expression=spec["expression"],
            )
        )


def _create_forms(db: Session, tenant_id: int) -> None:
    forms = [
        FormDefinition(
            tenant_id=tenant_id,
            key="vendor-intake",
            name="Vendor Intake Form",
            status="published",
            version=1,
            sections=[
                {"id": "company", "title": "Company Information"},
                {"id": "tax", "title": "Tax and Compliance"},
                {"id": "banking", "title": "Bank Details"},
            ],
            fields=[
                {"key": "legal_name", "label": "Legal name", "type": "text", "required": True},
                {"key": "gstin", "label": "GSTIN", "type": "text", "required": True},
                {"key": "annual_turnover", "label": "Annual turnover", "type": "currency", "required": True},
                {"key": "bank_account_verified", "label": "Bank account verified", "type": "boolean", "required": True},
                {"key": "insurance_expiry", "label": "Insurance expiry", "type": "date", "required": True},
            ],
        ),
        FormDefinition(
            tenant_id=tenant_id,
            key="purchase-request",
            name="Purchase Request",
            status="published",
            version=1,
            sections=[
                {"id": "request", "title": "Request Details"},
                {"id": "supplier", "title": "Supplier"},
                {"id": "budget", "title": "Budget"},
            ],
            fields=[
                {"key": "department", "label": "Department", "type": "select", "options": ["Stores", "Facilities", "IT"]},
                {"key": "supplier_code", "label": "Supplier code", "type": "text", "required": True},
                {"key": "total_amount", "label": "Total amount", "type": "currency", "required": True},
                {"key": "budget_code", "label": "Budget code", "type": "text", "required": True},
                {"key": "needed_by", "label": "Needed by", "type": "date", "required": True},
            ],
        ),
        FormDefinition(
            tenant_id=tenant_id,
            key="store-maintenance-request",
            name="Store Maintenance Request",
            status="published",
            version=1,
            sections=[
                {"id": "store", "title": "Store"},
                {"id": "issue", "title": "Issue"},
                {"id": "impact", "title": "Business Impact"},
            ],
            fields=[
                {"key": "store_code", "label": "Store code", "type": "text", "required": True},
                {"key": "asset_type", "label": "Asset type", "type": "select", "options": ["HVAC", "Refrigeration", "POS", "Electrical"]},
                {"key": "priority", "label": "Priority", "type": "select", "options": ["low", "medium", "high", "critical"]},
                {"key": "estimated_revenue_impact", "label": "Estimated revenue impact", "type": "currency"},
            ],
        ),
    ]
    db.add_all(forms)


def _create_workflow_runs(db: Session, tenant_id: int, workflows: dict[str, Workflow]) -> None:
    now = datetime(2026, 7, 23, 9, 30, tzinfo=timezone.utc)
    run_specs = [
        {
            "workflow": "vendor-onboarding",
            "status": "completed",
            "input_payload": {"vendor": "Nila Packaging Pvt Ltd", "risk_score": 42},
            "output_payload": {"supplier_code": "SUP-10482", "erp_status": "created"},
            "started_at": now - timedelta(days=2, hours=3),
            "finished_at": now - timedelta(days=2, hours=1, minutes=20),
        },
        {
            "workflow": "purchase-request-approval",
            "status": "completed",
            "input_payload": {"request_id": "PR-2026-0719", "total_amount": 184500},
            "output_payload": {"po_number": "PO-2026-8841", "approved_by": "operations_lead"},
            "started_at": now - timedelta(days=1, hours=6),
            "finished_at": now - timedelta(days=1, hours=4, minutes=45),
        },
        {
            "workflow": "purchase-request-approval",
            "status": "running",
            "input_payload": {"request_id": "PR-2026-0731", "total_amount": 612000},
            "output_payload": {"current_step": "finance_approval"},
            "started_at": now - timedelta(hours=2, minutes=15),
            "finished_at": None,
        },
        {
            "workflow": "inventory-reorder-monitor",
            "status": "completed",
            "input_payload": {"store_code": "BLR-014", "sku_count": 1860},
            "output_payload": {"reorder_requests_created": 14, "projected_stockout_prevented": 8},
            "started_at": now - timedelta(hours=5),
            "finished_at": now - timedelta(hours=4, minutes=50),
        },
        {
            "workflow": "inventory-reorder-monitor",
            "status": "failed",
            "input_payload": {"store_code": "HYD-022", "sku_count": 1425},
            "output_payload": None,
            "error_message": "POS inventory API returned HTTP 503 after 3 retries.",
            "started_at": now - timedelta(hours=1, minutes=40),
            "finished_at": now - timedelta(hours=1, minutes=32),
        },
    ]
    for spec in run_specs:
        db.add(
            WorkflowRun(
                tenant_id=tenant_id,
                workflow_id=workflows[spec["workflow"]].id,
                status=spec["status"],
                input_payload=spec["input_payload"],
                output_payload=spec["output_payload"],
                error_message=spec.get("error_message"),
                started_at=spec["started_at"],
                finished_at=spec["finished_at"],
            )
        )


def _create_approval_requests(
    db: Session,
    tenant_id: int,
    users: dict[str, User],
    workflows: dict[str, Workflow],
) -> None:
    approval_specs = [
        {
            "workflow": "purchase-request-approval",
            "requester": "store",
            "title": "Approve refrigeration spare parts for BLR-014",
            "status": "pending",
            "current_level": 2,
            "due_at": datetime(2026, 7, 24, 12, 0, tzinfo=timezone.utc),
            "payload": {
                "request_id": "PR-2026-0731",
                "store_code": "BLR-014",
                "supplier": "CoolGrid Services",
                "total_amount": 612000,
                "budget_code": "FAC-REF-2026",
            },
        },
        {
            "workflow": "vendor-onboarding",
            "requester": "procurement",
            "title": "Approve onboarding for GreenCart Organics",
            "status": "pending",
            "current_level": 1,
            "due_at": datetime(2026, 7, 25, 10, 0, tzinfo=timezone.utc),
            "payload": {
                "vendor": "GreenCart Organics LLP",
                "category": "Fresh produce",
                "risk_score": 68,
                "gstin": "29AAGCG2145Q1Z7",
            },
        },
        {
            "workflow": "purchase-request-approval",
            "requester": "operations",
            "title": "Approve store launch signage for PUNE-006",
            "status": "approved",
            "current_level": 2,
            "due_at": datetime(2026, 7, 21, 18, 0, tzinfo=timezone.utc),
            "decided_at": datetime(2026, 7, 21, 13, 45, tzinfo=timezone.utc),
            "payload": {
                "request_id": "PR-2026-0708",
                "supplier": "MetroSign Fabricators",
                "total_amount": 218750,
                "approved_po": "PO-2026-8794",
            },
        },
        {
            "workflow": "vendor-onboarding",
            "requester": "procurement",
            "title": "Reject incomplete onboarding for RapidCold Logistics",
            "status": "rejected",
            "current_level": 1,
            "due_at": datetime(2026, 7, 20, 12, 0, tzinfo=timezone.utc),
            "decided_at": datetime(2026, 7, 20, 9, 25, tzinfo=timezone.utc),
            "payload": {
                "vendor": "RapidCold Logistics",
                "category": "Cold-chain transport",
                "risk_score": 81,
                "rejection_reason": "Insurance certificate expired and bank verification missing.",
            },
        },
    ]
    for spec in approval_specs:
        db.add(
            ApprovalRequest(
                tenant_id=tenant_id,
                workflow_id=workflows[spec["workflow"]].id,
                requester_id=users[spec["requester"]].id,
                title=spec["title"],
                status=spec["status"],
                current_level=spec["current_level"],
                approval_matrix=[
                    {"level": 1, "role": "operations_lead", "user_id": users["operations"].id},
                    {"level": 2, "role": "finance_approver", "user_id": users["finance"].id},
                ],
                payload=spec["payload"],
                due_at=spec["due_at"],
                decided_at=spec.get("decided_at"),
            )
        )


def _create_automation_jobs(db: Session, tenant_id: int, workflows: dict[str, Workflow]) -> None:
    now = datetime(2026, 7, 23, 9, 30, tzinfo=timezone.utc)
    job_specs = [
        {
            "workflow": "inventory-reorder-monitor",
            "name": "Two-hour inventory reorder scan",
            "trigger_type": "schedule",
            "status": "enabled",
            "schedule": "0 */2 * * *",
            "payload": {"stores": ["BLR-014", "CHN-009", "HYD-022"], "minimum_days_of_cover": 7},
            "next_run_at": now + timedelta(minutes=30),
        },
        {
            "workflow": "vendor-onboarding",
            "name": "Vendor compliance document expiry check",
            "trigger_type": "schedule",
            "status": "enabled",
            "schedule": "30 2 * * *",
            "payload": {"lookahead_days": 30, "notify_roles": ["procurement_manager"]},
            "next_run_at": datetime(2026, 7, 24, 2, 30, tzinfo=timezone.utc),
        },
        {
            "workflow": "purchase-request-approval",
            "name": "Pending approval reminder",
            "trigger_type": "event",
            "status": "enabled",
            "schedule": None,
            "payload": {"event": "approval.pending_for_12_hours", "channel": "email"},
            "next_run_at": None,
        },
        {
            "workflow": "inventory-reorder-monitor",
            "name": "Hyderabad POS retry queue",
            "trigger_type": "retry",
            "status": "paused",
            "schedule": None,
            "retry_count": 3,
            "max_retries": 5,
            "payload": {"store_code": "HYD-022", "source_system": "store_pos"},
            "last_error": "POS inventory API returned HTTP 503 after 3 retries.",
            "next_run_at": now + timedelta(hours=1),
        },
    ]
    for spec in job_specs:
        db.add(
            AutomationJob(
                tenant_id=tenant_id,
                workflow_id=workflows[spec["workflow"]].id,
                name=spec["name"],
                trigger_type=spec["trigger_type"],
                status=spec["status"],
                schedule=spec["schedule"],
                retry_count=spec.get("retry_count", 0),
                max_retries=spec.get("max_retries", 3),
                payload=spec["payload"],
                last_error=spec.get("last_error"),
                next_run_at=spec["next_run_at"],
            )
        )
