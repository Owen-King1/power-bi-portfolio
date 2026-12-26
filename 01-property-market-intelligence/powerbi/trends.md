# Market Trends

**Phase 9.2 ready for review**

Open [UKProperty.pbip](project/UKProperty.pbip) in Power BI Desktop. Refresh if prompted, then select **Market Trends**. In Desktop edit mode, Ctrl-click **Trends** on the rail to follow the page link.

## Review the page

1. Choose Leeds, ending year 2024 and all property types. Both lines start at 100 in December 2019. By December 2024 the local index has risen 28.8% and the UK index 23.7%. The difference is 5.1 percentage points. The summary calculates growth from unrounded index values. Leeds beat the UK in four of five years. December 2022 had the biggest lead (+6.4 percentage points) and December 2021 fell behind (-4.6 points).
2. Select Detached, then add Flats and maisonettes. Both series use the same property types. A subset has equal weights across index levels. Choosing all types restores the published aggregate. Choosing another area replaces Leeds.
3. Choose Northern Ireland. Compare the solid local and dashed UK lines at the same quarter ends. Select the UK for a single national line. Earlier end years can show a shorter history starting in 2000.
4. Hover over a point on the line chart for both index levels and the month-end Bank Rate. Hover over a bar for both annual rates. The charts keep the whole comparison in view when you select a data point.
5. Switch the sidebar between its wide and compact layouts. The selections stay in place. Methods & sources explains the calculation.

## Reading the annual chart

Each bar is the local 12-month growth rate minus UK growth for the same dates and property types. Pine bars above zero indicate a lead and copper bars below zero indicate a shortfall. A market can outperform during a decline if its index falls less than the UK index. The UK-only view displays national growth in percent.

The chart ends each interval in the same month as the latest observation in the selected year. An October finish uses October-to-October changes. Earlier windows may contain fewer than five complete comparisons. Missing endpoints are excluded. Ties are excluded from wins and the most recent date breaks a tie for best performance. The summary uses the highest gap, or the smallest shortfall when all years trailed. Total growth compares the first and last index levels.

## Calculation and tests

The ending year sets the latest available price month. The disconnected [Trend Axis](project/UKProperty.SemanticModel/definition/tables/Trend%20Axis.tmdl) keeps previous years visible. The start is the first shared positive index level within 60 months of that endpoint. A complete comparison has 61 monthly observations or 21 quarterly observations including the starting point.

Each line equals 100 times its current index divided by its own starting index. The cumulative gap is the difference between the two rebased values. A period lead does not imply that the market led every month. The current year can be incomplete and recent values can change.

Run the [12 trend checks](tests/trends.dax), [11 annual checks](tests/annual.dax) and [16 property selection checks](tests/annual-types.dax) separately in DAX query view and the [offline layout tests](../tests/test_market_trends.py) with pytest. Reconcile any revised historical extract before updating fixed test expectations.
