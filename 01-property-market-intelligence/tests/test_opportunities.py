"""Investment Opportunities controls and linked scoring views."""
from powerbi.check_project import ROOT, read

PAGES = ROOT / "UKProperty.Report/definition/pages"
PAGE = PAGES / read(PAGES / "pages.json")["pageOrder"][5]
ITEMS = [read(f) for f in (PAGE / "visuals").glob("*/visual.json")]


def refs(item):
    return {p["queryRef"] for role in item["visual"]["query"]["queryState"].values()
            for p in role["projections"]}


def test_investment_inputs():
    controls = [v for v in ITEMS if v["visual"]["visualType"] == "slicer"]
    assert len(controls) == 9 and not any(v.get("isHidden") for v in controls)
    expected = {"Strategy.Preference": "'Balanced'", "Market Sensitivity.Thin markets": "'Include'",
                "Candidate Location.Market": None, "Purchase Budget.Budget label": None,
                "Growth Weight.Points": "30L", "Affordability Weight.Points": "25L",
                "Activity Weight.Points": "20L", "Stability Weight.Points": "15L",
                "Momentum Weight.Points": "10L"}
    for item in controls:
        ref, = refs(item)
        default = expected.pop(ref)
        obj = item["visual"]["objects"]
        settings = obj["general"][0]["properties"]
        if default is None:
            assert "filter" not in settings
        else:
            cond = settings["filter"]["filter"]["Where"][0]["Condition"]["In"]
            assert cond["Values"][0][0]["Literal"]["Value"] == default
        if not ref.endswith(".Points"):
            assert settings["selfFilterEnabled"]["expr"]["Literal"]["Value"] == "true"
        assert obj["selection"][0]["properties"]["singleSelect"]["expr"]["Literal"]["Value"] == "true"
    assert not expected


def test_investment_cross_filters():
    blocked = {(r["source"], r["target"]) for r in read(PAGE / "page.json")["visualInteractions"]
               if r["type"] == "NoFilter"}
    for hidden in (False, True):
        items = [i for i in ITEMS if bool(i.get("isHidden")) == hidden]
        tables = [i for i in items if i["visual"]["visualType"] == "tableEx"]
        shortlist, = [i for i in tables if "DimGeography.Area" in refs(i)]
        detail, = [i for i in tables if "Factor.Label" in refs(i)]
        assert refs(shortlist) == {"DimGeography.Area"} | {
            "Report Measures.Opportunity " + n for n in ("Rank", "Score", "Price", "Growth", "Sales")}
        assert refs(detail) == {"Factor.Label"} | {
            "Report Measures.Opportunity " + n for n in ("Actual Label", "Share", "Percentile", "Points")}
        assert (detail["name"], shortlist["name"]) in blocked
        assert not any(src == shortlist["name"] for src, _ in blocked)
        for item in tables:
            sort, = item["visual"]["query"]["sortDefinition"]["sort"]
            assert sort["direction"] == "Descending"
        cards = [i for i in items if i["visual"]["visualType"] == "card"]
        assert set.union(*(refs(i) for i in cards)) == {
            "Report Measures.Opportunity " + n for n in ("Universe", "Eligible", "Missing", "Thin", "Reading")}


def test_factor_tooltips_and_weight_labels():
    names = {"5-Year Price Growth", "Price vs Earnings", "Sales Growth", "Price Stability", "1-Year Price Growth"}
    controls = [i for i in ITEMS if i["visual"]["visualType"] == "slicer"
                and any(ref.endswith(" Weight.Points") for ref in refs(i))]
    assert {i["visual"]["objects"]["header"][0]["properties"]["text"]["expr"]["Literal"]["Value"].strip("'")
            for i in controls} == names
    tables = [i for i in ITEMS if i["visual"]["visualType"] == "tableEx" and "Factor.Label" in refs(i)]
    assert len(tables) == 2
    for item in tables:
        settings = item["visual"]["visualContainerObjects"]["visualTooltip"][0]["properties"]
        assert settings["type"]["expr"]["Literal"]["Value"] == "'Canvas'"
        assert settings["show"]["expr"]["Literal"]["Value"] == "true"
        tip = PAGES / settings["section"]["expr"]["Literal"]["Value"].strip("'")
        meta = read(tip / "page.json")
        assert meta["type"] == "Tooltip" and meta["visibility"] == "HiddenInViewMode"
        assert meta["pageBinding"]["acceptsFilterContext"] == "Default"
        measures = set.union(*(refs(read(f)) for f in (tip / "visuals").glob("*/visual.json")))
        assert measures == {"Report Measures.Opportunity " + key
                            for key in ("Factor Heading", "Explanation 1", "Explanation 2", "Explanation 3", "Direction")}


def test_scoring_guide_buttons_have_visible_labels():
    buttons = [i for i in ITEMS if i["visual"]["visualType"] == "actionButton"
               and "scoring guide" in str(i["visual"]["visualContainerObjects"]["visualLink"])]
    assert len(buttons) == 3
    for b in buttons:
        label, = [i for i in ITEMS if i["visual"]["visualType"] == "textbox"
                  and all(i["position"][k] == b["position"][k] for k in ("x", "y", "width", "height"))
                  and bool(i.get("isHidden")) == bool(b.get("isHidden"))
                  and i["position"]["tabOrder"] == {276: 273, 275: 272, 16: 24}[b["position"]["tabOrder"]]]
        assert label["position"]["z"] < b["position"]["z"]
        assert b["visual"]["visualContainerObjects"]["background"][0]["properties"]["show"]["expr"]["Literal"]["Value"] == "false"
