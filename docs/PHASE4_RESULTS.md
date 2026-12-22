# Phase 4 results

## Part A

| Script | Wall time |
| --- | ---: |
| evaluate_model.py | 6.992 s |
| save_enhanced_model.py | 1.305 s |

Temporary files in models/ after both runs = 0.

| Artifact field | Artifact value | metrics.json data field | Value |
| --- | --- | --- | --- |
| trained_at | 2026-12-22T18:42:17.643153+00:00 | — | — |
| training_records | 35826 | records | 35826 |
| first_created | 2025-12-22 | first_created | 2025-12-22 |
| last_created | 2026-12-15 | last_created | 2026-12-15 |

Direct handler results for /model/metrics included the model_artifact above, model_matches_metrics = true, overall.accuracy = 0.755 and overall.complaint_type_lookup_accuracy = 0.7607. Removing metrics.json raised HTTPException 503. Restoring it returned model_matches_metrics = true.

Direct /health and /predict results

```json
{"status":"ok"}
{"predicted_category":"1-3 Days","confidence":0.5697636008262634,"model":"Enhanced XGBoost"}
```

HTTP results from uvicorn on port 8002, run outside the Codex sandbox on a temporary copy of `backend/` and `models/`. The sandbox had blocked local HTTP.

| Request | Status | Result |
| --- | ---: | --- |
| GET /health | 200 | status ok |
| GET /model/metrics | 200 | model_matches_metrics true, accuracy 0.755, lookup 0.7607 |
| GET /model/metrics, metrics.json missing | 503 | Cannot read models/metrics.json. Run scripts/evaluate_model.py. |
| GET /model/metrics, metrics.json restored | 200 | model_matches_metrics true |
| POST /predict | 200 | 1-3 Days, confidence 0.5697636008262634 |

Python compilation and npm run build passed.

## Model accuracy on recent months

Tested on 2026-10 to 2026-11, trained on earlier months

| Method | Accuracy |
| --- | ---: |
| Enhanced XGBoost (this model) | 75.5% |
| Each complaint type's usual outcome | 76.1% |
| Always the most common outcome | 56.1% |

The model is about as accurate as predicting each complaint type's usual outcome (75.5% vs 76.1%).

### Correct by actual outcome

| Actual outcome | Predicted correctly |
| --- | ---: |
| Same Day | 89.3% |
| 1-3 Days | 54.1% |
| 3-7 Days | 5.6% |
| Over 7 Days | 83.5% |

Measured on 6,093 complaints. Updated 12/22/2026.

## Part B

Docker Compose v5.8.0. Run outside the Codex sandbox, which had blocked the Docker socket. Created ignored frontend/.env with `VITE_API_BASE_URL=http://localhost:8001`.

| Step | Result |
| --- | --- |
| 2. docker compose build | passed |
| 3. Dataloader, five steps | exit code 0, 85.2 s |
| 4. Models volume | enhanced_xgboost_pipeline.joblib 882437 bytes, metrics.json 16612 bytes, .tmp files 0 |
| 6. GET /health on 8001 | 200 |
| 6. GET /model/metrics on 8001 | 200 |
| 6. GET /analytics/categories on 8001 | 200 |
| 6. POST /predict on 8001 | 200 |
| 6. Frontend on 8080 | 200 |
| 7. bash -n scripts/refresh_data.sh | passed |
| 8. Local stack | left running, stop with `docker compose down` |

### Artifact in the volume

| Artifact field | Artifact value | metrics.json data field | Value |
| --- | --- | --- | --- |
| trained_at | 2026-12-22T18:49:04.441561+00:00 | — | — |
| training_records | 35833 | records | 35833 |
| first_created | 2025-12-22 | first_created | 2025-12-22 |
| last_created | 2026-12-15 | last_created | 2026-12-15 |

model_matches_metrics = true

### Responses

```json
[{"resolution_category":"Same Day","count":20566},{"resolution_category":"Over 7 Days","count":7542},{"resolution_category":"1-3 Days","count":4429},{"resolution_category":"3-7 Days","count":3296}]
{"predicted_category":"1-3 Days","confidence":0.5321183204650879,"model":"Enhanced XGBoost"}
```

### Row counts during a load

| Run | Queries | Queries during the load | Smallest count | Largest count |
| --- | ---: | ---: | ---: | ---: |
| Every 0.5 s for 60 s | 77 | 5 | 35833 | 35833 |
| Repeat load, 400 queries in one session | 400 | 54 | 35833 | 35833 |

In the repeat run, "during the load" counts only queries made while the replacement transaction held its write lock on the table.

### Numbers before and after the Docker refresh

| Measure | Part A | Part B |
| --- | ---: | ---: |
| Cleaned records | 35826 | 35833 |
| After test records | 1443 | 1450 |
| Random split accuracy | 0.7647 | 0.7643 |
| Time split accuracy | 0.755 | 0.755 |
| Complaint type lookup accuracy | 0.7607 | 0.7607 |
| Majority baseline accuracy | 0.5608 | 0.5608 |
| /predict confidence | 0.5698 | 0.5321 |

## Skipped

None.
