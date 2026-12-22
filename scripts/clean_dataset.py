import json
from collections import Counter, defaultdict
from datetime import datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo


INPUT_PATH = Path(__file__).resolve().parents[1] / "data" / "raw" / "311_sample.json"
OUTPUT_PATH = Path(__file__).resolve().parents[1] / "data" / "processed" / "311_cleaned.json"


def is_missing(value) -> bool:
    return value is None or value == ""


def parse_datetime(value):
    if not isinstance(value, str) or is_missing(value):
        return None

    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def get_resolution_category(resolution_hours: float) -> str:
    if resolution_hours < 24:
        return "Same Day"
    if resolution_hours < 72:
        return "1-3 Days"
    if resolution_hours < 168:
        return "3-7 Days"
    return "Over 7 Days"


def main() -> None:
    try:
        with INPUT_PATH.open("r", encoding="utf-8") as input_file:
            records = json.load(input_file)
    except FileNotFoundError as exc:
        raise SystemExit(f"Input file not found: {INPUT_PATH}") from exc
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid JSON file: {exc}") from exc

    if not isinstance(records, list):
        raise SystemExit("Unexpected file format: expected a list of records.")

    counts_path = INPUT_PATH.with_name("daily_counts.json")
    new_york = ZoneInfo("America/New_York")
    with counts_path.open(encoding="utf-8") as source:
        snapshots = {
            day["date"]: datetime.fromisoformat(day["fetched_at"]).astimezone(new_york).replace(tzinfo=None)
            for day in json.load(source)
        }

    counts = Counter()
    valid = []
    groups = defaultdict(Counter)
    for record in records:
        created = parse_datetime(record.get("created_date")) if isinstance(record, dict) else None
        if created is None:
            counts["missing"] += 1
            continue
        spelling = record.get("complaint_type")
        if isinstance(spelling, str):
            spelling = " ".join(spelling.split())
            groups[spelling.casefold()][spelling] += 1
        valid.append((record, created, spelling))

    canonical = {}
    for key, spellings in groups.items():
        preferred = [name for name in spellings if any(c.islower() for c in name)]
        canonical[key] = min(preferred or spellings, key=lambda name: (-spellings[name], name))

    cleaned_records = []
    category_counts = Counter()
    for record, created_date, spelling in valid:
        if isinstance(spelling, str):
            name = canonical[spelling.casefold()]
            counts["merged"] += name != record["complaint_type"]
            record["complaint_type"] = name

        day = record["created_date"][:10]
        if day not in snapshots:
            raise SystemExit(f"Missing snapshot for {day} in {counts_path}")
        snapshot = snapshots[day]
        if snapshot - created_date < timedelta(hours=168):
            counts["young"] += 1
            continue

        closed_date = parse_datetime(record.get("closed_date"))
        resolution_hours = None
        if closed_date is None:
            counts["open"] += 1
        elif closed_date < created_date:
            counts["negative"] += 1
            continue
        elif closed_date > snapshot:
            counts["future"] += 1
            continue
        else:
            resolution_hours = (closed_date - created_date).total_seconds() / 3600

        cleaned_record = dict(record)
        cleaned_record["created_time_known"] = created_date.time() != time.min
        cleaned_record["resolution_hours"] = resolution_hours
        cleaned_record["is_open"] = closed_date is None
        cleaned_record["instant_close"] = resolution_hours is not None and resolution_hours <= 1 / 60
        counts["instant"] += cleaned_record["instant_close"]
        cleaned_record["resolution_category"] = (
            "Over 7 Days" if resolution_hours is None else get_resolution_category(resolution_hours)
        )

        cleaned_records.append(cleaned_record)
        category_counts[cleaned_record["resolution_category"]] += 1

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_PATH.open("w", encoding="utf-8") as output_file:
        json.dump(cleaned_records, output_file, indent=2)

    print(f"Original record count: {len(records)}")
    print(f"Records removed: {len(records) - len(cleaned_records)}")
    print(f"Cleaned record count: {len(cleaned_records)}")
    print("Category distribution:")
    for category, count in category_counts.items():
        print(f"- {category}: {count}")
    print(f"Dropped missing or unreadable created date: {counts['missing']}")
    print(f"Dropped too new: {counts['young']}")
    print(f"Dropped negative duration: {counts['negative']}")
    print(f"Dropped closed after snapshot: {counts['future']}")
    print(f"Kept open labeled Over 7 Days: {counts['open']}")
    print(f"Kept instant closures flagged: {counts['instant']}")
    print(f"Complaint type values merged: {counts['merged']}")
    for key, spellings in groups.items():
        if len(spellings) > 1:
            originals = ", ".join(f"{name} ({count})" for name, count in spellings.items())
            print(f"{canonical[key]}: {originals}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        import sys
        print(f"[dataloader] FAILED: {e}", file=sys.stderr)
        sys.exit(1)
