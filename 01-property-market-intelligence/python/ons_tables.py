"""Parse D7BT, ASHE 8.7a/b, PIPR and ONS Geography without fuzzy joins."""
import csv
import io
import json
import re
import zipfile

import openpyxl
import pandas as pd
import xlrd

MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()


def inflation(path, start):
    rows = list(csv.reader(path.read_text(encoding="utf-8-sig").splitlines()))
    if ["CDID", "D7BT"] not in rows:
        raise ValueError("Wrong CPI series")
    values = []
    for label, value in rows:
        if re.fullmatch(r"\d{4} [A-Z]{3}", label):
            stamp = f"{label[:4]}-{MONTHS.index(label[5:])+1:02}-01"
            if stamp >= start:
                values.append((stamp, float(value)))
    return pd.DataFrame(values, columns=["Date", "CPI"])


def pay_sheet(archive, kind):
    name, = [n for n in archive.namelist() if f"7{kind}" in n.lower() and "gross" in n.lower()]
    data = archive.read(name)
    if name.endswith(".xls"):
        with xlrd.open_workbook(file_contents=data, on_demand=True) as book:
            sheet = book.sheet_by_name("Full-Time")
            rows = [sheet.row_values(i, 0, 4) for i in range(sheet.nrows)]
    else:
        book = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
        rows = list(book["Full-Time"].iter_rows(max_col=4, values_only=True))
        book.close()
    if str(rows[4][3]).strip() != "Median" or "annual" not in str(rows[0][0]).lower():
        raise ValueError(f"Unexpected annual pay layout {name}")
    return rows[5:]


def earnings(files, records, codes):
    result = []
    for key in sorted(k for k in files if k.startswith("pay")):
        year = int(key[3:])
        edition = records[key]["url"].split("/")[-2]
        with zipfile.ZipFile(files[key]) as archive:
            pay, cv = (pay_sheet(archive, k) for k in "ab")
        for a, b in zip(pay, cv, strict=True):
            name, code, _, value = a
            code = str(code).strip().lstrip("'")
            if str(name).strip() == "United Kingdom":
                code = "K02000001"
            if code not in codes:
                continue
            if a[:2] != b[:2]:
                raise ValueError(f"Pay and quality rows differ in {year}")
            amount = value if isinstance(value, (int, float)) else None
            error = b[3] if isinstance(b[3], (int, float)) else None
            result.append((year, code, amount, error, edition))
    return pd.DataFrame(result, columns=["Year", "AreaCode", "MedianPayGBP", "CVPct", "Edition"])


def rents(path, codes):
    result = []
    with path.open("rb") as source:
        book = openpyxl.load_workbook(source, read_only=True, data_only=True)
        rows = book["Table 1"].iter_rows(min_row=3, max_col=8, values_only=True)
        header = next(rows)
        if header[1] != "Area code" or header[7] != "Rental price":
            raise ValueError("Rental columns changed")
        for stamp, code, _, _, index, _, _, price in rows:
            if code in codes and not code.startswith(("S12", "N09")):
                if isinstance(price, (int, float)):
                    result.append((stamp.date().isoformat(), code, price, index))
        book.close()
    return pd.DataFrame(result, columns=["Date", "AreaCode", "MonthlyRentGBP", "RentIndex"])


def topology(features, wanted):
    # Absolute coordinates, one arc per closed ring. Preserve holes and islands.
    arcs, objects = [], []
    for item in sorted(features, key=lambda f: f["properties"]["LAD25CD"]):
        prop = item["properties"]
        code = prop["LAD25CD"]
        if code not in wanted:
            continue
        geom = item["geometry"]
        polygons = geom["coordinates"]
        if geom["type"] == "Polygon":
            polygons = [polygons]
        elif geom["type"] != "MultiPolygon":
            raise ValueError("Expected district polygons")
        parts = []
        for polygon in polygons:
            rings = []
            for ring in polygon:
                if len(ring) < 4 or ring[0] != ring[-1]:
                    raise ValueError(f"Invalid ring for {code}")
                rings.append([len(arcs)])
                arcs.append(ring)
            parts.append(rings)
        objects.append(dict(type="MultiPolygon", id=code, properties=dict(
            AreaCode=code, Name=prop["LAD25NM"]), arcs=parts))
    if len(objects) != len(wanted) or {o["id"] for o in objects} != wanted:
        raise ValueError("District map coverage mismatch")
    return dict(type="Topology", arcs=arcs, objects=dict(
        Districts=dict(type="GeometryCollection", geometries=objects)))


def geography(hpi, files, prefixes):
    regions = {r["attributes"]["LAD25CD"]: r["attributes"] for r in
               json.loads(files["regions"].read_bytes())["features"]}
    geo = hpi[["AreaCode", "RegionName"]].drop_duplicates().sort_values("AreaCode")
    geo["Level"] = geo.AreaCode.str[:3].map({
        "K02": "UK", "E12": "Region", **{k: "Nation" for k in ("E92","N92","S92","W92")},
        **{k: "District" for k in [*prefixes, "N09"]}}).fillna("Other aggregate")
    districts = set(geo.loc[geo.Level == "District", "AreaCode"])
    geo["Country"] = geo.AreaCode.str[0].map(dict(E="England", W="Wales", S="Scotland", N="Northern Ireland"))
    geo["EnglishRegionCode"] = [regions[x]["RGN25CD"] if x in districts and x.startswith("E")
                                else x if x.startswith("E12") else None for x in geo.AreaCode]
    geo["EnglishRegion"] = geo.EnglishRegionCode.map(dict(zip(geo.AreaCode, geo.RegionName)))
    geo["ScreeningArea"] = geo.AreaCode.str.startswith(tuple(prefixes))
    topo = topology(json.loads(files["boundaries"].read_bytes())["features"], districts)
    return geo, topo
