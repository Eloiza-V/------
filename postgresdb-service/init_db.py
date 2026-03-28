import os
import time
import psycopg2
from urllib.parse import urlparse
from sqlalchemy import create_engine

import shared.models  # noqa — registers all models with db.metadata
from shared.database import db


def wait_for_db(url: str, retries: int = 20, delay: int = 3):
    p = urlparse(url.replace("+psycopg2", ""))
    for i in range(retries):
        try:
            conn = psycopg2.connect(
                host=p.hostname, port=p.port or 5432,
                dbname=p.path.lstrip("/"),
                user=p.username, password=p.password,
            )
            conn.close()
            print("[init_db] PostgreSQL is ready.")
            return
        except Exception as e:
            print(f"[init_db] Waiting for PostgreSQL... ({i + 1}/{retries}): {e}")
            time.sleep(delay)
    raise RuntimeError("PostgreSQL did not become ready in time.")


db_url = os.environ["DATABASE_URL"]
wait_for_db(db_url)

engine = create_engine(db_url)
db.metadata.create_all(engine)
print("[init_db] All tables created successfully.")
