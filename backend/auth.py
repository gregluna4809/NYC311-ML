import secrets

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, EmailStr, Field

from .database import execute, lock_directory
from .security import (
    COOKIE,
    SECURE,
    SESSION_SECONDS,
    Db,
    Name,
    Password,
    current,
    digest,
    dummy,
    event,
    hasher,
    identity,
    invalidate,
    limit,
    matches,
    throttle,
)

router = APIRouter(prefix="/auth")
limited = [Depends(limit)]


class Login(BaseModel):
    email: EmailStr
    password: str = Field(max_length=256)


class Change(BaseModel):
    current_password: str = Field(max_length=256)
    password: Password


class Reset(BaseModel):
    token: str = Field(min_length=1, max_length=128)
    password: Password


class Accept(Reset):
    name: Name


@router.get("/me")
def me(user=Depends(current)):
    return user


def email_limit(body: Login):
    throttle("email:" + body.email.lower(), 10)


@router.post("/login", dependencies=[Depends(limit), Depends(email_limit)])
def login(body: Login, response: Response, request: Request, db: Db):
    email = body.email.lower()
    row = (
        execute(
            db,
            "SELECT * FROM identity_store.users WHERE email=:email FOR UPDATE",
            email=email,
        )
        .mappings()
        .first()
    )
    if (
        not matches(row["password_hash"] if row else dummy, body.password)
        or not row
        or not row["active"]
    ):
        raise HTTPException(401, "Incorrect email or password.")
    token = secrets.token_urlsafe(32)
    execute(
        db,
        "DELETE FROM identity_store.sessions WHERE expires_at<=now() OR digest=:old",
        old=digest(request.cookies.get(COOKIE, "")),
    )
    expires = execute(
        db,
        """INSERT INTO identity_store.sessions VALUES (:key,:uid,clock_timestamp()+make_interval(secs=>:ttl))
        RETURNING expires_at""",
        key=digest(token),
        uid=row["id"],
        ttl=SESSION_SECONDS,
    ).scalar_one()
    response.set_cookie(
        COOKIE,
        token,
        httponly=True,
        secure=SECURE,
        samesite="lax",
        max_age=SESSION_SECONDS,
    )
    return {
        **{k: row[k] for k in ("id", "email", "name", "role")},
        "expires_at": expires,
    }


@router.post("/logout")
def logout(request: Request, response: Response, db: Db):
    execute(
        db,
        "DELETE FROM identity_store.sessions WHERE digest=:key",
        key=digest(request.cookies.get(COOKIE, "")),
    )
    response.delete_cookie(COOKIE, secure=SECURE, httponly=True)
    return {"ok": True}


def set_password(db, uid, password):
    execute(
        db,
        "UPDATE identity_store.users SET password_hash=:ph WHERE id=:id",
        ph=hasher.hash(password),
        id=uid,
    )
    invalidate(db, uid)


@router.post("/password", dependencies=limited)
def change(body: Change, request: Request, db: Db, response: Response):
    uid = identity(request, db)["id"]
    ph = execute(
        db,
        "SELECT password_hash FROM identity_store.users WHERE id=:id FOR UPDATE",
        id=uid,
    ).scalar_one()
    identity(request, db)
    if not matches(ph, body.current_password):
        raise HTTPException(400, "Current password is incorrect.")
    set_password(db, uid, body.password)
    response.delete_cookie(COOKIE, secure=SECURE, httponly=True)
    event(db, uid, "password changed", uid)
    return {"ok": True}


def invalid():
    raise HTTPException(
        400,
        "This link has expired, was revoked or was already used. Ask an administrator for a new link.",
    )


@router.post("/accept", dependencies=limited)
def accept(body: Accept, db: Db):
    lock_directory(db)
    invite = (
        execute(
            db,
            """UPDATE identity_store.invites SET used=true
        WHERE digest=:key AND NOT used AND NOT revoked AND expires_at>clock_timestamp()
        RETURNING email,role""",
            key=digest(body.token),
        )
        .mappings()
        .first()
    )
    if not invite:
        invalid()
    uid = execute(
        db,
        """INSERT INTO identity_store.users(email,role,name,password_hash)
        VALUES (:email,:role,:name,:ph) RETURNING id""",
        **invite,
        name=body.name,
        ph=hasher.hash(body.password),
    ).scalar_one()
    event(db, uid, "invitation accepted", uid)
    return {"ok": True}


@router.post("/reset", dependencies=limited)
def reset(body: Reset, db: Db):
    lock_directory(db)
    key = digest(body.token)
    uid = execute(
        db,
        """SELECT u.id FROM identity_store.users u JOIN identity_store.resets r ON r.user_id=u.id
        WHERE r.digest=:key AND u.active FOR UPDATE OF u""",
        key=key,
    ).scalar()
    if (
        not uid
        or not execute(
            db,
            "DELETE FROM identity_store.resets WHERE digest=:key AND expires_at>clock_timestamp() RETURNING user_id",
            key=key,
        ).scalar()
    ):
        invalid()
    set_password(db, uid, body.password)
    event(db, uid, "password reset", uid)
    return {"ok": True}
