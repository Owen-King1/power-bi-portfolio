"""Guard the materialised county links and validate them against independent HPI totals."""
import csv
import re
from collections import defaultdict

from powerbi.check_project import ROOT

DATA = ROOT.parents[1] / "data"
MODEL = ROOT / "UKProperty.SemanticModel/definition/tables/Report Measures.tmdl"


def read_links():
    dax = MODEL.read_text(encoding="utf-8").split("VAR _Links = DATATABLE", 1)[1].split("VAR _Children", 1)[0]
    links = re.findall(r'\{ "(E\d{8})", "(E\d{8})" \}', dax)
    parents = {child: parent for parent, child in links}
    assert len(parents) == len(links)
    return parents


def test_county_hierarchy_is_complete():
    parents = read_links()
    with (DATA / "lookups/geography.csv").open(encoding="utf-8-sig") as source:
        geo = {row["AreaCode"]: row for row in csv.DictReader(source)}
    groups = {c for c in geo if c.startswith(("E10", "E11", "E13"))}
    districts = {c for c in geo if c.startswith(("E07", "E08", "E09"))}
    assert set(parents) == groups | districts
    assert {parents[c] for c in districts} == groups
    for code in districts:
        assert parents[parents[code]] == geo[code]["EnglishRegionCode"]
    for code, row in geo.items():
        if code.startswith("E") and row["Level"] == "District":
            assert geo[row["EnglishRegionCode"]]["Level"] == "Region"


def test_hpi_sales_support_each_county_and_london_group():
    children = defaultdict(list)
    for child, parent in read_links().items():
        if not parent.startswith("E12"):
            children[parent].append(child)
    months = defaultdict(dict)
    with (DATA / "processed/sales_volumes.csv").open(encoding="utf-8-sig") as source:
        for row in csv.DictReader(source):
            if row["SalesVolume"]:
                months[row["Date"]][row["AreaCode"]] = int(row["SalesVolume"])
    for parent, codes in children.items():
        # Some source releases differ by several sales. Compare complete months only.
        complete = [m for m in months.values() if parent in m and all(c in m for c in codes)]
        exact = sum(m[parent] == sum(m[c] for c in codes) for m in complete)
        assert len(complete) >= 120 and exact >= 0.90 * len(complete), parent
