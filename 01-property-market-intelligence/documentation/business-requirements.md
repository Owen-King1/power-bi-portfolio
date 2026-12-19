# UK Property Market Intelligence
## Phase 1 · Business requirements and KPI definitions

**Approved scope · v1.0** | Fictional consulting engagement | Public portfolio project

### Decision to support

At its quarterly review, a residential investment committee needs to select up to five local markets for further research. The acquisitions team should be able to explain why each area made the shortlist, what could change its ranking and whether a typical property fits its budget.

The report screens markets. Individual valuations, lending decisions, tax advice and forecasts of guaranteed returns are outside scope.

### Who uses it

| User | Decision | What the report must provide |
|---|---|---|
| Investment director | Which areas merit research this quarter? | Shortlist, comparisons against the UK and reasons for each ranking |
| Acquisitions analyst | Which property types fit our budget? | Geographic drill-through, price history, transaction activity and data caveats |
| Finance lead | How sensitive is a purchase to financing assumptions? | Side-by-side repayments, cash flow and equity under three scenarios |

### Reporting scope

- Cover the UK and all four nations in the overview. Use comparable quarters for cross-nation trends. Provide monthly detail where supported.
- Start with Great Britain local authorities for monthly screening. Show Northern Ireland separately at its published frequency. Investigate equivalent local quarterly comparisons during data discovery.
- Target January 2000 where available onward, with earlier history for calculations where available. Default to the latest five years. Use pounds sterling and nominal prices unless explicitly adjusted.
- Refresh after each monthly release. Display the observation period for every KPI, the source release date and the last successful model refresh separately.
- Use the latest common eligible period for rankings. Allow newer provisional prices in the overview with a visible warning. Keep sales on their own labelled reporting period.
- Never treat repeated quarterly observations as separate sales or new monthly changes. Flag thin markets. Agree a minimum sales threshold after examining actual distributions in Phase 3.

