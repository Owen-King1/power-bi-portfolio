"""Offline regression checks run by the existing refresh workflow's pytest step."""
import re

import pandas as pd
import pytest

from powerbi.check_project import ROOT, check, column_names
from powerbi.validate_model import DATA, METRICS, audit, generate, source


def test_model_contract():
    check(ROOT)


def test_reconciliation_matches_imported_facts():
    folder = ROOT / "UKProperty.SemanticModel" / "definition" / "tables"
    tables = {path.stem: path.read_text(encoding="utf-8-sig")
              for path in folder.glob("Fact*.tmdl") if path.stem[4].isupper()}
    dax = generate()
    names = re.findall(r'ROW\("Fact", "(\w+)"', dax)
    assert len(names) == len(set(names)) == len(tables)
    assert set(names) == set(tables)
    for table, column in re.findall(r"(Fact\w+)\[([^\]]+)\]", dax):
        assert column in column_names(tables[table]), (table, column)


@pytest.mark.parametrize("series", sorted(set(METRICS) - {"data_quality", "events", "bank_rate_changes"}))
def test_published_periods(series):
    frame = pd.read_csv(DATA / "processed" / f"{series}.csv")
    if series == "earnings":
        assert sorted(frame.Year.unique()) == list(range(2002, frame.Year.max() + 1))
        return
    dates = pd.to_datetime(frame.Date, format="%Y-%m-%d")
    assert dates.dt.day.eq(1).all()
    assert pd.date_range(dates.min(), dates.max(), freq="MS").difference(dates).empty
    if series in {"house_prices", "interest_rates", "inflation", "sales_volumes"}:
        assert dates.min() == pd.Timestamp("2000-01-01")
    if series == "house_prices":
        uk = dates[frame.AreaCode.eq("K02000001")].sort_values()
        ni = dates[frame.AreaCode.eq("N92000002")].sort_values()
        assert list(uk) == list(pd.date_range("2000-01-01", dates.max(), freq="MS"))
        assert list(ni) == list(pd.date_range("2000-03-01", ni.max(), freq="3MS"))


def test_partial_segment_and_zero_volume(tmp_path):
    folder = tmp_path / "processed"
    folder.mkdir()
    (folder / "property_conditions.csv").write_text(
        "Date,AreaCode,NewPrice,NewIndex,NewSalesVolume,OldPrice,OldIndex,OldSalesVolume\n"
        "2001-01-01,E06000001,,,0,10000,89,5\n"
        "2001-02-01,E06000001,,,,20000,98,\n", encoding="utf-8")
    frame = source("property_conditions", tmp_path)
    assert len(frame) == 3
    assert frame.Price.isna().sum() == 1
    assert frame.SalesVolume.count() == 2
    assert frame.SalesVolume.eq(0).sum() == 1


def test_rate_is_scaled_once():
    frame = pd.DataFrame({"Date": ["2000-01-01"], "bank_rate_pct": [5.75]})
    _, checks = audit("interest_rates", frame)
    assert any("(0.057500)" in assertion for assertion in checks)


def test_reject_missing_observation_date():
    with pytest.raises(ValueError, match="Missing observation dates"):
        audit("inflation", pd.DataFrame({"Date": [None], "CPI": [108.1]}))
