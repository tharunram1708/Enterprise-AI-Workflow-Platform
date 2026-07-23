# Business Requirements

## Product Goal

Build an enterprise platform where tenants can model business processes,
collect data through forms, evaluate rules, request approvals, and run
automation jobs from one secure workflow layer.

## Stakeholders

- Platform owner: owns roadmap, success metrics, and operating cost.
- Tenant administrator: configures tenant settings, users, branding, and limits.
- Workflow designer: creates workflows, rules, forms, and approval paths.
- Approver: reviews approval requests and records decisions.
- Operator: monitors automation runs, failures, and recovery actions.
- Security team: reviews authentication, authorization, audit, and isolation.

## Phase 1 Scope

- Establish the backend architecture.
- Create core data models for identity, tenants, workflows, rules, forms,
  approvals, and automation jobs.
- Add authentication with JWT access/refresh tokens and bcrypt password hashing.
- Add Alembic so database schema changes are versioned.
- Keep every tenant-owned record tied to `tenant_id`.

## Requirement Priorities

- Must have: tenant isolation, authentication, CRUD foundations, migrations.
- Should have: audit-friendly status fields and version fields.
- Could have: advanced workflow execution, visual designer metadata, analytics.
- Later: OAuth2 providers, MFA challenge flow, billing integration, queues.

## Key Risks

- Tenant data leakage if every query does not filter by `tenant_id`.
- Workflow/rule execution security if dynamic expressions are evaluated directly.
- Long-running automations need an external worker and queue, not web requests.
- MFA, device management, and billing require additional product decisions.

## Success Metrics

- A tenant admin can register and create tenant-owned assets.
- API routes consistently reject unauthenticated requests.
- Migration scripts can create the schema from an empty MySQL database.
- The structure supports new modules without changing existing module contracts.
