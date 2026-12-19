from pathlib import Path
import json

import pandas as pd
import pytest

from build_data import calendar_check, checked, digest, publish, validate
from ons_tables import inflation, topology
from property_config import DATA
from verify_data import verify


def test_cpi_excludes_quarters_and_years(tmp_path):
    file = tmp_path / "sample.csv"
    file.write_text("CDID,D7BT\n1999 DEC,71\n2000,72\n2000 Q1,72\n2000 JAN,71.9\n")
    assert inflation(file, "2000-01-01").values.tolist() == [["2000-01-01", 71.9]]
    file.write_text("CDID,OTHER\n")
    with pytest.raises(ValueError):
        inflation(file, "2000-01-01")


@pytest.mark.parametrize("dates", [["2000-01-01", "2000-03-01"], ["2000-02-01"]])
def test_missing_month(dates):
    with pytest.raises(ValueError):
        calendar_check(pd.DataFrame({"Date": dates}), "2000-01-01")


@pytest.mark.parametrize("keys,values", [(["a", "a"], [1, 2]), ([None], [1]), (["b"], [-1])])
def test_bad_keys_or_amounts(keys, values):
    with pytest.raises(ValueError):
        validate(pd.DataFrame({"key":keys, "amount":values}), ["key"], ["amount"])


def test_unmatched_boundaries():
    with pytest.raises(ValueError, match="coverage"):
        topology([], {"E00000000"})


def test_integrity_failure(tmp_path):
    file = tmp_path / "input"
    file.write_bytes(b"original")
    checksum = digest(file)
    file.write_bytes(b"changed")
    with pytest.raises(ValueError):
        checked(file, checksum)


def test_rollback_during_replacement(tmp_path, monkeypatch):
    stage, dest = tmp_path / "stage", tmp_path / "published"
    (stage / "metadata").mkdir(parents=True)
    dest.mkdir()
    for name in ["a", "b"]:
        (stage / name).write_text("candidate")
        (dest / name).write_text("prior")
    (stage / "metadata/source_manifest.json").write_text(json.dumps(
        {"files": {name: digest(stage / name) for name in ("a","b")}}))
    replace = Path.replace

    def fail_second(path, other):
        if path == stage / "b":
            raise OSError("simulated failure")
        return replace(path, other)

    monkeypatch.setattr(Path, "replace", fail_second)
    with pytest.raises(OSError):
        publish(stage, dest)
    assert [p.read_text() for p in dest.iterdir()] == ["prior", "prior"]


def test_published_files():
    verify()


def test_screening_matches_sales():
    quality = pd.read_csv(DATA / "metadata/data_quality.csv").set_index("AreaCode")
    assert len(quality) >= 349
    sales = pd.read_csv(DATA / "processed/sales_volumes.csv")
    assert not sales.AreaCode.str.startswith("N").any()
    end = quality.SalesThrough.unique().item()
    start = (pd.Timestamp(end) - pd.DateOffset(months=11)).strftime("%Y-%m-%d")
    totals = sales[sales.Date.between(start, end)].groupby("AreaCode").SalesVolume.sum(min_count=12)
    pd.testing.assert_series_equal(totals.reindex(quality.index), quality.Sales12M,
                                   check_names=False, check_dtype=False)
    assert (quality.ThinMarket == (quality.Sales12M < 500)).all()
    assert (quality.MissingPay == quality.MedianPayGBP.isna()).all()


def test_map_and_rent_coverage():
    geo = pd.read_csv(DATA / "lookups/geography.csv")
    mapping = json.loads((DATA / "lookups/boundaries.topojson").read_text(encoding="utf8"))
    objects = mapping["objects"]["Districts"]["geometries"]
    assert {obj["id"] for obj in objects} == set(geo.loc[geo.Level == "District", "AreaCode"])
    for obj in objects:
        for polygon in obj["arcs"]:
            for ring in polygon:
                arc = mapping["arcs"][ring[0]]
                assert arc[0] == arc[-1]
    rent = pd.read_csv(DATA / "processed/rental_prices.csv")
    assert not rent.AreaCode.str.startswith(("S12", "N09")).any()


def test_quarterly_ni_prices():
    prices = pd.read_csv(DATA / "processed/house_prices.csv")
    ni = prices[prices.AreaCode.str.startswith("N")]
    assert set(ni.Date.str[5:7]) == {"03","06","09","12"}
    assert ni.MonthlyChangePct.isna().all()


def test_manifest_matches_git_line_endings():
    assert b"\r" not in (DATA / "metadata/source_manifest.json").read_bytes()
