"""Prevent blank return actions and clipped district names in the Desktop report."""
from powerbi.check_project import ROOT, read

REPORT = ROOT / "UKProperty.Report/definition"
PAGES = REPORT / "pages"
ORDER = read(PAGES / "pages.json")["pageOrder"]


def test_visible_return_captions():
    for page in ORDER:
        profile = read(PAGES / page / "page.json").get("type") == "Drillthrough"
        if page not in ORDER[:8] and not profile:
            continue
        label = "Back to comparison" if profile else "Back to report"
        items = [read(f) for f in (PAGES / page / "visuals").glob("*/visual.json")]
        button, = [v for v in items if v["visual"]["visualType"] == "actionButton"
                   and f"'{label}'" in str(v["visual"]["objects"]["text"])]
        caption, = [v for v in items if v["visual"]["visualType"] == "textbox"
                    and v["visual"]["objects"]["general"][0]["properties"]
                    ["paragraphs"][0]["textRuns"][0]["value"] == label]
        for key in ("x", "y", "width", "height"):
            assert caption["position"][key] == button["position"][key]
        assert caption["position"]["z"] < button["position"]["z"]
        bg = button["visual"]["visualContainerObjects"]["background"][0]["properties"]
        assert bg["show"]["expr"]["Literal"]["Value"] == "false"
        assert bool(caption.get("isHidden")) == bool(button.get("isHidden")) == (not profile)
        for path in (REPORT / "bookmarks").glob("*.bookmark.json"):
            states = read(path)["explorationState"]["sections"].get(page, {}).get("visualContainers", {})
            if button["name"] in states:
                assert states[button["name"]]["singleVisual"].get("display") == (
                    states[caption["name"]]["singleVisual"].get("display"))


def test_long_district_names_wrap_in_both_layouts():
    visuals = [read(f)["visual"] for f in (PAGES / ORDER[2] / "visuals").glob("*/visual.json")]
    tables = [v for v in visuals if v["visualType"] == "tableEx"]
    assert len(tables) == 2
    for table in tables:
        props = table["objects"]["values"][0]["properties"]
        assert props["wordWrap"]["expr"]["Literal"]["Value"] == "true"
