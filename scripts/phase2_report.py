"""Print Phase 2 measurements from the cleaned sample."""

from decimal import Decimal, ROUND_HALF_UP

from baseline_report import DATA, percentage, read_records, table


def monthly_rows(cleaned):
    for month, rows in cleaned.groupby(cleaned["created_date"].str[:7]):
        closed = rows.loc[~rows["is_open"], "resolution_hours"]
        average = f"{closed.mean():.2f}" if len(closed) else "—"
        share = Decimal(100 * int(closed.lt(168).sum())) / len(rows)
        rounded = share.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        yield month, len(rows), rows["is_open"].sum(), average, f"{rounded}%"


def main():
    cleaned = read_records(DATA / "processed" / "311_cleaned.json")
    table("Monthly trend", ("Month", "Records", "Open", "Average closed hours", "% closed within 7 days"),
          monthly_rows(cleaned))

    for column, label in (("agency", "Agency"), ("complaint_type", "Complaint type")):
        groups = cleaned.groupby(column)["instant_close"].agg(["sum", "size"])
        table(f"Instant closures by {label.lower()}", (label, "Instant closures", "% of group"), (
            (name, count, percentage(count, total))
            for name, count, total in groups.nlargest(10, "sum").itertuples()
        ))

    categories = cleaned.groupby("resolution_category")["is_open"].agg(["size", "sum"])
    table("Categories", ("Category", "Records", "% of cleaned", "Open"), (
        (name, count, percentage(count, len(cleaned)), opened)
        for name, count, opened in categories.itertuples()
    ))


if __name__ == "__main__":
    main()
