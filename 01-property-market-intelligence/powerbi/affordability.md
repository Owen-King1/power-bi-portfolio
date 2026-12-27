# Affordability & Economics

**Phase 9.5 ready for review**

Open [UKProperty.pbip](project/UKProperty.pbip), refresh if prompted and select Affordability & Economics. In Desktop edit mode Ctrl-click Affordability on the left menu.

## Reproduce the comparison

1. Select Hartlepool, ending year 2026 and all property types. The October 2026 snapshot shows 3.65% annual UK CPI inflation, 5.09% real annual house price growth and a 3.75% month-end Bank Rate. The latest complete pay year is 2025. Mean price of £128,811 divided by median annual pay of £32,119 gives 4.01× locally, compared with 6.82× across the UK. Calculations use unrounded observations.
2. Select detached homes and flats together. The local multiple changes to 4.78×, the UK multiple to 8.06× and real growth to 2.39%. Annual pay and the national economic indicators remain unchanged. Rent is £567 and indicative gross yield is 4.84% across all homes. Ctrl-click **Clear types** to return to the official all-property series.
3. Choose 2024 to see the earlier two-year growth window and the completed 2024 pay year. Try City of London in 2026 for missing pay and Northern Ireland for quarterly prices.

## Reading the figures

- The price-to-earnings proxy uses the mean of twelve monthly prices divided by median annual pay for the same area and year. The UK comparison uses that year and the same property selection. It does not assess borrowing capacity. The pay estimate CV is the coefficient of variation. Higher values indicate lower precision.
- The solid line shows year-on-year index growth. The dashed line divides one plus nominal growth by one plus UK CPI inflation and subtracts one. Partial type selections average equally weighted index levels before calculating growth. The chart covers up to 24 calendar months. Quarterly areas have up to eight observations and no twelve-month price average.
- The ending year sets the latest local headline month for CPI, Bank Rate and real growth. Missing comparisons stay blank. Missing pay is never replaced with an older estimate. The first year of history lacks a prior-year comparison.
- The rental rows use the latest shared rent and all-property price month within the selected year. Annual rent growth uses the rent index. Indicative gross yield is twelve times monthly rent divided by the all-property price for that month, before expenses. A dash indicates missing data.

## Validation

Run [affordability.dax](tests/affordability.dax) in DAX query view after refresh. Expect 26 passing rows including the 15 nonempty combinations of property types. The snapshot checks use [processed data](../data/processed/) and may require reconciliation after revisions. [Page tests](../tests/test_affordability.py) check both sidebar widths, field bindings and shared filters.
