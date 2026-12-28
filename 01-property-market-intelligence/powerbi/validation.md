# Phase 6.10 · Final semantic model validation

**Desktop review passed · 20 December 2026 · phase 6.10 and phase 6 approved**

[Reviewed source revision](https://github.com/Owen-King1/power-bi-portfolio/tree/0db84cbd5af76f3bef34e04d78180ff9d5e73497/01-property-market-intelligence/data) · [Reconciliation query](tests/reconciliation.dax) · [Relationship tests](tests/relationships.dax) · [Coverage query](tests/coverage.dax)

This historical review predates the removal of the events timeline. See [report-wide QA](qa.md) for current counts.

The refreshed model retained **1,331,125 observations** across 13 fact tables. The six dimensions and 27 relationships passed their structural checks. Price, activity and earnings have different reporting periods. A combined comparison should use the latest period supported by every required input.

## What the evidence covers

| Check | Result | Scope |
|---|---|---|
| Published bundle | 18 of 18 matched | SHA-256 comparison of the manifest and 17 listed files with GitHub at the reviewed revision |
| Local Python suite | 59 passed | Includes 15 [model regression tests](../tests/test_model_validation.py) |
| Power Query SDK | 18 function tests, 18 staging queries, 13 transformations, 6 dimensions and 13 facts passed | Source contracts, segment reconciliation, keys, data types and dates |
| Desktop refresh | 19 tables | Fresh refresh in the phase 6.9 review copy using the GitHub connection. Four date descriptions differ from the repository copy. The queries, fields and relationships match. |
| CSV to Desktop | 113 of 113 checks passed | Python independently reshaped the published CSVs and generated DAX expectations for every fact |
| Filter propagation | 9 of 9 passed | Representative values, segment isolation and both alternate date paths |

The reconciliation compares row counts, date bounds, distinct area counts where applicable, nonblank numeric counts and diagnostic sums. Sums are checked within 0.0001 of the expected value after unit conversion. This is an aggregate comparison. A pair of offsetting row-level errors could escape it. The separate relationship tests check selected individual observations.

## How to interpret the data

| Series | Coverage in this snapshot | Reporting implication |
|---|---|---|
| UK house prices | 322 consecutive months, January 2000 to October 2026 | Use the official UK series for national comparisons. |
| Northern Ireland house prices | 107 consecutive national quarters, Q1 2000 to Q3 2026 | Compare the nations quarterly. Local histories vary. |
| Sales | January 2000 to August 2026 across the file. The UK aggregate begins January 2005. | August 2026 is the latest common UK price and sales month. Keep September and October prices available for price-only analysis. |
| Earnings | 2002 to 2026, including provisional 2026 estimates | The screening snapshot uses 2025 pay. Survey year end is a reference key. |
| Rents | January 2015 to November 2026 | Confirm matching areas and periods before calculating yields. |
| Monthly Bank Rate and CPI | January 2000 to November 2026 | Earlier policy changes start on 20 January 1975. |

Monthly continuity tests cover each file as a whole. The UK and Northern Ireland headline price series have additional individual checks. These checks do not imply complete coverage in every district.

### Screening exceptions

Of 405 geographies, 349 are in the screening universe and 348 have complete core inputs. Four have fewer than 500 sales over the trailing year through August 2026.

| Area | Sales | Treatment |
|---|---:|---|
| City of London | 128 | Required pay is missing. Leave unscored and show the low-volume warning. |
| Na h-Eileanan Siar | 338 | Keep eligible with a warning. |
| Orkney Islands | 327 | Keep eligible with a warning. |
| Shetland Islands | 253 | Keep eligible with a warning. |

The City of London appears in both exception groups. Missing median pay remains blank in 160 of 5,721 annual records. The model also retains 144 new-build observations with reported sales and missing prices. Do not replace those prices with zero.

## Repeat after a release

Use the project environment and run these commands from the property project folder in PowerShell 7. For a historical comparison, use the data and manifest from the same revision as the Desktop parameter pGitHubRef.

~~~powershell
python python/verify_data.py
python python/verify_data.py --revision (git rev-parse HEAD)
python powerbi/check_project.py
python -m pytest -q
python powerbi/validate_model.py | Set-Content -Encoding utf8NoBOM "$env:TEMP/property-review.dax"
~~~

The [existing refresh workflow](../../.github/workflows/refresh-property-data.yml) runs pytest against each candidate. It checks the model structure, source periods and generated field references. It does not run Desktop. The [Power Query SDK runner](tests/Test-Functions.ps1) runs on Windows with the [documented SDK setup](functions.md). Run it once with no suite switch, then separately with -Staging, -Transformations, -Dimensions and -Facts.

Refresh the project in Power BI Desktop. Run the newly generated query in DAX query view. Expect 13 rows with Passed equal to True. The checked-in query is a record of this review and contains snapshot-specific values. Repeat the relationship and coverage queries above. For any mismatch, isolate the affected fact, confirm the revision and compare the failed predicate with the published CSV before updating any expectations.

The review covers the semantic model. Power BI Service refresh, business measures, visuals and report interactions remain outside this phase.
