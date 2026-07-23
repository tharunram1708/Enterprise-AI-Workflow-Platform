from pathlib import Path
import sys

from sqlalchemy.exc import OperationalError

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.db.init_db import initialize_database
from app.db.seed_data import DEMO_PASSWORD, DEMO_TENANT_SLUG, seed_realistic_demo_data
from app.db.session import SessionLocal


def main() -> None:
    try:
        initialize_database()
        with SessionLocal() as db:
            counts = seed_realistic_demo_data(db)
    except OperationalError as exc:
        print("Could not connect to the configured database.")
        print("Check DATABASE_URL in .env, then run this script again.")
        print(f"Database error: {exc.orig}")
        raise SystemExit(1) from exc

    print(f"Seeded realistic demo data for tenant '{DEMO_TENANT_SLUG}'.")
    for table_name, row_count in counts.items():
        print(f"- {table_name}: {row_count}")
    print("Demo user password:", DEMO_PASSWORD)


if __name__ == "__main__":
    main()
