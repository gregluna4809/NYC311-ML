"""Use a fresh temporary database. TEST_DATABASE_URL needs CREATEDB permission."""

import os
import secrets
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

ORIGIN = "http://127.0.0.1:5173"
headers = {"origin": ORIGIN, "X-NYC311-CSRF": "1"}
password = secrets.token_urlsafe()
admin_email = "root@example.org"
email = "analyst@example.org"


@pytest.fixture(scope="module")
def service():
    server = create_engine(
        os.environ["TEST_DATABASE_URL"], isolation_level="AUTOCOMMIT"
    )
    name = "test_" + uuid4().hex
    with server.connect() as conn:
        conn.execute(text(f"CREATE DATABASE {name}"))
    with pytest.MonkeyPatch.context() as env:
        env.setenv(
            "DATABASE_URL",
            server.url.set(database=name).render_as_string(hide_password=False),
        )
        env.setenv("APP_BASE_URL", ORIGIN)
        from backend.app import app
        from backend.database import engine

        assert engine.url.database == name

        try:
            with engine.begin() as db:
                db.execute(
                    text(
                        "CREATE TABLE complaints_clean(borough text); INSERT INTO complaints_clean VALUES ('BRONX')"
                    )
                )
            command.upgrade(Config("backend/alembic.ini"), "head")
            yield app, engine
        finally:
            engine.dispose()
            with server.connect() as conn:
                conn.execute(text(f"DROP DATABASE {name}"))


def client(app):
    return TestClient(app, headers=headers, base_url=ORIGIN)


def login(c, address=admin_email, pw=password):
    return c.post("/auth/login", json={"email": address, "password": pw})


@pytest.fixture
def admin(service):
    from backend.bootstrap import bootstrap

    app, engine = service
    with engine.begin() as db:
        db.execute(
            text(
                "TRUNCATE identity_store.users, identity_store.invites, identity_store.limits RESTART IDENTITY CASCADE"
            )
        )
    bootstrap(admin_email, "Owner", password)
    c = client(app)
    assert login(c).status_code == 200
    return c


def invite(admin):
    response = admin.post("/admin/invites", json={"email": email, "role": "Analyst"})
    assert response.status_code == 200
    url = response.json()["link"]
    assert url.startswith(ORIGIN + "/accept#")
    return url.split("#")[1]


def redeem(c, token):
    return c.post(
        "/auth/accept", json={"name": "Sam", "password": password, "token": token}
    )


def analyst(admin, app):
    c = client(app)
    assert redeem(c, invite(admin)).is_success
    assert login(c, email).is_success
    return c


def test_access_and_migration(service, admin):
    c = client(service[0])
    assert c.get("/health").json() == {"status": "ok"}
    for path in [
        "analytics/boroughs",
        "analytics/categories",
        "analytics/agencies",
        "analytics/top-complaints",
        "analytics/trends/volume",
        "analytics/trends/resolution",
        "metadata/complaint-types",
        "model/metrics",
        "admin/users",
        "auth/me",
    ]:
        assert c.get("/" + path).status_code == 401
    assert c.post("/predict", json={}).status_code == 401
    assert login(c, pw="incorrect").status_code == 401
    assert login(c).is_success
    assert c.get("/analytics/boroughs").json() == [{"borough": "BRONX", "count": 1}]
    assert c.post("/predict", json={}, headers={"X-NYC311-CSRF": ""}).status_code == 403
    assert (
        c.post("/auth/logout", headers={"Origin": "https://other.example"}).status_code
        == 403
    )
    stale = client(service[0])
    stale.cookies.update(c.cookies)
    assert c.post("/auth/logout").is_success
    assert stale.get("/auth/me").status_code == 401
    with service[1].begin() as db:
        db.execute(text("UPDATE identity_store.sessions SET expires_at=now()"))
    assert admin.get("/auth/me").status_code == 401


def test_invitation_lifecycle(service, admin):
    app, engine = service
    c = client(app)
    expired = invite(admin)
    with engine.begin() as db:
        db.execute(text("UPDATE identity_store.invites SET expires_at=now()"))
    assert redeem(c, expired).status_code == 400
    revoked = invite(admin)
    iid = admin.get("/admin/users").json()["invites"][0]["id"]
    assert admin.post(f"/admin/invites/{iid}/revoke").is_success
    assert redeem(c, revoked).status_code == 400
    old = invite(admin)
    new = invite(admin)
    assert redeem(c, old).status_code == 400
    with ThreadPoolExecutor(2) as pool:
        results = list(
            pool.map(lambda _: redeem(client(app), new).status_code, range(2))
        )
    assert sorted(results) == [200, 400]
    assert redeem(c, new).status_code == 400
    assert login(c, email).json()["role"] == "Analyst"


