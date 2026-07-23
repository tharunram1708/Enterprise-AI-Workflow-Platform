from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.db.init_db import initialize_database


def main() -> None:
    created_tables = initialize_database()
    if created_tables:
        print("Created missing tables:")
        for table_name in created_tables:
            print(f"- {table_name}")
    else:
        print("Database is ready. No missing tables were found.")


if __name__ == "__main__":
    main()
