"""Offline fixtures exercise the complete refresh without contacting GOV.UK."""

import csv
import io
import json
import hashlib

import pytest
import requests

import fetch_hpi as hpi

BASE = "https://www.gov.uk/government/statistical-data-sets/uk-house-price-index-data-downloads-"
PAGE = BASE + "january-2027--2"
CSV = "https://publicdata.landregistry.gov.uk/UK-HPI-full-file-2027-01.csv"


def sample(price="300000"):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=sorted(hpi.REQUIRED))
    writer.writeheader()
    for stamp, sales in [("01/01/2000", ""), ("01/01/2027", "42000")]:
        writer.writerow(dict(Date=stamp, RegionName="United Kingdom", AreaCode=hpi.UK,
                             AveragePrice=price, Index="102.1", SalesVolume=sales))
    return stream.getvalue().encode()


class FixtureSession:
    def __init__(self):
        self.pages = {
            hpi.COLLECTION: (f'<a href="{PAGE}">new</a><a href="{BASE}december-2026">old</a>').encode(),
            PAGE: f'<a href="{CSV}?utm_source=test">full</a>'.encode(),
            CSV: sample(),
        }

    def get(self, url, **kwargs):
        response = requests.Response()
        response.status_code = 200
        response.raw = io.BytesIO(self.pages[url])
        return response


@pytest.fixture
def session(monkeypatch):
    monkeypatch.setattr(hpi, "MIN_ROWS", 2)
    monkeypatch.setattr(hpi, "MIN_AREAS", 1)
    return FixtureSession()


def test_repeat_and_revision(session, tmp_path):
    first = hpi.refresh(session, tmp_path)
    assert first["period"] == "2027-01"
    assert first["sha256"] == hashlib.sha256(sample()).hexdigest()
    assert hpi.refresh(session, tmp_path)["file"] == first["file"]
    assert len(list(tmp_path.glob("*/full.csv"))) == 1
    session.pages[CSV] = sample("301000")
    revised = hpi.refresh(session, tmp_path)
    assert revised["file"] != first["file"]
    assert (tmp_path / first["file"]).read_bytes() == sample()
    assert json.loads((tmp_path / "latest.json").read_text()) == revised


@pytest.mark.parametrize("bad", [
    b"<html>Unavailable</html>", sample("NaN"), sample("-1"),
    sample().replace(b"42000", b"-4"),
    sample().replace(b"01/01/2027", b"01/01/2000"),
    sample().replace(b"01/01/2027", b"01/02/2027"),
    sample().splitlines(keepends=True)[0],
    sample()[:-10],
])
def test_bad_data_keeps_last_good(session, tmp_path, bad):
    original = hpi.refresh(session, tmp_path)
    session.pages[CSV] = bad
    with pytest.raises(ValueError):
        hpi.refresh(session, tmp_path)
    assert json.loads((tmp_path / "latest.json").read_text()) == original
    assert (tmp_path / original["file"]).read_bytes() == sample()
    assert len(list(tmp_path.iterdir())) == 2


def test_interrupted_transfer(session, tmp_path, monkeypatch):
    original = hpi.refresh(session, tmp_path)

    def interrupt(*args):
        yield b"partial"
        raise requests.Timeout("interrupted")

    monkeypatch.setattr(requests.Response, "iter_content", interrupt)
    with pytest.raises(requests.Timeout):
        hpi.refresh(session, tmp_path)
    assert json.loads((tmp_path / "latest.json").read_text()) == original
    assert len(list(tmp_path.iterdir())) == 2


def test_changed_listing(session):
    session.pages[hpi.COLLECTION] = b"<html></html>"
    with pytest.raises(ValueError, match="No HPI"):
        hpi.discover(session)


def test_wrong_file_month(session):
    session.pages[PAGE] = session.pages[PAGE].replace(b"2027-01", b"2026-12")
    with pytest.raises(ValueError, match="matching full CSV"):
        hpi.discover(session)


def test_rollback(session, tmp_path):
    pointer = tmp_path / "latest.json"
    pointer.write_text('{"period":"2027-02"}')
    with pytest.raises(ValueError, match="older release"):
        hpi.refresh(session, tmp_path)
    assert json.loads(pointer.read_text())["period"] == "2027-02"
