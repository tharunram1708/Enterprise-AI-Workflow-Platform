from pathlib import Path
import sys

from sqlalchemy import inspect, text
from sqlalchemy.exc import OperationalError
from sqlalchemy.engine import make_url

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.core.config import settings
from app.db.session import engine


def main() -> None:
    url = make_url(settings.database_url)
    print("Configured database:")
    print(f"- driver: {url.drivername}")
    print(f"- user: {url.username}")
    print(f"- host: {url.host}")
    print(f"- port: {url.port or 3306}")
    print(f"- database: {url.database}")

    try:
        with engine.connect() as connection:
            version = connection.execute(text("SELECT VERSION()")).scalar_one()
            active_database = connection.execute(text("SELECT DATABASE()")).scalar_one()
            print(f"Connected to MySQL {version}.")
            print(f"Active database: {active_database}")

            inspector = inspect(connection)
            tables = inspector.get_table_names()
            if not tables:
                print("No tables found.")
                return

            print("Row counts:")
            for table_name in sorted(tables):
                quoted_table = f"`{table_name.replace('`', '``')}`"
                count = connection.execute(text(f"SELECT COUNT(*) FROM {quoted_table}")).scalar_one()
                print(f"- {table_name}: {count}")
    except OperationalError as exc:
        print("Could not connect to the configured database.")
        print("Run scripts/configure_mysql.py or fix DATABASE_URL in .env.")
        print(f"Database error: {exc.orig}")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
