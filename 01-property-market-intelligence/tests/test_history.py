import csv
import hashlib
import pytest

from record_refresh import append_receipt


def test_receipt(tmp_path):
    env = dict(GITHUB_RUN_ID="123", GITHUB_RUN_ATTEMPT="1", GITHUB_EVENT_NAME="schedule",
               GITHUB_SHA="abcdef", GITHUB_SERVER_URL="https://github.com",
               GITHUB_REPOSITORY="example/test")
    manifest = tmp_path / "source_manifest.json"
    manifest.write_text('{"sources":{"hpi":{"period":"2026-10","latest_uk_sales":"2026-08"}}}')
    append_receipt(tmp_path, env, False)
    with pytest.raises(ValueError, match="Duplicate"):
        append_receipt(tmp_path, env, True)
    env["GITHUB_RUN_ATTEMPT"] = "2"
    append_receipt(tmp_path, env, True)
    with (tmp_path / "refresh_history.csv").open() as handle:
        rows = list(csv.DictReader(handle))
    assert [r["DataChanged"] for r in rows] == ["False", "True"]
    assert rows[-1]["ManifestSHA256"] == hashlib.sha256(manifest.read_bytes()).hexdigest()
    assert rows[-1]["RunURL"].endswith("/actions/runs/123")
