"""Run Playwright with an ephemeral admin, real API and temporary PostgreSQL DB."""

import os
import secrets
import subprocess
import sys
import time
from urllib.request import urlopen
from uuid import uuid4

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, text

from scripts.load_to_postgres import metadata


def run():
    server = create_engine(
        os.environ["TEST_DATABASE_URL"], isolation_level="AUTOCOMMIT"
    )
    name = "test_" + uuid4().hex
    with server.connect() as conn:
        conn.execute(text(f"CREATE DATABASE {name}"))
    try:
        os.environ["DATABASE_URL"] = server.url.set(database=name).render_as_string(
            hide_password=False
        )
        os.environ["APP_BASE_URL"] = "http://127.0.0.1:5173"
        from backend.bootstrap import bootstrap
        from backend.database import engine, execute

        command.upgrade(Config("backend/alembic.ini"), "head")
        metadata.create_all(engine)
        with engine.begin() as db:
            execute(
                db,
                "INSERT INTO complaints_clean(unique_key,borough,agency,complaint_type,resolution_category) VALUES(1,'QUEENS','DOT','Street Condition','Same Day')",
            )
        password = secrets.token_urlsafe()
        bootstrap("owner@example.org", "Test Owner", password)
        engine.dispose()
        api = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "backend.app:app",
                "--port",
                "58439",
                "--no-access-log",
            ]
        )
        try:
            target = "http://127.0.0.1:58439"
            for _ in range(100):
                if api.poll() is not None:
                    raise RuntimeError("Test API stopped")
                try:
                    with urlopen(target + "/health", timeout=1):
                        break
                except OSError:
                    time.sleep(0.1)
            else:
                raise RuntimeError("Test API unavailable")
            env = dict(
                os.environ,
                VITE_API_BASE_URL="/api",
                API_PROXY_TARGET=target,
                NYC311_E2E_PASSWORD=password,
            )
            for key in ("TEST_URL", "DATABASE_URL", "TEST_DATABASE_URL"):
                env.pop(key, None)
            subprocess.run(["npm", "test"], cwd="frontend", env=env, check=True)
        finally:
            api.terminate()
            api.wait()
    finally:
        with server.connect() as conn:
            conn.execute(text(f"DROP DATABASE {name}"))


if __name__ == "__main__":
    run()
