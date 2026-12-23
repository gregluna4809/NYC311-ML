import json
from contextlib import asynccontextmanager
from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd
from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from . import admin, auth
from .database import engine
from .security import ORIGINS, current

# Run with:
# uvicorn backend.app:app --reload

ROOT_DIR = Path(__file__).resolve().parents[1]

MODEL_PATH = ROOT_DIR / "models" / "enhanced_xgboost_pipeline.joblib"
METRICS_PATH = ROOT_DIR / "models" / "metrics.json"
ENHANCED_FEATURE_COLUMNS = [
    "agency",
    "complaint_type",
    "borough",
    "hour_of_day",
    "day_of_week",
    "month",
    "weekend_flag",
]

prediction_artifact = None
prediction_artifact_error: str | None = None


@asynccontextmanager
async def lifespan(app):
    load_prediction_artifact()
    yield


app = FastAPI(
    lifespan=lifespan,
    title="NYC Civic ML API",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)
protected = APIRouter(dependencies=[Depends(current)])
app.include_router(auth.router)
app.include_router(admin.router)


def failure(status, message):
    return JSONResponse({"detail": message}, status_code=status)


@app.exception_handler(RequestValidationError)
async def invalid_input(request, exc):
    return failure(422, "Check the submitted fields and try again.")


@app.middleware("http")
async def protect(request: Request, call_next):
    # Only credentialed requests from explicitly trusted browser origins may write.
    if request.method not in ("GET", "HEAD", "OPTIONS") and (
        request.headers.get("origin") not in ORIGINS
        or request.headers.get("x-nyc311-csrf") != "1"
    ):
        return failure(403, "Untrusted request. Reload the application and try again.")
    try:
        response = await call_next(request)
    except Exception:
        return failure(500, "Service unavailable. Please try again later.")
    response.headers["Cache-Control"] = "no-store"
    return response


app.add_middleware(
    CORSMiddleware,
    allow_origins=ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-NYC311-CSRF"],
)


class PredictionRequest(BaseModel):
    agency: str
    complaint_type: str
    borough: str
    day_of_week: str
    month: int
    hour_of_day: int
    weekend_flag: bool


def load_prediction_artifact() -> None:
    global prediction_artifact, prediction_artifact_error

    if not MODEL_PATH.exists():
        prediction_artifact = None
        prediction_artifact_error = f"Model file not found: {MODEL_PATH}"
        return

    try:
        prediction_artifact = joblib.load(MODEL_PATH)
        prediction_artifact_error = None
    except Exception as exc:
        prediction_artifact = None
        prediction_artifact_error = f"Failed to load model: {exc}"


def fetch_count_rows(query: str) -> list[dict]:
    try:
        with engine.connect() as connection:
            rows = connection.execute(text(query)).fetchall()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="Analytics unavailable.") from exc

    return [dict(row._mapping) for row in rows]


def fetch_complaint_type_metadata() -> list[dict]:
    try:
        with engine.connect() as connection:
            rows = connection.execute(
                text(
                    """
                    SELECT DISTINCT complaint_type, agency
                    FROM complaints_clean
                    ORDER BY complaint_type, agency;
                    """
                )
            ).fetchall()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="Analytics unavailable.") from exc

    grouped_complaints: dict[str, list[str]] = {}
    for row in rows:
        complaint_type = row._mapping["complaint_type"]
        agency = row._mapping["agency"]
        if complaint_type is None or agency is None:
            continue
        grouped_complaints.setdefault(str(complaint_type), []).append(str(agency))

    return [
        {"complaint_type": complaint_type, "agencies": agencies}
        for complaint_type, agencies in grouped_complaints.items()
    ]


def get_predicted_class_confidence(probabilities, predicted_class) -> float:
    class_probabilities = probabilities[0]
    return float(class_probabilities[int(predicted_class)])


