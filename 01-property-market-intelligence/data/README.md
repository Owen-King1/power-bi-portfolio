# UK property market · Power BI data

[Project](../) · [File coverage](metadata/coverage.csv) · [District checks](metadata/data_quality.csv) · [Source URLs and checksums](metadata/source_manifest.json)

These files support a fictional investment committee's quarterly shortlist. Each series has its own latest observation. Compare prices and sales through their latest shared period. The [screening checks](metadata/data_quality.csv) show which areas have enough history and where earnings are missing.

## Import

Use a stable web base of `https://raw.githubusercontent.com/Owen-King1/power-bi-portfolio/main/01-property-market-intelligence/data/` and the relative paths below. Use anonymous access to the public files. For a fixed snapshot replace main with the commit SHA. Import UTF-8 CSV with headers, comma delimiters, ISO dates and decimal points. Preserve codes as text and missing numbers as null. The map is TopoJSON.

| Table | Grain and use |
|---|---|
| [House prices](processed/house_prices.csv) | Date and AreaCode. Mix-adjusted price in GBP, index, optional seasonally adjusted values and published percentage changes. Use the relevant official aggregate for each selection. |
| [Property types](processed/property_prices.csv) | Date and AreaCode. Unpivot the four [type prefixes](lookups/property_types.csv) in Power Query to pair each price with its index. |
| [Sales](processed/sales_volumes.csv) | Count by area and month for all properties. Never allocate to individual types. |
| [Buyer types](processed/buyer_types.csv) | Date and AreaCode. FTB means first-time buyer and FOO means former owner-occupier. |
| [Purchase methods](processed/purchase_methods.csv) | Date and AreaCode. Cash and mortgage prices, indices and sales. |
| [Build status](processed/property_conditions.csv) | Date and AreaCode. New and existing (Old) property prices, indices and sales. |
| [Bank Rate](processed/interest_rates.csv) · [Changes](processed/bank_rate_changes.csv) | Completed months and effective dates respectively. Values are percentage points. Divide by 100 once when applying percent formatting. |
| [Inflation](processed/inflation.csv) | UK monthly CPI index D7BT. For real annual growth divide the annual HPI ratio by the annual CPI ratio and subtract one. |
| [Pay](processed/earnings.csv) | Year and AreaCode. ASHE 8.7a median gross annual pay of full-time employees by residence, with median coefficient of variation in percent from 8.7b. Edition identifies revisions. |
| [Rents](processed/rental_prices.csv) | Date and AreaCode. Monthly private rent in GBP and index. Use matching months and areas for indicative yields. |
| [Geography](lookups/geography.csv) · [Map](lookups/boundaries.topojson) | One row per HPI code. Match AreaCode to the district geometry. Regions and national totals overlap districts and must be filtered separately. |
| [Historical events](lookups/events.csv) | Dated context with source links. Link to a daily calendar and group by month. No causal inference is implied. |

## Interpretation

- Monthly Date is the first of the reference month. Northern Ireland HPI uses the first day of the quarter's final month, once per completed quarter. Use quarterly comparisons across nations. Repeated NI sales cells are excluded from all district and nation sales extracts pending separate quarterly reconciliation. Published UK totals are retained.
- UK headline prices start in 2000. Local Scottish coverage starts in 2004 and Northern Irish coverage in 2005. Partial coverage varies by slice. Recent HPI prices and sales can be revised.
- Only exact geography codes are used, with an explicit UK total for early earnings tables. UK earnings start in 2002. Comparable local codes start in 2012. Earlier numeric identifiers and unmatched former districts are excluded. Code matches alone cannot correct for every boundary change. Use the annual table for matched-year affordability. The quality file uses the latest complete calendar year ending by the sales period. A blank estimate cannot support a score. Review high CVs before ranking.
- Local rents cover matched English and Welsh districts. Scottish and Northern Irish rental areas have different boundaries. National series are retained. ONS estimates the NI contribution in the latest two UK rent months. The City of London has no separate matched rent series.
- The map uses December 2025 generalised district boundaries, clipped to the set of HPI codes. The Isles of Scilly have no separate HPI code. English region membership uses the April 2025 lookup. This is a consistent display geography, not an archive of historical borders.
- The quality file reports distinct monthly coverage over 24 sales and 61 price months, latest twelve-month sales and the low-volume flag. SalesThrough denotes a reporting month. A warning below 500 sales does not exclude an area. Do not add the repeated quality-file earnings values to the annual fact table.

## Attribution

Contains HM Land Registry data © Crown copyright and database right 2020. This data is licensed under the Open Government Licence v3.0. [UK HPI producers and terms](https://www.gov.uk/government/publications/about-the-uk-house-price-index/about-the-uk-house-price-index).

Source: Office for National Statistics licensed under the Open Government Licence v.3.0
Contains OS data © Crown copyright and database right 2025. [Geographic terms](https://www.ons.gov.uk/methodology/geography/licences) · [Districts](https://www.arcgis.com/home/item.html?id=837dd9c41a7b458c974caf6e4ca56e7b) · [Regions](https://www.arcgis.com/home/item.html?id=1c17a07ff8fc44218883049f0afa3de1).

Bank Rate data from the [Bank of England Database](https://www.bankofengland.co.uk/legal/). ONS sources include D7BT, ASHE Table 8 and PIPR. Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). The transformations and screening rules are project calculations.

## Refresh monitoring

[Successful checks](metadata/refresh_history.csv) contains one row per successful hosted publication since tracking began. Use CheckedUTC to show when the sources were checked and the separate source periods to show data freshness. DataChanged is false when only this log was updated. The log is maintained separately from the 18-file bundle, so its manifest checksum can refer to the published snapshot without circular dependencies. [All attempts and failure logs](https://github.com/Owen-King1/power-bi-portfolio/actions/workflows/refresh-property-data.yml).
