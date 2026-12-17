
import os
import sqlite3
import psycopg
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SQLITE_PATH = os.path.join(BASE_DIR, "database", "thirukkural.db")
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL is missing from .env")

# Connect to the existing SQLite database
sqlite_conn = sqlite3.connect(SQLITE_PATH)
sqlite_conn.row_factory = sqlite3.Row

# Connect to Neon PostgreSQL
pg_conn = psycopg.connect(DATABASE_URL)

try:
    with pg_conn.cursor() as cursor:

        tables = [
            "kurals",
            "users",
            "favorite_kurals",
            "saved_stories"
        ]

        for table in tables:
            rows = sqlite_conn.execute(
                f"SELECT * FROM {table}"
            ).fetchall()

            if not rows:
                print(f"{table}: no records")
                continue

            columns = rows[0].keys()
            column_names = ", ".join(columns)
            placeholders = ", ".join(["%s"] * len(columns))

            query = f"""
                INSERT INTO {table} ({column_names})
                VALUES ({placeholders})
                ON CONFLICT DO NOTHING
            """

            data = [tuple(row) for row in rows]
            cursor.executemany(query, data)

            print(f"{table}: {len(rows)} records processed")

            # Reset automatic ID counters after preserving existing IDs
        for table in ["users", "favorite_kurals", "saved_stories"]:
            cursor.execute(f"""
                SELECT setval(
                    pg_get_serial_sequence('{table}', 'id'),
                    COALESCE(MAX(id), 1),
                    MAX(id) IS NOT NULL
                )
                FROM {table}
            """)

    pg_conn.commit()
    print("\nMigration completed successfully!")

except Exception:
    pg_conn.rollback()
    raise

finally:
    sqlite_conn.close()
    pg_conn.close()
