"""Validate the two layouts and shared controls on Property Type Analysis."""
from powerbi.check_project import ROOT, read

PAGES = ROOT / "UKProperty.Report/definition/pages"
PAGE = PAGES / read(PAGES / "pages.json")["pageOrder"][3]
ITEMS = [read(f) for f in (PAGE / "visuals").glob("*/visual.json")]


def refs(v):
    return {p["queryRef"] for role in v["query"]["queryState"].values() for p in role["projections"]}


def test_type_slicers():
    slicers = [item["visual"] for item in ITEMS if item["visual"]["visualType"] == "slicer"]
    assert len(slicers) == 4
    assert set.union(*(refs(v) for v in slicers)) == {
        "DimGeography.Area", "DimDate.Year", "DimPropertyType.Property type", "Purchase Budget.Budget label"}
    for v in slicers:
        objects = v["objects"]
        strict = objects["selection"][0]["properties"]["strictSingleSelect"]["expr"]["Literal"]["Value"]
        assert strict == ("false" if "DimPropertyType.Property type" in refs(v) else "true")
        if "DimDate.Year" not in refs(v):
            assert objects["general"][0]["properties"]["selfFilterEnabled"]["expr"]["Literal"]["Value"] == "true"
        if "Purchase Budget.Budget label" in refs(v):
            assert "£180,000" in str(objects["general"])


def test_budget_comparison():
    for hidden in (False, True):
        group = [item["visual"] for item in ITEMS if bool(item.get("isHidden")) == hidden]
        chart, = [v for v in group if v["visualType"] == "barChart"]
        table, = [v for v in group if v["visualType"] == "tableEx"]
        assert refs(chart) == refs(table) | {"Report Measures.Type Price"}
        assert "Type Budget" in str(chart["objects"]["y1AxisReferenceLine"])
        assert "Type Ink" in str(chart["objects"]["dataPoint"])
        assert "Type Ink" in str(table["objects"]["values"])
        cards = [v for v in group if v["visualType"] == "card"]
        assert set.union(*(refs(v) for v in cards)) == {
            "Report Measures.Type Budget", "Report Measures.Type Fit Count",
            "Report Measures.Type Fit", "Report Measures.Type Reading"}
    assert not read(PAGE / "page.json").get("visualInteractions")
