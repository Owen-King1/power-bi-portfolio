# UK property market · Data source register

[Project overview](../) · [Business requirements](business-requirements.md)

**Phase 3 approved · 19 December 2026** | Discovery snapshot. [Phase 4 refresh results](refresh.md) supersede the access checks in this historical discovery snapshot.

## What can we compare from 2000?

Use January 2000 as the start of the headline UK price chart. Allow each local series to start when observations exist. A single UK-wide start date for every metric would hide five useful years or introduce false values.

The [October 2026 release](https://www.gov.uk/government/statistical-data-sets/uk-house-price-index-data-downloads-october-2026), published 16 December, contains **153,135 rows, 54 columns and 405 distinct area codes**. The [full CSV](https://publicdata.landregistry.gov.uk/market-trend-data/house-price-index-data/UK-HPI-full-file-2026-10.csv) had no duplicate area-code and date pairs. The 405 codes include overlapping national, regional and other totals.

| Geography | Local codes sampled | Local HPI and sales available | Areas with all four price types in August 2026 |
|---|---:|---|---:|
| England | 295 | January 2000 | 294 |
| Wales | 22 | January 2000 | 22 |
| Scotland | 32 | January 2004 | 32 |
| Northern Ireland | 11 | January 2005, quarterly observations | 0 |

Counts use E06, E07, E08, E09, W06, S12 and N09 prefixes. January 2000, 2004, 2005 and August 2026 were checked as snapshots. The City of London only had a flat price among the four categories in August. Retain missing values. The UK aggregate index covers 2000, but UK sales and property-type prices begin in January 2005. [Methodology and quarterly treatment](https://www.gov.uk/government/publications/about-the-uk-house-price-index/quality-and-methodology).

## Recommended sources and access

| Source and decision | Grain and retrieval plan | Evidence and limitations |
|---|---|---|
| [UK HPI](https://www.gov.uk/government/publications/about-the-uk-house-price-index/about-the-uk-house-price-index) · Core | Discover the latest GOV.UK release and fetch its full CSV each month. Retain revisions. Split prices by type from all-property sales by area code and month. | Download verified. Prices extend to October 2026 and sales to August. Use the published index for growth. Preserve published growth for reconciliation because index values are rounded. |
| [ONS ASHE Table 8](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/earningsandworkinghours/datasets/placeofresidencebylocalauthorityashetable8) · Required for scoring | Annual ZIP workbooks. Select median gross annual pay for full-time employees of both sexes by residence. Join by area code and year. Prefer revised editions. | Catalogue verified. Check archive years, suppression, reliability flags and boundary changes before scoring. Use the latest common complete year for the annual price-to-earnings factor. Display that year explicitly. |
| [ONS CPI D7BT](https://www.ons.gov.uk/economy/inflationandpriceindices/timeseries/d7bt) · Core | UK all-items index. Read full CSV, retain monthly rows only and join on month. | Published history includes 2000. Test retrieval and continuity before reporting real growth. |
| [Bank of England Bank Rate](https://www.bankofengland.co.uk/boeapps/database/Bank-Rate.asp) · Core | Read the dated HTML change table. Select the last effective rate on or before each month end. Include the change preceding the first report month. | Table accessible and 2000 entries checked. Keep mortgage assumptions independent of Bank Rate. |
| [ONS geography portal](https://geoportal.statistics.gov.uk/) and [December 2025 district boundaries](https://www.data.gov.uk/dataset/d6c2a698-7cf8-4c12-aad5-4ee4fb47154c/local-authority-districts-december-2025-boundaries-uk-buc) · Lookup required, polygons conditional | Use HPI names and codes initially. Match a dated ONS district-to-region lookup for England and country codes elsewhere. Test generalised polygons against those codes. | Candidate boundary catalogue has no licence specified. Verify the exact lookup, geometry rights and unmatched areas before publication. Use ranked tables while unresolved. |
| [ONS private rents](https://www.ons.gov.uk/economy/inflationandpriceindices/datasets/priceindexofprivaterentsukmonthlypricestatistics) · Optional | Monthly workbook. Test England and Wales local rent levels against matching price periods. | [ONS methods](https://www.ons.gov.uk/peoplepopulationandcommunity/housing/methodologies/priceindexofprivaterentsqmi) use different rental areas in Scotland and Northern Ireland. Avoid district joins there. Label any area yield as indicative. Keep manual rent input available. |
| [HM Land Registry Price Paid Data](https://www.gov.uk/government/statistical-data-sets/price-paid-data-downloads) · Defer | England and Wales transaction CSVs from 1995. | HPI supplies the agreed sales KPI. Address fields introduce third-party rights and extra processing without UK-wide coverage. |

### Refresh and redistribution checks

- ONS catalogue pages were readable through web research. Direct automated requests to the ASHE, CPI and rent pages returned browser challenges. Test supported downloads or official data services in Phase 4. If needed, use a dated publisher download supplied manually and disclose its age. Do not overwrite validated files with an error page.
- Record source URL, release date, retrieval time, units, vintage, row count and checksum per file. Keep raw downloads outside Git. Publish only validated, permitted extracts with source acknowledgements.
- UK HPI is published under the [Open Government Licence](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). The [Bank database terms](https://www.bankofengland.co.uk/legal/) allow reuse under the OGL. Credit HM Land Registry and the UK HPI producers, ONS and the Bank of England for their respective series. Check individual workbook notices and [geographic attribution requirements](https://www.ons.gov.uk/methodology/geography/licences) before distribution.
- HPI snapshot SHA-256 is `5E8AF0B316C6A7AB2495D85F36445B86B758F826F2DAC272A5D37FC44D573E35`.

## Screening rules

1. Keep UK and four-nation comparisons in the overview. Use completed quarters and the official Northern Ireland quarterly series for quarterly totals. Never add repeated monthly copies.
2. Start monthly screening with 349 Great Britain areas. All had 24 populated sales months from September 2024 to August 2026. Use August as the latest candidate common month in this snapshot. Show provisional warnings and rerun after revisions. Require five years of price history, full volatility and sales windows and valid matched earnings. Report exclusions before showing scores.
3. The four lowest trailing 12-month counts were 128, 253, 327 and 338. The next was 582. Flag fewer than 500 sales as thin activity for review. This warning is a judgement call. Do not automatically remove small markets or change approved weights. Compare shortlist sensitivity with and without flagged areas.
4. Keep the full score unavailable if comparable earnings cannot be obtained. Offer budget comparisons separately. Show the year of earnings used and avoid presenting current rankings as historical backtests.
