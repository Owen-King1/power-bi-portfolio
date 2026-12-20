# Phase 6.6 · Dimension tables

The [six Import tables](project/UKProperty.SemanticModel/definition/tables/) belong to **03 Dimensions**. The staging and transformation queries remain connection-only. Reopen UKProperty.pbip after pulling project changes. Refresh in Power BI Desktop to populate the local cache.

## Review the model

| Table | Source key | Rows at review | What to inspect |
|---|---|---:|---|
| DimDate | Date | 18,993 | Drill from year through quarter and month to day. Month names and month-year labels have chronological sort keys. |
| DimGeography | AreaCode | 405 | Drill from country to area. Use English region separately where available. |
| DimPropertyType | PropertyTypeCode | 4 | Detached, semi-detached, terraced, flats and maisonettes |
| DimBuyerType | BuyerTypeCode | 2 | First-time buyer and former owner-occupier |
| DimPurchaseMethod | PurchaseMethodCode | 2 | Cash and mortgage |
| DimBuildStatus | BuildStatusCode | 2 | New build and existing property |

Each table has one non-null key. Technical join keys and sort fields are hidden. The [optimised model](optimisation.md) keeps AreaCode visible for maps and derives a separate numeric AreaKey for joins. Numeric dimension attributes default to no summarisation. The property labels use the published lookup. Three small fixed category lists match the paired columns in the source extracts. If those codes change, update the corresponding unpivot and dimension together.

### Calendar scope

DimDate uses the coverage register and pStartDate to generate full calendar years. At review the range runs from 1 January 1975 through 31 December 2026, preserving early Bank Rate changes. The model marks DimDate as a time table with Date as its key. Filter **In reporting window** to True for the configured start, currently 1 January 2000. A calendar date alone does not establish availability. Use the latest observation from each series when displaying results.

### Geography and comparison scope

The geography lookup contains 360 districts, nine English regions, four nations, one UK row and 31 other aggregates. Filter **Screening area** to True for the 349 investment candidates. Apply the separate quality checks before ranking. Use the official aggregate row for benchmarks. Adding rows across levels double-counts markets. Country may be blank for the UK and English region is only populated where supplied.

### Verification

From the property project folder, run the [Power Query SDK](functions.md) audit in PowerShell 7.

~~~powershell
./powerbi/tests/Test-Functions.ps1 -PQTest 'C:\tools\Microsoft.PowerQuery.SdkTools\tools\PQTest.exe' -Dimensions
~~~

The [test](tests/dimensions.pq) executes the saved partitions. It checks keys, cell errors, complete calendar years, date coverage, screening membership, geographic coverage and the category codes and labels used by all four unpivots. The offline project checker also checks Import metadata and keys. Fact tables, relationships and report interactions are deferred to subsequent phases.
