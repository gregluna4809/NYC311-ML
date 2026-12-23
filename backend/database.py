import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv(Path(__file__).resolve().parents[1] / ".env")
engine = create_engine(
    os.environ["DATABASE_URL"], hide_parameters=True, pool_pre_ping=True
)


def execute(db, sql, **params):
    return db.execute(text(sql), params)


def transaction():
    with engine.begin() as db:
        yield db


def lock_directory(db):
    # Serialize directory mutations before rechecking permissions and admin count.
    execute(db, "SELECT pg_advisory_xact_lock(311002)")
