"""Check the design catalogue against the current TMDL, page list and approved presets."""
import csv
from pathlib import Path
import re
import tomllib

from powerbi.check_project import MAIN, ROOT, column_names

FOLDER = ROOT.parent / "dax"
MODEL = ROOT / "UKProperty.SemanticModel" / "definition" / "tables"
SETTINGS = ROOT.parents[1] / "python" / "settings.toml"


def catalogue():
    with (FOLDER / "measures.csv").open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def test_dax_dependency_order():
    seen, names = set(), set()
    phase = 0
    for row in catalogue():
        key = row["ID"]
        assert re.fullmatch(r"[A-Z][0-9]{2}", key) and key not in seen
        name = row["Measure"].casefold()
        assert name and name not in names
        assert row["Definition"] and row["Acceptance"] and row["Folder"]
        assert row["Status"] in {"Planned", "In review", "Verified"}
        assert row["Visibility"] in {"Hidden", "Visible"}
        assert row["Format"] in {"Text", "GBP", "Index", "Percent", "Points", "Score",
                                 "ScoreDelta", "Multiple", "Month", "Date", "Timestamp",
                                 "Year", "Count", "Flag", "Number", "Dynamic"}
        assert row["Sources"] or row["DependsOn"], key
        assert set(row["DependsOn"].split()) <= seen, key
        assert row["Phase"].startswith("7.")
        assert int(row["Phase"].split(".")[1]) >= phase
        phase = int(row["Phase"].split(".")[1])
        names.add(name)
        seen.add(key)


def test_dax_bindings():
    inputs = set()
    fields = set()
    pages = set()
    for table in MODEL.glob("*.tmdl"):
        cols = column_names(table.read_text(encoding="utf-8-sig"))
        fields.update(f"{table.stem}[{col}]" for col in cols)
    for row in catalogue():
        assert row["Pages"]
        pages.update(row["Pages"].split())
        for target in filter(None, row["Sources"].split(";")):
            if target.startswith("@"):
                inputs.add(target)
            else:
                assert target in fields, (row["ID"], target)
    assert pages == {f"P{i}" for i in range(1, len(MAIN) + 1)}
    guide = (FOLDER / "README.md").read_text(encoding="utf8")
    assert inputs == set(re.findall(r"@[A-Za-z]+", guide))


def test_strategy_specification():
    settings = tomllib.loads(SETTINGS.read_text(encoding="utf8"))
    guide = (FOLDER / "README.md").read_text(encoding="utf8")
    for strategy, weights in settings["weights"].items():
        order = ["growth", "affordability", "activity", "stability", "momentum"]
        values = " | ".join(str(weights[f]) for f in order)
        assert f"| {strategy} | {values} |" in guide
        assert sum(weights.values()) == 100
    assert settings["screening"]["default_strategy"] == "balanced"
    assert settings["screening"]["shortlist_size"] == 5
    assert settings["screening"]["warn_below_annual_sales"] == 500


def test_implemented_measures():
    rows = {row["ID"]: row for row in catalogue() if row["Phase"].startswith("7.")}
    text = (MODEL / "Report Measures.tmdl").read_text(encoding="utf-8-sig")
    assert "column Placeholder" in text and "isHidden" in text.split("column Placeholder")[1]
    blocks = re.split(r"\n\tmeasure '", text)[1:]
    actual = {}
    for block in blocks:
        key = re.search(r"annotation CatalogueID = (\w+)", block)[1]
        if key in rows:
            assert key not in actual
            actual[key] = block.split("annotation CatalogueID")[0]
    assert set(actual) == set(rows) == (
        {f"M{i:02}" for i in range(1, 12)} | {f"{group}{i:02}" for group in "TE" for i in range(1, 15) if (group, i) != ("T", 13)}
        | {f"S{i:02}" for i in range(1, 7)}
        | {f"{group}{i:02}" for group, n in (("R", 13), ("I", 10), ("F", 11), ("Q", 8))
           for i in range(1, n + 1)}
    )
    for key, block in actual.items():
        row = rows[key]
        assert row["Status"] == "Verified"
        assert block.startswith(row["Measure"] + "' =")
        assert "displayFolder: " + row["Folder"] in block
        assert ("isHidden" in block) == (row["Visibility"] == "Hidden")
        assert ("formatString:" in block or "formatStringDefinition =" in block) == (row["Format"] not in {"Text", "Flag"})
        dependencies = {other for other, item in rows.items()
                        if f'[{item["Measure"]}]' in block}
        assert dependencies == set(row["DependsOn"].split()), key


def test_disconnected_budget():
    table = (MODEL / "Purchase Budget.tmdl").read_text(encoding="utf8")
    assert "GENERATESERIES ( 1000, 5000000, 1000 )" in table
    assert "Purchase Budget" not in (MODEL.parent / "relationships.tmdl").read_text(encoding="utf8")
    assert "Purchase Budget[Amount GBP]" in next(r["Sources"] for r in catalogue() if r["ID"] == "E01")
