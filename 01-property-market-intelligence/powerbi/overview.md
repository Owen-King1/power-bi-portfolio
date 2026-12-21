# Executive Overview

**Phase 8 approved · Phase 9.1 ready for review**

The investment committee can use this page to compare one market with the UK and identify five GB markets for further research. Open [UKProperty.pbip](project/UKProperty.pbip), refresh the model and select Executive Overview.

## Read the page

1. Open Area or Property type and type into the search box to narrow the options. Start with Leeds. The four cards show the latest price, annual index growth, the growth gap in percentage points and sales over twelve months. Check the dates before comparing price and sales. Positive growth can coincide with lower sales.
2. The chart starts with the latest 60 calendar months for the selection. Choose a year to examine an earlier period. The year picker follows the configured reporting window, starting in 2000 in this project. Without prior-year history, the page explains why growth is unavailable.
3. Select Northern Ireland. Quarterly changes replace monthly changes on the growth card. Each annual comparison uses the UK observation for the same month. The chart connects the published quarterly points.
4. Select a property type. Prices and the benchmark change together. The 12-month sales card always reports all property types in the selected area and year. UK HPI supplies no sales breakdown by property type. The GB ranking retains its own screening date and all-property universe throughout.
5. Select a shortlist row to see the largest weighted contribution beneath the table. Select it again to return to the strategy and eligible market count. A large contribution can reflect both the weight and the market’s percentile. It is not a projected return.
6. In Desktop, Ctrl-click Reset filters to return to the UK aggregate. This clears the initial Leeds selection. With no area selected, the chart draws one national series.

## Scope and evidence

The screening date is the common eligible period. The summary uses the latest available price and rolling sales windows, which can differ. Recent prices may be revised. The footer uses verified release and successful model completion records when available. The current evidence tables are empty, so the page marks both dates unverified. Pipeline execution and file retrieval times are separate events.

The two report tooltips provide benchmark and scoring detail. The main page also exposes both comparisons without hover. The [presentation measures](project/UKProperty.SemanticModel/definition/tables/Report%20Measures.tmdl) in **10 Executive Overview** cover the chart window and comparison series (O01–O04), provenance and screening scope (O05–O06), tooltip detail (O07–O08), dated captions and commentary (O09–O11).

Run [overview.dax](tests/overview.dax) in DAX query view after refresh. Each row should return True. Run `python -m pytest -q` from the project directory for the layout, interaction, navigation and accessibility checks.
