# UK Property Market Intelligence · Power BI development

[Project overview](../) · [Business requirements](../documentation/business-requirements.md) · [Data dictionary](../data/)

## Open the project

Keep the complete [project folder](project/) together. Open **UKProperty.pbip** in Power BI Desktop. For a new checkout, use a short local path to leave room for nested visual files. The entry file points to UKProperty.Report, which uses a relative path to UKProperty.SemanticModel. No Python installation is needed to open the report.

**Phase 9 approved** · [Report-wide QA review](qa.md)

**Phase 8 approved** · [Executive Overview approved](overview.md) · [Market Trends approved](trends.md) · [Geographic Intelligence approved](geography.md) · [Phase 9.4 Property Type Analysis approved](property-types.md) · [Phase 9.5 Affordability & Economics approved](affordability.md) · [Phase 9.6 Investment Opportunities approved](opportunities.md) · [Phase 9.7 Investment Simulator approved](simulator.md) · [Phase 9.8 Market Explorer approved](explorer.md) · [Reusable components](components.md) · [Accessibility and design standards](accessibility.md) · [Review the navigation, page templates and approved wireframes](navigation.md).

**Phase 8.3 approved** · The [Whitfell Analytics theme](../../brand/theme.md) is embedded in this report. Phase 8.2 approved Pine & Copper with Georgia and Segoe UI.

**Phase 7 approved** · The original 87 measures were approved. Phase 9.2 retired T13. See the [integrated review](dax/review.md), [development standards](dax/) and [measure catalogue](dax/measures.csv).

Phase 6.10 and phase 6 overall are approved. Six [dimension tables](dimensions.md) and 12 [fact tables](facts.md) are configured for Import. The opening page is Executive Overview. All eight report pages are implemented. Reopen the project after pulling model changes and refresh in Desktop to populate the local cache. The GitHub refresh workflow is operational. Desktop and service refresh have separate setup steps.

[Final model validation](validation.md) covers the refreshed Desktop model, source reconciliation and coverage exceptions. [Semantic model optimisation](optimisation.md) reduced measured column storage by 20.2% in the review snapshot. [Review the star schema](relationships.md) and its four Model view layouts. The [17 GitHub staging queries](staging.md) feed [12 transformation queries](transformations.md). Both groups have model loading disabled.

## GitHub connection parameters

Phase 5 is approved. GitHub Actions checks the upstream files weekly. In Desktop, open **Transform data → Home → Manage Parameters**. The **00 Parameters** group contains five required inputs and a derived text query named cfgDataPath. Select that query to preview the relative folder.

| Parameter | Type | Default | Use |
|---|---|---|---|
| pGitHubOwner | Text | Owen-King1 | Public organisation or user |
| pRepository | Text | power-bi-portfolio | Repository name only |
| pGitHubRef | Text | main | Follow the published branch or pin a commit for repeatable review |
| pDataFolder | Text | 01-property-market-intelligence/data | Repository-relative folder without surrounding slashes |
| pStartDate | Date | 1 January 2000 | Inclusive reporting start for later transformations |

For a reproducible check, set pGitHubRef to `7bc7a0d0bd313e6141d3ae465ca00bb4d2ed8aad`. Check that cfgDataPath includes this revision, then return to main for live releases. Use simple branch names or full commit hashes. Keep credentials outside these public definitions.

The generated path ends with a slash. For example, appending `processed/inflation.csv` selects the CPI file. The [reader functions](functions.md) use the literal host `https://raw.githubusercontent.com` with the RelativePath option. Keep the host fixed so queries share a single source. The date parameter is independent of the URL. Apply it only after retaining necessary history for growth and rate calculations.

**Verification** · Desktop evaluated the default relative path. An independent anonymous HTTP check matched the CPI file to the published SHA-256 manifest on main and the pinned revision. The [five source functions](functions.md) passed 18 checks in the Power Query engine. At Phase 6, all six dimension and 13 original fact queries passed the Power Query SDK audit. Nine DAX filter checks passed in a refreshed Desktop review copy. Service refresh remains unconfigured.

## Page plan

| Order | Page | Decision or question |
|---|---|---|
| 1 | Executive Overview | Which markets merit the committee’s attention? |
| 2 | Market Trends | How did growth compare with the UK over the same period? |
| 3 | Geographic Intelligence | Which nearby markets deserve a closer look? |
| 4 | Property Type Analysis | Which property types fit the budget? |
| 5 | Affordability & Economics | How do prices compare with pay and inflation? |
| 6 | Investment Opportunities | Why did an area make the shortlist? |
| 7 | Investment Simulator | How sensitive is cash flow to financing assumptions? |
| 8 | Market Explorer | Can an analyst reproduce a comparison? |

Keep the main pages in this order on 1280 × 720 canvases. Add supporting drill-through and tooltip pages after the main pages. Preserve existing page identifiers when editing. Use the shared theme and keep the chart roles consistent across pages.

## Development standards

**Configured now.** The report uses [enhanced PBIR](https://learn.microsoft.com/en-us/power-bi/developer/embedded/projects-enhanced-report-format) and the semantic model uses TMDL. Model culture and source query culture are en-GB. Automatic date tables are disabled in project metadata. The model discourages implicit measures. These settings apply to this project.

**Power Query conventions for subsequent stages**

| Group | Example | Load policy |
|---|---|---|
| 00 Parameters | pGitHubRef | Configuration only |
| 01 Functions | fnReadCsv | Reusable functions only |
| 02 Staging | stgHousePrices | Reference from model queries and disable load |
| 02a Transformations | trPropertyPrices | Reference staging queries and disable load |
| 03 Dimensions | DimGeography | Load once per unique business key |
| 04 Facts | FactHousePrices | Load at the documented grain |
| 05 Monitoring | RefreshHistory | Separate pipeline checks from observation dates |

Use Import mode for the published files. Keep the web host static and use relative paths. Store no credentials or local developer paths in the model. Declare column types explicitly. Read ISO dates and decimal points consistently. Preserve geography codes as text, maintain nulls, and raise a useful error for missing required columns.

**Model and measures**

- Define grain and keys before building relationships. Use one-to-many relationships with single-direction filtering from dimensions. Document exceptions. Use a dedicated daily DimDate and handle annual earnings and quarterly Northern Ireland prices explicitly.
- Use singular business names for fields, hide technical keys and describe measures. Prefer explicit measures such as [Average Price GBP] and [Annual Growth %]. Group measures by business topic. Use numeric formats for GBP, percentages and percentage-point gaps. Convert source percentage points to ratios once.
- Use official aggregate prices for the selected level. Never sum overlapping geographies or average local averages to produce national figures. Return blank for unsupported comparisons. Label the latest eligible reference period for each measure.
- Treat the area code as the map key. Show units, filter context, keyboard order and descriptive alt text. Pair colour with a label or symbol. Keep observed prices and hypothetical scenarios visibly distinct.

## Review before committing

1. Save in Desktop and close it before editing project files externally. Reopen after external changes to avoid overwriting them with an older in-memory version.
2. Run `python powerbi/check_project.py` from the property project directory. This offline check covers file references, main page order, sizes and model defaults. It does not execute Power Query or DAX.
3. Inspect the Git diff. Keep report definitions, model definitions and intentionally shared resources. Exclude caches, local settings, pending query edits and credentials. Keep any future release PBIX separate from the editable project.
4. Reopen in Desktop. Once queries exist, refresh and compare representative numbers with the [source checks](../documentation/refresh.md). Check empty selections, benchmark behaviour and accessibility before each report release.
