"""Regression checks for the integrated scoring and simulation model."""
import re
import tomllib
from powerbi.tests.reconcile_strategy import ROOT, rank

TABLES = ROOT / "powerbi/project/UKProperty.SemanticModel/definition/tables"


def test_exact_rank_keys():
    assert rank({"a": 10, "b": 20, "c": 20}) == {"a": 0, "b": 3, "c": 3}
    assert rank(dict.fromkeys(range(6), 7)) == dict.fromkeys(range(6), 5)
    assert rank({"one": 1}) == {}


def test_weight_presets_match_settings():
    settings = tomllib.loads((ROOT / "python/settings.toml").read_text(encoding="utf8"))
    text = (TABLES / "Report Measures.tmdl").read_text(encoding="utf8")
    block = text.split("measure 'Factor Weight %' =")[1].split('"Custom",')[0]
    for key, weights in settings["weights"].items():
        name = key.replace("_", " ").capitalize()
        section = block.split(f'"{name}", SWITCH')[1].split("SWITCH")[0]
        actual = {k.lower(): int(v) for k, v in re.findall(r'"(\w+)", (\d+)', section)}
        assert actual == weights


def test_scenario_inputs_are_independent():
    text = (TABLES / "Report Measures.tmdl").read_text(encoding="utf8")
    for case in ("Conservative", "Base", "Optimistic"):
        for item in ("Purchase", "Deposit", "Mortgage", "Term", "Holding", "Rent", "Costs", "Growth"):
            name = f"{case} {item}"
            assert f"'{name}'[" in text
            assert "GENERATESERIES" in (TABLES / f"{name}.tmdl").read_text(encoding="utf8")
    assert "formatStringDefinition =" in text
