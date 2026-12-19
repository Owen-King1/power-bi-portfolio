# Refresh and verification

[Environment setup](python-setup.md) · [Data dictionary and attribution](../data/) · [Published coverage](../data/metadata/coverage.csv)

Run from the property project folder in PowerShell after installing the pinned environment.

~~~powershell
.\.venv\Scripts\python.exe python/refresh.py
if ($LASTEXITCODE -ne 0) { throw "Refresh failed" }
.\.venv\Scripts\python.exe -m pytest -q
if ($LASTEXITCODE -ne 0) { throw "Tests failed" }
git status --short
~~~

The command downloads and builds locally. It never commits or pushes. Review updated coverage and failed checks before publishing. Run one process at a time. The [weekly workflow](automation.md) handles GitHub publication. The Power BI service refresh is a separate step.

## Workflow

1. [HPI](hpi-collection.md) and [Bank Rate](bank-rate-collection.md) collectors validate independent local snapshots.
2. [ONS collection](../python/fetch_ons.py) downloads monthly CPI, the latest listed PIPR workbook, ASHE annual archives, and fixed-vintage ArcGIS features. Revised earnings editions take priority over provisional ones. Older archives are reused when their URLs match. On a fresh machine all archives are downloaded. Use python/fetch_ons.py --resume to reuse downloads after a transfer failure. The vintage of the two geography products requires review when districts change.
3. [ONS parsing](../python/ons_tables.py) pairs full-time annual pay with its uncertainty measure. Only compatible codes enter the output. The map preserves polygon rings and islands. [Build](../python/build_data.py) checks source hashes, keys, market coverage, signs, dates and counts before replacing files. A decrease in table rows or reporting horizon requires manual review. If a file move fails, the builder attempts to restore previous files. This is a single-writer process. Avoid reading during replacement.
4. For a rebuild without downloads, run python/build_data.py with the same interpreter after a successful collection. Raw caches and temporary builds stay out of Git. The dated events file is curated manually.
5. Run python/verify_data.py to check local hashes. Add --revision main on a clean checkout matching GitHub to download and verify the public bundle. A Git commit ID can be substituted for main. The wrapper runs local integrity checks automatically.

## Reference checks for the December 2026 build

| Observation | Expected |
|---|---|
| UK headline HPI, October 2026 | £272,566 and index 104.5 |
| UK January 2000 CPI | 71.9 |
| UK full-time annual median pay, 2025 revised | £39,157.20 |
| UK published private rent, November 2026 | £1,415 per month |
| Matched districts on map | 360 |
| GB districts with 24 sales months and 61 price months through August 2026 | 349 |
| Districts with 2025 median pay in that group | 348 |

The quality file is a screening input. It does not establish investment suitability. The first build exposes uncertainty through CVPct without imposing a new rejection threshold.
