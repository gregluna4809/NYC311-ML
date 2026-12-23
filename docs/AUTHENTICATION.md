# Invitation-only access

Sign-in is required for every analytics page, complaint metadata, model measurements and predictions. Only the health check and sign-in and link redemption flows are public. There is no registration, demo account or outbound email.

## Local Compose setup

Run these commands in Bash at the repository root. Keep the existing root `.env`. For a new installation copy `.env.example` to `.env`, set database credentials and supply the NYC Open Data token or leave its value empty. Use URL-safe random database credentials. Changing PostgreSQL environment values does not rotate passwords in an existing volume.

For an existing Sprint 1 installation with data and models in its Compose volumes:

```bash
export APP_BASE_URL=http://localhost:8080
docker compose build backend frontend
docker compose up -d --wait postgres
docker compose run --rm --no-deps backend python -m alembic -c backend/alembic.ini upgrade head
docker compose run --rm --no-deps backend python -m backend.bootstrap
docker compose up -d --no-deps backend frontend
```

On a fresh installation, populate the sample and model volumes after PostgreSQL starts and before starting the API:

```bash
docker compose build dataloader
docker compose run --rm --no-deps dataloader
```

The bootstrap command requires a terminal. Enter the first administrator’s email, display name and password twice at the prompts. Password entry is hidden. Use 12–256 characters. The command refuses to run after any account exists. Skip it on later upgrades. Visit http://localhost:8080/login using the same hostname as the configured origin.

Alembic records revisions in `nyc311_auth_version`. The migration creates the separate `identity_store` schema. It does not touch complaint tables. Back up the database before upgrades. There is no destructive downgrade. The existing refresh job replaces only the complaint sample. Keep the PostgreSQL volume and include accounts in backups.

## Access and recovery

1. An Admin opens **Users**, enters the recipient’s email, selects Analyst or Admin and clicks **Create invitation**. The role and email are fixed on the server. An Analyst can use the four analytics pages and Account. An Admin also manages Users.
2. Verify the recipient and deliver the complete one-time link privately, including everything after the hash sign. Anyone holding it can claim that account. Only the creation response includes the link. Dismiss it after delivery. Use **Replace** for a lost link, **Revoke** to withdraw access or create another invitation for the same email to change the intended role.
3. The recipient confirms their display name and sets their own password. Sign in with the invited email. The browser removes the fragment immediately. Reopen the original link if you refresh before submitting.
4. For recovery, verify the person independently and use **Reset link** on their active account. Deliver it privately just like an invitation. A replacement invalidates the previous link. Redemption signs out every session for the account. A user can also change their password under **Account** by supplying their current password.
5. Deactivation immediately removes sessions and reset links. Reactivation requires a new login. Role changes take effect on the next API request. The UI rechecks on focus, after directory changes and every 30 seconds. Keep a second trusted administrator for recovery. If the only administrator loses access there is no public recovery or bootstrap bypass.

Administrative activity is recorded in `identity_store.events` with time, actor, action and target. Do not log request bodies, cookie headers, private link responses or credentials at the proxy, API or monitoring layer.

## Configuration

| Setting | Local example | Purpose |
| --- | --- | --- |
| APP_BASE_URL | http://localhost:8080 | Trusted frontend origin for links and write requests, without a path |
| SESSION_HOURS | 12 | Absolute session lifetime |
| INVITE_HOURS | 48 | Invitation lifetime |
| RESET_MINUTES | 30 | Password reset lifetime |
| DATABASE_URL | postgresql+psycopg2://user:password@localhost:5432/database | PostgreSQL URL, supplied by Compose or exported for direct commands |
| POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_DB | See .env.example | Compose database settings |
| VITE_API_BASE_URL | /api | Client API prefix. Docker excludes local frontend environment files |
| API_PROXY_TARGET | http://127.0.0.1:8001 | Vite development proxy target |

The local override binds ports 8080 and 8001 to loopback. For Vite, set the backend’s APP_BASE_URL to http://localhost:5173 before starting it, then run `cd frontend && VITE_API_BASE_URL=/api npm run dev`. Use the same hostname throughout. Local HTTP uses a host-only HttpOnly SameSite=Lax cookie. Credentialed CORS permits the configured local origin and localhost or 127.0.0.1 on 5173 and 8080.

In production set APP_BASE_URL to your exact HTTPS origin, for example https://analytics.example.org. The base Compose file requires this setting at API startup. HTTPS selects a Secure, HttpOnly, SameSite=Lax, host-only cookie with a __Host- prefix and path /. Use the base Compose file without the local override. Terminate HTTPS at Caddy and route /api/* to FastAPI with /api stripped, preserving Origin. Route other paths to the frontend. Nginx also supports proxying /api/ to backend:8000 on the Compose network. Keep internal ports private. Allow only trusted proxy addresses in Uvicorn’s FORWARDED_ALLOW_IPS when forwarding client IPs. Without a trusted forwarded address, clients share the proxy’s IP quota. Never trust arbitrary forwarded headers.

State changes require the configured Origin and the X-NYC311-CSRF header with value 1. The API restricts credentialed cross-origin requests to its explicit allowlist. PostgreSQL counts login attempts by normalized email (10 per five minutes) and limits login, password changes, invitation creation and redemption, reset issuance and redemption to 40 attempts per route and client address per five minutes. Sessions and links use random opaque credentials. The server stores SHA-256 digests and Argon2id password hashes.

## Direct development and tests

For a separate local Python environment use Python 3.11 or 3.12. Export DATABASE_URL and APP_BASE_URL before running the API, migration or interactive bootstrap. Do not pass passwords as command arguments.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt -r backend/requirements-test.txt
python -m alembic -c backend/alembic.ini upgrade head
python -m backend.bootstrap
python -m uvicorn backend.app:app --port 8001 --no-access-log
```

For tests, export TEST_DATABASE_URL with a PostgreSQL test server URL and permission to create databases. Use a dedicated test server. Both suites create randomly named temporary databases and drop them when finished. Leave ports 5173 and 58439 free. The browser runner generates its own temporary administrator and exercises the real FastAPI service.

```bash
source .venv/bin/activate
(cd frontend && npm ci && npx playwright install chromium && npm run build && npm audit)
python -m pytest backend/tests -q
python -m backend.tests.browser
pip-audit
```
