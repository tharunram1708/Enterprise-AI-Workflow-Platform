# Enterprise AI Workflow & Automation Platform

Phase 1 implementation: FastAPI backend foundation with MySQL, SQLAlchemy ORM,
Pydantic schemas, JWT authentication, bcrypt password hashing, and Alembic.

## What is included

- Identity API: register, login, refresh, logout, current user.
- Multi-tenant foundation: tenant records, branding/config/limits fields.
- Identity platform additions: MFA flag management, sessions/devices, login
  history, and security policy.
- Tenant platform additions: tenant analytics, monitoring, backup metadata,
  billing plan, branding, configuration, and limits.
- Workflow designer: workflow CRUD, visual JSON model, version fields,
  publishing, validation, execution, templates, run history, and rollback.
- Rule engine: categorized rules, nested JSON conditions, dynamic expression
  testing, execution, audit output, and priority ordering.
- Form builder: dynamic forms, sections, components, validation rules,
  conditional field metadata, attachment metadata, drafts, templates, and
  analytics.
- Approval engine: multi-level approval requests, dynamic matrix data,
  escalation, delegation, history, SLA indicators, reassignment, rejection, and
  notification payloads.
- Automation engine: scheduled/event/conditional job metadata, retry logic,
  synchronous Phase 1 processing hooks, monitoring, dead-letter listing, batch
  run, and failure recovery.
- Platform foundation endpoints: service registry and runtime configuration.
- Alembic migration environment wired to the SQLAlchemy models.

See `docs/enterprise-platform-phases.md` and
`docs/software-requirements-specification.md` for the Phase 1 discovery and
requirement engineering artifacts.

## Run locally

1. Install dependencies:

```powershell
.\.venv\Scripts\pip install -r requirements.txt
```

2. Configure the Python app against your local MySQL instance:

```powershell
.\.venv\Scripts\python scripts\configure_mysql.py
```

This asks for your MySQL host, port, user, password, and database name, then
writes the local `.env`, creates the database/tables, and loads realistic demo
data.

To verify which database Python is connected to:

```powershell
.\.venv\Scripts\python scripts\check_database_connection.py
```

Manual configuration option: copy `.env.example` to `.env` and edit
`DATABASE_URL`.

3. Apply migrations:

```powershell
.\.venv\Scripts\alembic upgrade head
```

Development shortcut: the app can create the database and any missing tables
from the SQLAlchemy models when `AUTO_CREATE_DATABASE=true` and
`AUTO_CREATE_TABLES=true` are set in `.env`.

You can also run the same initializer directly:

```powershell
.\.venv\Scripts\python scripts\init_database.py
```

To load realistic demo data for the workflow platform:

```powershell
.\.venv\Scripts\python scripts\seed_realistic_data.py
```

This creates the `kaveri-retail-group` tenant with production-shaped records:
users, published workflows, form definitions, routing rules, workflow runs,
approval requests, and automation jobs. Demo login accounts use the password
`DemoPass!2026`; for example:

```text
ananya.iyer@kaveri.example.com
rohan.mehta@kaveri.example.com
priya.nair@kaveri.example.com
```

Manual MySQL setup option:

```powershell
mysql -u root -p < database/mysql_setup.sql
```

The manual setup script now includes the Phase 1-10 platform indexes used by
session history, tenant analytics, workflow history, approval monitoring, and
automation monitoring endpoints.

Then load the realistic data with:

```powershell
mysql -u root -p < database/seed_realistic_demo_data.sql
```

The seed data uses workflow `nodes`/`edges` and the safe rule expression grammar
used by the API rule engine.

Then use this database URL format in `.env`:

```env
DATABASE_URL="mysql+pymysql://enterprise_ai_app:change-this-mysql-password@localhost:3306/enterprise_ai_platform"
```

4. Start the API:

```powershell
.\.venv\Scripts\uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs`.

## Documentation references used

- FastAPI security and JWT flow: https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/
- FastAPI database patterns: https://fastapi.tiangolo.com/tutorial/sql-databases/
- SQLAlchemy ORM/session patterns: https://docs.sqlalchemy.org/en/20/orm/session.html
- Alembic migration environment: https://alembic.sqlalchemy.org/en/latest/tutorial.html
- Pydantic settings: https://docs.pydantic.dev/latest/concepts/pydantic_settings/
- Python bcrypt package: https://github.com/pyca/bcrypt
- MySQL create user and grants: https://dev.mysql.com/doc/refman/8.4/en/creating-accounts.html
- MySQL create table syntax: https://dev.mysql.com/doc/refman/8.4/en/create-table.html
