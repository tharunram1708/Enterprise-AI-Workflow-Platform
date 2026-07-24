"""enterprise platform indexes

Revision ID: 20260724_0002
Revises: 20260720_0001
Create Date: 2026-07-24
"""

from alembic import op

revision = "20260724_0002"
down_revision = "20260720_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_index("ix_tenants_status", "tenants", ["status"])
    op.create_index("ix_tenants_billing_plan", "tenants", ["billing_plan"])

    op.create_index("ix_auth_sessions_user_created_at", "auth_sessions", ["user_id", "created_at"])
    op.create_index("ix_auth_sessions_user_revoked_at", "auth_sessions", ["user_id", "revoked_at"])

    op.create_index("ix_workflows_tenant_status", "workflows", ["tenant_id", "status"])
    op.create_index("ix_workflows_tenant_published", "workflows", ["tenant_id", "is_published"])

    op.create_index(
        "ix_workflow_runs_tenant_workflow_created",
        "workflow_runs",
        ["tenant_id", "workflow_id", "created_at"],
    )
    op.create_index("ix_workflow_runs_tenant_status", "workflow_runs", ["tenant_id", "status"])

    op.create_index("ix_rules_tenant_category_status", "rules", ["tenant_id", "category", "status"])
    op.create_index("ix_forms_tenant_status", "forms", ["tenant_id", "status"])

    op.create_index(
        "ix_approval_requests_tenant_status_due",
        "approval_requests",
        ["tenant_id", "status", "due_at"],
    )
    op.create_index("ix_approval_requests_tenant_updated", "approval_requests", ["tenant_id", "updated_at"])

    op.create_index("ix_automation_jobs_tenant_status", "automation_jobs", ["tenant_id", "status"])
    op.create_index("ix_automation_jobs_tenant_next_run", "automation_jobs", ["tenant_id", "next_run_at"])
    op.create_index("ix_automation_jobs_tenant_trigger", "automation_jobs", ["tenant_id", "trigger_type"])


def downgrade() -> None:
    op.drop_index("ix_automation_jobs_tenant_trigger", table_name="automation_jobs")
    op.drop_index("ix_automation_jobs_tenant_next_run", table_name="automation_jobs")
    op.drop_index("ix_automation_jobs_tenant_status", table_name="automation_jobs")

    op.drop_index("ix_approval_requests_tenant_updated", table_name="approval_requests")
    op.drop_index("ix_approval_requests_tenant_status_due", table_name="approval_requests")

    op.drop_index("ix_forms_tenant_status", table_name="forms")
    op.drop_index("ix_rules_tenant_category_status", table_name="rules")

    op.drop_index("ix_workflow_runs_tenant_status", table_name="workflow_runs")
    op.drop_index("ix_workflow_runs_tenant_workflow_created", table_name="workflow_runs")

    op.drop_index("ix_workflows_tenant_published", table_name="workflows")
    op.drop_index("ix_workflows_tenant_status", table_name="workflows")

    op.drop_index("ix_auth_sessions_user_revoked_at", table_name="auth_sessions")
    op.drop_index("ix_auth_sessions_user_created_at", table_name="auth_sessions")

    op.drop_index("ix_tenants_billing_plan", table_name="tenants")
    op.drop_index("ix_tenants_status", table_name="tenants")
