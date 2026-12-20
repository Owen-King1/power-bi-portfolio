# Time intelligence and benchmarking

**Phase 7.3 ready for review.** Phase 7.2 is approved. Open [UKProperty.pbip](../project/UKProperty.pbip) and expand Report Measures → 02 Time and benchmarks. Twelve measures are visible. Shared Start and Previous Sales 12M support other calculations and are hidden.

## What changed in Hartlepool?

In August 2026 the all-property index rose 6.95% year on year in Hartlepool and 1.45% across the UK. Hartlepool outpaced the national market by **5.51 percentage points**. Meanwhile, the district recorded 1,284 sales over twelve months, down 20% from 1,605 in the prior year. The committee can see that faster price growth coincided with fewer transactions.

| Measure | Hartlepool | UK |
| --- | ---: | ---: |
| Monthly price growth | 1.39% | 0.19% |
| Five-year compound annual growth | 3.67% | 2.85% |
| Standard deviation of 36 monthly returns | 2.08% | 0.79% |
| Twelve months of sales through August 2026 | 1,284 | 847,557 |
| Previous twelve months | 1,605 | 961,193 |

Figures use the phase 6.10 snapshot. Growth comes from the published index levels. Rounding can produce differences from source growth fields. The gap uses unrounded ratios.

## Using the measures

- **T01–T06** use Price Period and exact offsets of one, three, twelve or sixty months. Quarterly growth needs a quarter-closing observation. October alone gives a blank. UK Annual Growth % keeps the local date and property segment. An unavailable UK segment leaves the gap blank.
- **T07–T08** use a single segment and an explicit area selection for the chart. Put Month start on the axis and Area code on the legend. Select the UK and Northern Ireland for 2026. Both start at 100 in March and reach 101.95 and 104.59 respectively in September. Including Northern Ireland restricts the chart to quarter ends. Every selected series and the UK must have a positive index on the base date. A geography breakdown without an explicit selection is suppressed. An unrestricted UK card uses the UK alone.
- **T09–T12** anchor volume on Sales Period and volatility on Price Period. Sales change compares consecutive complete twelve-month windows. Zero counts as reported. A missing month invalidates its window. Volatility requires 37 positive monthly index levels and uses population standard deviation.
- **T13** lists events for one month in date order. Pair the label with FactEvents[Date], [Event] and [Source URL] for individual links in the detail view.
- **T14** uses the selected countries' official national series plus the UK. With no geography filter it checks all four nations and the UK. September 2026 is their latest common quarter in this snapshot. Use the returned month to align comparison visuals. The measure does not filter other visuals automatically.

## Reproduce the checks

1. Run [market.dax](../tests/market.dax) and [time-intelligence.dax](../tests/time-intelligence.dax) separately in DAX query view. All 16 market checks and 20 time checks passed in an isolated Desktop project using the existing model cache. Five warm runs of the time query took 1.87, 1.45, 1.47, 1.53 and 1.47 seconds including local client overhead. This measures the whole test query. Visual timings remain untested.
2. Export [time-areas.dax](../tests/time-areas.dax) results in column order to a UTF-8 CSV with raw decimal values and empty cells for blanks. From the property project run `python powerbi/tests/reconcile_time.py areas.csv`. All eight results for each of 405 areas matched the August extracts, including missing observations. The [Python comparison](../tests/reconcile_time.py) checks every code once.
3. Run `python -m pytest -q` for catalogue and reference checks. Synthetic cases cover reported zero, a zero denominator, constant returns and missing observations. Reconcile source revisions before updating the snapshot checks. No role-based security test was performed.
