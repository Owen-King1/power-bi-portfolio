"""Market Trends layout, filter and measure contracts."""
import re

from powerbi.check_project import ROOT, read

PAGES = ROOT / "UKProperty.Report/definition/pages"
PAGE = PAGES / read(PAGES / "pages.json")["pageOrder"][1]


def items():
    return [read(f) for f in (PAGE / "visuals").glob("*/visual.json")]


def test_trend_slicers():
    slicers = {d["visual"]["query"]["queryState"]["Values"]["projections"][0]["queryRef"]: d["visual"]
               for d in items() if d["visual"]["visualType"] == "slicer"}
    assert set(slicers) == {"DimGeography.Area", "DimDate.Year", "DimPropertyType.Property type"}
    for field, visual in slicers.items():
        controls = visual["objects"]["selection"][0]["properties"]
        assert controls["strictSingleSelect"]["expr"]["Literal"]["Value"] == (
            "false" if field.startswith("DimPropertyType.") else "true")
    assert "In reporting window" in str(items())


def test_trend_data_in_both_layouts():
    for hidden in (False, True):
        visuals = [d["visual"] for d in items() if bool(d.get("isHidden")) == hidden]
        chart, = [v for v in visuals if v["visualType"] == "lineChart"]
        roles = chart["query"]["queryState"]
        assert {k: [p["queryRef"] for p in v["projections"]] for k, v in roles.items()} == {
            "Category": ["Trend Axis.Month"],
            "Y": ["Report Measures.Trend Local", "Report Measures.Trend UK"],
            "Tooltips": ["Report Measures.Trend Rate"],
        }
        assert "Trend Caption" in str(chart["visualContainerObjects"])
        assert {v["query"]["queryState"]["Values"]["projections"][0]["queryRef"]
                for v in visuals if v["visualType"] == "card"} == {
            "Report Measures.Trend Insight"}


def test_trend_axis_is_independent_of_year_filters():
    model = ROOT / "UKProperty.SemanticModel/definition"
    assert "Trend Axis" not in (model / "relationships.tmdl").read_text(encoding="utf8")
    table = (model / "tables/Trend Axis.tmdl").read_text(encoding="utf8")
    assert "DimDate[In reporting window]" in table
    measures = (model / "tables/Report Measures.tmdl").read_text(encoding="utf8")
    assert re.findall(r"CatalogueID = (MT\d+)", measures) == [f"MT{i:02}" for i in range(1, 18)]

def test_trends_does_not_require_an_events_feed():
    model = ROOT / "UKProperty.SemanticModel/definition"
    assert not (model / "tables/FactEvents.tmdl").exists()
    assert "lookups/events.csv" not in (model / "expressions.tmdl").read_text(encoding="utf8")
    for item in items():
        assert "Milestone" not in str(item)
        if item["visual"]["visualType"] == "lineChart":
            assert item["position"]["height"] >= 400


def test_annual_chart_layout_and_filters():
    entries = items()
    filters = {d["name"] for d in entries if d["visual"]["visualType"] == "slicer"}
    blocked = {(x["source"], x["target"]) for x in read(PAGE / "page.json")["visualInteractions"]
               if x["type"] == "NoFilter"}
    for hidden in (False, True):
        view = {d["visual"]["visualType"]: d for d in entries if bool(d.get("isHidden")) == hidden}
        annual, line, insight = (view[k] for k in ("columnChart", "lineChart", "card"))
        assert line["position"]["x"] + line["position"]["width"] < annual["position"]["x"]
        assert line["position"]["height"] == annual["position"]["height"]
        for target in (annual, line, insight):
            assert not any((source, target["name"]) in blocked for source in filters)
        for source, target in [(annual, line), (line, annual), (annual, insight), (line, insight)]:
            assert (source["name"], target["name"]) in blocked
        visual = annual["visual"]
        assert {k: [v["queryRef"] for v in data["projections"]]
                for k, data in visual["query"]["queryState"].items()} == {
            "Category": ["Trend Axis.Month"],
            "Y": ["Report Measures.Annual Lead", "Report Measures.Annual Lag", "Report Measures.Annual National"],
            "Tooltips": ["Report Measures.Annual Local", "Report Measures.Annual UK"],
        }
        assert visual["query"]["sortDefinition"]["sort"][0]["direction"] == "Ascending"
        assert "Annual Title" in str(visual["visualContainerObjects"])
        assert "Annual Caption" in str(visual["visualContainerObjects"])
        assert "#FFFFFF" in str(visual["objects"]["labels"])
        assert all(colour in str(visual["objects"]["dataPoint"]) for colour in ("#006E69", "#A34E24"))