def test_roles(service, admin):
    c = analyst(admin, service[0])
    assert c.get("/admin/users").status_code == 403
    assert c.post("/admin/users/2", json={"role": "Admin"}).status_code == 403
    assert (
        c.post(
            "/admin/invites", json={"email": "other@example.org", "role": "Admin"}
        ).status_code
        == 403
    )
    for change in [{"role": "Analyst"}, {"active": False}]:
        assert admin.post("/admin/users/1", json=change).status_code == 409
    assert admin.post("/admin/users/2", json={"role": "Admin"}).is_success
    assert c.get("/admin/users").is_success
    assert admin.post("/admin/users/2", json={"role": "Analyst"}).is_success
    assert c.get("/admin/users").status_code == 403
    assert admin.post("/admin/users/2", json={"active": False}).is_success
    assert c.get("/auth/me").status_code == 401
    assert login(c, email).status_code == 401
    assert admin.post("/admin/users/2", json={"active": True}).is_success
    assert c.get("/auth/me").status_code == 401
    assert login(c, email).is_success


def test_recovery(service, admin):
    c = analyst(admin, service[0])
    other = client(service[0])
    assert login(other, email).is_success
    new = secrets.token_urlsafe()

    def issue():
        return admin.post("/admin/users/2/reset").json()["link"].split("#")[1]

    def reset(token):
        return c.post("/auth/reset", json={"token": token, "password": new})

    expired = issue()
    with service[1].begin() as db:
        db.execute(text("UPDATE identity_store.resets SET expires_at=now()"))
    assert reset(expired).status_code == 400
    old = issue()
    token = issue()
    assert reset(old).status_code == 400
    assert reset(token).is_success
    assert reset(token).status_code == 400
    for session in [c, other]:
        assert session.get("/auth/me").status_code == 401
    assert login(c, email).status_code == 401
    assert login(c, email, new).is_success
    assert c.post(
        "/auth/password", json={"current_password": new, "password": password}
    ).is_success
    assert c.get("/auth/me").status_code == 401
    assert login(c, email).is_success


def test_shared_limit(service, admin):
    for _ in range(10):
        assert login(client(service[0]), email, "wrong").status_code == 401
    assert login(client(service[0]), email, "wrong").status_code == 429
    for _ in range(40):
        assert redeem(client(service[0]), "bad").status_code == 400
    assert redeem(client(service[0]), "bad").status_code == 429


def test_bootstrap_cookie_storage_and_events(service, admin):
    from backend.bootstrap import bootstrap
    from backend.security import COOKIE, digest

    app, engine = service
    with pytest.raises(SystemExit):
        bootstrap("new@example.org", "Other", password)
    c = client(app)
    response = login(c)
    flags = response.headers["set-cookie"].lower()
    assert "httponly" in flags and "samesite=lax" in flags and "max-age=" in flags
    token = invite(admin)
    with engine.begin() as db:
        assert db.execute(
            text("SELECT digest FROM identity_store.invites")
        ).scalar() == digest(token)
        assert (
            db.execute(text("SELECT password_hash FROM identity_store.users"))
            .scalar()
            .startswith("$argon2id$")
        )
        assert (
            digest(c.cookies[COOKIE])
            in db.execute(text("SELECT digest FROM identity_store.sessions"))
            .scalars()
            .all()
        )
        assert (
            db.execute(
                text("SELECT action FROM identity_store.events WHERE target=:email"),
                {"email": email},
            ).scalar()
            == "invited Analyst"
        )
        savepoint = db.begin_nested()
        db.execute(text("TRUNCATE complaints_clean"))
        assert (
            db.execute(text("SELECT count(*) FROM identity_store.users")).scalar() == 1
        )
        savepoint.rollback()
    assert c.get("/auth/me").is_success


def test_concurrent_admin_changes(service, admin):
    c = analyst(admin, service[0])
    assert admin.post("/admin/users/2", json={"role": "Admin"}).is_success

    def demote(pair):
        client, uid = pair
        return client.post(f"/admin/users/{uid}", json={"role": "Analyst"}).status_code

    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(demote, [(admin, 1), (c, 2)]))
    assert sorted(results) == [200, 409]
