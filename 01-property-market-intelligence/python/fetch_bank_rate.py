"""Collect official Bank Rate changes and derive completed UK calendar months."""

from bisect import bisect_right
from calendar import monthrange
import csv
from datetime import date, datetime, timezone
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo

from bs4 import BeautifulSoup
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from property_config import RAW, load_settings

URL = "https://www.bankofengland.co.uk/boeapps/database/Bank-Rate.asp"
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def parse_history(html, today):
    soup = BeautifulSoup(html, "html.parser")
    tables = [t for t in soup.select("table")
              if [th.get_text(strip=True) for th in t.select("th")] == ["Date Changed", "Rate"]]
    if len(tables) != 1:
        raise ValueError("Expected one official rate table")
    changes = {}
    for row in tables[0].select("tr")[1:]:
        stamp, value = [cell.get_text(strip=True) for cell in row.select("td")]
        match = re.fullmatch(r"(\d{1,2}) ([A-Za-z]{3}) (\d{2}|\d{4})", stamp)
        if not match or not re.fullmatch(r"-?\d+(?:\.\d+)?", value):
            raise ValueError(f"Unexpected Bank Rate row: {stamp} {value}")
        year = int(match[3])
        if len(match[3]) == 2:
            # The published table begins in 1975. Avoid platform-specific %y cutoffs.
            year += 1900 if year >= 75 else 2000
        day = date(year, MONTHS.index(match[2]) + 1, int(match[1]))
        rate = Decimal(value)
        if day in changes or day > today or not -5 <= rate <= 30:
            raise ValueError(f"Review date or rate for {day}")
        changes[day] = rate
    headline = re.search(r"Current official Bank Rate\s+(-?\d+(?:\.\d+)?)\s*%",
                         " ".join(soup.stripped_strings))
    if not changes or not headline or Decimal(headline[1]) != changes[max(changes)]:
        raise ValueError("Current rate does not reconcile to latest change")
    return dict(sorted(changes.items()))


def monthly(changes, start, today):
    dates = sorted(changes)
    if start.day != 1 or not dates or dates[0] > start:
        raise ValueError("Missing opening rate or invalid start date")
    month = start
    while month < today.replace(day=1):
        end = month.replace(day=monthrange(month.year, month.month)[1])
        effective = dates[bisect_right(dates, end) - 1]
        yield month, end, effective, changes[effective]
        month = date(month.year + month.month // 12, month.month % 12 + 1, 1)


def write_csv(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def checksum(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def refresh(session, root=RAW / "bank_rate", now=None):
    with session.get(URL, timeout=(10, 45), allow_redirects=False) as response:
        response.raise_for_status()
        if response.status_code != 200:
            raise ValueError(f"Unexpected status {response.status_code}")
        html = response.content
    now = now or datetime.now(timezone.utc)
    today = now.astimezone(ZoneInfo("Europe/London")).date()
    start = load_settings()["report"]["start_date"]
    changes = parse_history(html, today)
    if len(changes) < 259 or min(changes) != date(1975, 1, 20):
        raise ValueError("History shorter than discovery baseline")
    rows = list(monthly(changes, start, today))
    if not rows:
        raise ValueError("No complete reporting months")
    root.mkdir(parents=True, exist_ok=True)
    pointer = root / "latest.json"
    if pointer.exists():
        old = json.loads(pointer.read_text())
        if (len(changes) < old["changes"] or max(changes).isoformat() < old["latest_change"]
                or rows[-1][1].isoformat() < old["last_month_end"]):
            raise ValueError("History regressed. Review source before replacing files")
    with TemporaryDirectory(dir=root) as tmp:
        stage = Path(tmp) / "snapshot"
        stage.mkdir()
        write_csv(stage / "changes.csv", ["effective_date", "bank_rate_pct"], changes.items())
        write_csv(stage / "monthly.csv",
                  ["month_start", "month_end", "effective_date", "bank_rate_pct"], rows)
        hashes = {name: checksum(stage / name) for name in ("changes.csv", "monthly.csv")}
        key = hashlib.sha256("".join(hashes.values()).encode()).hexdigest()
        target = root / key
        record = dict(source=URL, retrieved_utc=now.isoformat(), folder=key, sha256=hashes,
                      changes=len(changes), latest_change=max(changes).isoformat(),
                      current_rate_pct=str(changes[max(changes)]), months=len(rows),
                      first_month=rows[0][0].isoformat(), last_month_end=rows[-1][1].isoformat())
        payload = json.dumps(record, indent=2) + "\n"
        if target.exists():
            if any(checksum(target / name) != digest for name, digest in hashes.items()):
                raise ValueError("Stored Bank Rate files failed verification")
        else:
            (stage / "manifest.json").write_text(payload, encoding="utf-8")
            stage.rename(target)
        temporary = Path(tmp) / "latest.json"
        temporary.write_text(payload, encoding="utf-8")
        temporary.replace(pointer)
    return record


def main():
    with requests.Session() as session:
        session.headers["User-Agent"] = "PowerBI-Portfolio/1.0 (+https://github.com/Owen-King1/power-bi-portfolio)"
        session.mount("https://", HTTPAdapter(max_retries=Retry(
            total=3, backoff_factor=1, status_forcelist=(429, 500, 502, 503, 504))))
        print(json.dumps(refresh(session), indent=2))


if __name__ == "__main__":
    try:
        main()
    except (requests.RequestException, ValueError, OSError, csv.Error) as error:
        sys.exit(f"Bank Rate refresh failed: {error}")
