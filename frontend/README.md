# NYC Civic ML Frontend

The frontend is a React, TypeScript, and Vite dashboard for NYC311-ML.

* **Overview** shows sampled complaint counts and monthly seven-day closure rates.
* **Explore** compares boroughs, agencies, resolution categories and top complaint types in charts or tables.
* **Predictions** submits complaint details to FastAPI.
* **Model & Data** explains sampling and shows measured performance against baselines.

Nginx serves the app shell for direct links to each page. React Router handles navigation.

## Local checks

Run `npm ci`, `npm run build`, `npx playwright install chromium` and `npm test` from this directory.
Tests mock API responses and start Vite on port 5173. To check an already running frontend container instead, use `TEST_URL=http://localhost:8080 npm test`.

All dashboard data is loaded from the FastAPI backend. Analytics and trend data are not hardcoded in the frontend.

## Environment

Local development uses `frontend/.env`:

```ini
VITE_API_BASE_URL=http://localhost:8001
```

For production deployments, set:

```ini
VITE_API_BASE_URL=https://nyc311.pulse-forge.com/api
```

In production, the frontend and backend containers run behind the shared external
Caddy reverse proxy on the Docker `edge` network. Do not publish the app
container ports directly to the host; Caddy should route public traffic to the
containers over `edge`.
