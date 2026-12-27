"""Validate page destinations, visibility bookmarks and local navigation artwork."""
import pytest

from powerbi.check_project import MAIN, ROOT, read

REPORT = ROOT / "UKProperty.Report"
DEFINITION = REPORT / "definition"
PAGES = DEFINITION / "pages"
BOOKS = DEFINITION / "bookmarks"
ORDER = read(PAGES / "pages.json")["pageOrder"][:len(MAIN)]


def literal(props, key):
    return props[key]["expr"]["Literal"]["Value"].strip("'")


def bookmarks():
    return {item["name"]: read(BOOKS / (item["name"] + ".bookmark.json"))
            for item in read(BOOKS / "bookmarks.json")["items"]}


def test_navigation_index():
    records = bookmarks()
    assert len(records) >= 3 * len(ORDER)
    assert all(key == value["name"] for key, value in records.items())
    for page in ORDER:
        assert sum(book["explorationState"]["activeSection"] == page
                   for book in records.values()) >= 3


@pytest.mark.parametrize("page", ORDER, ids=MAIN)
def test_page_navigation(page):
    files = list((PAGES / page / "visuals").glob("*/visual.json"))
    visuals = {f.parent.name: read(f) for f in files}
    links = {}
    images = {}
    for key, item in visuals.items():
        assert key == item["name"]
        pos = item["position"]
        for coord, size, bound in [("x", "width", 1280), ("y", "height", 720)]:
            assert 0 <= pos[coord] < pos[coord] + pos[size] <= bound
        visual = item.get("visual", {})
        link = visual.get("visualContainerObjects", {}).get("visualLink")
        if link:
            props = link[0]["properties"]
            assert literal(props, "show") == "true" and literal(props, "tooltip")
            links[key] = props
        if visual.get("visualType") == "image":
            url = visual["objects"]["general"][0]["properties"]["imageUrl"]
            images[key] = url["expr"]["ResourcePackageItem"]["ItemName"]

    books = {key: b for key, b in bookmarks().items()
             if b["explorationState"]["activeSection"] == page}
    reset = set()
    if page in (ORDER[6], ORDER[7]):
        key, = [k for k, b in books.items() if b["options"].get("suppressDisplay")]
        reset.add(key)
        assert not books.pop(key)["options"]["suppressData"]
    states = {}
    for key, book in books.items():
        opts = book["options"]
        assert opts["suppressData"] and opts["suppressActiveSection"]
        assert opts["applyOnlyToTargetVisuals"]
        targets = book["explorationState"]["sections"][page]["visualContainers"]
        assert set(targets) == set(opts["targetVisualNames"]) <= visuals.keys()
        states[key] = {v for v, state in targets.items()
                       if state["singleVisual"].get("display", {}).get("mode") != "hidden"}
    wide, slim, help_view = list(books)[:3]
    assert states[wide] == {k for k in visuals if not visuals[k].get("isHidden")}
    shared = states[wide] & states[slim]
    assert shared == {k for k, v in visuals.items() if v["visual"]["visualType"] == "slicer"}
    assert not states[help_view] & (states[wide] | states[slim])
    assert set.union(*states.values()) == set(visuals)
    resources = {x["name"]: x["path"] for package in read(DEFINITION / "report.json")["resourcePackages"]
                 for x in package["items"] if x["type"] == "Image"}
    guides = {help_view}
    if page == ORDER[5]:
        scoring, = [k for k, b in books.items() if "How scoring works" in b["displayName"]]
        assert not states[scoring] & (states[wide] | states[slim] | states[help_view])
        guides.add(scoring)
    for state, visible in states.items():
        active = [links[key] for key in visible if key in links]
        destinations = [literal(a, "navigationSection") for a in active if literal(a, "type") == "PageNavigation"]
        toggles = {literal(a, "bookmark") for a in active if literal(a, "type") == "Bookmark"}
        if state in guides:
            assert toggles == {wide} and not destinations
            continue
        assert sorted(destinations) == sorted(ORDER)
        assert toggles == guides | reset | {slim if state == wide else wide}
        assert sum(literal(a, "type") == "ClearAllSlicers" for a in active) == (0 if reset else 1)
        rail, = visible & images.keys()
        assert visuals[rail]["position"]["width"] == (184 if state == wide else 64)
        expected = f"WhitfellNav{ORDER.index(page) + 1}{'wide' if state == wide else 'slim'}.png"
        assert images[rail] == expected
        assert (REPORT / "StaticResources/RegisteredResources" / resources[expected]).is_file()
