# Phase 6.8 · Relationships and star schema

[Model layouts](project/UKProperty.SemanticModel/diagramLayout.json) · [Relationship definitions](project/UKProperty.SemanticModel/definition/relationships.tmdl) · [DAX checks](tests/relationships.dax)

The model connects [six dimensions](dimensions.md) to [12 facts](facts.md) through 24 active and two inactive relationships. Filters flow from each unique dimension key to the matching fact rows. Facts never filter each other. This preserves independent observation dates and avoids multiplying rows when market segments overlap.

## Explore in Model view

| Layout | What to inspect |
|---|---|
| All tables | All model tables. Follow the arrows from the one side to the many side. |
| Prices and affordability | Prices, sales, rents, annual earnings and the latest screening snapshot share geography. |
| Market segments | Each category dimension filters just its own fact. Calendar and geography are shared. |
| Rates and inflation | National series share the calendar. Local geography leaves them unchanged. |

For example, filter **DimGeography** to Hartlepool and **DimDate** to January 2000. The source shows £40,617 overall and £78,657 for detached homes. The property type selection changes the segment analysis only. Use FactSalesVolumes for headline activity. The source provides no sales breakdown by property type.

## Active filter paths

| Dimension | Active links | Fact keys |
|---|---:|---|
| DimDate | 12 | Date on ten facts, Period end for earnings and Effective date for Bank Rate changes |
| DimGeography | 9 | Hidden [area key](optimisation.md) on the eight geographic series and the screening snapshot |
| DimPropertyType | 1 | FactPropertyPrices property type code |
| DimBuyerType | 1 | FactBuyerTypes buyer type code |
| DimPurchaseMethod | 1 | FactPurchaseMethods purchase method code |
| DimBuildStatus | 1 | FactPropertyConditions build status code |

Use full calendar years for annual earnings. A month filter outside December excludes the year-end observation. Future affordability measures need explicit year matching. Northern Ireland HPI appears once per quarter. Use equivalent quarters for cross-nation comparisons.

## Inactive date paths

- **FactInterestRates[Effective date]** identifies when a rate took effect. The active Date key identifies the reporting month. A single decision can apply to several months. Count decisions using FactBankRateChanges.
- **FactDataQuality[Sales through]** identifies the sales cutoff for the current screening snapshot. Keeping it inactive prevents an ordinary date filter from hiding the latest checks. Activating it cannot reconstruct historical screening results.

Both alternate paths use USERELATIONSHIP within the [test query](tests/relationships.dax). The snapshot still responds to geography.

## Repeat the review

1. Run `python powerbi/check_project.py` from the property project folder to check endpoints, data types, cardinality, filter direction, active roles and diagram membership.
2. Open the latest UKProperty.pbip in Desktop and refresh. Git excludes the local data cache.
3. Run [relationships.dax](tests/relationships.dax) in DAX query view. All nine rows returned True in the phase review. The first five compare with historical observations. Check for source revisions before updating expected values.

The DAX checks are representative filter tests. The offline checks cover every relationship. Report interactions and business measures belong to later phases.
