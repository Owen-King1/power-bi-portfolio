# DAX architecture · Phase 7.1

[Measure catalogue](measures.csv) · [Approved brief](../../documentation/business-requirements.md) · [Validated model](../validation.md) · [Runnable design example](../tests/architecture.dax)

**Phases 7.1–7.4 approved.** [Phase 7.5](screening.md) adds S01–S06 for review, bringing the implemented total to 45. See [affordability and economy](economy.md). See also [time intelligence and benchmarking](time-intelligence.md). The catalogue defines 87 measures, including 12 hidden helpers. [Phase 7.2](market.md) implements M01–M11 on a dedicated Report Measures table alongside the 19 data tables. The decision is whether the committee can explain a shortlist of up to five markets and compare financing scenarios without mixing observed and assumed values.

## Build order

Read the CSV from top to bottom. IDs stay stable if a display name changes. Sources lists direct table columns and proposed inputs. DependsOn lists earlier measure IDs. Each row specifies its folder, visibility, output format, target pages, definition and acceptance case. A planned test is distinct from a passed test.

| Phase | Folder | Count | Review criterion |
|---|---|---:|---|
| 7.2 | 01 Market | 11 | Reconcile individual price, index and volume observations for all supported slices. |
| 7.3 | 02 Time and benchmarks | 14 | Check monthly and quarterly endpoints, rolling windows and UK comparisons. |
| 7.4 | 03 Affordability and economy | 14 | Match area, earnings year, CPI, rates and rents. Keep budget independent of pay. |
| 7.5 | 04 Screening | 6 | Reconcile the eligible population and every exclusion at one common cutoff. |
| 7.6 | 05 Scoring and shortlist | 13 | Reproduce all three strategies independently in Python, including ties and post-score filters. |
| 7.7 | 06 Scenario inputs | 10 | Isolate three assumption sets and reject invalid combinations. |
| 7.8 | 07 Simulator | 11 | Reconcile financed, zero-rate, mature and cash purchases. |
| 7.9 | 08 Presentation and quality | 8 | Label time periods, limitations and source status. Check numeric export. |
| 7.10 | Integrated review | — | Refresh a clean copy, rerun tests, benchmark visuals when available and record owner sign-off. |

### Page map

| Code | Page | Illustrative measures |
|---|---|---|
| P1 | Executive Overview | M06 price, T03 growth, T06 gap, T09 activity, R11 shortlist |
| P2 | Market Trends | T08 rebased index, T13 events, T14 comparable quarter |
| P3 | Geographic Intelligence | M06 price, T06 gap, E13 matched yield, R08 peer rank |
| P4 | Property Type Analysis | M02 segment, M06 price, E02 budget gap |
| P5 | Affordability & Economics | E06 proxy, E08 real growth, E09 Bank Rate, Q08 pay reliability |
| P6 | Investment Opportunities | S03 exclusions, R05 percentile, R06 contribution, R07 score, R11 shortlist |
| P7 | Investment Simulator | I01 scenario, F03 repayment, F05 cash flow, F09 equity |
| P8 | Market Explorer | Q06 numeric metric, Q01 availability, Q02 period, Q04 release |

## Model and filter contracts

Use **Report Measures** as the disconnected home table. Keep its placeholder column hidden and maintain the model overview and validation inventory together. Keep tests in DAX query view. The eight numbered display folders are business topics. Use a hidden helper only when logic is reused or isolates a testable observation. Keep the model culture en-GB and automatic date tables disabled.

