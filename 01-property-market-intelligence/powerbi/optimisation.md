# Phase 6.9 · Semantic model optimisation

The [phase 6.8 model](https://github.com/Owen-King1/power-bi-portfolio/tree/cbd600a/01-property-market-intelligence/powerbi/project) repeated official geography codes in nine fact tables. Each copy accounted for roughly 1.07 MB of dictionary storage. Moving the relationships to integer keys and removing repeated date fields saved **10.64 MB** across the measured VertiPaq structures.

## Desktop comparison

| Metric | Phase 6.8 | Phase 6.9 |
|---|---:|---:|
| Column segment bytes | 14,048,992 | 12,895,816 |
| Dictionary bytes | 38,672,306 | 29,189,526 |
| Combined bytes | 52,721,298 | 42,085,342 |
| Imported columns | 113 | 108 |
| Fact observations | 1,331,125 | 1,331,125 |
| Grouping result rows | 135 | 135 |
| Median warm query time | 24.5 ms | 20.6 ms |

The **20.2% reduction** covers the two storage counters above. File size, total application memory, refresh time and report rendering were outside this measurement. Both changes were tested together.

The [benchmark](tests/optimisation.dax) groups four fact counts by year and country. Five consecutive warm executions in each Desktop window took 27.5, 19.9, 27.0, 24.5 and 17.2 ms for the baseline and 23.0, 15.1, 21.3, 14.8 and 20.6 ms for the candidate. The ranges overlap. The first observed candidate run took 351.6 ms while other work was running. Cache state and concurrent activity varied, so these results support a storage claim only.

## Model decisions

- **Geography.** Use DimGeography → Location → Area code for map matching. [fnAddAreaKey](project/UKProperty.SemanticModel/definition/expressions.tmdl) validates one uppercase letter followed by eight digits. The character number times 100,000,000 plus the numeric suffix gives a stable integer independent of file order. All nine geographic facts use this hidden key. Malformed or unknown codes fail refresh. The trade-off is a lookup during refresh.
- **Calendar.** Use DimDate → Period boundaries for month and quarter ends. Five HPI facts and the monthly Bank Rate table no longer import redundant period ends. The [fact audit](tests/facts.pq) checks that these still match month end, including Northern Ireland observations in the last month of each quarter. Annual earnings retain their year-end relationship.
- **Field list.** All 19 tables and 108 columns carry descriptions. Of the 71 visible columns, 64 are grouped in display folders. Seven single-field tables keep their only visible field at the top level. The remaining 37 columns are hidden. GBP amounts retain fixed decimals, ratios use percentage formatting and all columns default to no summarisation.

## Repeat the checks

1. Open separate copies of the baseline and current project. Set pGitHubRef to the same data revision in each, for example cbd600a765427b0cb0b341d734958c8cac12302a. Refresh both in Desktop.
2. Run each [benchmark query](tests/optimisation.dax) individually in DAX query view. Compare row counts before comparing bytes. Warm the grouping query and record five more runs per model.
3. Run the [relationship tests](tests/relationships.dax). All nine returned True after optimisation. The [dimension audit](tests/dimensions.pq) confirms unique geography keys and codes. The fact audit checks row counts, dates, uniqueness and dimension membership.
4. Run python powerbi/check_project.py from the property project folder to check descriptions, formats, source projections and all 26 current relationships. Desktop caches stay local.
