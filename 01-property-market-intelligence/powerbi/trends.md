# Market Trends

**Phase 9.2 ready for review**

Open [UKProperty.pbip](project/UKProperty.pbip) in Power BI Desktop. Refresh if prompted, then select **Market Trends**. In Desktop edit mode, Ctrl-click **Trends** on the rail to follow the page link.

## Review the page

1. Choose Leeds, ending year 2024 and all property types. Both lines start at 100 in December 2019. By December 2024 the local index has risen 28.8% and the UK index 23.7%. The difference is 5.1 percentage points. The summary calculates growth from unrounded index values. Leeds beat the UK in four of five years. December 2022 had the biggest lead (+6.4 percentage points) and December 2021 fell behind (-4.6 points).
2. Select Detached, then add Flats and maisonettes. Both series use the same property types. A subset has equal weights across index levels. Choosing all types restores the published aggregate. Choosing another area replaces Leeds.
3. Choose Northern Ireland. Compare the solid local and dashed UK lines at the same quarter ends. Select the UK for a single national line. Earlier end years can show a shorter history starting in 2000.
4. Hover over a point on the line chart for both index levels and the month-end Bank Rate. Hover over a bar for the local and UK rates for that period. Drilling leaves the cumulative chart in view.
5. Switch the sidebar between its wide and compact layouts. The selections stay in place. Methods & sources explains the calculation.

## Drill from years into quarters and months

Right-click a specific year bar and choose **Drill down**. Repeat on a quarter bar to inspect its three months. Use the **Drill up** arrow to return one level. In the visual header you can also enable drill mode and select individual bars. Use this single-bar path for the linked insight. **Show next level** and **Expand all** do not pass a single parent period to the commentary card.

Try Leeds with all types and 2024 as the ending year. Drill into December 2022, then the quarter ending June 2022. Leeds led in three of the four quarters and one of those three months. June led by just 0.03 percentage points. The card shows the strongest and weakest relative changes, with the most recent period breaking ties. A positive spread counts as a lead even when a small change rounds to zero on the axis.

| Level | Comparison | Example ending October 2026 |
| --- | --- | --- |
| Year | Closing index against 12 months earlier | October 2025 to October 2026 |
| Quarter | Closing index against three months earlier | January, April, July and October quarter ends |
| Month | Closing index against one month earlier | August, September and October in the last quarter |

Ending months follow the selected market's latest observation. They can differ from calendar quarters. The area and property type filters still apply within a drill path. If a new ending year or market puts the drilled period outside the active window, drill up and choose a bar in the new window. For Northern Ireland the monthly level stays empty and explains that data is quarterly.

## Reading the annual chart

Each bar is the local 12-month growth rate minus UK growth for the same dates and property types. Pine bars above zero indicate a lead and copper bars below zero indicate a shortfall. A market can outperform during a decline if its index falls less than the UK index. The UK-only view displays national growth in percent.

The chart ends each interval in the same month as the latest observation in the selected year. An October finish uses October-to-October changes. Earlier windows may contain fewer than five complete comparisons. Missing endpoints are excluded. Ties are excluded from wins and the most recent date breaks a tie for best performance. The summary uses the highest gap, or the smallest shortfall when all years trailed. Total growth compares the first and last index levels.

## Calculation and tests

The ending year sets the latest available price month. The disconnected [Trend Axis](project/UKProperty.SemanticModel/definition/tables/Trend%20Axis.tmdl) keeps previous years visible. The start is the first shared positive index level within 60 months of that endpoint. A complete comparison has 61 monthly observations or 21 quarterly observations including the starting point.

Each line equals 100 times its current index divided by its own starting index. The cumulative gap is the difference between the two rebased values. A period lead does not imply that the market led every month. The current year can be incomplete and recent values can change.

Run the [12 trend checks](tests/trends.dax), [11 annual checks](tests/annual.dax) and [16 property selection checks](tests/annual-types.dax) separately in DAX query view and the [offline layout tests](../tests/test_market_trends.py) with pytest. Reconcile any revised historical extract before updating fixed test expectations.

## Drill tests

The disconnected [comparison axis](project/UKProperty.SemanticModel/definition/tables/Comparison%20Axis.tmdl) groups the chart. The commentary card receives drill filters from the chart. The cumulative series uses its own axis.

Run [year](tests/drill-year.dax), [quarter](tests/drill-quarter.dax), [month](tests/drill-month.dax) and [coverage](tests/drill-coverage.dax) in DAX query view. The first three compare all 16 property filter states against independently extracted UK and Leeds index levels. The remaining ten checks include alternative markets, the UK-only display, dates and missing monthly data. Regenerate the reference fixtures with `python powerbi/tests/generate_drill.py` after reviewing historical source revisions.
