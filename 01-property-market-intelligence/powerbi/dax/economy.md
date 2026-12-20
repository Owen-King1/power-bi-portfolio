# Affordability and economy

**Phase 7.4 ready for review.** Open [UKProperty.pbip](../project/UKProperty.pbip) and expand Report Measures → 03 Affordability and economy. Thirteen measures are visible. Mean Annual Price GBP is a hidden helper. The disconnected Purchase Budget table supplies a future slicer.

## How far would £180,000 go?

In August 2026 the average Hartlepool property was £40,380 below the illustrative budget. A detached property averaged £250,650, putting it £70,650 above the same ceiling. The table uses all properties in both geographies.

| August 2026 snapshot | Hartlepool | United Kingdom |
| --- | ---: | ---: |
| Average price | £139,620 | £274,460 |
| Budget less price | +£40,380 | −£94,460 |
| 2025 mean of monthly prices | £128,810.58 | £267,126.00 |
| 2025 median annual pay | £32,118.50 | £39,157.20 |
| Custom price-to-earnings proxy | 4.01× | 6.82× |
| Annual HPI growth after CPI inflation | +3.75% | −1.59% |
| Monthly rent | £558 | £1,400 |
| Indicative gross yield | 4.80% | 6.12% |
| Annual rent index growth | +0.34% | +3.83% |

Hartlepool had a lower price relative to local pay and a lower indicative yield. The pay multiple is a custom area comparison. It cannot establish whether a household qualifies for a mortgage. Yield combines separate area averages and excludes expenses and vacancies. An individual property's return will vary.

## Filter behaviour

- **E01–E02** use one amount from Purchase Budget[Amount GBP]. The proposed range is £1,000 to £5 million in £1,000 increments. No selection leaves screening unrestricted. Invalid and multiple selections produce blank measures. The screening step must distinguish an invalid filter from an unfiltered table using ISFILTERED. Budget gap follows the selected segment.
- **E03–E06** use the latest published calendar year ending by the price month, including December at month end. The edition is shared across areas for the same anchor. Suppressed pay stays blank. Require twelve monthly all-property observations for the year. Quarterly coverage alone cannot produce this proxy.
- **E07–E08** compare CPI at the price month with CPI twelve months earlier. Divide the nominal growth factor by the inflation factor, then subtract one. Missing endpoints leave real growth blank.
- **E09–E10** use Month start for month-end Bank Rate and Date for individual decisions. A multi-decision period shows the last change against the immediately preceding decision. March 2020 had cuts of 0.50 and 0.15 percentage points. No decision gives a blank change. The rate card can have a later date than the price card.
- **E11–E14** match rent and all-property price by area and month. The UK review series match through October 2026 even though November rent is available. Annual growth uses rent index levels. Both the pay proxy and yield remain all-property comparisons when a property type is selected.

## Verification

Run [economy.dax](../tests/economy.dax) in DAX query view. All 22 cases and 36 prior cases passed in an isolated Desktop copy using the existing cache. Five warm runs of the economy query took 891, 859, 865, 877 and 856 ms including client overhead. These timings cover the test query only.

Export [economy-areas.dax](../tests/economy-areas.dax) in column order as UTF-8 CSV with raw numbers and blank cells for missing values. Run `python powerbi/tests/reconcile_economy.py areas.csv` from the property project. The [independent calculation](../tests/reconcile_economy.py) matched 5,670 cells across 405 areas. The date check uses the integer date serial and the mean price uses four-decimal currency precision. Check source revisions before updating snapshot expectations.
