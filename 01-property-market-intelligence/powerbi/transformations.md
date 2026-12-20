# Phase 6.5 · Data transformations and unpivoting

Open **Transform data → 02a Transformations → trPropertyPrices** in Desktop. Filter to one area and date. Each available property type now has its own row, so a single slicer can compare types using the same price and index fields. All 13 queries reference the [staging layer](staging.md) and have loading disabled pending model design.

## Four ways to slice the market

Each row represents one area, source date and category. Counts below come from the Phase 6.5 live audit and may change on refresh.

| Query | Categories | Source rows | Output rows |
|---|---|---:|---:|
| trPropertyPrices | Detached, semi-detached, terraced, flat | 124,941 | 498,909 |
| trBuyerTypes | First-time buyer, former owner-occupier | 70,172 | 139,948 |
| trPurchaseMethods | Cash, mortgage | 69,776 | 139,552 |
| trPropertyConditions | New build, existing property | 124,154 | 248,308 |

These views overlap. Adding sales across purchase methods and property conditions would count the same sales twice. Use trSalesVolumes for headline volumes and trHousePrices for official aggregate prices.

[fnUnpivotSegments](project/UKProperty.SemanticModel/definition/expressions.tmdl) groups the price, index and applicable sales fields by exact category prefix. It unpivots the records together and expands the metrics into typed columns. Property type labels come from stgPropertyTypes.

Only a category with every metric missing is omitted. For example, 144 new-build observations had a sales volume but lacked both price and index. They retain the published volume, including any zero, with HasSales true and HasPrice false. A missing price stays blank.

## Dates, units and coverage

fnReportingPeriod keeps the original date and adds frequency, period end and a reporting flag. The default window starts in 2000. Earlier observations remain available for lookbacks. Northern Ireland HPI observations carry quarterly labels. Do not repeat them across months or infer quarterly rental data from the area code.

| Query | Rows | Interpretation |
|---|---:|---|
| trHousePrices | 126,026 | Monthly and annual growth are decimal ratios for percentage formatting. |
| trSalesVolumes | 124,068 | Keep published volume observations separate from the price series. |
| trInterestRates | 323 | Store Bank Rate as a ratio, so 5.75% becomes 0.0575. |
| trBankRateChanges | 259 | Retain effective dates, including history before 2000. |
| trInflation | 323 | Keep the monthly CPI index in index units. |
| trEarnings | 5,721 | Year end identifies the survey year. Publication timing is separate. Flag provisional estimates and missing pay. |
| trRentalPrices | 47,331 | Preserve monthly observations and source coverage. |
| trDataQuality | 349 | Require positive pay, 24 sales months, 61 price months and a trailing sales count for complete inputs. Flag low volume separately. |
| trEvents | 8 | Keep exact event dates alongside month keys for timeline filtering. |

## Reproduce the audit

From the property project folder, use PowerShell 7 and the [Power Query SDK setup](functions.md).

~~~powershell
./powerbi/tests/Test-Functions.ps1 -PQTest 'C:\tools\Microsoft.PowerQuery.SdkTools\tools\PQTest.exe' -Transformations
~~~

The [audit](tests/transformations.pq) checks row counts, cell errors and column types. For each category it reconciles non-null counts and metric sums against the corresponding source columns. Price and index sums serve only as test checks. Additional cases cover sparse records, zero sales, suppressed pay, dates, labels and unit conversions. The audit uses the selected GitHub revision. Service refresh and model relationships remain outside this phase.
