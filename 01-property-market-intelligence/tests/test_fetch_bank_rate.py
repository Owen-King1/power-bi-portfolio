"""Offline Bank Rate tests using a synthetic table and no live downloads."""

import csv
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
import json
from unittest.mock import MagicMock

import pytest
import requests

import fetch_bank_rate as bank


def page(rows, headline="4"):
    body = "".join(f"<tr><td>{d}</td><td>{v}</td></tr>" for d, v in rows)
    return (f"<p>Current official Bank Rate {headline}%</p><table><tr><th>Other</th></tr></table>"
            "<table><tr><th>Date Changed</th><th>Rate</th></tr>"
            f"{body}</table>").encode()


def test_century_and_sorting():
    changes = bank.parse_history(page([("05 Nov 26", "4.00"), ("20 Jan 75", "11.25"),
                                       ("13 Jan 00", "5.75")]), date(2026, 12, 1))
    assert list(changes) == [date(1975, 1, 20), date(2000, 1, 13), date(2026, 11, 5)]


@pytest.mark.parametrize("html", [
    b"<html>Access denied</html>", page([("05 Nov 26", "3.75")]),
    page([("05 Nov 26", "4")] * 2), page([("05 Nov 27", "4")]),
    page([("31 Feb 26", "4")]), page([("05 Nov 26", "NaN")]),
    page([("05 Nov 26", "400")], "400"),
])
def test_invalid_pages(html):
    with pytest.raises(ValueError):
        bank.parse_history(html, date(2026, 12, 1))


def test_month_end_and_carry_forward():
    changes = {date(2018, 8, 2): Decimal("0.75"), date(2020, 3, 11): Decimal("0.25"),
               date(2020, 3, 19): Decimal("0.10"), date(2020, 5, 1): Decimal("1.00")}
    rows = list(bank.monthly(changes, date(2020, 2, 1), date(2020, 5, 31)))
    assert [r[-1] for r in rows] == [Decimal("0.75"), Decimal("0.10"), Decimal("0.10")]
    assert rows[0][1] == date(2020, 2, 29)
    assert rows[-1][2] == date(2020, 3, 19)


def test_opening_rate_required():
    with pytest.raises(ValueError, match="opening"):
        list(bank.monthly({date(2000, 2, 1): 4}, date(2000, 1, 1), date(2001, 1, 1)))


def test_refresh_and_failure(tmp_path):
    session = MagicMock()
    response = session.get.return_value.__enter__.return_value
    response.status_code = 200
    start = date(1975, 1, 20)
    history = [(f"{d.day} {bank.MONTHS[d.month-1]} {d.year}", "5")
               for d in (start + timedelta(days=i) for i in range(258))]
    response.content = page(history + [("05 Nov 26", "4.00")])
    now = datetime(2026, 12, 19, tzinfo=timezone.utc)
    record = bank.refresh(session, tmp_path, now)
    assert record == bank.refresh(session, tmp_path, now)
    assert record["months"] == 323
    folder = tmp_path / record["folder"]
    with (folder / "monthly.csv").open() as data:
        assert list(csv.reader(data))[-1] == ["2026-11-01", "2026-11-30", "2026-11-05", "4.00"]
    response.content = page(history + [("01 Oct 26", "4.00")])
    with pytest.raises(ValueError, match="regressed"):
        bank.refresh(session, tmp_path, now)
    response.raise_for_status.side_effect = requests.HTTPError("403")
    with pytest.raises(requests.HTTPError):
        bank.refresh(session, tmp_path, now)
    assert json.loads((tmp_path / "latest.json").read_text()) == record
    assert len(list(tmp_path.iterdir())) == 2