def predict_resolution_category(payload: PredictionRequest) -> dict:
    if prediction_artifact is None:
        raise HTTPException(status_code=500, detail="Prediction unavailable.")

    feature_row = {
        "agency": payload.agency,
        "complaint_type": payload.complaint_type,
        "borough": payload.borough,
        "hour_of_day": payload.hour_of_day,
        "day_of_week": payload.day_of_week,
        "month": payload.month,
        "weekend_flag": payload.weekend_flag,
    }

    try:
        if isinstance(prediction_artifact, dict):
            feature_columns = prediction_artifact.get(
                "feature_columns", ENHANCED_FEATURE_COLUMNS
            )
            input_frame = pd.DataFrame(
                [{column: feature_row[column] for column in feature_columns}]
            )
            label_encoder = prediction_artifact["label_encoder"]

            if "pipeline" in prediction_artifact:
                pipeline = prediction_artifact["pipeline"]
                prediction = pipeline.predict(input_frame.astype(str))
                probabilities = pipeline.predict_proba(input_frame.astype(str))
            else:
                model = prediction_artifact["model"]
                encoder = prediction_artifact["encoder"]
                encoded_features = encoder.transform(input_frame.astype(str))
                prediction = model.predict(encoded_features)
                probabilities = model.predict_proba(encoded_features)

            predicted_class = int(prediction[0])
            return {
                "predicted_category": str(
                    label_encoder.inverse_transform([predicted_class])[0]
                ),
                "confidence": get_predicted_class_confidence(
                    probabilities, predicted_class
                ),
            }

        prediction = prediction_artifact.predict([feature_row])
        probabilities = prediction_artifact.predict_proba([feature_row])
        predicted_class = prediction[0]
        classes = list(getattr(prediction_artifact, "classes_", []))
        if predicted_class in classes:
            confidence = float(probabilities[0][classes.index(predicted_class)])
        else:
            confidence = float(max(probabilities[0]))
        return {
            "predicted_category": str(predicted_class),
            "confidence": confidence,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Prediction unavailable.") from exc


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@protected.post("/predict")
def predict(payload: PredictionRequest) -> dict:
    prediction = predict_resolution_category(payload)
    return {
        "predicted_category": prediction["predicted_category"],
        "confidence": prediction["confidence"],
        "model": "Enhanced XGBoost",
    }


@protected.get("/metadata/complaint-types")
def complaint_type_metadata() -> list[dict]:
    return fetch_complaint_type_metadata()


@protected.get("/analytics/categories")
def analytics_categories() -> list[dict]:
    return fetch_count_rows(
        """
        SELECT resolution_category, COUNT(*) AS count
        FROM complaints_clean
        GROUP BY resolution_category
        ORDER BY count DESC;
        """
    )


@protected.get("/analytics/boroughs")
def analytics_boroughs() -> list[dict]:
    return fetch_count_rows(
        """
        SELECT borough, COUNT(*) AS count
        FROM complaints_clean
        GROUP BY borough
        ORDER BY count DESC;
        """
    )


@protected.get("/analytics/agencies")
def analytics_agencies() -> list[dict]:
    return fetch_count_rows(
        """
        SELECT agency, COUNT(*) AS count
        FROM complaints_clean
        GROUP BY agency
        ORDER BY count DESC;
        """
    )


@protected.get("/analytics/top-complaints")
def analytics_top_complaints() -> list[dict]:
    return fetch_count_rows(
        """
        SELECT complaint_type, COUNT(*) AS count
        FROM complaints_clean
        GROUP BY complaint_type
        ORDER BY count DESC
        LIMIT 10;
        """
    )


@protected.get("/analytics/trends/volume")
def analytics_trends_volume() -> list[dict]:
    return fetch_count_rows(
        """
        SELECT
            TO_CHAR(DATE_TRUNC('month', created_date), 'YYYY-MM') AS month,
            COUNT(*) AS count
        FROM complaints_clean
        WHERE created_date IS NOT NULL
        GROUP BY DATE_TRUNC('month', created_date)
        ORDER BY DATE_TRUNC('month', created_date);
        """
    )


@protected.get("/analytics/trends/resolution")
def analytics_trends_resolution() -> list[dict]:
    return fetch_count_rows(
        """
        SELECT
            TO_CHAR(DATE_TRUNC('month', created_date), 'YYYY-MM') AS month,
            ROUND(100.0 * COUNT(*) FILTER (
                WHERE is_open IS NOT TRUE AND resolution_hours < 168
            ) / COUNT(*), 1) AS closed_within_7_days_pct,
            COUNT(*) AS records
        FROM complaints_clean
        WHERE created_date IS NOT NULL
        GROUP BY DATE_TRUNC('month', created_date)
        ORDER BY DATE_TRUNC('month', created_date);
        """
    )


@lru_cache(maxsize=1)
def read_metrics(modified_ns: int) -> dict:
    return json.loads(METRICS_PATH.read_text(encoding="utf-8"))


@protected.get("/model/metrics")
def model_metrics() -> dict:
    try:
        metrics = read_metrics(METRICS_PATH.stat().st_mtime_ns)
    except (OSError, ValueError) as exc:
        raise HTTPException(
            status_code=503,
            detail="Model measurements unavailable.",
        ) from exc

    keys = ("trained_at", "training_records", "first_created", "last_created")
    artifact = matches = None
    if isinstance(prediction_artifact, dict) and all(
        key in prediction_artifact for key in keys
    ):
        artifact = {key: prediction_artifact[key] for key in keys}
        matches = (
            artifact["training_records"] == metrics["data"]["records"]
            and artifact["last_created"] == metrics["data"]["last_created"]
        )
    return {**metrics, "model_artifact": artifact, "model_matches_metrics": matches}


app.include_router(protected)
