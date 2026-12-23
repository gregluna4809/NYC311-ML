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

Use the default same-origin `/api` prefix. Vite proxies to the local API on port 8001. The container uses Nginx. See [authentication setup](../docs/AUTHENTICATION.md) for cookie settings, CORS, proxy configuration and the real browser integration suite.
