"""Fetch the latest official UK HPI release. Run from any working directory."""

import csv
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from property_config import RAW

COLLECTION = "https://www.gov.uk/government/collections/uk-house-price-index-reports"
RELEASE = re.compile(r"/government/statistical-data-sets/uk-house-price-index-data-downloads-([a-z]+)-(\d{4})(?:--\d+)?")
MONTHS = "january february march april may june july august september october november december".split()
UK = "K02000001"
# Lower bounds based on the October 2026 discovery snapshot.
MIN_ROWS, MIN_AREAS = 150_000, 400
REQUIRED = set("Date RegionName AreaCode AveragePrice Index SalesVolume DetachedPrice "
               "SemiDetachedPrice TerracedPrice FlatPrice CashPrice MortgagePrice "
               "FTBPrice FOOPrice NewPrice OldPrice".split())


def links(session, url, host):
    with session.get(url, timeout=(10, 30), allow_redirects=False) as response:
        check_response(response)
        page = BeautifulSoup(response.content, "html.parser")
    for anchor in page.select("a[href]"):
        link = urlsplit(urljoin(url, anchor["href"]))
        if link.scheme == "https" and link.netloc == host:
            yield link._replace(query="", fragment="")


def check_response(response):
    response.raise_for_status()
    if response.status_code != 200:
        raise ValueError(f"Unexpected HTTP status {response.status_code}")


def discover(session):
    releases = {}
    for link in links(session, COLLECTION, "www.gov.uk"):
        match = RELEASE.fullmatch(link.path)
        if match and match[1] in MONTHS:
            period = f"{match[2]}-{MONTHS.index(match[1]) + 1:02}"
            releases.setdefault(period, set()).add(link.geturl())
    if not releases:
        raise ValueError("No HPI downloads found on the GOV.UK collection")
    period = max(releases)
    if len(releases[period]) != 1:
        raise ValueError("Ambiguous latest release")
    release = next(iter(releases[period]))
    files = {link.geturl() for link in links(session, release, "publicdata.landregistry.gov.uk")
             if link.path.endswith(f"/UK-HPI-full-file-{period}.csv")}
    if len(files) != 1:
        raise ValueError(f"Expected one matching full CSV for {period}")
    return period, release, files.pop()


def download(session, url, path):
    digest = hashlib.sha256()
    with session.get(url, stream=True, timeout=(10, 90), allow_redirects=False) as response:
        check_response(response)
        with path.open("wb") as output:
            for block in response.iter_content(1024 * 1024):
                if output.tell() + len(block) > 200_000_000:
                    raise ValueError("Unexpected file size")
                output.write(block)
                digest.update(block)
    return digest.hexdigest()


def validate(path, period):
    seen, codes, current = set(), set(), set()
    latest_sales = ""
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = csv.reader(source, strict=True)
        header = next(rows, [])
        if not REQUIRED.issubset(header) or len(set(header)) != len(header):
            raise ValueError("Missing or duplicate HPI columns")
        positions = [header.index(k) for k in
                     ("Date", "AreaCode", "RegionName", "AveragePrice", "Index", "SalesVolume")]
        for row in rows:
            try:
                if len(row) != len(header):
                    raise ValueError("Wrong field count")
                stamp, code, name, price, index, sales = (row[i] for i in positions)
                if not re.fullmatch(r"01/(0[1-9]|1[0-2])/\d{4}", stamp):
                    raise ValueError("Expected first of month")
                month = stamp[6:] + "-" + stamp[3:5]
                if month > period or not name.strip() or not re.fullmatch("[A-Z][0-9]{8}", code):
                    raise ValueError("Unexpected month or geography")
                if (code, month) in seen:
                    raise ValueError("Duplicate area and month")
                if not all(math.isfinite(n) and n > 0 for n in (float(price), float(index))):
                    raise ValueError("Invalid price or index")
                if sales and not sales.isdecimal():
                    raise ValueError("Invalid sales count")
            except ValueError as error:
                raise ValueError(f"Line {rows.line_num}: {error}") from error
            seen.add((code, month))
            codes.add(code)
            if month == period:
                current.add(code)
            if code == UK and sales:
                latest_sales = max(latest_sales, month)
    if (len(seen) < MIN_ROWS or len(current) < MIN_AREAS or UK not in current
            or (UK, "2000-01") not in seen or not latest_sales):
        raise ValueError("Incomplete release or missing UK coverage")
    return dict(rows=len(seen), columns=len(header), areas=len(codes),
                latest_areas=len(current), latest_uk_sales=latest_sales)


def refresh(session, root=RAW / "hpi"):
    period, release, url = discover(session)
    root.mkdir(parents=True, exist_ok=True)
    pointer = root / "latest.json"
    previous = json.loads(pointer.read_text()) if pointer.exists() else None
    if previous and period < previous["period"]:
        raise ValueError("Refusing an older release")
    with TemporaryDirectory(dir=root) as tmp:
        folder = Path(tmp)
        path = folder / "full.csv"
        digest = download(session, url, path)
        stats = validate(path, period)
        if previous and (stats["rows"] < previous["rows"] or stats["latest_areas"] < previous["latest_areas"]):
            raise ValueError("Row or area count decreased. Review the release before replacing data")
        target = root / f"{period}-{digest}"
        record = dict(period=period, release_url=release, csv_url=url,
                      retrieved_utc=datetime.now(timezone.utc).isoformat(),
                      sha256=digest, file=f"{target.name}/full.csv", **stats)
        payload = json.dumps(record, indent=2) + "\n"
        if not target.exists():
            snapshot = folder / "snapshot"
            snapshot.mkdir()
            path.rename(snapshot / "full.csv")
            (snapshot / "manifest.json").write_text(payload, encoding="utf-8")
            snapshot.rename(target)
        else:
            with (target / "full.csv").open("rb") as stored:
                if hashlib.file_digest(stored, "sha256").hexdigest() != digest:
                    raise ValueError("Stored snapshot checksum mismatch")
        temporary = folder / "latest.json"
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
        sys.exit(f"HPI refresh failed: {error}")
