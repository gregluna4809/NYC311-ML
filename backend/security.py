import hashlib
import os
import secrets
from typing import Annotated, Literal
from urllib.parse import urlsplit

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import Depends, HTTPException, Request
from pydantic import Field, StringConstraints
from sqlalchemy.engine import Connection

from .database import engine, execute, transaction

BASE = os.environ["APP_BASE_URL"].rstrip("/")
url = urlsplit(BASE)
SECURE = url.scheme == "https"
if (
    not url.hostname
    or url.username
    or url.path
    or url.query
    or url.fragment
    or (
        not SECURE
        and not (url.scheme == "http" and url.hostname in ("localhost", "127.0.0.1"))
    )
):
    raise RuntimeError("APP_BASE_URL must be an HTTPS origin or local HTTP origin")
ORIGINS = [BASE]
if not SECURE:
    ORIGINS += [
        f"http://{host}:{port}"
        for host in ("localhost", "127.0.0.1")
        for port in (5173, 8080)
    ]

COOKIE = "__Host-nyc311" if SECURE else "nyc311_local"
SESSION_SECONDS = int(os.getenv("SESSION_HOURS", "12")) * 3600
INVITE_HOURS = int(os.getenv("INVITE_HOURS", "48"))
RESET_MINUTES = int(os.getenv("RESET_MINUTES", "30"))
if min(SESSION_SECONDS, INVITE_HOURS, RESET_MINUTES) <= 0:
    raise RuntimeError("Expiry settings must be positive")

Db = Annotated[Connection, Depends(transaction, scope="function")]
Role = Literal["Admin", "Analyst"]
Name = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
]
Password = Annotated[str, Field(min_length=12, max_length=256)]
hasher = PasswordHasher()
dummy = hasher.hash(secrets.token_urlsafe(32))


def matches(encoded, password):
    try:
        return hasher.verify(encoded, password)
    except VerifyMismatchError:
        return False


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def event(db, actor, action, target):
    execute(
        db,
        "INSERT INTO identity_store.events(actor,action,target) VALUES (:actor,:action,:target)",
        actor=actor,
        action=action,
        target=str(target),
    )


def throttle(bucket, maximum):
    # Commit even when the subsequent request is rejected.
    with engine.begin() as db:
        execute(db, "DELETE FROM identity_store.limits WHERE until_at <= now()")
        count = execute(
            db,
            """INSERT INTO identity_store.limits AS l VALUES (:key,1,now()+interval '5 minutes')
            ON CONFLICT (bucket) DO UPDATE SET attempts=l.attempts+1 RETURNING attempts""",
            key=digest(bucket),
        ).scalar_one()
    if count > maximum:
        raise HTTPException(429, "Too many attempts. Try again in five minutes.")


def limit(request: Request):
    throttle(request.scope["route"].path + ":" + request.client.host, 40)


def identity(request, db):
    user = (
        execute(
            db,
            """SELECT u.id,u.email,u.name,u.role,s.expires_at
        FROM identity_store.sessions s JOIN identity_store.users u ON u.id=s.user_id
        WHERE digest=:key AND expires_at>clock_timestamp() AND u.active""",
            key=digest(request.cookies.get(COOKIE, "")),
        )
        .mappings()
        .first()
    )
    if not user:
        raise HTTPException(401, "Sign in again to continue.")
    return dict(user)


def current(request: Request):
    with engine.connect() as db:
        return identity(request, db)


def invalidate(db, uid):
    execute(db, "DELETE FROM identity_store.sessions WHERE user_id=:id", id=uid)
    execute(db, "DELETE FROM identity_store.resets WHERE user_id=:id", id=uid)
