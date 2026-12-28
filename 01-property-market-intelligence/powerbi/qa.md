# Phase 10 · Report-wide quality assurance

**Desktop review complete. Phase 9 and all eight pages are approved. Publication checks remain open.**

The [reviewed revision](https://github.com/Owen-King1/power-bi-portfolio/tree/5702fed4e8d37fc2bc8fbbf0ea81c520ce745e0b/01-property-market-intelligence) supplied the model and data. The subsequent QA changes affect the report layout, tests and documentation. The model logic and source files were unchanged.

## Findings and corrections

- The eight Methods & sources return buttons and the District profile Back button worked but Desktop rendered empty rectangles. Each now has a separate visible caption beneath its transparent action. Verified both paths in Desktop and added [caption and bookmark checks](../tests/test_report_qa.py) for all nine.
- Long district names were truncated. Both Geographic Intelligence tables now wrap names. Armagh City Banbridge and Craigavon appeared in full. Keyboard drill-through retained the September 2026 price of £194,132, growth of 10.6% and UK gap of +9.1 percentage points. Back restored the district comparison.
- The earlier validation record includes the retired events table. Current counts are 12 fact tables and 26 relationships. The previous review remains available as historical evidence.

## Desktop evidence

A fresh Git archive without a local cache opened on Executive Overview and completed a Desktop refresh from the configured GitHub main branch. The existing Desktop account had public-source privacy settings configured. All eight main pages rendered with data. A separate review copy loaded the resulting cache for the corrected controls and timing checks. The repository contains no imported data cache.

| Check | Result |
| --- | --- |
| Project regression suite | 129 passed, including source integrity failure and rollback, navigation, bookmarks, theme, contrast, tab order and field bindings |
| Structure | 501 report definitions validated against the locally available JSON schemas. The model loaded in Desktop with 248 measures. |
| Imported data | 1,331,117 fact rows. All 12 reconciliation results passed, covering 108 source predicates. Nine relationship checks passed. |
| Live DAX | 607 results passed across 27 suites. [Suite counts](tests/qa-results.csv) count each fact table once. Model checks used the clean refresh. Page checks ran on the same model revision in the existing snapshot copy. |
| Independent calculations | Across 405 geographies, 3,240 time-series and 5,670 economic values matched the CSV calculations, including blanks. |
| Screening | 349 districts matched. 348 qualified, falling to 345 after low-volume exclusions. All 2,079 scores, ranks and shortlist positions matched the independent strategy calculation across three presets and two volume settings. |

### Page review

| Page | Example verified in Desktop or DAX |
| --- | --- |
| Executive Overview | Leeds £247,978, +2.7% growth, +1.6 pp vs UK and 9,309 all-type sales. |
| Market Trends | Year, quarter and month comparisons and commentary tested across 16 property selection states at each level. |
| Geographic Intelligence | Map and district results loaded. Quarter alignment and the District profile round trip passed. |
| Property Type Analysis | Budget, type combinations, missing data and UK comparisons. |
| Affordability & Economics | Earnings multiple, real growth, CPI, rate and rent coverage. |
| Investment Opportunities | Three presets, custom weights, budget, exclusions, tied ranks, five displayed inputs and score contributions. |
| Investment Simulator | 84 scenario results checking six amounts each, including zero interest, cash, maturity and negative equity. |
| Market Explorer | 24 checks covering 12 metrics, reporting periods, single and multiple types, missing pay and unsupported selections. |

## Performance

Local Power BI Desktop on an Intel Core i7-9700KF with 16 GiB RAM. Each sample used a local ADOMD connection, one warm-up and five timed executions including reading the rows. Tests used one Desktop instance after the concurrent validation runs. Model storage counters reported 13,474,984 segment bytes and 5,564,382 dictionary bytes.

| Query | Rows | Median | Range |
| --- | ---: | ---: | ---: |
| Year and country counts from [optimisation.dax](tests/optimisation.dax) | 135 | 9.1 ms | 8.7–16.1 ms |
| Four Leeds overview cards together | 1 | 145.3 ms | 139.1–148.4 ms |
| Six simulator outputs by case | 3 | 212.0 ms | 204.7–216.7 ms |
| Leeds HPI Explorer matrix and fixed comparisons | 322 | 208.4 ms | 204.8–212.8 ms |

These are local query timings. Full-page rendering, cold starts, Service latency and concurrent users require separate measurements. The large generated validation suites run many filter cases and are unsuitable for estimating a single user interaction.

## Reproduce the checks

Run these commands from the property project directory with the project environment active. For live tests, open the project, refresh, then supply the local port of that Desktop model. The PowerShell runner reads DAX results and fails on false, missing or empty results. Use PowerShell 7 and adjust DesktopBin if Desktop is installed elsewhere.

~~~powershell
python -m pytest -q
python powerbi/check_project.py
$port = [int](Read-Host 'Local Desktop model port')
./powerbi/tests/Test-Report.ps1 -Port $port
~~~

The snapshot assertions refer to the data reviewed above. Compare future differences with source revisions before changing expected values. For independent cross-checks, export time-areas, economy-areas, screening-areas and strategy-areas from the [test queries](tests/) to CSV and run their corresponding reconcile scripts. The financial and market checks use the published portfolio extracts. No separate publisher re-download was made in this review.

## Before publication

1. Build and test a phone summary. No dedicated mobile layout was present in the reviewed project.
2. Exercise all pages with a screen reader, high contrast and keyboard-only navigation at presentation zoom. Automated checks and the sampled keyboard actions do not certify accessibility.
3. In an authorised Power BI Service workspace, test credentials, scheduled refresh, sharing permissions, rendered performance and export. The GitHub workflow updates source files only. No report was published or shared during QA.
4. The current source bundle lacks verified publisher release dates and a model refresh log. Preserve the existing source labels and missing-date disclosures until evidence is available.