The [UK HPI methodology](https://www.gov.uk/government/publications/about-the-uk-house-price-index/quality-and-methodology) explains the publication lag, revisions, volatility in small markets and quarterly Northern Ireland figures.

### Report requirements

| Page | Question the user should be able to answer | Required interaction |
|---|---|---|
| Executive overview | What changed and where should we investigate? | Select a period and area, inspect the benchmark and reset filters |
| Market trends | Has this market consistently outperformed? | Compare indexed growth over a shared interval |
| Geographic intelligence | Where are similar markets located? | Select an area on a map or table and drill through to its profile |
| Property types | What does the budget buy in this area? | Switch between detached, semi-detached, terraced and flats where available |
| Affordability and economics | How have prices moved relative to earnings and inflation? | Inspect matched time periods and coverage |
| Investment opportunities | Why did an area rank highly? | Change weights, inspect component scores and compare up to five areas |
| Investment simulator | What happens if rates rise or growth slows? | Compare conservative, base and optimistic assumptions |
| Market explorer | Can an analyst verify the underlying numbers? | Choose measures and dimensions and inspect an export-friendly table |

Supporting views will explain definitions, filters, data quality and ranking exclusions. Show a mobile summary and demonstrate regional access roles separately using fictional users.

### KPI register

Use the published mix-adjusted average price and the corresponding non-seasonally adjusted house price index (HPI). Match geography, segment and period before comparing. Use the published aggregate at each level. Suppress unsupported combinations, incomplete windows and invalid denominators with an explanation.

| Measure | Definition | Interpretation |
|---|---|---|
| Average price | Published UK HPI average price for the selected area, period and type | Typical market price in GBP, not an individual quote |
| Annual growth | HPI divided by the same period a year earlier, minus one | Main growth headline |
| Monthly growth | HPI divided by the previous month's HPI, minus one | Monthly series only. Use quarter-on-quarter for quarterly series |
| UK performance gap | Area annual growth minus matching UK annual growth | Percentage points. Retain the UK benchmark when an area is filtered |
| Five-year annualised growth | (HPI now / HPI five years earlier) raised to 1/5, minus one | Long-term growth rate |
| Sales activity | Sum of 12 eligible monthly transaction counts | Market size indicator. Do not apply unsupported property-type filters |
| Sales change | Latest eligible 12-month sales divided by preceding 12-month sales, minus one | Change in activity relative to local history |
| Budget gap | Purchase budget minus published average price | Negative means the typical price exceeds budget |
| Price-to-earnings proxy | Mean of 12 monthly published prices divided by matched annual median gross earnings | Multiple of annual earnings. Label as a custom proxy |
| Real annual growth | (1 + annual HPI growth) / (1 + matched annual CPI inflation) minus one | Inflation-adjusted growth |
| Screening score | Weighted average of eligible component percentiles | Relative score from 0 to 100, separate from expected returns |

Earnings, CPI, interest rates and rental series require source checks in Phase 3. If earnings coverage is insufficient, show budget gap on the overview and seek review before changing the score. Rental income may be entered manually.

### Shortlist rules

1. Compare local authorities at a common date using all-property data. Require complete inputs and adequate activity. List excluded areas and reasons.
2. Convert each factor to a 0–100 percentile within the eligible peer group, assigning tied values the same average rank. Invert factors where lower is preferable.
3. Apply the balanced weights below. Divide by the sum of active weights. If all weights are zero, prompt for a positive weight. Suppress scores with fewer than two eligible peers.
4. Apply budget and location filters after scoring so that narrowing the list preserves the original benchmark. Show the peer group, candidate count and score breakdown. Resolve equal scores by area code for display ordering.

| Factor | Measure | Preferred direction | Weight |
|---|---|---|---:|
| Capital growth | Five-year annualised HPI growth | Higher | 30% |
| Affordability | Price-to-earnings proxy | Lower | 25% |
| Activity | Sales change over successive 12-month windows | Higher | 20% |
| Stability | Standard deviation of 36 monthly HPI growth rates | Lower | 15% |
| Momentum | Annual HPI growth | Higher | 10% |

The weights express client preferences. Test whether changing them materially alters the shortlist. Highlight that historical growth and momentum overlap and that rising activity does not establish ease of resale.

### Scenario assumptions

Use a fixed-rate repayment mortgage with monthly payments, a constant nominal annual rate divided by 12 and no overpayments. Allow a cash purchase and a zero rate. Cap outstanding debt at zero once the term ends.

- Loan equals purchase price less deposit. Monthly cash flow equals rent less monthly operating expenses and debt service.
- Gross yield equals annual rent divided by purchase price. Net operating yield deducts operating expenses before financing and tax.
- Projected value equals purchase price compounded at the selected annual growth rate for the holding period. Equity equals projected value less outstanding debt.
- Show gains and cash flows separately. Exclude tax, purchase and disposal costs unless explicitly added. Label all projections as illustrative and keep them separate from observed figures.

### Acceptance tests for the finished report

- Reconcile prices, growth and transaction counts to official figures at UK, regional and local levels with matched dates and published rounding. Explain any revisions.
- Verify a move from index 100 to 105 shows 5% growth. Against 3% UK growth, the gap must be +2 percentage points.
- Confirm that a quarterly observation repeated across three months is counted once. Missing sales must never appear as zero.
- Reproduce a shortlist independently in Python. Check tied scores, missing inputs, zero weights and stable ranks when filtering.
- For a £200,000 purchase with 25% down at 0% over 25 years, verify a £150,000 loan, £500 monthly repayment and £120,000 outstanding after five years.
- Test drill-through, reset, keyboard navigation, mobile summary, empty results and readable labels. Record performance on a stated test machine.
- Refresh a clean download without local file paths. Test failed-source handling and preserve the last validated files. Verify Service refresh separately if available.

### Strategy presets

| Strategy | Growth | Affordability | Activity | Stability | Momentum |
|---|---:|---:|---:|---:|---:|
| Balanced | 30% | 25% | 20% | 15% | 10% |
| Growth focused | 45% | 15% | 15% | 5% | 20% |
| Risk averse | 15% | 25% | 20% | 35% | 5% |

Use Balanced by default. Confirm the earliest reliable date for each series during data discovery and label any differences in coverage.

### Phase 3 decisions

The scope includes January 2000 onward where available, buyer types, financing methods, new builds versus existing homes, and rent comparisons where areas match. The monthly shortlist starts from the 349 Great Britain authorities identified in the discovery snapshot and applies eligibility checks at each refresh. Flag fewer than 500 annual sales without automatically excluding the market. Add a historical events timeline to Market Trends, with dated sources and no assumption of causation.
