"""Download ONS source files into an ignored, checksum-verified cache."""
import hashlib
import json
import re
import sys
import time
from datetime import datetime, timezone
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from property_config import RAW

CACHE = RAW / "ons"
RENT = "https://www.ons.gov.uk/economy/inflationandpriceindices/datasets/priceindexofprivaterentsukmonthlypricestatistics"
PAY = "https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/earningsandworkinghours/datasets/placeofresidencebylocalauthorityashetable8"
CPI = "https://www.ons.gov.uk/generator?uri=/economy/inflationandpriceindices/timeseries/d7bt/mm23&format=csv"
GIS = "https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/"
REGIONS = GIS + "LAD25_RGN25_EN_LU_v2/FeatureServer/0/query?where=1%3D1&outFields=*&returnGeometry=false&f=json"
MAP = GIS + "Local_Authority_Districts_DEC_2025_Boundaries_UK_BUC/FeatureServer/0/query?where=1%3D1&outFields=LAD25CD,LAD25NM&outSR=4326&geometryPrecision=5&f=geojson"


def links(session, url, extension):
    response = session.get(url, timeout=45)
    response.raise_for_status()
    for a in BeautifulSoup(response.content, "html.parser").select("a[href]"):
        href = a["href"]
        if href.startswith("/file?uri=/") and href.endswith(extension):
            yield urljoin(url, href)


def fetch(reuse=False):
    CACHE.mkdir(parents=True, exist_ok=True)
    with requests.Session() as session:
        session.headers["User-Agent"] = "PowerBI-Portfolio/1.0 (+https://github.com/Owen-King1/power-bi-portfolio)"
        session.mount("https://", HTTPAdapter(max_retries=Retry(
            total=3, backoff_factor=1, status_forcelist=(429, 500, 502, 503, 504))))
        targets = {"cpi": CPI, "regions": REGIONS, "boundaries": MAP,
                   "rents": next(links(session, RENT, ".xlsx"))}
        for url in links(session, PAY, ".zip"):
            edition = url.split("/")[-2]
            year = edition[:4]
            if re.fullmatch("20[0-9]{2}", year):
                key = "pay" + year
                if key not in targets or "revised" in edition:
                    targets[key] = url
        if len(targets) < 29:
            raise ValueError("Missing annual earnings downloads")
        records = {}
        for name, url in targets.items():
            index = CACHE / (name + ".json")
            if index.exists():
                old = json.loads(index.read_text())
                if old["url"] == url and (reuse or (name.startswith("pay") and
                        int(name[3:]) < datetime.now().year - 2)):
                    if (CACHE / old["sha256"]).exists():
                        records[name] = old
                        continue
            print("Downloading", name, flush=True)
            response = session.get(url, timeout=90)
            response.raise_for_status()
            data = response.content
            if name in ("boundaries", "regions"):
                if len(response.json().get("features", [])) < 295:
                    raise ValueError("Geographic service returned incomplete results")
            elif name == "cpi":
                if b"D7BT" not in data[:300]:
                    raise ValueError("Unexpected CPI file")
            elif not data.startswith(b"PK"):
                raise ValueError("Expected ZIP or XLSX")
            digest = hashlib.sha256(data).hexdigest()
            path = CACHE / digest
            tmp = CACHE / "download.tmp"
            tmp.write_bytes(data)
            tmp.replace(path)
            records[name] = dict(url=url, sha256=digest, retrieved_utc=datetime.now(timezone.utc).isoformat())
            index.write_text(json.dumps(records[name]))
            time.sleep(0.5)
        tmp = CACHE / "pending.json"
        tmp.write_text(json.dumps(records, indent=2))
        tmp.replace(CACHE / "sources.json")


if __name__ == "__main__":
    fetch("--resume" in sys.argv)
