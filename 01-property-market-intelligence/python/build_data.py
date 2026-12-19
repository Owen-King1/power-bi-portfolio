"""Build a validated Power BI import bundle. Local inputs only, no network access."""
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from fetch_ons import CACHE
from ons_tables import earnings, geography, inflation, rents
from property_config import DATA, RAW, STAGING, load_settings

KEY = ["Date", "AreaCode"]
UK = "K02000001"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def checked(path, expected):
    if digest(path) != expected:
        raise ValueError(f"Input checksum mismatch: {path.name}")
    return path


def validate(frame, keys, positive=()):
    if frame.empty or frame[keys].isna().any().any() or frame.duplicated(keys).any():
        raise ValueError(f"Missing or duplicate keys {keys}")
    for column in positive:
        values = pd.to_numeric(frame[column].dropna(), errors="raise")
        if values.empty or not ((values > 0) & (values < float("inf"))).all():
            raise ValueError(f"Invalid values in {column}")


def calendar_check(frame, start):
    expected = pd.date_range(start, frame.Date.max(), freq="MS").strftime("%Y-%m-%d")
    if sorted(frame.Date) != list(expected) or not len(expected):
        raise ValueError("Missing monthly observations")


def housing(raw, start):
    data = raw.copy()
    data.Date = pd.to_datetime(data.Date, format="%d/%m/%Y").dt.strftime("%Y-%m-%d")
    data = data[data.Date >= start].sort_values(KEY)
    validate(data, KEY, ["AveragePrice", "Index"])
    ni = data.AreaCode.str.startswith("N")
    # Retain one price observation per completed NI quarter. Do not infer NI sales totals.
    data = data[~ni | data.Date.str[5:7].isin(["03", "06", "09", "12"])]
    prices = data[KEY + ["AveragePrice", "Index", "IndexSA", "AveragePriceSA", "1m%Change", "12m%Change"]].copy()
    prices.loc[prices.AreaCode.str.startswith("N"), "1m%Change"] = None
    prices = prices.rename(columns={"1m%Change": "MonthlyChangePct", "12m%Change": "AnnualChangePct"})
    output = {"house_prices": prices}
    def sales(cols):
        part = data.loc[~data.AreaCode.str.startswith("N"), KEY + cols].dropna(subset=cols, how="all")
        for col in cols:
            part[col] = part[col].astype("Int64")
            if (part[col] < 0).any():
                raise ValueError(f"Negative {col}")
        return part
    output["sales_volumes"] = sales(["SalesVolume"])
    for name, groups in {"property_prices": ["Detached", "SemiDetached", "Terraced", "Flat"],
                         "buyer_types": ["FTB", "FOO"], "purchase_methods": ["Cash", "Mortgage"],
                         "property_conditions": ["New", "Old"]}.items():
        cols = [g + suffix for g in groups for suffix in ("Price", "Index")]
        if name in ("purchase_methods", "property_conditions"):
            cols += [g + "SalesVolume" for g in groups]
            part = data[KEY + cols].copy()
            for col in cols[-2:]:
                part.loc[part.AreaCode.str.startswith("N"), col] = None
                part[col] = part[col].astype("Int64")
                if (part[col] < 0).any():
                    raise ValueError("Negative segmented sales")
        else:
            part = data[KEY + cols]
        output[name] = part.dropna(subset=cols, how="all")
    return output


def screening(frames, geo, config):
    areas = geo.loc[geo.ScreeningArea, "AreaCode"]
    sales = frames["sales_volumes"]
    end = sales.loc[sales.AreaCode == UK, "Date"].max()
    months = pd.date_range(end=end, periods=24, freq="MS").strftime("%Y-%m-%d")
    pivot = sales.pivot(index="AreaCode", columns="Date", values="SalesVolume").reindex(
        index=areas, columns=months)
    year = int(end[:4]) - (end[5:7] != "12")
    pay = frames["earnings"]
    annual = pay[pay.Year == year].set_index("AreaCode").reindex(areas)
    prices = frames["house_prices"].pivot(index="AreaCode", columns="Date", values="Index")
    history = pd.date_range(end=end, periods=61, freq="MS").strftime("%Y-%m-%d")
    report = annual[["MedianPayGBP", "CVPct"]].copy()
    report["PayYear"] = year
    report["SalesThrough"] = end
    report["SalesMonths"] = pivot.count(axis=1)
    report["Sales12M"] = pivot.iloc[:, -12:].sum(axis=1, min_count=12)
    report["ThinMarket"] = report.Sales12M < config["warn_below_annual_sales"]
    report["PriceMonths"] = prices.reindex(index=areas, columns=history).count(axis=1)
    report["MissingPay"] = report.MedianPayGBP.isna()
    return report.reset_index()


