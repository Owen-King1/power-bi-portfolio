"""Verify a local or published bundle against the checked-in manifest."""
import argparse
import hashlib
import json
from urllib.parse import quote

import requests

from property_config import DATA

BASE = "https://raw.githubusercontent.com/Owen-King1/power-bi-portfolio/"
PROJECT = "/01-property-market-intelligence/data/"


def verify(folder=DATA, revision=None):
    path = "metadata/source_manifest.json"
    local = (folder / path).read_bytes()
    manifest = json.loads(local)
    files = {**manifest["files"], path: hashlib.sha256(local).hexdigest()}
    with requests.Session() as session:
        for name, expected in files.items():
            if revision:
                response = session.get(BASE + quote(revision, safe="") + PROJECT + name, timeout=90)
                response.raise_for_status()
                data = response.content
            else:
                data = (folder / name).read_bytes()
            if hashlib.sha256(data).hexdigest() != expected:
                raise ValueError(f"Checksum mismatch for {name}")
    print(f"Verified {len(files)} files at {revision or folder}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--revision", help="GitHub commit or branch to check against the local manifest")
    verify(revision=parser.parse_args().revision)
