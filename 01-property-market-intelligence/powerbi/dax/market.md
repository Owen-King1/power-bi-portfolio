# Phase 7.2 · Core market measures

[Measure definitions](../project/UKProperty.SemanticModel/definition/tables/Report%20Measures.tmdl) · [Catalogue](measures.csv) · [Desktop tests](../tests/market.dax)

After opening UKProperty.pbip, refresh in Desktop and expand **Report Measures → 01 Market**. This disconnected table uses one hidden placeholder and has no relationships. The six visible fields support cards and charts. Five hidden helpers handle geography, segment selection and exact observations.

| Visible measure | Behaviour |
|---|---|
| Price Period | Latest month with a reported price inside the selected window |
| Average Price GBP | Published price for that month, area and segment |
| House Price Index | Unadjusted index for the same price observation |
| Observation Frequency | Monthly or quarterly, drawn from the selected price series |
| Sales Period | Latest month with an available supported sales count |
| Monthly Sales | Sales at that independent cutoff, including a genuine zero |

## Reading the results

For the 2026 selection in the [validated snapshot](../validation.md), the UK price card shows **£272,566 for October** and the sales card shows **57,548 for August**. For a direct comparison select August, when the UK price was £274,460 and the index was 105.2. These counts refer to the published UK aggregate.

Use DimDate Month year or Month start on trend axes. A monthly cell containing no observation returns blank. A card or wider period returns the latest available month within its own filters. Dates use the first day of the month. Northern Ireland HPI appears only in the final month of a quarter. Its September 2026 price was £207,272. August remains blank.

| Selection | Price and index source | Monthly sales source |
|---|---|---|
| All properties | FactHousePrices | FactSalesVolumes |
| Property type | FactPropertyPrices | Unavailable |
| Buyer type | FactBuyerTypes | Unavailable |
| Purchase method | FactPurchaseMethods | FactPurchaseMethods |
| Build status | FactPropertyConditions | FactPropertyConditions |

Use the dimensions for filters. Area Context defaults to the official UK code when geography is unrestricted. Explicit selections on DimGeography[Area] support multiple areas. Code filters still require one code. Prices and index levels give equal weight to the selected areas and to types within a subset. All local visuals use the same [containment rules](../overview.md#selecting-multiple-areas). The sales card ignores property type. Cross-segment combinations such as cash and detached lack a published intersection. Price Observation GBP, Index Observation and Sales Observation require a single reference month and exactly one matching row.

## Verification

Run [market.dax](../tests/market.dax) in DAX query view after a refresh. All 16 cases returned True in the review model. The test values use the phase 6.10 snapshot. Inspect official revisions before changing expectations. The source has no observed zero-volume example in the three volume series, so the zero case is covered by the existing synthetic transformation check and an explicit ISBLANK test in the period logic.

The [cross-check query](../tests/market-areas.dax) returned 393 areas for August 2026. The three numeric results for each area matched an outer join of the August house price and sales extracts on AreaCode, including missing values. For a full-window check, an unrestricted UK card returned October pricing and August sales. Grouping Northern Ireland by month in 2026 returned only March, June and September.

The Python suite checks names, IDs, folder, dependencies, visibility and format presence against the catalogue. It also checks that all 27 original relationships are preserved. Desktop is required for DAX evaluation.
