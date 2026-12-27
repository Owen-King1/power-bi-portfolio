# Property Type Analysis

**Phase 9.4 ready for review**

Open [UKProperty.pbip](project/UKProperty.pbip) in Power BI Desktop, refresh if prompted and select Property Type Analysis. In edit mode Ctrl-click the Property types button in the left menu.

## Try the comparison

1. Choose Hartlepool, 2024 and £180,000. Search for a budget using a comma, for example **180,000**. The budget runs from £1,000 to £5 million in £1,000 steps. Each area uses the latest published month in the chosen year.
2. In December 2024, three of the four averages fit. Semi-detached homes averaged £141,309, leaving £38,691. Detached homes averaged £235,640, exceeding the budget by £55,640.
3. Change the budget to £120,000. The dashed line moves, two averages fit and terraced homes are closest at £101,420. The next type up, semi-detached, would need another £21,309.
4. Select detached homes and flats together. Only flats fit. Ctrl-click **Clear types** in Desktop to restore all types while retaining area, year and budget.
5. Compare Belfast with Northern Ireland. The national series has quarterly type prices. The district series has no breakdown. The report explains that limitation and keeps missing figures blank.

## Interpretation

Closest fit means the highest available average at or below the budget. If no average fits, the card gives the minimum additional amount needed. The count excludes missing prices. The table shows budget minus price and year-on-year change in the published index. The sign of the gap conveys the same information as the colour. Growth requires the same month one year earlier.

These are UK House Price Index averages. They do not indicate how many listings are affordable. The budget excludes taxes, fees and financing costs. The £180,000 starting value is illustrative and applies only to this page.

## Checks

Run [property-types.dax](tests/property-types.dax) in DAX query view after refreshing. All 26 rows should pass. The first 15 rows cover every nonempty selection of the four types. Check revised historical values against the [source extract](../data/processed/property_prices.csv) before changing expected results. [Layout tests](../tests/test_property_types.py) check both sidebar widths, measure bindings and slicer settings.
