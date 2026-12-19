# Bank of England · Official Bank Rate

[Project](../) · [Setup](python-setup.md) · [Collector](../python/fetch_bank_rate.py) · [Tests](../tests/test_fetch_bank_rate.py)

## Run from the property project folder

~~~powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe python/fetch_bank_rate.py
if ($LASTEXITCODE -ne 0) { throw "Bank Rate refresh failed" }
$meta = Get-Content data/raw/bank_rate/latest.json -Raw | ConvertFrom-Json
Import-Csv "data/raw/bank_rate/$($meta.folder)/monthly.csv" | Select-Object -Last 5
~~~

The collector reads the [official Bank Rate history](https://www.bankofengland.co.uk/boeapps/database/Bank-Rate.asp) and reconciles the latest rate against the page headline. Source credit goes to the Bank of England Database under its [database reuse terms](https://www.bankofengland.co.uk/legal/). Monthly observations are derived for this project.

## Reading the outputs

- **changes.csv** contains each published effective date and the rate in percentage points, including history before 2000.
- **monthly.csv** contains one row per completed London calendar month from the configured start. Join month_start to the HPI observation month. The effective_date identifies the last change on or before month_end. Future changes never fill earlier months. The current incomplete month is excluded even when a rate change is already known.
- **bank_rate_pct** stores 4.00 for 4%. Divide by 100 once for a Power BI percentage measure. Do not sum across months. Keep the mortgage simulator's borrowing rate independent.
- **latest.json** points to the verified local folder and records retrieval time, source, hashes, coverage and row counts. A changed output creates another snapshot. An identical run verifies and reuses the files. Run one collector instance at a time.

## Checks and limitations

Two live runs on 19 December 2026 produced identical output hashes. The source included 259 observations from 20 January 1975. The 323 completed months ran from January 2000 to November 2026. March 2020 closed at 0.10% following two changes and April carried forward the March 19 rate.

The scraper rejects malformed dates, duplicate dates, unexpected rates outside the review range of −5% to 30%, missing history, headline mismatches and regressions in coverage. An unsuccessful refresh leaves the previous pointer in place. Review any source redesign or historical correction before changing safeguards.

An initial generic HTTP client request returned 403. Both live runs succeeded with the portfolio's identifying user agent. If hosted access fails, review publisher access and retain the last validated snapshot. Hosted scheduling and distribution of processed files remain separate steps.
