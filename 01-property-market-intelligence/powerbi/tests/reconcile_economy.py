"""Compare economy-areas.dax with the August 2026 public extracts."""
import csv
from datetime import date
from math import isclose
from pathlib import Path
import sys

DATA = Path(__file__).resolve().parents[2] / "data"


def records(name):
    with (DATA / f"{name}.csv").open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def load_inputs():
    prices = {}
    rents = {}
    for row in records("processed/house_prices"):
        if row["Date"].startswith("2025-") or row["Date"] == "2026-08-01":
            prices.setdefault(row["AreaCode"], {})[row["Date"]] = row
    for row in records("processed/rental_prices"):
        if row["Date"] in {"2025-08-01", "2026-08-01"}:
            rents.setdefault(row["AreaCode"], {})[row["Date"]] = row
    pay = {r["AreaCode"]: float(r["MedianPayGBP"]) for r in records("processed/earnings")
           if r["Year"] == "2025" and r["MedianPayGBP"]}
    cpi = {r["Date"]: float(r["CPI"]) for r in records("processed/inflation")}
    rate = next(float(r["bank_rate_pct"]) / 100 for r in records("processed/interest_rates")
                if r["Date"] == "2026-08-01")
    decisions = [(r["effective_date"], float(r["bank_rate_pct"]))
                 for r in records("processed/bank_rate_changes") if r["effective_date"] < "2026-09"]
    decisions.sort()
    change = decisions[-1][1] - decisions[-2][1] if decisions[-1][0].startswith("2026-08") else None
    return prices, rents, pay, cpi, rate, change


def number(row, field):
    return float(row[field]) if row.get(field) else None


def expected(area, inputs):
    prices, rents, pay, cpi, rate, decision = inputs
    local = prices.get(area, {})
    current = local.get("2026-08-01", {})
    price = number(current, "AveragePrice")
    budget = 180000
    if not price:
        return [budget, *([None] * 7), rate, decision, *([None] * 4)]
    annual = [number(local.get(f"2025-{month:02}-01", {}), "AveragePrice") for month in range(1, 13)]
    mean = round(sum(annual) / 12, 4) if None not in annual else None
    salary = pay.get(area)
    multiple = mean / salary if salary and mean else None
    inflation = cpi["2026-08-01"] / cpi["2025-08-01"] - 1
    old_index = number(local.get("2025-08-01", {}), "Index")
    index = number(current, "Index")
    real = index / old_index / (1 + inflation) - 1 if index and old_index else None
    rental = rents.get(area, {})
    latest = rental.get("2026-08-01", {})
    rent = number(latest, "MonthlyRentGBP")
    base = number(rental.get("2025-08-01", {}), "RentIndex")
    end = number(latest, "RentIndex")
    matched = (date(2026, 8, 1) - date(1899, 12, 30)).days if rent is not None else None
    gross = rent * 12 / price if matched else None
    growth = end / base - 1 if matched and base and end else None
    return [budget, budget - price, 2025, salary, mean, multiple, inflation, real,
            rate, decision, matched, rent, gross, growth]


def reconcile(path):
    inputs = load_inputs()
    remaining = {r["AreaCode"] for r in records("lookups/geography")}
    count = 0
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.reader(source):
            if not row or "Area code" in row[0]:
                continue
            area, _, *values = row
            remaining.remove(area)
            for i, (raw, target) in enumerate(zip(values, expected(area, inputs), strict=True), 1):
                value = float(raw) if raw.strip() else None
                if value != target and (None in (value, target) or not isclose(
                        value, target, rel_tol=1e-12, abs_tol=1e-8)):
                    raise ValueError((area, f"E{i:02}", value, target))
                count += 1
    if remaining:
        raise ValueError(f"Missing areas {remaining}")
    print(f"{count} matching values including blanks")


if __name__ == "__main__":
    reconcile(Path(sys.argv[1]))
