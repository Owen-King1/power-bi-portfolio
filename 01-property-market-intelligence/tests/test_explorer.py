"""Market Explorer bindings, reset scope and numeric exports."""
import re
from powerbi.check_project import ROOT, read

REPORT = ROOT / "UKProperty.Report/definition"
PAGE = read(REPORT / "pages/pages.json")["pageOrder"][7]
ITEMS = {f.parent.name: read(f) for f in (REPORT / "pages" / PAGE / "visuals").glob("*/visual.json")}


def test_explorer_reset():
    reset, = [b for f in (REPORT / "bookmarks").glob("*.bookmark.json")
              if (b := read(f))["displayName"] == "08 · Reset filters"]
    states = reset["explorationState"]["sections"][PAGE]["visualContainers"]
    filters = {k for k, d in ITEMS.items() if d["visual"]["visualType"] == "slicer"}
    assert filters == set(states) == set(reset["options"]["targetVisualNames"])
    assert reset["options"]["suppressDisplay"] and reset["options"]["suppressActiveSection"]
    expected = {"DimGeography": "United Kingdom", "Explorer Metric": "House Price Index",
                "DimDate": None, "DimPropertyType": None}
    for key, state in states.items():
        v = ITEMS[key]["visual"]
        col, = v["query"]["queryState"]["Values"]["projections"]
        table = col["field"]["Column"]["Expression"]["SourceRef"]["Entity"]
        value = expected.pop(table)
        merge = state["singleVisual"]["objects"]["merge"]
        flt = merge["general"][0]["properties"]["filter"]["filter"]
        assert flt["From"][0]["Entity"] == table
        if value is None:
            assert not flt["Where"]
        else:
            assert flt["Where"][0]["Condition"]["In"]["Values"] == [[{"Literal": {"Value": f"'{value}'"}}]]
    assert not expected


def test_explorer_export_and_selection():
    blocked = {(i["source"], i["target"]) for i in read(REPORT / "pages" / PAGE / "page.json")["visualInteractions"]
               if i["type"] == "NoFilter"}
    for hidden in (False, True):
        view = [v for v in ITEMS.values() if bool(v.get("isHidden")) == hidden]
        matrix, = [v for v in view if v["visual"]["visualType"] == "pivotTable"]
        visual = matrix["visual"]
        assert visual["visualContainerObjects"]["visualHeader"][0]["properties"]["show"]["expr"]["Literal"]["Value"] == "true"
        values = visual["query"]["queryState"]["Values"]["projections"]
        assert values[0]["queryRef"] == "Report Measures.Explorer Row"
        assert len(values) == 7
        cards = [v for v in view if v["visual"]["visualType"] == "card"]
        assert len(cards) == 5
        assert all((matrix["name"], v["name"]) in blocked for v in cards)
        assert not any(target == matrix["name"] for _, target in blocked)


def test_explorer_metric_coverage():
    tables = ROOT / "UKProperty.SemanticModel/definition/tables"
    model = (tables / "Explorer Metric.tmdl").read_text(encoding="utf8")
    metrics = set(re.findall(r'"([^"]+)"', model.split("source =")[-1]))
    dax = (ROOT.parent / "tests/explorer.dax").read_text(encoding="utf8")
    assert len(metrics) == 12
    assert set(re.findall(r'\[KPI\] = "([^"]+)"', dax)) == metrics
    measures = (tables / "Report Measures.tmdl").read_text(encoding="utf8")
    row = measures.split("measure 'Explorer Row' =")[1].split("annotation CatalogueID")[0]
    assert "formatStringDefinition =" in row and "FORMAT (" not in row
