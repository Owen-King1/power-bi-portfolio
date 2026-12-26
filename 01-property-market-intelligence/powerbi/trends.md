# Market Trends

**Phase 9.2 ready for review**

Open [UKProperty.pbip](project/UKProperty.pbip) in Power BI Desktop. Refresh if prompted, then select **Market Trends**. In Desktop edit mode, Ctrl-click **Trends** on the rail to follow the page link.

## Review the page

1. Choose Leeds, ending year 2024 and all property types. Both lines start at 100 in December 2019. By December 2024 the local index has risen 28.8% and the UK index 23.7%. The difference is 5.1 percentage points. The summary uses unrounded index values.
2. Select Detached, then add Flats and maisonettes. Both series use the same property types. A subset has equal weights across index levels. Choosing all types restores the published aggregate. Choosing another area replaces Leeds.
3. Choose Northern Ireland. Compare the solid local and dashed UK lines at the same quarter ends. Select the UK for a single national line. Earlier end years can show a shorter history starting in 2000.
4. Hover over March 2020 on the monthly series to see both recorded events and the month-end Bank Rate. The timeline shows up to three most recent events within the chart period, in date order. Month-end Bank Rate readings fill empty slots. [Dated sources](../data/lookups/events.csv) include the Bank of England, GOV.UK and the Electoral Commission. Timing alone cannot establish causation.
5. Switch the sidebar between its wide and compact layouts. The selections stay in place. Methods & sources explains the calculation.

## Calculation and tests

The ending year sets the latest available price month. The disconnected [Trend Axis](project/UKProperty.SemanticModel/definition/tables/Trend%20Axis.tmdl) keeps previous years visible. The start is the first shared positive index level within 60 months of that endpoint. A complete comparison has 61 monthly observations or 21 quarterly observations including the starting point.

Each line equals 100 times its current index divided by its own starting index. The cumulative gap is the difference between the two rebased values. A period lead does not imply that the market led every month. The current year can be incomplete and recent values can change.

Run [15 DAX checks](tests/trends.dax) in DAX query view and the [offline layout tests](../tests/test_market_trends.py) with pytest. Reconcile any revised historical extract before updating fixed test expectations.
