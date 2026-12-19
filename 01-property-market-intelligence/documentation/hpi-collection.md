# UK House Price Index collection

[Project](../) · [Python setup](python-setup.md) · [Source register](data-sources.md) · [Collector](../python/fetch_hpi.py)

## Run on demand

After setup, run from the property project folder in PowerShell. Use one refresh process at a time.

~~~powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe python/fetch_hpi.py
if ($LASTEXITCODE -ne 0) { throw "HPI refresh failed" }
$latest = Get-Content data/raw/hpi/latest.json -Raw | ConvertFrom-Json
Get-FileHash (Join-Path data/raw/hpi $latest.file) -Algorithm SHA256
~~~

The printed hash should match the manifest's sha256 field, ignoring case. The first command runs offline tests. The second requires public internet access and prints the retrieval record.

## How the collector decides what to keep

1. Read the [GOV.UK collection](https://www.gov.uk/government/collections/uk-house-price-index-reports) and select the newest dated data download by reporting month. Follow only a unique matching full CSV on the Land Registry host. A changed link pattern or ambiguous match stops the refresh.
2. Download to a temporary directory with timeouts, transient HTTP retries and a 200 MB ceiling. Check the core schema, row widths, month keys, geography codes, positive prices and indices, optional sales counts and duplicate keys. Preserve the full original bytes including pre-2000 records for later calculations.
3. Require UK coverage in January 2000 and the release month, UK sales observations, at least 150,000 rows and 400 latest-period areas. Stop on older releases or declines in row or latest-area counts. These are discovery-based safeguards. Review legitimate changes against the official release before changing thresholds.
4. Keep each distinct file under data/raw/hpi by period and SHA-256 with its first manifest. A repeat download checks the existing file. A revised file gets its own directory. Replace latest.json only after validation. This file records the latest successful retrieval time in UTC, source URLs, counts, checksum, UK sales period and relative file path.

A failure returns a non-zero exit code. Inspect the error and the official release before retrying. The last accepted pointer remains available locally. These checks do not validate every optional segment or prove that all published figures are final.

## Verification

Two live runs on 19 December 2026 selected the [October release](https://www.gov.uk/government/statistical-data-sets/uk-house-price-index-data-downloads-october-2026). Both produced one shared 35,350,468-byte CSV with 153,135 rows, 54 columns and 405 area codes. The checksum matched the discovery snapshot. UK sales ended in August 2026.

Raw snapshots and local manifests are ignored by Git. Scheduled execution, persistence across hosted runners and processed Power BI files are separate milestones.
