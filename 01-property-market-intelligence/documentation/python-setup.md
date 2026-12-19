# Python setup

[Project](../) · [Data sources](data-sources.md) · [Reporting defaults](../python/settings.toml)

Phase 4.1 provides an isolated Python environment and offline checks. Collection and scheduled refresh are separate milestones.

## Reproduce on Windows

Install 64-bit Python 3.15.2. From the repository root in PowerShell, run the following commands in a fresh checkout.

~~~powershell
Set-Location 01-property-market-intelligence
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r python/requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q
~~~

Use the last two commands to check an existing environment. Expect no broken requirements and five passing tests at this milestone. Activation is optional. Select the same virtual environment interpreter in your editor.

The pinned package list was tested in two Windows environments on one machine. Recheck the lock on the chosen GitHub Actions runner before enabling automation.

## What the checks cover

- Read and validate the reporting defaults, including rejecting an invalid strategy total.
- Resolve data directories from the module location even when launched from another folder.
- Exercise Requests and Beautiful Soup offline and round-trip an in-memory Excel workbook through pandas and openpyxl. The legacy Excel reader xlrd is import-checked only.

## Working with data

Use [property_config.py](../python/property_config.py) for project-relative paths. Collection steps should create data/raw and data/staging as needed. Both directories, local environment files and the virtual environment are excluded from Git. Only reviewed outputs belong in data/processed, data/lookups and data/metadata. The tests require no API keys or live publisher access.
