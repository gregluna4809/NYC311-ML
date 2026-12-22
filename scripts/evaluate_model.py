import json
import os
from datetime import datetime, timezone
from math import sqrt
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, log_loss, precision_recall_fscore_support
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder

from save_enhanced_model import (
    BASE_FEATURE_COLUMNS,
    FEATURE_COLUMNS,
    INPUT_PATH,
    TARGET_COLUMN,
    add_time_features,
    make_one_hot_encoder,
    make_xgboost_classifier,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
TEST_MONTHS = 2
EMBARGO_DAYS = 7
MIN_GROUP_RECORDS = 100
TOP_COMPLAINT_TYPES = 20
CALIBRATION_BINS = 10
OUTPUT_PATH = PROJECT_ROOT / "models" / "metrics.json"


def load_data():
    data = pd.read_json(INPUT_PATH)
    required = BASE_FEATURE_COLUMNS + ["created_date", TARGET_COLUMN, "instant_close"]
    missing = [key for key in required if key not in data]
    if missing:
        hint = ". Rerun Phase 2 clean_dataset.py" if "instant_close" in missing else ""
        raise SystemExit(f"Missing required columns: {', '.join(missing)}{hint}")
    data = add_time_features(data).dropna(subset=FEATURE_COLUMNS + [TARGET_COLUMN]).copy()
    if data.empty:
        raise SystemExit("No complete records available.")
    data["created_date"] = pd.to_datetime(data["created_date"])
    encoder = LabelEncoder()
    data["target"] = encoder.fit_transform(data[TARGET_COLUMN].astype(str))
    return data, encoder.classes_.tolist()


def time_split(data):
    dates = data.created_date
    latest = dates.max()
    last = latest.to_period("M")
    if not latest.is_month_end:
        last -= 1
    months = pd.period_range(end=last, periods=TEST_MONTHS, freq="M")
    start = months[0].start_time
    end = last.end_time
    cutoff = start - pd.Timedelta(days=EMBARGO_DAYS)
    train = data[dates < cutoff]
    test = data[dates.between(start, end)]
    split = dict(
        method="time", test_months=months.astype(str).tolist(),
        train_end_exclusive=str(cutoff.date()), embargo_days=EMBARGO_DAYS,
        test_start=str(start.date()), test_end=str(end.date()),
        train_records=len(train), embargo_records=int(((dates >= cutoff) & (dates < start)).sum()),
        test_records=len(test), after_test_records=int((dates > end).sum()),
    )
    return train, test, split


def evaluate(name, train, test, classes, features=FEATURE_COLUMNS, model=None):
    labels = np.arange(len(classes))
    counts = pd.crosstab(train.complaint_type, train.target).reindex(columns=labels, fill_value=0)
    totals = counts.sum()
    missing = [classes[i] for i in labels if totals[i] == 0]
    if missing:
        raise SystemExit(f"{name} missing training categories: {', '.join(missing)}")
    # Columns follow LabelEncoder's alphabetical order, so idxmax resolves ties.
    majority = totals.idxmax()
    lookup = test.complaint_type.map(counts.idxmax(axis=1)).fillna(majority)
    if model is None:
        model = Pipeline([
            ("encoder", make_one_hot_encoder()),
            ("classifier", make_xgboost_classifier(len(classes))),
        ])
        model.fit(train[features].astype(str), train.target)
    x = test[features].astype(str)
    predicted = model.predict(x)
    probabilities = model.predict_proba(x)
    np.testing.assert_allclose(probabilities.sum(axis=1), 1, atol=1e-6, rtol=0)
    scored = test.assign(correct=test.target == predicted, lookup_correct=test.target == lookup,
                         probability=probabilities[np.arange(len(test)), predicted])
    precision, recall, f1, support = precision_recall_fscore_support(
        test.target, predicted, labels=labels, zero_division=0
    )
    variant = dict(
        name=name, train_records=len(train), test_records=len(test),
        accuracy=scored.correct.mean(), majority_baseline_accuracy=(test.target == majority).mean(),
        complaint_type_lookup_accuracy=scored.lookup_correct.mean(),
        macro_f1=f1.mean(), recall=dict(zip(classes, recall)),
    )
    overall = {key: variant[key] for key in MEASURES}
    overall["log_loss"] = log_loss(test.target, probabilities, labels=labels)
    overall["per_category"] = {
        category: dict(precision=precision[i], recall=recall[i], f1=f1[i], support=int(support[i]))
        for i, category in enumerate(classes)
    }
    overall["confusion_matrix"] = dict(
        labels=classes, rows=confusion_matrix(test.target, predicted, labels=labels).tolist()
    )
    return variant, model, scored, overall


def calibration(scored):
    bins = []
    error = 0
    edges = np.arange(CALIBRATION_BINS + 1) / CALIBRATION_BINS
    indices = np.searchsorted(edges[1:-1], scored.probability, side="right")
    for i, lower in enumerate(edges[:-1]):
        rows = scored[indices == i]
        entry = dict(lower=lower, upper=edges[i + 1], records=len(rows),
                     mean_probability=None, accuracy=None)
        if len(rows):
            probability = rows.probability.astype(float).mean()
            accuracy = rows.correct.mean()
            entry.update(mean_probability=probability, accuracy=accuracy)
            error += len(rows) * abs(accuracy - probability)
        bins.append(entry)
    return dict(expected_calibration_error=error / len(scored), bins=bins)


def group_scores(scored, column):
    groups = scored.groupby(column)
    sizes = groups.size().sort_values(ascending=False)
    if column == "complaint_type":
        sizes = sizes.head(TOP_COMPLAINT_TYPES)
    results = []
    for value, n in sizes.items():
        rows = groups.get_group(value)
        p = rows.correct.mean()
        # Wilson score interval at 95%.
        z = 1.959963984540054
        denominator = 1 + z**2 / n
        center = (p + z**2 / (2 * n)) / denominator
        margin = z * sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denominator
        results.append(dict(
            value=value, records=n, accuracy=p, ci_low=center - margin, ci_high=center + margin,
            complaint_type_lookup_accuracy=rows.lookup_correct.mean(),
            most_common_category=rows[TARGET_COLUMN].mode().iloc[0], enough_records=n >= MIN_GROUP_RECORDS,
        ))
    return results


MEASURES = ["accuracy", "majority_baseline_accuracy", "complaint_type_lookup_accuracy", "macro_f1"]
GROUPS = ["borough", "agency", "complaint_type"]


def measure(data, classes):
    train, test, split = time_split(data)
    stratify = data.target if data.target.value_counts().min() >= 2 else None
    random_train, random_test = train_test_split(data, test_size=0.2, random_state=42, stratify=stratify)
    random = evaluate("Random split (old method)", random_train, random_test, classes)[0]
    main, model, scored, overall = evaluate("Time split (main)", train, test, classes)
    without_month = [key for key in FEATURE_COLUMNS if key != "month"]
    filtered_test = test[test.instant_close.eq(False)]
    filtered_train = train[train.instant_close.eq(False)]
    variants = [
        random, main,
        evaluate("Time split, no month", train, test, classes, without_month)[0],
        evaluate("Time split, no instant closures in test", train, filtered_test, classes, model=model)[0],
        evaluate("Time split, no instant closures in training or test", filtered_train, filtered_test, classes)[0],
    ]
    return dict(
        generated_at=datetime.now(timezone.utc).isoformat(), model="Enhanced XGBoost",
        note="Measured on a time split. The saved model is retrained on all cleaned records.",
        features=FEATURE_COLUMNS, categories=classes,
        data=dict(records=len(data), first_created=str(data.created_date.min().date()),
                  last_created=str(data.created_date.max().date())),
        split=split, overall=overall, calibration=calibration(scored),
        groups=dict(min_records=MIN_GROUP_RECORDS, **{key: group_scores(scored, key) for key in GROUPS}),
        variants=variants,
    )


def rounded(value):
    if isinstance(value, dict):
        return {key: rounded(item) for key, item in value.items()}
    if isinstance(value, list):
        return [rounded(item) for item in value]
    if isinstance(value, (float, np.floating)):
        return round(float(value), 4)
    return value


def table(title, headers, rows):
    print(f"### {title}\n")
    for row in [headers, ["---"] * len(headers), *rows]:
        print("| " + " | ".join("—" if v is None else str(v).replace("|", r"\|") for v in row) + " |")
    print()


def print_report(report):
    split = report["split"]
    table("Split", ["Measure", "Value"], [
        ["Latest created date", report["data"]["last_created"]],
        ["Test months", ", ".join(split["test_months"])],
        *[[key, split[key]] for key in ("test_start", "test_end", "train_end_exclusive",
                                        "train_records", "embargo_records", "test_records", "after_test_records")],
    ])
    categories = report["categories"]
    headers = ["Accuracy", "Majority accuracy", "Complaint type lookup accuracy", "Macro F1"]
    table("Variants", ["Variant", "Train", "Test", *headers, *["Recall " + c for c in categories]],
          [[v["name"], v["train_records"], v["test_records"], *[v[k] for k in MEASURES],
            *v["recall"].values()] for v in report["variants"]])
    overall = report["overall"]
    table("Main model", [*headers, "Log loss"], [[*[overall[k] for k in MEASURES], overall["log_loss"]]])
    table("Per category", ["Category", "Precision", "Recall", "F1", "Support"],
          [[key, *row.values()] for key, row in overall["per_category"].items()])
    table("Confusion matrix", ["Actual / predicted", *categories],
          [[key, *row] for key, row in zip(categories, overall["confusion_matrix"]["rows"])])
    cal = report["calibration"]
    table("Calibration", ["Lower", "Upper", "Records", "Mean probability", "Accuracy"],
          [row.values() for row in cal["bins"]])
    print(f"Expected calibration error (ECE): {cal['expected_calibration_error']}\n")
    for key in GROUPS:
        title = key.replace("_", " ")
        table("By " + title, [title.capitalize(), "Records", "Accuracy", "95% Wilson low",
                              "95% Wilson high", headers[2], "Most common category", "Flag"],
              [[row["value"], row["records"], row["accuracy"], row["ci_low"], row["ci_high"],
                row["complaint_type_lookup_accuracy"], row["most_common_category"],
                "" if row["enough_records"] else "too few to judge"] for row in report["groups"][key]])


if __name__ == "__main__":
    report = rounded(measure(*load_data()))
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    temporary = OUTPUT_PATH.with_name(OUTPUT_PATH.name + ".tmp")
    temporary.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    os.replace(temporary, OUTPUT_PATH)
    print_report(report)