1. **Observation.** Identify a single official geography and exact fact date before reading a value. A national default is allowed only for a genuinely unfiltered national visual where the UK row is accessible. Return blank for mixed aggregates and unsupported totals. Never average districts into a national price. Default overview history is the last five years within the reporting window. Calculations may look earlier.
2. **Segment.** When no segment is selected, use the headline facts. Exactly one selected type, buyer, financing method or build status switches to the corresponding fact. Require one category in the current cell. Multiple axes cannot be intersected from separate published breakdowns. Volume exists only for headline, financing method and build status. The raw headline sales fact remains isolated from type filters. Its context-aware display measure must suppress an unsupported breakdown.
3. **Time.** A card can use the last available observation inside the user's window. A chart point must use its own period. Capture the anchor before clearing date filters to retrieve offset months. Never forward-fill. The monthly date key is the first of the month. For Northern Ireland HPI use the quarter's final month once. Compare all nations at a common completed quarter. Require positive index endpoints, complete rolling windows and a positive denominator.
4. **Benchmark.** Freeze the local reference period and segment. Replace geography alone with K02000001. Apply the same date to both series and remain inside the viewer's security scope. If the UK row is restricted, suppress the comparison. Keep an explicit comparison set for rebasing. All series share a starting month and a value of 100.
5. **Time-sensitive context.** At the reviewed snapshot, UK prices end October 2026, sales end August 2026 and the latest complete screening pay year is 2025. Derive these from the data. An annual pay measure explicitly applies 31 December of the chosen year. The affordability proxy requires all 12 monthly prices in that calendar year. The national CPI comparison must use the same month as the price. Use the active month role for Bank Rate, the effective date for policy decisions and USERELATIONSHIP only for an explicit alternate role.
6. **Exceptions.** Preserve real zeros. Check both operands for blanks before arithmetic. A missing series returns BLANK() with a separate explanation. No fallback to stale pay or a neighbouring geography. Screening is the latest available snapshot. The inactive sales cutoff cannot supply historic screening results.

## How the shortlist works

Derive one GB all-property anchor from the quality snapshot. Validate 61 consecutive price and index months, two complete 12-month sales windows, the 36 monthly changes, matched earnings and all five factors. The initial 349 areas and 348 with core inputs are review counts. Recheck eligibility on each refresh. A market below 500 sales in twelve months receives a warning. Only the separate sensitivity test removes such markets. Recompute the entire peer distribution when that test changes.

| Preset from [settings](../../python/settings.toml) | Growth ↑ | Affordability ↓ | Activity ↑ | Stability ↓ | Momentum ↑ |
|---|---:|---:|---:|---:|---:|
| balanced | 30 | 25 | 20 | 15 | 10 |
| growth_focused | 45 | 15 | 15 | 5 | 20 |
| risk_averse | 15 | 25 | 20 | 35 | 5 |
| Factor ID | T04 | E06 | T11 | T12 | T03 |

Start with Balanced. Choose five-year CAGR, price-to-earnings, successive annual sales change, population standard deviation of monthly returns and annual growth respectively. Population deviation treats the full 36-month window as the population. The population convention was approved in phase 7.1. Warn that momentum and growth overlap and activity is a proxy for market movement.

- Build the eligible peer set once per evaluation from all accessible screening geographies. Remove the current area row and report location restriction for scoring. Security still applies. Single-direction relationships must remain intact.
- For N peers, count strictly worse values W and equal values E including the current peer. Percentile = 100 × (W + (E − 1) / 2) / (N − 1). Lower is better for the pay multiple and volatility. Scores of 10, 20 and 20 on a higher-is-better factor give 0, 75 and 75. All ties give 50. Require at least two peers.
- Sum percentile × weight and divide by total weight. Use unrounded inputs. Require all five valid factors even if a preference weight is zero. Negative weights are invalid. A zero total suppresses scoring and prompts for a positive weight. Show component contributions and preserve the original peer rank when filtering candidates.
- Apply the location selection and purchase budget after scoring. Select at most five by descending score then ascending official area code. Give equal scores the same peer rank and distinct display positions. Separate exclusions, warnings and filtered-out candidates. Scores represent relative preferences and carry no return forecast.

## Proposed inputs and dependencies

Names starting with @ denote logical inputs. Purchase Budget and Market Sensitivity now supply @Budget and @Sensitivity. There are 25 measures with a direct dependency on one or more of these inputs. Later measures can also depend on them indirectly.

