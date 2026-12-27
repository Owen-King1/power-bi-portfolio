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
        types, = [i for i in filters if "DimPropertyType" in str(i["visual"]["query"])]
        assert not any(source == types["name"] for source, _ in blocked)
        for source in [chart["name"], *(i["name"] for i in filters if i != types)]:
            assert (source, note) in blocked and (source, table) in blocked
        for target in cards.values():
            assert (table, target) in blocked and (chart["name"], target) in blocked


def test_text_search_and_kpi_spacing():
    for idx in (0, 7):
        page = PAGES / read(PAGES / "pages.json")["pageOrder"][idx]
        visuals = [read(f) for f in (page / "visuals").glob("*/visual.json")]
        slicers = [v for v in visuals if v["visual"]["visualType"] == "slicer"]
        assert len(slicers) == (4 if idx == 7 else 3)
        for item in slicers:
            visual = item["visual"]
            column = visual["query"]["queryState"]["Values"]["projections"][0]["field"]["Column"]
            if column["Property"] in {"Area", "Property type", "KPI"}:
                enabled = visual["objects"]["general"][0]["properties"]["selfFilterEnabled"]
                assert enabled["expr"]["Literal"]["Value"] == "true"
            assert item["position"]["height"] >= 76
        bottom = max(s["position"]["y"] + s["position"]["height"] for s in slicers)
        if idx == 0:
            cards = [v for v in visuals if v["visual"]["visualType"] == "card"
                     and "title" in v["visual"]["visualContainerObjects"]]
            assert len(cards) == 8
            for card in cards:
                assert card["position"]["y"] - bottom >= 16
                assert card["position"]["height"] >= 124
            titles = [v["visual"]["visualContainerObjects"]["title"][0]["properties"]
                      ["text"]["expr"]["Literal"]["Value"] for v in cards]
            assert titles.count("'12-month sales · All types'") == 2


def test_property_filter_reaches_both_layouts_and_tooltips():
    order = read(PAGES / "pages.json")["pageOrder"]
    for page in (order[0], order[7]):
        items = [read(f) for f in (PAGES / page / "visuals").glob("*/visual.json")]
        picker, = [i for i in items if i["visual"]["visualType"] == "slicer"
                   and "DimPropertyType" in str(i["visual"]["query"])]
        selection = picker["visual"]["objects"]["selection"][0]["properties"]
        for setting in ("singleSelect", "strictSingleSelect"):
            assert selection[setting]["expr"]["Literal"]["Value"] == "false"
        assert not any(i["source"] == picker["name"] and i["type"] == "NoFilter"
                       for i in read(PAGES / page / "page.json").get("visualInteractions", []))
        for hidden in (False, True):
            visuals = [i["visual"] for i in items if bool(i.get("isHidden")) == hidden]
            fields = {proj["field"]["Measure"]["Property"]
                      for v in visuals for role in v.get("query", {}).get("queryState", {}).values()
                      for proj in role["projections"] if "Measure" in proj["field"]}
            if page == order[0]:
                assert {"Price Card", "Growth Card", "Gap Card", "Sales Card", "Overview Brief",
                        "Overview Growth %", "Overview UK %", "Overview Rank", "Listed Score",
                        "Listed Price", "Overview Screening Note"} <= fields
            else:
                assert {"Month Rate", "Month Price", "Month Benchmark",
                        "Month Gap", "Area Monthly Sales", "Month Coverage", "Coverage Note"} <= fields
    hover = [read(f)["visual"] for key in order[8:] for f in (PAGES / key / "visuals").glob("*/visual.json")]
    for measure in ["Overview Screen Price", "Overview Rank", "Overview Driver", "Overview Growth Detail"]:
        assert any(measure in str(v) for v in hover)


def test_single_area_slicer_and_fixed_sales_card():
    order = read(PAGES / "pages.json")["pageOrder"]
    for page in (order[0], order[7]):
        items = [read(f) for f in (PAGES / page / "visuals").glob("*/visual.json")]
        area, = [i for i in items if i["visual"]["visualType"] == "slicer"
                 and "DimGeography.Area" in str(i["visual"]["query"])]
        selection = area["visual"]["objects"]["selection"][0]["properties"]
        for setting in ("singleSelect", "strictSingleSelect"):
            assert selection[setting]["expr"]["Literal"]["Value"] == "true"
        assert selection["selectAllCheckboxEnabled"]["expr"]["Literal"]["Value"] == "false"
        blocked = {link["target"] for link in read(PAGES / page / "page.json")["visualInteractions"]
                   if link["source"] == area["name"] and link["type"] == "NoFilter"}
        for item in items:
            visual = item["visual"]
            if visual["visualType"] in ("lineChart", "pivotTable", "card"):
                if "Overview Screening Note" not in str(visual["query"]):
                    assert item["name"] not in blocked
        if page == order[0]:
            cards = [i["visual"] for i in items if "Report Measures.Sales Card" in str(i)]
            assert len(cards) == 2
            for card in cards:
                header = card["visualContainerObjects"]
                assert "Sales Caption" in str(header["subTitle"])
                assert "Sales Ink" in str(card["objects"])
