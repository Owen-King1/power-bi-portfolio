"""Append a receipt for a successful hosted check, separate from the input bundle."""
import csv
from datetime import datetime, timezone
import hashlib
import json
import os

from property_config import METADATA

FIELDS = ["CheckedUTC", "RunID", "Attempt", "Trigger", "DataChanged", "HPIPeriod",
          "UKSalesThrough", "InputCommit", "ManifestSHA256", "RunURL"]


def append_receipt(folder, env, changed):
    data = (folder / "source_manifest.json").read_bytes()
    hpi = json.loads(data)["sources"]["hpi"]
    history = folder / "refresh_history.csv"
    run, attempt = env["GITHUB_RUN_ID"], env["GITHUB_RUN_ATTEMPT"]
    if history.exists():
        with history.open(encoding="utf8", newline="") as source:
            rows = csv.DictReader(source)
            if rows.fieldnames != FIELDS:
                raise ValueError("Unexpected refresh history columns")
            if any((row["RunID"], row["Attempt"]) == (run, attempt) for row in rows):
                raise ValueError("Duplicate run receipt")
    with history.open("a", encoding="utf8", newline="") as target:
        writer = csv.writer(target, lineterminator="\n")
        if target.tell() == 0:
            writer.writerow(FIELDS)
        writer.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), run,
                         attempt, env["GITHUB_EVENT_NAME"], changed, hpi["period"],
                         hpi["latest_uk_sales"], env["GITHUB_SHA"], hashlib.sha256(data).hexdigest(),
                         f"{env['GITHUB_SERVER_URL']}/{env['GITHUB_REPOSITORY']}/actions/runs/{run}"])


if __name__ == "__main__":
    append_receipt(METADATA, os.environ, os.environ["DATA_CHANGED"] == "true")