| Inputs | Design and ownership |
|---|---|
| @Budget, @Location | Disconnected budget and candidate-area selectors. No selection leaves the list unrestricted. Reject invalid or multiple budget selections. |
| @Factor, @Strategy, @Weights, @Sensitivity | Five-row factor axis, preset selector, preset matrix sourced from settings plus five adjustable weights, and an include-thin-markets switch defaulting to on. |
| @Scenario | Disconnected Conservative, Base and Optimistic rows. Evaluate each column independently. No scenario grand total. |
| @Purchase, @Deposit, @Mortgage, @Term, @Holding, @Rent, @Costs, @Growth | Scenario-specific input selectors in pounds, decimal rates and whole years. Agree defaults, ranges and steps at 7.7. Keep manual rent and mortgage assumptions independent of published rent and Bank Rate. |
| @Metric | Approved KPI selector mapping each measure to valid axes, observation date, format and explanatory text. Use a field parameter if it preserves the individual numeric formats more simply. |
| @Release | Requires a publisher dataset, edition, publication date and evidence of revision status. Use the actual pay edition where available. File retrieval and pipeline build times cannot substitute for a release date. |
| @Refresh | Requires verified semantic-model completion metadata from the refresh host. Keep blank until available. A pipeline run or query evaluation timestamp cannot certify model completion. |

### Simulator boundary

Use a fixed monthly payment in arrears. With principal L, monthly rate r and n payments, payment = L × r / (1 − (1 + r)^−n). At zero rate use L / n. Cash has zero debt service. After k payments use the present value of remaining payments at r, or L − k × payment at zero rate. Set debt to zero at maturity. Keep negative equity visible. Use full precision until display.

The approved monthly cash flow represents the next month at the holding horizon. Cumulative cash flow includes payments only through maturity. Assume constant rent and operating expenses. Capital gain, equity and cash flow remain separate. Exclude tax, fees, transaction costs and overpayments. Label all scenarios illustrative. With £200,000 price, 25% deposit, 25 years and 0% interest, expect £150,000 borrowed, £500 monthly payment and £120,000 remaining after five years.

## Development and review standards

- Store one explicit measure per catalogue entry. Use the exact business name and folder, a description covering definition, filter scope, unit and blank conditions, and stable lineage tags. Keep catalogue IDs in the register. Use qualified column references, unqualified measure references, named VAR blocks, RETURN and DIVIDE for ratios. Avoid implicit measures and ambiguous defaults.
- Keep numeric values numeric. GBP uses £ and thousands separators with two decimals. Percent stores 0.05 for 5.0%. Points stores 2 for +2.0 pp. Index, Score, ScoreDelta and Multiple display two decimals with a signed delta or × suffix where applicable. Count and Year are whole numbers. Month, Date and Timestamp use MMM yyyy, dd MMM yyyy and dd MMM yyyy HH:mm UTC. Flag is Boolean, Text is for labels, Number preserves raw factor precision and Dynamic follows the selected KPI. Use formatting metadata instead of FORMAT for numeric output.
- Use narrow dimension filters and small virtual peer tables. Limit iteration to eligible areas or required dates. Keep raw access in base measures. Introduce a calculation group only after repeated time logic and format behaviour have tests across monthly, quarterly and annual series.
- Deliver each batch with query-local cases, a reviewable TMDL diff and independent expected values. Test valid selections, missing observations, zero, multiple selections, totals, boundaries and restricted access. Record timings against the [baseline procedure](../optimisation.md). Reconcile the complete shortlist in Python before accepting ranking measures.
- Move a row from Planned to In review when implemented and to Verified only after its result is reconciled. Run python -m pytest -q from the property project folder. [Catalogue checks](../../tests/test_dax_catalogue.py) validate dependency order, bindings, page coverage and preset consistency. They cannot establish business correctness.

### Worked check in Desktop

The [query-only example](../tests/architecture.dax) passed five assertions against the [validated snapshot](../validation.md). At August 2026, Hartlepool HPI moved from 102.1 to 109.2 and UK HPI from 103.7 to 105.2. The resulting annual growth rates were 6.9540% and 1.4465%, a gap of +5.5075 pp. Missing prior history and ambiguous area context returned blank. The example covers one exact all-property observation. Do not apply its temporary QA definitions as model measures.
