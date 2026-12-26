# Geographic Intelligence

**Phase 9.3 ready for review**

Open [UKProperty.pbip](project/UKProperty.pbip) in Power BI Desktop and refresh if prompted. Open Geographic Intelligence or Ctrl-click Geography in the left menu.

## Review the page

1. Reset filters to compare the four countries. Pick 2024 and leave Property type on All. The map shows December 2024 annual index growth for 360 districts. Copper indicates declines, cream sits at zero and pine indicates gains. Colours stop changing beyond ±8%. The sortable table gives the exact figures.
2. Choose England and select Leeds. The price should be £238,383 and annual growth +4.4%, or 1.4 percentage points above the UK. Select the row again to clear it. The UK comparison retains the property selection and date.
3. Choose detached homes and flats together. The Leeds price becomes £296,047 and growth rounds to +3.7%. Subsets use equal weights across published prices and indices. All types uses the official all-property series.
4. Right-click a district and choose **Drill through → District profile**. The three cards and the indexed district and UK chart share a quarter-end. Both lines start at 100 on the first shared observation within five years. Use Ctrl-click on Back to comparison in Desktop edit mode.
5. Try Northern Ireland with a property subset, then clear Property type. The district series covers all homes combined only. In 2024 Belfast should show £169,319 and +10.4% growth from the published index levels.

## Method and limitations

The map uses the latest UK quarter-end in the selected year so quarterly Northern Ireland observations can be compared with monthly Great Britain data. A newer monthly observation may appear on other pages. Year-on-year growth uses index levels twelve months apart. The UK gap is calculated before rounding. The table prioritises the same-period UK comparison over the indicative screening score used on the Overview.

England and Wales start in 2000, Scotland in 2004 and Northern Ireland in 2005. Annual growth needs a prior-year observation. Missing data are left blank. Grey shapes can be outside the selection or missing a comparison. Selecting multiple rows does not produce a combined district price.

The embedded [map](project/UKProperty.Report/StaticResources/RegisteredResources/Districts.json) is a copy of the [ONS boundary lookup](../data/lookups/boundaries.topojson). Each geometry's Name is set to the [published market name](../data/lookups/geography.csv) using its official area code. This lets both visuals share the Area field for selection and drillthrough. No external geocoding is required. When refreshing boundaries, rebuild the embedded copy with the same mapping and run the [boundary and visual tests](../tests/test_geography.py).

Run [geography.dax](tests/geography.dax) in DAX query view after refresh. Each row should return True. Reconcile any revised historical inputs against UK HPI before updating expected values.
