"""Check reading order and the authored colour pairs in the Whitfell report."""
import pytest

from powerbi.check_project import ROOT, read

REPORT = ROOT / "UKProperty.Report"
PAGES = REPORT / "definition/pages"
BOOKS = REPORT / "definition/bookmarks"
ORDER = read(PAGES / "pages.json")["pageOrder"]


def literal(value):
    return value["expr"]["Literal"]["Value"].strip("'")


def colour(fill):
    return literal(fill["solid"]["color"])


def luminance(rgb):
    def linear(channel):
        x = int(channel, 16) / 255
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4

    return sum(weight * linear(rgb[i:i+2]) for i, weight in
               [(1, 0.2126), (3, 0.7152), (5, 0.0722)])


def ratio(a, b):
    light, dark = sorted((luminance(a), luminance(b)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


def check_text(foreground, background):
    assert ratio(foreground, background) >= 4.5, (foreground, background)


def test_navigation_artwork_and_data_colours():
    # Fixed artwork colours, including the current-page indicator and hover state.
    for fg in ["#FFFFFF", "#DCE9E4", "#ACCEC3", "#C0DAD0"]:
        check_text(fg, "#123F39")
    for bg in ["#28594F", "#466F68"]:
        check_text("#FFFFFF", bg)
    assert ratio("#E6AB81", "#28594F") >= 3
    theme_name = read(REPORT / "definition/report.json")["themeCollection"]["customTheme"]["name"]
    theme = read(REPORT / "StaticResources/RegisteredResources" / theme_name)
    for fg in theme["dataColors"][:8]:
        for bg in ["#FFFFFF", "#F6F5F0"]:
            check_text(fg, bg)


def check_content(item, page):
    visual = item["visual"]
    container = visual["visualContainerObjects"]
    name = literal(container["general"][0]["properties"]["altText"])
    assert 0 < len(name.strip()) <= 250
    background = container["background"][0]["properties"]
    bg = colour(background["color"]) if literal(background["show"]) == "true" else "#F6F5F0"
    kind = visual["visualType"]
    objects = visual["objects"]
    if kind == "textbox":
        for paragraph in objects["general"][0]["properties"]["paragraphs"]:
            for run in paragraph["textRuns"]:
                if run["value"].strip():
                    style = run["textStyle"]
                    check_text(style["color"], bg)
                    assert float(style["fontSize"].removesuffix("pt")) >= 10
    for key in ["title", "subTitle"]:
        if key in container:
            props = container[key][0]["properties"]
            check_text(colour(props["fontColor"]), bg)
            assert float(literal(props["fontSize"]).rstrip("D")) >= 10
    if kind == "actionButton":
        assert literal(container["visualLink"][0]["properties"]["tooltip"]) == name
        assert min(item["position"][k] for k in ["height", "width"]) >= 40
        button = objects["text"][0]["properties"]
        if "fontColor" in button:
            check_text(colour(button["fontColor"]), bg)
    if kind == "slicer":
        for key in ["header", "items"]:
            check_text(colour(objects[key][0]["properties"]["fontColor"]), bg)
    if kind == "card":
        expression = objects["labels"][0]["properties"]["color"]["solid"]["color"]
        if "Literal" in expression["expr"]:
            check_text(literal(expression), bg)
    if kind in ("tableEx", "pivotTable"):
        headers = objects["columnHeaders"][0]["properties"]
        check_text(colour(headers["fontColor"]), colour(headers["backColor"]))
    if kind == "tableEx":
        columns = visual["query"]["queryState"]["Values"]["projections"]
        refs = {v["queryRef"] for v in columns}
        if page == ORDER[6]:
            assert {"Scenario.Case name", "Report Measures.Sim Monthly Cash Flow",
                    "Report Measures.Sim Projected Equity"} <= refs
        elif page == ORDER[5]:
            if "DimGeography.Area" in refs:
                assert {"Report Measures.Opportunity Sales", "Report Measures.Opportunity Rank"} <= refs
            else:
                assert {"Factor.Label", "Report Measures.Opportunity Share", "Report Measures.Opportunity Points"} <= refs
        elif page == ORDER[4]:
            assert refs == {"Household Metric.Metric", "Report Measures.Household Period", "Report Measures.Household Value"}
        elif page == ORDER[3]:
            assert refs == {"DimPropertyType.Property type", "Report Measures.Type Gap", "Report Measures.Type Growth"}
        elif page == ORDER[2]:
            assert {"DimGeography.Area", "Report Measures.District Growth", "Report Measures.District Gap"} <= refs
        else:
            assert "Report Measures.Listed Volume" in refs
    if kind == "lineChart":
        assert any(literal(line["properties"]["lineStyle"]) == "dashed"
                   for line in objects["lineStyles"] if "lineStyle" in line["properties"])
        assert "dashed" in name.lower() and "solid" in name.lower()


@pytest.mark.parametrize("page", ORDER)
def test_accessible_views(page):
    items = {f.parent.name: read(f) for f in (PAGES / page / "visuals").glob("*/visual.json")}
    for item in items.values():
        check_content(item, page)
    views = []
    for f in BOOKS.glob("*.bookmark.json"):
        state = read(f)["explorationState"]
        if state["activeSection"] == page and not read(f)["options"].get("suppressDisplay"):
            settings = state["sections"][page]["visualContainers"]
            views.append([items[k] for k, obj in settings.items()
                          if obj["singleVisual"].get("display", {}).get("mode") != "hidden"])
    if page in ORDER[8:]:
        views = [list(items.values())]
    else:
        assert len(views) == (4 if page == ORDER[5] else 3)
    for group in views:
        sequence = {}
        for item in group:
            tab = item["position"]["tabOrder"]
            kind = item["visual"]["visualType"]
            if tab == -1:
                assert kind == "image" or (kind == "textbox" and item["position"]["y"] == 83)
                continue
            assert kind != "image" and tab >= 0 and tab not in sequence
            sequence[tab] = item
        ordered = [sequence[k] for k in sorted(sequence, reverse=True)]
        if page in ORDER[:8]:
            assert ordered[0]["visual"]["visualType"] == "textbox"
            assert ordered[-1]["visual"]["visualType"] == "actionButton"
        data = [v for v in ordered if v["visual"]["visualType"] not in ("textbox", "actionButton")]
        coords = [(v["position"]["y"], v["position"]["x"]) for v in data]
        assert coords == sorted(coords)
