"""Integration contracts for the two Executive Overview layouts."""
from powerbi.check_project import ROOT, read

PAGES = ROOT / "UKProperty.Report/definition/pages"
PAGE = PAGES / read(PAGES / "pages.json")["pageOrder"][0]


def test_overview_selection_scope():
    items = [read(f) for f in (PAGE / "visuals").glob("*/visual.json")]
    blocked = {(i["source"], i["target"]) for i in read(PAGE / "page.json")["visualInteractions"]
               if i["type"] == "NoFilter"}
    assert len(blocked) == len(read(PAGE / "page.json")["visualInteractions"])
    filters = [i for i in items if i["visual"]["visualType"] == "slicer"]
    year, = [i for i in filters if "filterConfig" in i]
    window, = year["filterConfig"]["filters"]
    assert window["field"]["Column"]["Property"] == "In reporting window"
    assert year["visual"]["query"]["sortDefinition"]["sort"][0]["direction"] == "Descending"
    for hidden in [False, True]:
        view = [i for i in items if bool(i.get("isHidden")) == hidden]
        table, = [i["name"] for i in view if i["visual"]["visualType"] == "tableEx"]
        chart, = [i for i in view if i["visual"]["visualType"] == "lineChart"]
        series = chart["visual"]["query"]["queryState"]["Y"]["projections"]
        assert [s["queryRef"] for s in series] == [
            "Report Measures.Overview Growth %", "Report Measures.Overview UK %"]
        cards = {i["visual"]["query"]["queryState"]["Values"]["projections"][0]
                 ["field"]["Measure"]["Property"]: i["name"]
                 for i in view if i["visual"]["visualType"] == "card"}
        note = cards.pop("Overview Screening Note")
        assert (table, note) not in blocked
        assert (table, chart["name"]) in blocked
        for source in [chart["name"], *(i["name"] for i in filters)]:
            assert (source, note) in blocked and (source, table) in blocked
        for target in cards.values():
            assert (table, target) in blocked and (chart["name"], target) in blocked
