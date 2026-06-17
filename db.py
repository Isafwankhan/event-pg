"""
db.py — PostgreSQL connection and table setup
"""

import os
import psycopg2
import psycopg2.extras
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    return psycopg2.connect(os.getenv("DATABASE_URL"))


def init_db():
    """Create the events table if it doesn't exist."""
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS events (
                    id        SERIAL PRIMARY KEY,
                    name      VARCHAR(200) NOT NULL,
                    description TEXT,
                    date      DATE NOT NULL,
                    location  VARCHAR(200),
                    category  VARCHAR(100)
                )
            """)
        conn.commit()
        conn.close()
        print("[OK] Database initialized successfully")
    except Exception as e:
        print(f"[WARNING] Could not initialize database: {e}")
        print("  The database will need to be set up manually before use.")
