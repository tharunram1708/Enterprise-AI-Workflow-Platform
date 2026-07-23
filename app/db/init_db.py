from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import make_url

from app import models  # noqa: F401
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine


def _quote_mysql_name(name: str) -> str:
    return f"`{name.replace('`', '``')}`"


def create_database_if_missing() -> None:
    url = make_url(settings.database_url)
    if not url.drivername.startswith("mysql") or not url.database:
        return

    server_url = url.set(database=None)
    database_name = _quote_mysql_name(url.database)
    server_engine = create_engine(server_url, isolation_level="AUTOCOMMIT", pool_pre_ping=True)

    try:
        with server_engine.connect() as connection:
            connection.execute(
                text(
                    f"CREATE DATABASE IF NOT EXISTS {database_name} "
                    "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
                )
            )
    finally:
        server_engine.dispose()


def create_missing_tables() -> list[str]:
    before = set(inspect(engine).get_table_names())
    Base.metadata.create_all(bind=engine)
    after = set(inspect(engine).get_table_names())
    return sorted(after - before)


def initialize_database() -> list[str]:
    if settings.auto_create_database:
        create_database_if_missing()

    if not settings.auto_create_tables:
        return []

    return create_missing_tables()
