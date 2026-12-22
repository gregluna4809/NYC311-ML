"""Print the Phase 0 data measurements as plain-text Markdown tables."""

import json
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd


DATA = Path(__file__).resolve().parents[1] / "data"


def parse_datetime(value):
    if pd.isna(value) or value == "":
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def read_records(path):
    with path.open(encoding="utf-8") as source:
        return pd.DataFrame(json.load(source))


def table(title, headers, rows):
    def line(values):
        cells = [str(value).replace("|", r"\|").replace("\n", " ") for value in values]
        print("| " + " | ".join(cells) + " |")

    print(f"### {title}\n")
    line(headers)
    line(["---"] * len(headers))
    for row in rows:
        line(row)
    print()


def percentage(count, total):
    return f"{100 * count / total:.2f}%" if total else "—"


def clock_time(seconds):
    return str(timedelta(seconds=float(seconds))).zfill(8 if float(seconds).is_integer() else 15)


def distribution(values, limit=None):
    labels = values.fillna("(null or missing)").replace("", "(empty)")
    counts = labels.value_counts()
    return counts.head(limit) if limit is not None else counts


def report_raw(raw):
    created = raw["created_date"].map(parse_datetime)
    closed_values = raw["closed_date"]
    closed = closed_values.map(parse_datetime)
    missing = closed_values.isna() | closed_values.eq("")
    day = created.dt.normalize()
    times = (created - day).dt.total_seconds()
    daily = times.groupby(day).agg(["size", "min", "max"])
    table("A1. Records per day", ("Measurement", "Value"), (
        ("Raw records", len(raw)), ("Distinct days", len(daily)),
        ("Minimum records per day", daily["size"].min()),
        ("Median records per day", daily["size"].median()),
        ("Maximum records per day", daily["size"].max()),
    ))
    table("A2. Daily coverage", ("Measurement", "Value"), (
        ("Median earliest time", clock_time(daily["min"].median())),
        ("Median latest time", clock_time(daily["max"].median())),
        ("95th percentile of latest time", clock_time(daily["max"].quantile(.95))),
        ("Days with a latest record after 01:00", daily["max"].gt(3600).sum()),
    ))
    hours = created.dt.hour.value_counts().reindex(range(24), fill_value=0)
    table("A3. Created hour", ("Hour", "Records", "% of raw"), (
        (f"{hour:02d}", count, percentage(count, len(raw))) for hour, count in hours.items()
    ))
    midnight = times.eq(0)
    table("A4. Created at midnight", ("Records", "% of raw"), (
        (midnight.sum(), percentage(midnight.sum(), len(raw))),
    ))
    table("A4. Top midnight agencies", ("Agency", "Records"),
          distribution(raw.loc[midnight, "agency"], 10).items())
    table("A5. Missing closed date", ("Records", "% of raw"), (
        (missing.sum(), percentage(missing.sum(), len(raw))),
    ))
    table("A5. Missing closed date by status", ("Status", "Records", "% of missing"), (
        (status, count, percentage(count, missing.sum()))
        for status, count in distribution(raw.loc[missing, "status"]).items()
    ))
    months = missing.groupby(created.dt.strftime("%Y-%m")).agg(["sum", "size"])
    table("A6. Missing closed date by created month", ("Month", "Missing", "Records", "% of month"), (
        (month, count, total, percentage(count, total)) for month, count, total in months.itertuples()
    ))
    table("A7. Closed before created", ("Measurement", "Records"), (
        ("Negative durations", closed.lt(created).sum()),
    ))


def report_cleaned(cleaned, raw_count):
    total = len(cleaned)
    table("B1. Record counts", ("Measurement", "Records"), (
        ("Cleaned records", total), ("Removed records", raw_count - total),
    ))
    table("B2. Resolution categories", ("Category", "Records", "% of cleaned"), (
        (category, count, percentage(count, total))
        for category, count in distribution(cleaned["resolution_category"]).items()
    ))
    hours = cleaned["resolution_hours"]
    buckets = (
        ("Exactly 0 hours", hours.eq(0)),
        ("Over 0 and up to 1 minute", hours.gt(0) & hours.le(1 / 60)),
        ("Over 1 minute and up to 1 hour", hours.gt(1 / 60) & hours.le(1)),
        ("Over 1 hour and under 24 hours", hours.gt(1) & hours.lt(24)),
    )
    table("B3. Resolution duration buckets", ("Duration", "Records", "% of cleaned"), (
        (label, mask.sum(), percentage(mask.sum(), total)) for label, mask in buckets
    ))
    for title, column, limit in (
        ("Top agencies", "agency", 10), ("Top complaint types", "complaint_type", 10),
        ("Borough values", "borough", None),
    ):
        table(f"B4. {title}", ("Value", "Records"), distribution(cleaned[column], limit).items())
    months = cleaned["created_date"].map(parse_datetime).dt.strftime("%Y-%m")
    monthly = hours.groupby(months).agg(["mean", "size"])
    table("B5. Monthly resolution time", ("Month", "Average resolution hours", "Records"), (
        (month, f"{average:.2f}", count) for month, average, count in monthly.itertuples()
    ))


def main():
    raw = read_records(DATA / "raw" / "311_sample.json")
    cleaned = read_records(DATA / "processed" / "311_cleaned.json")
    print("## Raw data\n")
    report_raw(raw)
    print("## Cleaned data\n")
    report_cleaned(cleaned, len(raw))


if __name__ == "__main__":
    main()
