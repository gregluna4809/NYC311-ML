"""Keep identity data independent of the sample replacement transaction."""

from alembic import op

revision = "001_accounts"
down_revision = None


def upgrade():
    op.execute("""
    CREATE SCHEMA identity_store;
    CREATE TABLE identity_store.users (
        id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        email text UNIQUE NOT NULL CHECK (email = lower(email)),
        name text NOT NULL,
        role text NOT NULL CHECK (role IN ('Admin','Analyst')),
        active boolean NOT NULL DEFAULT true,
        password_hash text NOT NULL
    );
    CREATE TABLE identity_store.sessions (
        digest text PRIMARY KEY,
        user_id bigint NOT NULL REFERENCES identity_store.users,
        expires_at timestamptz NOT NULL
    );
    CREATE INDEX sessions_user ON identity_store.sessions(user_id);
    CREATE TABLE identity_store.invites (
        id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        email text NOT NULL,
        role text NOT NULL CHECK (role IN ('Admin','Analyst')),
        digest text UNIQUE NOT NULL,
        expires_at timestamptz NOT NULL,
        revoked boolean NOT NULL DEFAULT false,
        used boolean NOT NULL DEFAULT false
    );
    CREATE UNIQUE INDEX one_invite ON identity_store.invites(email) WHERE NOT revoked AND NOT used;
    CREATE TABLE identity_store.resets (
        user_id bigint PRIMARY KEY REFERENCES identity_store.users,
        digest text UNIQUE NOT NULL,
        expires_at timestamptz NOT NULL
    );
    CREATE TABLE identity_store.events (
        occurred_at timestamptz NOT NULL DEFAULT now(),
        actor bigint REFERENCES identity_store.users,
        action text NOT NULL,
        target text NOT NULL
    );
    CREATE TABLE identity_store.limits (
        bucket text PRIMARY KEY,
        attempts int NOT NULL,
        until_at timestamptz NOT NULL
    );
    """)


def downgrade():
    raise RuntimeError("Account removal requires an explicit backup and recovery plan.")
