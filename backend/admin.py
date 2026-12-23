import secrets
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, EmailStr

from .database import execute, lock_directory
from .security import (
    BASE,
    INVITE_HOURS,
    RESET_MINUTES,
    Db,
    Role,
    digest,
    event,
    identity,
    invalidate,
    limit,
)

router = APIRouter(prefix="/admin")


def administrator(request: Request, db: Db):
    if request.method != "GET":
        lock_directory(db)
    user = identity(request, db)
    if user["role"] != "Admin":
        raise HTTPException(403, "Administrator access required.")
    return user["id"]


Admin = Annotated[int, Depends(administrator)]


class Invite(BaseModel):
    email: EmailStr
    role: Role


class Update(BaseModel):
    role: Role | None = None
    active: bool | None = None


@router.get("/users")
def directory(db: Db, actor: Admin):
    users = (
        execute(
            db,
            "SELECT id,name,email,role,active FROM identity_store.users ORDER BY email",
        )
        .mappings()
        .all()
    )
    invites = (
        execute(
            db,
            """SELECT id,email,role,expires_at FROM identity_store.invites
        WHERE NOT used AND NOT revoked AND expires_at>now() ORDER BY expires_at""",
        )
        .mappings()
        .all()
    )
    return {"users": users, "invites": invites}


@router.post("/invites", dependencies=[Depends(limit)])
def invite(body: Invite, db: Db, actor: Admin):
    email = body.email.lower()
    if execute(
        db, "SELECT id FROM identity_store.users WHERE email=:email", email=email
    ).scalar():
        raise HTTPException(409, "This email already has an account.")
    execute(
        db,
        "UPDATE identity_store.invites SET revoked=true WHERE email=:email AND NOT used",
        email=email,
    )
    token = secrets.token_urlsafe(32)
    expires = execute(
        db,
        """INSERT INTO identity_store.invites(email,role,digest,expires_at)
        VALUES (:email,:role,:key,now()+make_interval(hours=>:hours)) RETURNING expires_at""",
        email=email,
        role=body.role,
        key=digest(token),
        hours=INVITE_HOURS,
    ).scalar_one()
    event(db, actor, "invited " + body.role, email)
    return {"link": BASE + "/accept#" + token, "expires_at": expires}


@router.post("/invites/{iid}/revoke")
def revoke(iid: int, db: Db, actor: Admin):
    if not execute(
        db,
        "UPDATE identity_store.invites SET revoked=true WHERE id=:id AND NOT used AND NOT revoked",
        id=iid,
    ).rowcount:
        raise HTTPException(404, "Invitation no longer pending.")
    event(db, actor, "revoked invitation", iid)
    return {"ok": True}


def account(db, uid):
    row = (
        execute(
            db, "SELECT * FROM identity_store.users WHERE id=:id FOR UPDATE", id=uid
        )
        .mappings()
        .first()
    )
    if not row:
        raise HTTPException(404, "Account not found.")
    return row


@router.post("/users/{uid}")
def update(uid: int, body: Update, db: Db, actor: Admin):
    row = account(db, uid)
    active = row["active"] if body.active is None else body.active
    role = body.role or row["role"]
    if (not active or role != "Admin") and row["active"] and row["role"] == "Admin":
        if not execute(
            db,
            "SELECT 1 FROM identity_store.users WHERE id<>:id AND active AND role='Admin'",
            id=uid,
        ).scalar():
            raise HTTPException(409, "Keep at least one active administrator.")
    execute(
        db,
        "UPDATE identity_store.users SET role=:role,active=:active WHERE id=:id",
        id=uid,
        active=active,
        role=role,
    )
    if not active:
        invalidate(db, uid)
    event(db, actor, f"role={role} active={active}", uid)
    return {"ok": True}


@router.post("/users/{uid}/reset", dependencies=[Depends(limit)])
def issue_reset(uid: int, db: Db, actor: Admin):
    if not account(db, uid)["active"]:
        raise HTTPException(409, "Reactivate this account first.")
    token = secrets.token_urlsafe(32)
    expires = execute(
        db,
        """INSERT INTO identity_store.resets VALUES (:id,:key,now()+make_interval(mins=>:minutes))
        ON CONFLICT (user_id) DO UPDATE SET digest=excluded.digest,expires_at=excluded.expires_at RETURNING expires_at""",
        id=uid,
        key=digest(token),
        minutes=RESET_MINUTES,
    ).scalar_one()
    event(db, actor, "issued reset", uid)
    return {"link": BASE + "/reset#" + token, "expires_at": expires}
