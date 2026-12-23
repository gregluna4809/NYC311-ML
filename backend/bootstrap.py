import sys
from getpass import getpass

from pydantic import EmailStr, TypeAdapter, ValidationError
from sqlalchemy.exc import SQLAlchemyError

from .database import engine, execute, lock_directory
from .security import Name, Password, event, hasher


def bootstrap(email, name, password):
    email = TypeAdapter(EmailStr).validate_python(email).lower()
    name = TypeAdapter(Name).validate_python(name)
    password = TypeAdapter(Password).validate_python(password)
    with engine.begin() as db:
        lock_directory(db)
        if execute(db, "SELECT 1 FROM identity_store.users LIMIT 1").scalar():
            raise SystemExit("Accounts already exist. Use Users to manage access.")
        uid = execute(
            db,
            """INSERT INTO identity_store.users(email,name,password_hash,role)
            VALUES (:email,:name,:ph,'Admin') RETURNING id""",
            email=email,
            name=name,
            ph=hasher.hash(password),
        ).scalar_one()
        event(db, uid, "bootstrap", uid)


if __name__ == "__main__":
    if not sys.stdin.isatty() or len(sys.argv) != 1:
        raise SystemExit("Run interactively without arguments.")
    email = input("Administrator email: ")
    name = input("Display name: ")
    password = getpass("Password (12–256 characters): ")
    if password != getpass("Confirm password: "):
        raise SystemExit("Passwords differ.")
    try:
        bootstrap(email, name, password)
    except ValidationError:
        raise SystemExit("Check email, name and password length.") from None
    except SQLAlchemyError:
        raise SystemExit("Check database connectivity and migrations.") from None
    print("Administrator created.")
