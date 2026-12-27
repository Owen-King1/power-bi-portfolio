# Investment Opportunities

**Phase 9.6 ready for review**

Open [UKProperty.pbip](project/UKProperty.pbip) and refresh if prompted. Select Investment Opportunities or Ctrl-click Opportunities in Desktop edit mode.

## Try the shortlist

1. Start with Balanced, all markets, no budget limit and Include. The August 2026 snapshot uses 2025 pay. Of 349 GB districts, 348 qualify. Falkirk leads with 91.74 points. Growth and affordability contribute 48.89 points together.
2. Click East Ayrshire. The breakdown shows its 90.46 points and five contributions. Click the row again to return to the leader.
3. Search Budget limit for **150,000**. East Ayrshire now leads the list, retaining GB rank 2. Choose a single market to check its score. Ctrl-click **Clear limits** in Desktop to clear the market and budget while keeping the other controls.
4. Switch to Growth focused. East Ayrshire leads at 94.09. Risk averse puts Falkirk first at 93.60. The five input boxes affect only Custom. Start with the saved inputs and change Growth from 30 to 5. The total is now 75, so Growth receives 6.7% of the score. A zero total disables ranking until a positive weight is entered.
5. Exclude low-volume markets. Four districts have fewer than 500 sales over twelve months. One also lacks pay, so the eligible count falls by three to 345. The count cards describe the GB universe before market and budget limits.

## Read the five factors

Hover over a factor in the breakdown for its definition and scoring direction. In Desktop edit mode Ctrl-click **How scoring works** for a worked example. Ctrl-click **Close scoring guide** to return with the current filter choices.

| Factor | Actual figure | Better score |
|---|---|---|
| 5-Year Price Growth | Compound annual change in the house price index over five years | Higher |
| Price vs Earnings | Mean of twelve monthly prices divided by median annual pay for the same year | Lower |
| Sales Growth | Percentage change in total sales over two successive twelve-month periods | Higher |
| Price Stability | Population standard deviation of 36 monthly house price index changes | Lower volatility |
| 1-Year Price Growth | Percentage change in the index over the past twelve months | Higher |

Actual figures come from the selected market or the leading qualifying market if no eligible row is selected. Changing strategy or weights can change the leader. If the same market stays selected, its historical figures stay the same. Excluding low-volume peers can change the percentile of an unchanged figure. A market that no longer qualifies is replaced by the new leader. No matches leave the actual figures empty.

In the August 2026 snapshot Falkirk sales fell 1.68%, yet Sales Growth ranked at the 94.5th percentile because most eligible markets had larger falls. Its 0.71% monthly volatility is a measure of price variability. It is separate from the annual growth rate.

## How the score works

The [scoring specification](dax/README.md#how-the-shortlist-works) defines eligibility, weights and ties. The page uses the latest common all-property prices and sales for Great Britain. Northern Ireland reports quarterly and cannot meet the monthly history requirement.

Higher five-year annualised growth, annual sales change and one-year price momentum improve a score. Lower price-to-pay multiples and lower volatility over 36 monthly returns improve it too. Growth and momentum overlap. Sales activity cannot guarantee ease of resale.

Each factor contributes its peer percentile multiplied by its share of the total weight. A score is the sum of unrounded contributions. Displayed figures may differ by a hundredth when added. Equal scores share a GB rank. The official area code breaks ties for the five available shortlist positions. Budget and market limits apply after scoring. Changing the low-volume rule recalculates percentiles. The ranking helps prioritise research and does not predict returns.

## Validation

Run [opportunities.dax](tests/opportunities.dax) in DAX query view. Its 52 checks include 40 shortlisted rows covering three presets and one custom strategy with both volume rules. The expected ranks and totals come from the independent [CSV factors](tests/reconcile_screening.py) and [midrank calculation](tests/reconcile_strategy.py). Reconcile refreshed inputs before updating snapshot expectations. The [page tests](../tests/test_opportunities.py) check controls, links and both sidebar widths.

[Factor checks](tests/factor-values.dax) cover all five inputs across 20 filter and selection scenarios. Run them in DAX query view. The [generator](tests/generate_factor_checks.py) independently calculates expectations from the CSV extracts, including each individual custom weight, tied results, changed leaders and exclusions. After refresh, review changes to those inputs before regenerating from the project directory with `python powerbi/tests/generate_factor_checks.py`.
