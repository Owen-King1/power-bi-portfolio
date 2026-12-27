# Investment Opportunities

**Phase 9.6 ready for review**

Open [UKProperty.pbip](project/UKProperty.pbip) and refresh if prompted. Select Investment Opportunities or Ctrl-click Opportunities in Desktop edit mode.

## Try the shortlist

1. Start with Balanced, all markets, no budget limit and Include. The August 2026 snapshot uses 2025 pay. Of 349 GB districts, 348 qualify. Falkirk leads with 91.74 points. Growth and affordability contribute 48.89 points together.
2. Click East Ayrshire. The breakdown shows its 90.46 points and five contributions. Click the row again to return to the leader.
3. Search Budget limit for **150,000**. East Ayrshire now leads the list, retaining GB rank 2. Choose a single market to check its score. Ctrl-click **Clear limits** in Desktop to clear the market and budget while keeping the other controls.
4. Switch to Growth focused. East Ayrshire leads at 94.09. Risk averse puts Falkirk first at 93.60. The five input boxes affect only Custom. Start with the saved inputs and change Growth from 30 to 5. The total is now 75, so Growth receives 6.7% of the score. A zero total disables ranking until a positive weight is entered.
5. Exclude low-volume markets. Four districts have fewer than 500 sales over twelve months. One also lacks pay, so the eligible count falls by three to 345. The count cards describe the GB universe before market and budget limits.

## How the score works

The [scoring specification](dax/README.md#how-the-shortlist-works) defines eligibility, weights and ties. The page uses the latest common all-property prices and sales for Great Britain. Northern Ireland reports quarterly and cannot meet the monthly history requirement.

Higher five-year annualised growth, annual sales change and one-year price momentum improve a score. Lower price-to-pay multiples and lower volatility over 36 monthly returns improve it too. Growth and momentum overlap. Sales activity cannot guarantee ease of resale.

Each factor contributes its peer percentile multiplied by its share of the total weight. A score is the sum of unrounded contributions. Displayed figures may differ by a hundredth when added. Equal scores share a GB rank. The official area code breaks ties for the five available shortlist positions. Budget and market limits apply after scoring. Changing the low-volume rule recalculates percentiles. The ranking helps prioritise research and does not predict returns.

## Validation

Run [opportunities.dax](tests/opportunities.dax) in DAX query view. Its 52 checks include 40 shortlisted rows covering three presets and one custom strategy with both volume rules. The expected ranks and totals come from the independent [CSV factors](tests/reconcile_screening.py) and [midrank calculation](tests/reconcile_strategy.py). Reconcile refreshed inputs before updating snapshot expectations. The [page tests](../tests/test_opportunities.py) check controls, links and both sidebar widths.
