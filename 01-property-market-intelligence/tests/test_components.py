"""Contract checks for the reusable report components."""
import re

from powerbi.check_project import ROOT, read

PAGES = ROOT / "UKProperty.Report/definition/pages"
ORDER = read(PAGES / "pages.json")["pageOrder"]


def visuals(page):
    return [read(f) for f in (PAGES / page / "visuals").glob("*/visual.json")]


def test_component_fields():
    folder = ROOT / "UKProperty.SemanticModel/definition/tables"
    text = (folder / "Report Measures.tmdl").read_text(encoding="utf-8-sig")
    ids = re.findall(r"annotation CatalogueID = (V\d+)", text)
    assert sorted(ids) == [f"V{i:02}" for i in range(1, 21)]

    def walk(node):
        if isinstance(node, list):
            for item in node:
                walk(item)
        elif isinstance(node, dict):
            for kind, binding in node.items():
                if kind in ("Measure", "Column") and "Property" in binding:
                    source = binding["Expression"]["SourceRef"].get("Entity")
                    if source:
                        model = (folder / (source + ".tmdl")).read_text(encoding="utf-8-sig")
                        assert f"{kind.lower()} '{binding['Property']}'" in model
                walk(binding)

    for page in ORDER:
        walk(visuals(page))


def test_component_interactions():
    tips = set()
    for page in [ORDER[0], ORDER[7]]:
        items = visuals(page)
        filters = {v["name"] for v in items if v["visual"]["visualType"] == "slicer"}
        assert len(filters) == (4 if page == ORDER[7] else 3)
        for hidden in [True, False]:
            view = [v for v in items if bool(v.get("isHidden")) == hidden]
            types = [v["visual"]["visualType"] for v in view]
            if page == ORDER[0]:
                assert types.count("card") == 7
                assert types.count("lineChart") == types.count("tableEx") == 1
                table, = [v["name"] for v in view if v["visual"]["visualType"] == "tableEx"]
                links = read(PAGES / page / "page.json")["visualInteractions"]
                type_filter, = [i["name"] for i in items if i["name"] in filters
                                and "DimPropertyType" in str(i["visual"]["query"])]
                assert filters - {type_filter} == filters & {l["source"] for l in links
                                   if l["target"] == table and l["type"] == "NoFilter"}
            else:
                assert types.count("pivotTable") == 1
            for v in view:
                tooltip = v["visual"].get("visualContainerObjects", {}).get("visualTooltip")
                if tooltip:
                    tips.add(tooltip[0]["properties"]["section"]["expr"]["Literal"]["Value"].strip("'"))
    assert len(tips) == 2 and tips <= set(ORDER[8:])
    for key in tips:
        page = read(PAGES / key / "page.json")
        assert page["type"] == page["pageBinding"]["type"] == "Tooltip"
        assert page["visibility"] == "HiddenInViewMode"
        for v in visuals(key):
            box = v["position"]
            assert box["x"] + box["width"] <= page["width"]
            assert box["y"] + box["height"] <= page["height"]

def test_conditional_formatting_targets_rows():
    for page in (ORDER[0], ORDER[7]):
        for item in visuals(page):
            visual = item["visual"]
            if visual["visualType"] not in {"tableEx", "pivotTable"}:
                continue
            rules = [v for v in visual["objects"]["values"] if "selector" in v]
            assert len(rules) == (1 if visual["visualType"] == "tableEx" else 2)
            for rule in rules:
                assert rule["selector"]["data"] == [{"dataViewWildcard": {"matchingOption": 1}}]
                assert "Measure" in rule["properties"]["fontColor"]["solid"]["color"]["expr"]
