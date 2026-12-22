import hashlib
import json
import os
from calendar import monthrange
from datetime import date, datetime, time, timedelta, timezone
from time import sleep
from pathlib import Path
from zoneinfo import ZoneInfo

import requests


ENDPOINT = "https://data.cityofnewyork.us/resource/erm2-nwe9.json"
SELECT_COLUMNS = "unique_key,created_date,closed_date,agency,complaint_type,borough,status"
OUTPUT_PATH = Path(__file__).resolve().parents[1] / "data" / "raw" / "311_sample.json"
TIMEOUT_SECONDS = 120
PAGE_SIZE = 50000
RETRY_WAITS = (5, 15, 45)
SUMMARY_FIELDS = ("date", "total_records", "hourly_counts", "midnight_exact_count", "fetched_at")


def new_york_today(now=None) -> date:
    if now is None:
        now = datetime.now(timezone.utc)
    return now.astimezone(ZoneInfo("America/New_York")).date()


def get_request_headers() -> dict[str, str]:
    app_token = os.getenv("NYC_OPENDATA_APP_TOKEN")
    if not app_token:
        return {}

    return {"X-App-Token": app_token}


def subtract_months(value: date, months: int) -> date:
    year, month_index = divmod(value.year * 12 + value.month - 1 - months, 12)
    month = month_index + 1
    return date(year, month, min(value.day, monthrange(year, month)[1]))


def format_socrata_timestamp(value: date) -> str:
    return datetime.combine(value, time.min).strftime("%Y-%m-%dT%H:%M:%S")


def fetch_page(day, params, headers):
    for wait in (*RETRY_WAITS, None):
        try:
            response = requests.get(ENDPOINT, params=params, headers=headers, timeout=TIMEOUT_SECONDS)
            response.raise_for_status()
            records = response.json()
            if not isinstance(records, list):
                raise ValueError("expected a list of records")
            return records
        except (requests.exceptions.RequestException, ValueError) as exc:
            if wait is None:
                raise SystemExit(f"Download failed for {day.isoformat()}: {exc}") from exc
            sleep(wait)


def fetch_day_records(day: date) -> list[dict]:
    records = []
    params = {
        "$select": SELECT_COLUMNS,
        "$where": (
            f"created_date >= '{format_socrata_timestamp(day)}' "
            f"AND created_date < '{format_socrata_timestamp(day + timedelta(days=1))}'"
        ),
        "$order": "unique_key ASC",
        "$limit": PAGE_SIZE,
        "$offset": 0,
    }
    headers = get_request_headers()
    while True:
        page = fetch_page(day, params, headers)
        records.extend(page)
        if len(page) < PAGE_SIZE:
            return records
        params["$offset"] += PAGE_SIZE


def sample_day(day, sample_size):
    records = fetch_day_records(day)
    hourly_counts = [0] * 24
    midnight_count = 0
    for record in records:
        created = datetime.fromisoformat(record["created_date"])
        hourly_counts[created.hour] += 1
        midnight_count += created.time() == time.min

    records.sort(key=lambda record: hashlib.sha256(str(record["unique_key"]).encode()).digest())
    return {
        "date": day.isoformat(),
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "total_records": len(records),
        "hourly_counts": hourly_counts,
        "midnight_exact_count": midnight_count,
        "sample": records[:sample_size],
    }


def write_json(path, value):
    temporary_path = path.with_suffix(".tmp")
    with temporary_path.open("w", encoding="utf-8") as output:
        json.dump(value, output, indent=2)
    temporary_path.replace(path)


def main() -> None:
    sample_size = int(os.getenv("SAMPLE_PER_DAY", "100"))
    refetch_days = int(os.getenv("REFETCH_DAYS", "30"))
    if sample_size < 0 or refetch_days < 0:
        raise ValueError("SAMPLE_PER_DAY and REFETCH_DAYS must be nonnegative")

    today = new_york_today()
    first_day = subtract_months(today, 12)
    first_refetch_day = today - timedelta(days=refetch_days)
    cache_dir = OUTPUT_PATH.parent / "days"
    cache_dir.mkdir(parents=True, exist_ok=True)
    samples = []
    counts = []

    day = first_day
    while day < today:
        cache_path = cache_dir / f"{day.isoformat()}.json"
        cached = None
        if cache_path.exists() and day < first_refetch_day:
            with cache_path.open(encoding="utf-8") as cache_file:
                cached = json.load(cache_file)
        if cached is None or len(cached["sample"]) < min(sample_size, cached["total_records"]):
            cached = sample_day(day, sample_size)
            write_json(cache_path, cached)
            source = "fetched"
        else:
            source = "cached"
        sample = cached["sample"][:sample_size]
        samples.extend(sample)
        counts.append({field: cached[field] for field in SUMMARY_FIELDS})
        print(f"{day.isoformat()} {source} total={cached['total_records']} sampled={len(sample)}")
        day += timedelta(days=1)

    for cache_path in cache_dir.glob("????-??-??.json"):
        try:
            cached_day = date.fromisoformat(cache_path.stem)
        except ValueError:
            continue
        if cached_day < first_day:
            cache_path.unlink()

    write_json(OUTPUT_PATH, samples)
    write_json(OUTPUT_PATH.parent / "daily_counts.json", counts)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        import sys
        print(f"[dataloader] FAILED: {e}", file=sys.stderr)
        sys.exit(1)
