from getpass import getpass
from pathlib import Path
from urllib.parse import quote
import sys

import pymysql
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app import models  # noqa: F401
from app.db.base import Base
from app.db.seed_data import DEMO_PASSWORD, DEMO_TENANT_SLUG, seed_realistic_demo_data


def _prompt(default: str, label: str) -> str:
    value = input(f"{label} [{default}]: ").strip()
    return value or default


def _write_env(database_url: str) -> None:
    env_path = PROJECT_ROOT / ".env"
    env_path.write_text(
        "\n".join(
            [
                'APP_NAME="Enterprise AI Workflow Platform"',
                'APP_ENV="local"',
                "DEBUG=true",
                'API_V1_PREFIX="/api/v1"',
                f'DATABASE_URL="{database_url}"',
                "AUTO_CREATE_DATABASE=false",
                "AUTO_CREATE_TABLES=true",
                'SECRET_KEY="change-this-development-secret-key-32bytes"',
                "ACCESS_TOKEN_EXPIRE_MINUTES=30",
                "REFRESH_TOKEN_EXPIRE_DAYS=7",
                'FEATURE_FLAGS="workflow_designer,rule_engine,form_builder,approval_engine,automation_engine"',
                "",
            ]
        ),
        encoding="utf-8",
    )


def main() -> None:
    print("Configure Python -> MySQL connection")
    host = _prompt("localhost", "MySQL host")
    port = int(_prompt("3306", "MySQL port"))
    username = _prompt("root", "MySQL user")
    password = getpass("MySQL password: ")
    database = _prompt("enterprise_ai_platform", "Database name")

    try:
        connection = pymysql.connect(host=host, port=port, user=username, password=password, autocommit=True)
    except pymysql.MySQLError as exc:
        print("Could not connect to MySQL with those credentials.")
        print(f"MySQL error: {exc}")
        raise SystemExit(1) from exc

    with connection:
        with connection.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{database.replace('`', '``')}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            cursor.execute("SELECT VERSION()")
            mysql_version = cursor.fetchone()[0]

    password_part = f":{quote(password, safe='')}" if password else ""
    database_url = f"mysql+pymysql://{quote(username, safe='')}{password_part}@{host}:{port}/{database}"
    _write_env(database_url)

    engine = create_engine(database_url, pool_pre_ping=True)
    with engine.connect() as connection:
        active_database = connection.execute(text("SELECT DATABASE()")).scalar_one()
    Base.metadata.create_all(bind=engine)

    with Session(engine) as db:
        counts = seed_realistic_demo_data(db)

    print(f"Connected to MySQL {mysql_version}.")
    print(f"Configured .env for database '{active_database}'.")
    print(f"Seeded realistic demo data for tenant '{DEMO_TENANT_SLUG}'.")
    for table_name, row_count in counts.items():
        print(f"- {table_name}: {row_count}")
    print("Demo user password:", DEMO_PASSWORD)


if __name__ == "__main__":
    main()
