# Phase 7 review · 87 DAX measures

[Open UKProperty.pbip](../project/UKProperty.pbip) · [Measure catalogue](measures.csv) · [Model measures](../project/UKProperty.SemanticModel/definition/tables/Report%20Measures.tmdl)

All 87 measures are implemented, including 12 hidden helpers. The final 42 cover strategy selection, scoring, scenario inputs, cash flows and presentation. The portfolio owner approved phase 7. Report design begins with the consulting identity.

## What changes when the committee changes strategy?

The August 2026 screening snapshot uses 2025 earnings. Of 349 GB markets, 348 qualify by default. No budget or location filter is applied here. Scores range from 0 to 100 and express relative preferences. They do not predict investment returns.

| Position | Balanced | Growth focused | Risk averse |
| ---: | --- | --- | --- |
| 1 | Falkirk · 91.74 | East Ayrshire · 94.09 | Falkirk · 93.60 |
| 2 | East Ayrshire · 90.46 | St Helens · 92.68 | Rochdale · 88.18 |
| 3 | South Lanarkshire · 89.24 | Rhondda Cynon Taf · 91.56 | West Lothian · 85.99 |
| 4 | North Lanarkshire · 88.88 | North Lanarkshire · 90.92 | South Lanarkshire · 85.71 |
| 5 | Rochdale · 88.14 | South Lanarkshire · 90.42 | City of Glasgow · 85.53 |

South Lanarkshire appears under all three strategies. Removing low-volume markets reduces the comparison set to 345 and leaves the top five in the same order for each preset. Growth and momentum overlap. Sales change measures transaction activity.

### 7.6 · Reproduce the ranking

Use Strategy[Preference] and Market Sensitivity[Thin markets] as single-select controls. Custom uses five independent weight tables with 0–100 points each, defaulting to the Balanced weights. Positive weights are normalised. An all-zero selection suppresses the score. Use Factor[Component] for the five contributions. Use Candidate Location and Purchase Budget to narrow the list after ranking. Show only nonblank Shortlist Position values and sort ascending. The original Peer Rank stays visible.

The hidden Peer Inputs table recalculates the five factors from eligible all-property observations at refresh. Peer Percentiles computes average ranks for ties for both sensitivity populations. Lower affordability multiples and volatility score higher. The rank ordering key uses twice the midrank and whole weight points to avoid floating-point tie splits. Equal scores share a competition rank. Official area code breaks shortlist ties. The model uses compatibility level 1606 to support dynamic formatting, matching the local Desktop project.

This is a public data model. No security roles were tested. A narrower accessible peer set triggers percentile recalculation in the measures. If introducing row-level security, secure the disconnected input and comparison tables as well as the geography dimension. Hidden tables alone do not enforce access restrictions.

## 7.7–7.8 · Illustrative property simulator

The following defaults and bounds are proposed for review. Put Scenario[Case name] on matrix columns. Each case has eight independent input tables. Clearing a selector restores its default. Multiple selections invalidate the scenario, except that a cash purchase ignores financing inputs. A total across scenarios returns blank.

| Input | Conservative | Base | Optimistic | Allowed range and step |
| --- | ---: | ---: | ---: | --- |
| Purchase | £200,000 | £200,000 | £200,000 | £1,000–£5m by £1,000 |
| Deposit | 25% | 25% | 25% | 0–100% by 1 point |
| Mortgage | 6% | 5% | 4% | 0–20% by 5 basis points |
| Term | 25 years | 25 years | 25 years | 1–40 by 1 year |
| Hold | 5 years | 5 years | 5 years | 0–50 by 1 year |
| Monthly rent | £900 | £1,000 | £1,100 | £0–£20,000 by £25 |
| Monthly expenses | £300 | £250 | £200 | £0–£10,000 by £25 |
| Annual growth | −2% | 2% | 5% | −50% to +50% by 25 basis points |

Mortgage and growth selectors store basis points. For example, 500 means 5%. The measures return decimal ratios. Label controls in percent when building the simulator page.

| Result after five years | Conservative | Base | Optimistic |
| --- | ---: | ---: | ---: |
| Monthly repayment | £966.45 | £876.89 | £791.76 |
| Next month's cash flow | −£366.45 | −£126.89 | +£108.24 |
| Remaining debt | £134,898 | £132,870 | £130,657 |
| Projected equity | £45,886 | £87,946 | £124,599 |
| Cumulative cash flow | −£21,987 | −£7,613 | +£6,495 |

Base equity increases while rent falls short of costs and repayments. The model assumes fixed monthly payments in arrears, constant rent and operating expenses. Payments stop at maturity. Cash flow excludes the deposit and capital gain. Tax, fees, transaction costs and overpayments are excluded.

## 7.9 · Explorer and evidence

Explorer Metric[KPI] switches between 12 numeric measures with a dynamic format string. Include Observation Label, Data Availability and Context Title alongside the value. Prices and sales have distinct reporting months. Pay Reliability % is the published coefficient of variation. Lower values indicate less relative uncertainty.

Source Release Date and Last Successful Refresh UTC return blanks in this snapshot. Release Evidence and Refresh Evidence are intentionally empty typed tables. Populate them from a verified publisher record and successful model completion log when available. The current files supply retrieval and pipeline times only. Pay editions are shown as published. HPI revision status remains unavailable. The tests verify these blank states only.

## 7.10 · Integrated verification

A fresh Desktop refresh of an isolated project passed all 13 fact-table reconciliation rows and 96 DAX cases. The test queries are [market](../tests/market.dax), [time](../tests/time-intelligence.dax), [economy](../tests/economy.dax), [screening](../tests/screening.dax) and [integrated](../tests/integrated.dax). Run them individually in DAX query view after refresh. Check expected values against any source revisions.

Export [strategy-areas.dax](../tests/strategy-areas.dax) as an unformatted UTF-8 CSV in query column order. Run `python powerbi/tests/reconcile_strategy.py results.csv` from the property project. The independent Python calculation matched 2,079 scores, ranks and shortlist positions across three presets and both sensitivity choices. Run `python -m pytest -q` and `python powerbi/check_project.py` for the offline checks. Visual timings and interaction tests await report design.
