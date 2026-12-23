# NYC311-ML

**Understand how New York responds.**

A full-stack analytics application for exploring NYC 311 service requests, comparing complaint patterns, and predicting complaint closure categories with machine learning.

Built by **Gregory Luna** using Python, FastAPI, PostgreSQL, React, TypeScript, and XGBoost. Deployed on DigitalOcean with Docker and HTTPS through Caddy.

**[Open the application](https://nyc311.pulse-forge.com/login)** · **[Authentication guide](docs/AUTHENTICATION.md)** · **[Data rules](docs/DATA_RULES.md)**

> Access is invitation-only. There is no public signup or shared demo account. The source code and project documentation are available here for review.

## Why I built it

I wanted to take a machine learning project beyond a notebook and build an application people could actually use. NYC 311 data offered a practical problem: understanding service-request patterns and estimating how long complaints might take to close.

The project brings together data ingestion, cleaning, SQL analytics, model evaluation, API development, frontend design, authentication, and deployment. It also makes the limits of the data and predictions visible to users.

## Explore the application

| Page | What it does |
| --- | --- |
| **Overview** | Summarizes the complaint sample, monthly sampled volume, and the share closed within seven days. |
| **Explore** | Compares boroughs, agencies, complaint types, and closure categories using charts and tables. |
| **Predictions** | Estimates a closure category from complaint type, agency, borough, and time-related inputs. |
| **Model & Data** | Shows measured model performance, baseline comparisons, evaluation periods, and sampling methodology. |
| **Account** | Lets signed-in users manage their password. |
| **Users** | Gives administrators tools to invite users, manage roles and access, and issue recovery links. |

The interface includes persistent navigation, a responsive mobile menu, independent loading and error states, and a redesigned sign-in page with an original NYC-inspired skyline illustration.

## Machine learning

The prediction service uses an enhanced XGBoost model to assign one of four categories:

| Category | Recorded elapsed time |
| --- | --- |
| Same Day | Less than 24 hours |
| 1–3 Days | At least 24 hours and less than 72 hours |
| 3–7 Days | At least 72 hours and less than 168 hours |
| Over 7 Days | At least 168 hours, including retained complaints still open at their snapshot |

The application displays the predicted category and its model probability. These are estimates, not service guarantees. A recorded closure is also not proof that the underlying issue was resolved to the resident’s satisfaction.

Evaluation uses later months for testing and earlier months for training. The Model & Data page compares measured accuracy with two baselines: always predicting the most common outcome, and predicting each complaint type’s usual outcome. It also shows per-category results and warns when the served model and measurement metadata do not match.

Performance is read from generated metrics rather than a fixed accuracy claim in this README. See the [Phase 3 results](docs/PHASE3_RESULTS.md) and [Phase 4 results](docs/PHASE4_RESULTS.md) for implementation details.

## Understanding the data

The application uses a capped daily sample from NYC Open Data over a rolling 12-month window. It does **not** contain every NYC 311 request.

- Counts and volume charts describe the loaded sample, not complete citywide totals.
- Outcomes reflect the snapshot at which records were fetched; open records are not a live backlog.
- Complaints younger than seven days at their snapshot are excluded, including early closures, to avoid favoring fast outcomes.
- Missing closure dates are treated as open. Retained open complaints have reached the seven-day cutoff.
- Invalid dates and negative durations are removed. Instant closures are retained and flagged.
- Complaint-type capitalization and whitespace are normalized.
- Time handling follows America/New_York.

See [Data rules](docs/DATA_RULES.md) for the exact definitions. Agency and borough comparisons should be interpreted alongside their sample sizes and complaint mix.

## Architecture

| Layer | Technology and responsibility |
| --- | --- |
| Data pipeline | Python downloads, cleans, evaluates, trains, and loads the complaint sample. |
| Storage | PostgreSQL stores complaint data and a separate identity schema. |
| Machine learning | XGBoost and scikit-learn support training, evaluation, and predictions. |
| API | FastAPI and SQLAlchemy serve authenticated analytics and predictions. |
| Frontend | React, TypeScript, Vite, React Router, and Recharts provide the interface. |
| Access | PostgreSQL-backed sessions, Argon2id password hashing, invitations, and role checks. |
| Deployment | Docker Compose, Nginx, Caddy, and DigitalOcean. |

The frontend communicates with the API through the same-origin `/api` prefix. Nginx supports direct navigation and refreshes on application routes. Production HTTPS terminates at Caddy.

## Accounts and access

An **Analyst** can use the analytics pages, predictions, and their account page. An **Admin** can also manage users and invitations.

Authentication includes server-side sessions, HttpOnly cookies, Secure cookies in production, CSRF protection, persistent rate limiting, and backend authorization. Invitations and recovery links expire and can be used only once. Administrators copy and deliver these links privately; the application does not send email.

The first administrator is created through an interactive bootstrap command. Subsequent users join through invitations. Complaint refreshes do not erase identity records.

## Run locally with Docker

These commands use Bash and work in WSL. Install Git and a recent Docker Compose version supporting `!override` in Compose files. Docker must be accessible from your terminal.

### 1. Clone and configure

```bash
git clone https://github.com/gregluna4809/NYC311-ML.git
cd NYC311-ML
cp .env.example .env
```

Edit `.env` before starting a fresh database. Set your own URL-safe PostgreSQL credentials and use `APP_BASE_URL=http://localhost:8080`. Set `NYC_OPENDATA_APP_TOKEN` to your token, or leave it empty. Do not leave the example token text as a real value.

For an existing installation, keep the existing `.env` and database credentials. Changing environment values does not change the password in an initialized PostgreSQL volume.

### 2. Build and initialize

```bash
export APP_BASE_URL=http://localhost:8080
docker compose build backend frontend dataloader
docker compose up -d --wait postgres

# Fresh installation only: download data and create model artifacts.
docker compose run --rm --no-deps dataloader

# Apply identity migrations.
docker compose run --rm --no-deps backend \
  python -m alembic -c backend/alembic.ini upgrade head

# First account only: prompts privately for administrator credentials.
docker compose run --rm --no-deps backend python -m backend.bootstrap

docker compose up -d --no-deps backend frontend
```

Open **http://localhost:8080/login**. Use the same hostname as `APP_BASE_URL`. The bootstrap password must contain 12–256 characters. Skip bootstrap when accounts already exist, and skip the initial dataloader step when upgrading an installation with populated data and model volumes.

For recovery, configuration, development proxies, and production setup, see [Authentication guide](docs/AUTHENTICATION.md).

## Data refresh

The one-shot dataloader runs:

```text
download_sample.py → clean_dataset.py → evaluate_model.py
→ save_enhanced_model.py → load_to_postgres.py
```

The workflow evaluates and retrains the model and atomically replaces the loaded complaint sample. It is a full sampled reload, not an incremental historical archive.

```bash
docker compose run --rm dataloader
```

Production schedules refreshes through cron. Deployment-specific model reload and service lifecycle procedures should be verified when operating the refresh workflow.

## Testing

Frontend checks:

```bash
cd frontend
npm ci
npx playwright install chromium
npm run build
npm test
```

Backend integration tests use PostgreSQL. The real authentication browser suite runs against FastAPI with isolated test accounts and databases. Follow the [test setup instructions](docs/AUTHENTICATION.md#direct-development-and-tests) before running them.

Release validation has covered authentication, invitation redemption, authorization, password recovery, concurrent account operations, data preservation during migrations, predictions, responsive layouts, and direct-route refreshes.

## Project layout

```text
backend/       FastAPI, authentication, migrations, and integration tests
frontend/      React application, styles, and browser tests
scripts/       Data ingestion, cleaning, training, evaluation, and refresh
db/            Complaint database schema
docs/          Architecture, data rules, authentication, and phase reports
data/          Local data directories; Compose uses persistent volumes
models/        Model artifact directory; Compose uses a persistent volume
```

## Planned improvements

- Shared date, borough, agency, and complaint-type filters.
- Searchable complaint records with detail views.
- Chart-to-record drill-down.
- Saved analyses and prediction history.
- Dedicated borough and agency comparison pages.

These are planned features, not current functionality.

## Author

**Gregory Luna** — [GitHub](https://github.com/gregluna4809)

NYC311-ML is an independent portfolio project using NYC Open Data. It is not affiliated with, endorsed by, or operated by the City of New York.
