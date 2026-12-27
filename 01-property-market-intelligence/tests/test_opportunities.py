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
        detail, = [i for i in tables if "Factor.Component" in refs(i)]
        assert refs(shortlist) == {"DimGeography.Area"} | {
            "Report Measures.Opportunity " + n for n in ("Rank", "Score", "Price", "Growth", "Sales")}
        assert refs(detail) == {"Factor.Component"} | {
            "Report Measures.Opportunity " + n for n in ("Share", "Percentile", "Points")}
        assert (detail["name"], shortlist["name"]) in blocked
        assert not any(src == shortlist["name"] for src, _ in blocked)
        for item in tables:
            sort, = item["visual"]["query"]["sortDefinition"]["sort"]
            assert sort["direction"] == "Descending"
        cards = [i for i in items if i["visual"]["visualType"] == "card"]
        assert set.union(*(refs(i) for i in cards)) == {
            "Report Measures.Opportunity " + n for n in ("Universe", "Eligible", "Missing", "Thin", "Reading")}
