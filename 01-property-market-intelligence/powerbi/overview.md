# Executive Overview

**Phase 8 approved · Phase 9.1 ready for review**

The investment committee can use this page to compare one or more markets with the UK and identify five GB markets for further research. Open [UKProperty.pbip](project/UKProperty.pbip), refresh the model and select Executive Overview.

## Read the page

1. Open Area or Property type and type into the search box to narrow the options. Start with Leeds. The four cards show the latest price, annual index growth, the growth gap in percentage points and sales over twelve months. Check the dates before comparing price and sales. Positive growth can coincide with lower sales.
2. The chart starts with the latest 60 calendar months for the selection. Choose a year to examine an earlier period. The year picker follows the configured reporting window, starting in 2000 in this project. Without prior-year history, the page explains why growth is unavailable.
3. Select Northern Ireland. Quarterly changes replace monthly changes on the growth card. Each annual comparison uses the UK observation for the same month. The chart connects the published quarterly points.
4. Choose one or more property types. Prices, both trend lines, the gap and the GB ranking follow the same set. The fourth card always shows rolling 12-month sales across all property types. The source does not break sales down by type.
5. Select a shortlist row to see the largest weighted contribution beneath the table. Select it again to return to the strategy and eligible market count. A large contribution can reflect both the weight and the market’s percentile. It is not a projected return.
6. In Desktop, Ctrl-click Reset filters to return to the UK aggregate. This clears the initial Leeds selection. With no area selected, the chart draws one national series.

## Scope and evidence

The screening date is the common eligible period. The summary uses the latest available price and rolling sales windows, which can differ. Recent prices may be revised. The footer uses verified release and successful model completion records when available. The current evidence tables are empty, so the page marks both dates unverified. Pipeline execution and file retrieval times are separate events.

The two report tooltips provide benchmark and scoring detail. The main page also exposes both comparisons without hover. The [presentation measures](project/UKProperty.SemanticModel/definition/tables/Report%20Measures.tmdl) in **10 Executive Overview** cover the chart window and comparison series (O01–O04), provenance and screening scope (O05–O06), tooltip detail (O07–O08), dated captions and commentary (O09–O11).

## Selecting multiple areas

Search and select without Ctrl. Executive Overview and Market Explorer have independent slicers. If a selected area contains another selection, both stay ticked. The calculations keep only the largest selected geography in each branch. Remove that geography to restore its selected descendants. The overview and monthly coverage notes explain exclusions. The GB shortlist remains independent of local filters.

For the year ending December 2024, Leeds and West Yorkshire together use the official West Yorkshire price of GBP 201,225 and 29,502 sales. Adding Manchester gives GBP 222,441.50 and 34,454 sales. Each remaining area carries equal weight in price and index levels. Growth compares the mean index with its value a year earlier. Sales use the same 12 complete months and cover all property types. Missing observations still follow the coverage rules.

### Hierarchy maintenance

The hidden Excluded Area Codes measure uses UK, Great Britain, England and Wales, individual nations and the English region codes in the geography lookup. Its inline table links all 233 two-tier, metropolitan and London districts to 29 groups, then those groups to regions. Unitary authorities belong directly to their region. The county links use the [ONS April 2025 lookup](https://www.arcgis.com/home/item.html?id=3a815d3b4fa746a98390f52b1196d37d). The metropolitan and London groups follow HPI sales coverage. No extra credentials or refresh dependencies are required.

This is the published geography snapshot, applied consistently across the time series. Review the inline links when geography codes change. Run [hierarchy checks](../tests/test_area_hierarchy.py) for complete membership, regional consistency and historical sales reconciliation. Published parent totals can differ slightly from district sums, so the report uses the official parent observation.

## How property selection works

Select one or more types without Ctrl. Overview and Market Explorer each have their own slicer. Clearing it or choosing all four types restores the published all-property price and index.

| Selection | Price and growth | Five-market shortlist |
| --- | --- | --- |
| One type | Published type price and unadjusted index | Markets ranked for that type |
| Two or three | Equal mean of published prices and equal mean of index levels | Mean of the selected types’ scores |
| All four or cleared | Published all-property series | Original all-property model |

For a subset, annual growth is the percentage change in the mean of the selected index levels from the same month a year earlier. Apply the same selection and date to the UK before calculating the gap. This is an analytical comparison. The available data cannot support transaction weighting. Require complete coverage at each endpoint. A missing category must never silently increase another category’s weight. For example, detached and flat prices of £439,674 and £152,420 in Leeds in December 2024 give a two-type mean of £296,047.

The [type screen](project/UKProperty.SemanticModel/definition/tables/Type%20Screen.tmdl) checks the source grain on refresh and calculates within-type percentile ranks for eligible GB markets at the shared screening month. Price growth, momentum and stability use each type’s indices. Affordability uses twelve prices for the type and the area’s matched median pay. Sales activity and the low-volume flag use all properties because no type breakdown is published. Only markets with all the selected types qualify. Strategy weights apply to the average percentile for each factor. The shortlist remains independent of local area and year filters.

## Regression checks

Refresh first, then run these queries in DAX query view. All Pass values should be True.

- [Containment](tests/containment.dax) compares the cards, captions, colours, growth tooltip, both trend lines and Explorer values against manually reduced selections.
- [Area selection](tests/areas.dax) checks combined prices, sales, benchmarks, coverage and overlap.
- [Type selection](tests/type-selection.dax) checks the four individual types, six pairs, four triples, all types and the reset equivalent against stored December 2024 source values for Leeds and the UK.
- [Shortlist](tests/type-shortlist.dax) checks the same combinations against a separate reconstruction of the balanced scores, order and prices. It checks each row’s driver.
- [Coverage](tests/type-coverage.dax) checks a true reset, a missing component, national and quarterly data, area sales, the five-year window and uniqueness.
- [Overview](tests/overview.dax) checks the default page, historical and national selections. Review fixed snapshot expectations if the publisher revises history.

In Desktop, select Detached, then add Flats and maisonettes. Check the chart label, unchanged all-type sales card, ranking and explanation under the shortlist. Repeat on Explorer with the same area and year. The latest common monthly values should match. Clear the selections and confirm that the official aggregate returns.
