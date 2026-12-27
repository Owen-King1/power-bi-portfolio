"""Check simulator input bindings, reset scope and independent reference values."""
from powerbi.check_project import ROOT, read
from powerbi.tests.generate_simulator import CASES, FIELDS, FORMATS, generate, simulate

REPORT = ROOT / "UKProperty.Report/definition"
PAGE = read(REPORT / "pages/pages.json")["pageOrder"][6]
ITEMS = {f.parent.name: read(f) for f in (REPORT / "pages" / PAGE / "visuals").glob("*/visual.json")}


def test_simulator_inputs_and_reset():
    reset, = [b for f in (REPORT / "bookmarks").glob("*.bookmark.json")
              if (b := read(f))["displayName"] == "07 · Reset inputs"]
    states = reset["explorationState"]["sections"][PAGE]["visualContainers"]
    controls = {k: d for k, d in ITEMS.items() if d["visual"]["visualType"] == "slicer"}
    assert set(states) == set(controls) == set(reset["options"]["targetVisualNames"])
    assert reset["options"]["suppressDisplay"] and reset["options"]["suppressActiveSection"]
    expected = {case + " " + name: FORMATS[i].format(values[i])
                for case, values in CASES.items() for i, name in enumerate(FIELDS)}
    for key, d in controls.items():
        v = d["visual"]
        col, = v["query"]["queryState"]["Values"]["projections"]
        tab = col["queryRef"].removesuffix(".Input")
        props = v["objects"]["general"][0]["properties"]
        assert props["selfFilterEnabled"]["expr"]["Literal"]["Value"] == "true"
        selection = v["objects"]["selection"][0]["properties"]
        assert selection["strictSingleSelect"]["expr"]["Literal"]["Value"] == "true"
        merge = states[key]["singleVisual"]["objects"]["merge"]
        assert merge["general"][0]["properties"]["filter"] == props["filter"]
        flt = props["filter"]["filter"]
        assert flt["From"][0]["Entity"] == tab
        clause = flt["Where"][0]["Condition"]["In"]
        assert clause["Expressions"][0]["Column"]["Property"] == "Input"
        assert clause["Values"][0][0]["Literal"]["Value"] == "'" + expected.pop(tab) + "'"
    assert not expected


def test_simulator_results_and_controls_fit():
    for hidden in (True, False):
        group = [d for d in ITEMS.values() if d["visual"]["visualType"] == "slicer"
                 or bool(d.get("isHidden")) == hidden]
        table, = [d for d in group if d["visual"]["visualType"] == "tableEx"]
        assert len(table["visual"]["objects"]["columnWidth"]) == 7
        data = [d["position"] for d in group if d["visual"]["visualType"] in ("slicer", "card", "tableEx")]
        assert len(data) == 26
        for i, pos in enumerate(data):
            for other in data[:i]:
                assert any(pos[a] + pos[b] <= other[a] or other[a] + other[b] <= pos[a]
                           for a, b in (("x", "width"), ("y", "height")))


def test_reference_schedule_and_generated_checks():
    assert simulate(200000, 25, 0, 25, 1000, 250, 0, 5) == (500, 250, 15000, 200000, 120000, 80000)
    assert simulate(200000, 100, 6, 25, 1000, 250, 0, 30) == (0, 750, 270000, 200000, 0, 200000)
    assert (ROOT.parent / "tests/simulator.dax").read_text(encoding="utf8") == generate()
