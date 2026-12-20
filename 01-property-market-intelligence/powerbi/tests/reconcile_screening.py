"""Rebuild GB screening from public extracts and compare a screening-areas.dax export."""
import csv
from datetime import date
from math import isfinite
from pathlib import Path
from statistics import pstdev
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[2]


def rows(name):
    with (ROOT / "data" / f"{name}.csv").open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def thin_market(total, threshold):
    return total < threshold


def factors(index, sales, prices, pay):
    if len(index) != 61 or min(index) <= 0 or len(sales) != 24 or sum(sales[12:]) <= 0:
        return None
    if not pay or pay <= 0 or len(prices) != 12 or min(prices) <= 0:
        return None
    values = (
        (index[0] / index[60]) ** 0.2 - 1,
        sum(prices) / 12 / pay,
        sum(sales[:12]) / sum(sales[12:]) - 1,
        pstdev(index[i] / index[i + 1] - 1 for i in range(36)),
        index[0] / index[12] - 1,
    )
    return values if all(map(isfinite, values)) else None


def reference(factor_values=None):
    settings = tomllib.loads((ROOT / "python/settings.toml").read_text(encoding="utf8"))
    threshold = settings["screening"]["warn_below_annual_sales"]
    areas = {r["AreaCode"] for r in rows("lookups/geography") if r["ScreeningArea"] == "True"}
    snapshot = list(rows("metadata/data_quality"))
    quality = {r["AreaCode"]: r for r in snapshot}
    if areas != set(quality) or len(snapshot) != len(areas):
        raise ValueError("Snapshot membership mismatch")
    (cutoff,) = {date.fromisoformat(r["SalesThrough"]) for r in snapshot}
    (year,) = {int(r["PayYear"]) for r in snapshot}
    earnings = list(rows("processed/earnings"))
    if year != max(int(r["Year"]) for r in earnings if int(r["Year"]) <= cutoff.year - (cutoff.month < 12)):
        raise ValueError("Incorrect pay edition")
    pay = {r["AreaCode"]: float(r["MedianPayGBP"]) for r in earnings
           if int(r["Year"]) == year and r["MedianPayGBP"]}
    series = {}
    for name in ("house_prices", "sales_volumes"):
        table = series[name] = {code: {} for code in areas}
        for row in rows("processed/" + name):
            code = row["AreaCode"]
            if code not in areas:
                continue
            at = date.fromisoformat(row["Date"])
            offset = 12 * (cutoff.year - at.year) + cutoff.month - at.month
            if offset in table[code]:
                raise ValueError((code, at, "duplicate month"))
            table[code][offset] = row

    for code in sorted(areas):
        hpi = series["house_prices"][code]
        volume = series["sales_volumes"][code]
        def price(i):
            return hpi.get(i, {}).get("AveragePrice")

        index = [float(hpi[i]["Index"]) for i in range(61)
                 if price(i) and float(price(i)) > 0 and hpi[i]["Index"]]
        sales = [int(volume[i]["SalesVolume"]) for i in range(24) if volume.get(i, {}).get("SalesVolume")]
        annual = [float(r["AveragePrice"]) for r in hpi.values()
                  if r["Date"].startswith(str(year)) and r["AveragePrice"]]
        warning = thin_market(sum(sales[:12]), threshold)
        if warning != (quality[code]["ThinMarket"] == "True"):
            raise ValueError((code, "incorrect warning"))
        reason = ""
        if len(index) != 61 or min(index) <= 0:
            reason = "Incomplete price or index history"
        elif len(sales) != 24:
            reason = "Incomplete sales history"
        elif pay.get(code, 0) <= 0:
            reason = "Missing pay"
        elif sum(sales[12:]) <= 0:
            reason = "Missing sales change"
        elif len(annual) != 12 or min(annual) <= 0:
            reason = "Missing affordability"
        values = factors(index, sales, annual, pay.get(code))
        eligible = values is not None
        if eligible and factor_values is not None:
            factor_values[code] = values
        if eligible != (not reason):
            raise ValueError((code, "unexpected factor result"))
        yield code, (cutoff - date(1899, 12, 30)).days, warning, reason, eligible, eligible and not warning, price(0)


def reconcile(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        actual = [r for r in csv.reader(stream) if r and "Area code" not in r[0]]
    expected = list(reference())
    for row, target in zip(sorted(actual), expected, strict=True):
        if [s.casefold() for s in row] != [str(s).casefold() for s in target]:
            raise ValueError((row, target))
    print(len(expected), "areas matched,", sum(r[4] for r in expected), "eligible,",
          sum(r[5] for r in expected), "excluding thin markets")


if __name__ == "__main__":
    reconcile(Path(sys.argv[1]))