def assemble():
    cfg = load_settings()
    start = cfg["report"]["start_date"].isoformat()
    records = json.loads((CACHE / "sources.json").read_text())
    files = {k: checked(CACHE / r["sha256"], r["sha256"]) for k, r in records.items()}
    hpi = json.loads((RAW / "hpi/latest.json").read_text())
    bank = json.loads((RAW / "bank_rate/latest.json").read_text())
    raw = pd.read_csv(checked(RAW / "hpi" / hpi["file"], hpi["sha256"]), low_memory=False)
    geo, topo = geography(raw, files, cfg["screening"]["area_prefixes"])
    codes = set(geo.AreaCode)
    frames = housing(raw, start)
    for file, name in [("monthly.csv", "interest_rates"), ("changes.csv", "bank_rate_changes")]:
        path = RAW / "bank_rate" / bank["folder"] / file
        frames[name] = pd.read_csv(checked(path, bank["sha256"][file])).rename(columns={"month_start":"Date"})
    frames["inflation"] = inflation(files["cpi"], start)
    frames["earnings"] = earnings(files, records, codes)
    frames["rental_prices"] = rents(files["rents"], codes)
    frames["rental_prices"] = frames["rental_prices"].query("Date >= @start")
    for name in ("inflation", "interest_rates"):
        calendar_check(frames[name], start)
        if frames[name].Date.max() < frames["house_prices"].Date.max():
            raise ValueError(f"{name} lags house prices")
    calendar_check(frames["house_prices"].query("AreaCode == @UK"), start)
    validate(geo, ["AreaCode"])
    if len(geo[geo.ScreeningArea]) < 349:
        raise ValueError("Review district coverage")
    quality = screening(frames, geo, cfg["screening"])
    if quality.MissingPay.mean() > 0.1 or quality.SalesMonths.max() < 24:
        raise ValueError("Review screening coverage")
    frames["geography"] = geo
    frames["data_quality"] = quality
    frames["property_types"] = pd.DataFrame([
        ("Detached","Detached"), ("SemiDetached","Semi-detached"), ("Terraced","Terraced"),
        ("Flat","Flats and maisonettes")], columns=["Prefix","Label"])
    frames["events"] = pd.read_csv(Path(__file__).with_name("events.csv"))
    for key in ("rental_prices", "earnings"):
        if frames[key].AreaCode.nunique() < 320:
            raise ValueError(f"Review {key} area coverage")
    if frames["earnings"].CVPct.dropna().lt(0).any():
        raise ValueError("Negative coefficient of variation")
    if len(frames["rental_prices"]) < 45000:
        raise ValueError("Truncated rental series")
    records.update(hpi=hpi, bank_rate=bank)
    return frames, topo, records


def write_bundle(folder, frames, topo, records):
    for name in ["processed", "lookups", "metadata"]:
        (folder / name).mkdir()
    def save(path, value):
        path.write_text(json.dumps(value, ensure_ascii=False, allow_nan=False,
                                   separators=(",", ":")), encoding="utf-8")
    save(folder / "lookups/boundaries.topojson", topo)
    summary = []
    codes = set(frames["geography"].AreaCode)
    for name, df in frames.items():
        keys = {"bank_rate_changes":["effective_date"], "interest_rates":["Date"],
                "inflation":["Date"], "earnings":["Year","AreaCode"], "events":["Date","Event"],
                "data_quality":["AreaCode"], "geography":["AreaCode"], "property_types":["Prefix"]}.get(name, KEY)
        validate(df, keys, [c for c in df if c.endswith(("Price","Index","GBP")) or c == "CPI"])
        if "AreaCode" in df and not set(df.AreaCode) <= codes:
            raise ValueError("Unknown geography")
        group = ("metadata" if name == "data_quality" else "lookups" if name in
                 ("geography","property_types","events") else "processed")
        output = folder / group / (name + ".csv")
        df.sort_values(keys).to_csv(output, index=False, lineterminator="\n", float_format="%.12g")
        dates = df[keys[0]] if keys[0] in ("Date","Year","effective_date") else None
        summary.append([name,len(df),df.AreaCode.nunique() if "AreaCode" in df else "",
                        dates.min() if dates is not None else "", dates.max() if dates is not None else ""])
    pd.DataFrame(summary, columns=["Table","Rows","Areas","First","Last"]).to_csv(
        folder / "metadata/coverage.csv", index=False, lineterminator="\n")
    hashes = {p.relative_to(folder).as_posix(): digest(p) for p in folder.glob("*/*")}
    manifest = dict(built_utc=datetime.now(timezone.utc).isoformat(), sources=records, files=hashes)
    (folder / "metadata/source_manifest.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf8", newline="\n")


def publish(folder, destination):
    manifest = "metadata/source_manifest.json"
    new = json.loads((folder / manifest).read_text())
    for name, expected in new["files"].items():
        checked(folder / name, expected)
    old = destination / manifest
    if old.exists():
        prior = pd.read_csv(destination / "metadata/coverage.csv", dtype=str).set_index("Table")
        current = pd.read_csv(folder / "metadata/coverage.csv", dtype=str).set_index("Table")
        for table, row in prior.iterrows():
            if (table not in current.index or int(current.at[table, "Rows"]) < int(row["Rows"])
                    or (pd.notna(row["Last"]) and current.at[table, "Last"] < row["Last"])):
                raise ValueError(f"Coverage regressed: {table}")

        for name, record in json.loads(old.read_text())["sources"].items():
            if name not in new["sources"] or new["sources"][name]["retrieved_utc"] < record["retrieved_utc"]:
                raise ValueError(f"Source regression: {name}")
    backup = folder / "previous"
    moved = []
    try:
        for name in [*new["files"], manifest]:
            target = destination / name
            target.parent.mkdir(parents=True, exist_ok=True)
            exists = target.exists()
            if exists:
                (backup / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(target, backup / name)
            (folder / name).replace(target)
            moved.append((name, exists))
    except OSError:
        for name, exists in reversed(moved):
            if exists:
                (backup / name).replace(destination / name)
            else:
                (destination / name).unlink()
        raise


if __name__ == "__main__":
    STAGING.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=STAGING) as tmp:
        write_bundle(Path(tmp), *assemble())
        publish(Path(tmp), DATA)
    print((DATA / "metadata/coverage.csv").read_text())
