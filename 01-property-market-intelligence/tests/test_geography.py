"""Regression checks for district coverage, native map bindings and drillthrough."""
import csv
from pathlib import Path

from powerbi.check_project import ROOT, read

REPORT = ROOT / "UKProperty.Report"
DEFINITION = REPORT / "definition"
PAGES = DEFINITION / "pages"
ORDER = read(PAGES / "pages.json")["pageOrder"]
PAGE = PAGES / ORDER[2]


def test_boundary_keys_and_names():
    lookups = Path(__file__).resolve().parents[1] / "data/lookups"
    with (lookups / "geography.csv").open(encoding="utf-8-sig") as f:
        areas = {r["AreaCode"]: r["RegionName"] for r in csv.DictReader(f) if r["Level"] == "District"}
    topo = read(lookups / "boundaries.topojson")
    shapes = topo["objects"]["Districts"]["geometries"]
    assert len(shapes) == len(areas) == len(set(areas.values())) == 360
    assert {g["id"] for g in shapes} == set(areas)
    for g in shapes:
        g["properties"]["Name"] = areas[g["id"]]
    assert topo == read(REPORT / "StaticResources/RegisteredResources/Districts.json")


def test_geographic_views():
    assert "'District'" in str(read(PAGE / "page.json")["filterConfig"])
    visuals = [read(f)["visual"] for f in (PAGE / "visuals").glob("*/visual.json")]
    for kind in ("shapeMap", "tableEx"):
        copies = [v for v in visuals if v["visualType"] == kind]
        assert len(copies) == 2 and copies[0]["query"] == copies[1]["query"]
        for v in copies:
            roles = v["query"]["queryState"]
            assert {p["queryRef"] for r in roles.values() for p in r["projections"]} == {
                "DimGeography.Area", "Report Measures.District Price",
                "Report Measures.District Growth", "Report Measures.District Gap",
            }
            if kind == "shapeMap":
                assert roles["Value"]["projections"][0]["queryRef"] == "Report Measures.District Growth"
                assert "Districts.json" in str(v["objects"]["shape"])
    slicers = [v for v in visuals if v["visualType"] == "slicer"]
    assert len(slicers) == 3
    for v in slicers:
        col = v["query"]["queryState"]["Values"]["projections"][0]["queryRef"]
        if col != "DimDate.Year":
            assert v["objects"]["general"][0]["properties"]["selfFilterEnabled"]["expr"]["Literal"]["Value"] == "true"


def test_district_profile_binding():
    profile, = [p for p in ORDER if read(PAGES / p / "page.json")["displayName"] == "District profile"]
    page = read(PAGES / profile / "page.json")
    assert page["visibility"] == "HiddenInViewMode"
    binding = page["pageBinding"]
    assert binding["type"] == "Drillthrough" and binding["acceptsFilterContext"] == "Default"
    param, = binding["parameters"]
    flt, = page["filterConfig"]["filters"]
    assert param["boundFilter"] == flt["name"] and param["fieldExpr"] == flt["field"]
    assert flt["field"]["Column"]["Property"] == "Area"
    visuals = [read(f)["visual"] for f in (PAGES / profile / "visuals").glob("*/visual.json")]
    assert any("'Back'" in str(v) for v in visuals if v["visualType"] == "actionButton")
    chart, = [v for v in visuals if v["visualType"] == "lineChart"]
    assert [p["queryRef"] for p in chart["query"]["queryState"]["Y"]["projections"]] == [
        "Report Measures.Profile Local", "Report Measures.Profile UK"]
