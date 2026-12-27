"""Check the Affordability page controls, KPI bindings and both navigation widths."""
from powerbi.check_project import ROOT, read

PAGES = ROOT / "UKProperty.Report/definition/pages"
PAGE = PAGES / read(PAGES / "pages.json")["pageOrder"][4]
ITEMS = [read(f) for f in (PAGE / "visuals").glob("*/visual.json")]


def refs(v):
    return {p["queryRef"] for role in v["query"]["queryState"].values() for p in role["projections"]}


def test_affordability_filters():
    controls = [v for v in ITEMS if v["visual"]["visualType"] == "slicer"]
    assert len(controls) == 3 and not any(v.get("isHidden") for v in controls)
    assert set.union(*(refs(v["visual"]) for v in controls)) == {
        "DimGeography.Area", "DimDate.Year", "DimPropertyType.Property type"}
    for item in controls:
        v = item["visual"]
        obj = v["objects"]
        strict = obj["selection"][0]["properties"]["strictSingleSelect"]["expr"]["Literal"]["Value"]
        assert strict == ("false" if "DimPropertyType.Property type" in refs(v) else "true")
        if "DimDate.Year" not in refs(v):
            assert obj["general"][0]["properties"]["selfFilterEnabled"]["expr"]["Literal"]["Value"] == "true"
    assert not read(PAGE / "page.json").get("visualInteractions")


def test_affordability_layouts():
    for hidden in (False, True):
        group = [item["visual"] for item in ITEMS if bool(item.get("isHidden")) == hidden]
        line, = [v for v in group if v["visualType"] == "lineChart"]
        assert refs(line) == {"Trend Axis.Short month", "Report Measures.Household Nominal",
                              "Report Measures.Household Adjusted"}
        table, = [v for v in group if v["visualType"] == "tableEx"]
        assert refs(table) == {"Household Metric.Metric", "Report Measures.Household Period",
                               "Report Measures.Household Value"}
        cards = [v for v in group if v["visualType"] == "card"]
        assert len(cards) == 5
        assert set.union(*(refs(v) for v in cards)) == {
            "Report Measures.Household " + name
            for name in ("Multiple Card", "CPI Card", "Real Card", "Rate Card", "Reading")}
