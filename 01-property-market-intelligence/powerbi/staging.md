# GitHub staging queries

[Power BI project](README.md) · [Data dictionary](../data/) · [Shared functions](functions.md) · [Model expressions](project/UKProperty.SemanticModel/definition/expressions.tmdl)

Phase 6.3 is approved. Open **Transform data → 02 Staging** to inspect the inputs. The 18 queries return tables in the editor. Each is a shared M expression with loading disabled. The report canvas will still prompt for data until model tables are added. Reference these inputs in later queries to keep a single definition of each source.

## What is connected

The default revision is main. The 17 CSV readers validate their complete header sets and apply explicit en-GB types. The JSON reader validates the manifest and exposes one row per source. The district TopoJSON file is reserved for the map visual. It is not a staging table.

| Query | Input under the configured data folder | Staging convention |
|---|---|---|
| stgHousePrices | processed/house_prices.csv | Keep published indices and percentage changes |
| stgSalesVolumes | processed/sales_volumes.csv | Whole transaction counts |
| stgPropertyPrices | processed/property_prices.csv | Four separate price and index pairs |
| stgBuyerTypes | processed/buyer_types.csv | First-time and former owner-occupier pairs |
| stgPurchaseMethods | processed/purchase_methods.csv | Cash and mortgage counts, prices and indices |
| stgPropertyConditions | processed/property_conditions.csv | New and existing homes |
| stgInterestRates | processed/interest_rates.csv | Reference month, month end and effective date |
| stgBankRateChanges | processed/bank_rate_changes.csv | Retain pre-2000 history |
| stgInflation | processed/inflation.csv | Monthly UK CPI index |
| stgEarnings | processed/earnings.csv | Whole reporting year, currency, uncertainty and edition |
| stgRentalPrices | processed/rental_prices.csv | Monthly rent and index |
| stgGeography | lookups/geography.csv | Text codes and logical screening flag |
| stgPropertyTypes | lookups/property_types.csv | Prefix-to-label lookup |
| stgEvents | lookups/events.csv | Event date, label and source URL |
| stgDataQuality | metadata/data_quality.csv | Preserve coverage, missing-pay and thin-market flags |
| stgRefreshHistory | metadata/refresh_history.csv | UTC timestamp with time zone, text run ID and logical change flag |
| stgCoverage | metadata/coverage.csv | Keep mixed annual and monthly period labels as text |
| stgSourceManifest | metadata/source_manifest.json | Source key, URL, two UTC timestamps and nested details and file hashes |

Monetary columns use fixed decimal currency. Percentages retain source units. No start-date filters, imputations, unpivots or joins are applied here. Keep the nulls that distinguish unavailable sales or suppressed estimates from zero. Use the annual and quarterly reporting conventions in the data dictionary during modelling.

## Check a refresh

The Desktop preview can read the public source using anonymous access at https://raw.githubusercontent.com/. A large preview may show 999+ rows. Use the complete query test for full row counts.

Run from the property project folder with the [Power Query SDK test setup](functions.md).

~~~powershell
./powerbi/tests/Test-Functions.ps1 -PQTest 'C:\tools\Microsoft.PowerQuery.SdkTools\tools\PQTest.exe' -Staging
~~~

The [live audit](tests/staging.pq) executes the saved model expressions against the selected GitHub revision. It checks 15 tables against the published coverage register, verifies that the register contains 15 rows, and requires non-empty history and manifest results. It also checks for untyped columns. The runner requires a result for every staging query. The separate offline project checker compares the staged file list with the local data inventory.

For a mismatch, check the referenced revision, source headers and coverage register. Keep the contract strict and review intentional source changes before updating the expected columns. Desktop previews and the SDK audit are separate from a model or Power BI Service refresh.
