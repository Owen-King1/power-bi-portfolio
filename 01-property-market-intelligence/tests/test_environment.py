from datetime import date
from io import BytesIO

import pandas as pd
import pytest
import requests
import xlrd
from bs4 import BeautifulSoup

import property_config as project


def test_approved_defaults():
    config = project.load_settings()
    assert config["report"]["start_date"] == date(2000, 1, 1)
    assert config["report"]["historical_events_timeline"]
    screening = config["screening"]
    assert screening["warn_below_annual_sales"] == 500
    assert screening["default_strategy"] == "balanced"
    assert set(screening["area_prefixes"]) == {"E06", "E07", "E08", "E09", "W06", "S12"}
    assert set(config["weights"]) == {"balanced", "growth_focused", "risk_averse"}


def test_reject_bad_weights(tmp_path):
    settings = tmp_path / "bad.toml"
    settings.write_text(project.SETTINGS.read_text().replace("growth = 30", "growth = 31"))
    with pytest.raises(ValueError, match="Invalid weights"):
        project.load_settings(settings)


def test_paths_independent_of_working_directory(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    assert project.load_settings()["report"]["currency"] == "GBP"
    for folder in (project.PROCESSED, project.LOOKUPS, project.METADATA):
        assert folder.is_dir()


def test_offline_html():
    response = requests.Response()
    response.status_code = 200
    response.raise_for_status()
    assert BeautifulSoup("<td>London</td>", "html.parser").td.text == "London"


def test_excel_round_trip():
    assert xlrd.__version__
    stream = BytesIO()
    sample = pd.DataFrame({"area": ["Test"], "price": [200000]})
    sample.to_excel(stream, engine="openpyxl", index=False)
    stream.seek(0)
    pd.testing.assert_frame_equal(sample, pd.read_excel(stream, engine="openpyxl"))
