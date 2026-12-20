"""Reconcile the August 2026 time-areas.dax export with the public extracts."""
import csv
import math
from pathlib import Path
import statistics
import sys

DATA = Path(__file__).resolve().parents[2] / "data" / "processed"


def series(file, column):
    result = {}
    with (DATA / file).open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            year, month, _ = map(int, row["Date"].split("-"))
            offset = (2026 - year) * 12 + 8 - month
            if 0 <= offset <= 60 and row[column]:
                result.setdefault(row["AreaCode"], {})[offset] = float(row[column])
    return result


def expected(prices, volumes, code):
    hpi = prices.get(code, {})
    sales = volumes.get(code, {})

    def ratio(a, b):
        if a is not None and b and b > 0:
            return a / b - 1

    def growth(n):
        if hpi.get(0, 0) > 0:
            return ratio(hpi[0], hpi.get(n))

    def total(start):
        if 0 in sales and all(i in sales for i in range(start, start + 12)):
            return sum(sales[i] for i in range(start, start + 12))

    annual = growth(12)
    uk = prices["K02000001"]
    benchmark = ratio(uk.get(0), uk.get(12))
    gap = 100 * (annual - benchmark) if None not in (annual, benchmark) else None
    five = growth(60)
    cagr = (1 + five) ** 0.2 - 1 if five is not None else None
    volatility = None
    if all(hpi.get(i, 0) > 0 for i in range(37)):
        volatility = statistics.pstdev(hpi[i] / hpi[i + 1] - 1 for i in range(36))
    now, prior = total(0), total(12)
    return growth(1), annual, cagr, gap, now, prior, ratio(now, prior), volatility


def reconcile(path):
    prices = series("house_prices.csv", "Index")
    volumes = series("sales_volumes.csv", "SalesVolume")
    with (DATA.parent / "lookups/geography.csv").open(encoding="utf-8-sig") as source:
        remaining = {row["AreaCode"] for row in csv.DictReader(source)}
    count = 0
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.reader(source):
            if not row or "Area code" in row[0]:
                continue
            code, _, *values = row
            remaining.remove(code)
            for i, (raw, target) in enumerate(zip(values, expected(prices, volumes, code), strict=True)):
                value = float(raw) if raw.strip() else None
                if value != target and (None in (value, target) or not math.isclose(value, target, abs_tol=1e-9)):
                    raise ValueError((code, i, value, target))
                count += 1
    if remaining:
        raise ValueError(f"Missing areas {remaining}")
    print(f"{count} matching values including blanks")


if __name__ == "__main__":
    reconcile(Path(sys.argv[1]))
