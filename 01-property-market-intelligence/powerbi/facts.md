# Phase 6.7 · Fact tables

[Model definitions](project/UKProperty.SemanticModel/definition/tables/) · [Dimensions](dimensions.md) · [Source dictionary](../data/) · [Automated audit](tests/facts.pq)

The **04 Facts** group contains 13 Import tables. Each selects fields from one [transformation](transformations.md). The projection keeps the source values and removes redundant labels and calendar attributes. Technical keys are hidden from the field list. All columns default to no summarisation. Relationships and DAX measures are separate development steps.

## What each row represents

The keys below use Power Query field names. Since [phase 6.9](optimisation.md), fnAddAreaKey derives the numeric AreaKey from the official geography code before column selection. Counts reflect the review snapshot and can change at refresh.

| Table | Unique row key | Rows | Use |
|---|---|---:|---|
| FactHousePrices | Date, AreaKey | 126,026 | Official price, index, seasonal adjustments and growth |
| FactSalesVolumes | Date, AreaKey | 124,068 | Headline sales volume |
| FactPropertyPrices | Date, AreaKey, PropertyTypeCode | 498,909 | Price and index by property type |
| FactBuyerTypes | Date, AreaKey, BuyerTypeCode | 139,948 | Price and index by buyer group |
| FactPurchaseMethods | Date, AreaKey, PurchaseMethodCode | 139,552 | Cash and mortgage prices, indices and sales |
| FactPropertyConditions | Date, AreaKey, BuildStatusCode | 248,308 | New and existing prices, indices and sales |
| FactRentalPrices | Date, AreaKey | 47,331 | Monthly rent and rental index |
| FactEarnings | PeriodEnd, AreaKey | 5,721 | Annual median pay, reliability, availability and edition |
| FactInterestRates | Date | 323 | Bank Rate at month end and the applicable effective date |
| FactBankRateChanges | EffectiveDate | 259 | Individual changes including earlier history |
| FactInflation | Date | 323 | National CPI index |
| FactDataQuality | AreaKey | 349 | Current screening snapshot with separate pay and sales cutoffs |
| FactEvents | Date, Event | 8 | Dated historical context with a source URL |

## Reporting rules

- For total sales, use FactSalesVolumes. A mortgaged new home can appear in both segment breakdowns. Keep those analyses separate. Sum counts only across disjoint areas and periods. Never allocate headline sales to property or buyer types.
- Use official prices at the requested geography. Do not sum prices, rents, median earnings, rates or indices. GBP fields use fixed decimal values. Growth, Bank Rate and coefficients of variation are already ratios. Preserve missing values and zero sales separately.
- Monthly keys use the first day of the reference month. Northern Ireland HPI uses the first day of the final month of each quarter. Use Frequency and DimDate month end to compare equivalent periods. No monthly observations are generated from quarterly data.
- Earnings use the survey year end as a reference key. Do not infer the release date from that key. FactDataQuality holds only the latest screening snapshot. Its repeated pay and trailing sales fields support checks and must stay out of historical totals.
- Use monthly rates for period comparisons and exact change dates for policy history. Events retain their exact dates, including multiple events within the same month.

## Reproduce verification

From the property project folder, run the offline checker and the [Power Query SDK](functions.md) audit in PowerShell 7.

~~~powershell
python powerbi/check_project.py
./powerbi/tests/Test-Functions.ps1 -PQTest 'C:\tools\Microsoft.PowerQuery.SdkTools\tools\PQTest.exe' -Facts
~~~

The runner reads the saved TMDL partitions and checks their Import settings and source projections. The audit compares each fact count with its transformation, checks for cell errors and duplicate or missing keys, tests date bounds against the calendar and verifies geographic and category membership. Run the dimension audit separately to check calendar continuity. These checks do not populate Desktop's local cache or test relationship filtering.
