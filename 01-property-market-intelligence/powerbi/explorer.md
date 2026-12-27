# Market Explorer

**Phase 9.8 ready for review**

Open [UKProperty.pbip](project/UKProperty.pbip), refresh if prompted and select Market Explorer. The page opens on Leeds. In Desktop edit mode, Ctrl-click **Reset filters** for the United Kingdom, all years, all types and House Price Index. The sidebar and Methods & sources keep the current selections. Other pages have independent filters.

## Reproduce a comparison

1. Select Leeds and Annual Growth %. For October 2026 the reviewed snapshot shows 2.7% versus 1.1% for the UK. The gap is +1.6 percentage points. The model calculates gaps before rounding.
2. Choose 2024 and select Detached plus Flats and maisonettes. Price and index calculations weight the selected types equally. Selecting all four restores the published aggregate. Monthly sales remain area totals.
3. Clear the year and choose Sales 12M. Leeds has 9,309 sales in the twelve months to August 2026. Prices run to October. Missing observations stay blank.
4. Hover over the matrix and choose **More options → Export data**. Keep the area, year, types and metric with the file. The first numeric column is labelled Selected KPI for every metric. The other columns are fixed comparisons.

## Understand the period

| Metric group | Reading the matrix |
| --- | --- |
| Average price, house price index, annual growth, five-year compound growth, UK performance gap and real growth | Based on the selected price series. Real growth uses CPI. Northern Ireland has quarterly observations and limited type coverage. |
| Rolling sales and change in sales | All types. A rolling total needs 12 observations. Change needs the previous 12 as well. |
| Price to earnings | All types. The card uses the latest complete earnings year available by the selected period. The matrix reports it once in December of that year. Clear the year filter to see earlier editions. |
| Monthly rent and indicative gross yield | All types. Uses months with both rent and price observations. |
| Screening score | Balanced strategy for eligible GB districts across all types. Only the common screening month has a score. Other years remain blank. |

The coverage card describes the chosen metric. The final matrix column describes monthly prices and sales. Release or source shows the publisher date if verified and otherwise identifies the series. Retrieval dates are excluded.

## Validation

Run [explorer.dax](tests/explorer.dax) in DAX query view. Expect 24 passing checks for the reviewed data, including all twelve metrics, missing observations, single and multiple types, and historic periods. Reconcile snapshot values when source data changes. The [page tests](../tests/test_explorer.py) check reset targets, numeric bindings, export controls and both sidebar layouts.
