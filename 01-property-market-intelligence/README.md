[Portfolio](../) / 01

# UK Property Market Intelligence

[**Read the case study and view all eight pages**](portfolio/) · [Download the walkthrough](https://github.com/Owen-King1/power-bi-portfolio/raw/refs/heads/main/01-property-market-intelligence/portfolio/walkthrough.mp4) · [Download the Desktop project](https://github.com/Owen-King1/power-bi-portfolio/raw/refs/heads/main/01-property-market-intelligence/portfolio/UKProperty.zip)

[![Whitfell Analytics executive overview](portfolio/screens/01.png)](portfolio/)

[![UK property data refresh](https://github.com/Owen-King1/power-bi-portfolio/actions/workflows/refresh-property-data.yml/badge.svg)](https://github.com/Owen-King1/power-bi-portfolio/actions/workflows/refresh-property-data.yml)

[Weekly refresh guide](documentation/automation.md) · [Successful checks](data/metadata/refresh_history.csv) · [Model validation and coverage](powerbi/validation.md)

A residential investment committee needs a shortlist of up to five local markets each quarter. An analyst must be able to explain why each area qualified and how the shortlist changes when the committee prioritises affordability or price stability.

**[Business requirements, scoring rules and acceptance tests](documentation/business-requirements.md)**

[Open the Power BI project and development standards](powerbi/) · Five [Power Query parameters](powerbi/#github-connection-parameters) define the GitHub location and reporting start. [Five M functions](powerbi/functions.md) retrieve and validate public files. [17 staging queries](powerbi/staging.md) connect the published files to Power Query. [12 transformation queries](powerbi/transformations.md) reshape market segments and preserve data quality flags. [Six dimensions](powerbi/dimensions.md) provide the calendar, geography and market categories. [12 fact tables](powerbi/facts.md) preserve the original reporting periods and separate overlapping market breakdowns. Explore the [star schema and live DAX checks](powerbi/relationships.md). The [optimisation study](powerbi/optimisation.md) compares storage and query timings in Power BI Desktop.

**Phase 9 approved** · [Report-wide QA review](powerbi/qa.md)

**Phase 8 approved** · [Phase 9.1 Executive Overview approved](powerbi/overview.md) · [Phase 9.2 Market Trends approved](powerbi/trends.md) · [Phase 9.3 Geographic Intelligence approved](powerbi/geography.md) · [Phase 9.4 Property Type Analysis approved](powerbi/property-types.md) · [Phase 9.5 Affordability & Economics approved](powerbi/affordability.md) · [Phase 9.6 Investment Opportunities approved](powerbi/opportunities.md) · [Phase 9.7 Investment Simulator approved](powerbi/simulator.md) · [Phase 9.8 Market Explorer approved](powerbi/explorer.md) · [Accessibility and design standards](powerbi/accessibility.md) · [Try the live components](powerbi/components.md).

**Phase 7 approved** · Explore the [shortlists and illustrative simulator](powerbi/dax/review.md), [DAX architecture](powerbi/dax/) and [measure catalogue](powerbi/dax/measures.csv).

## How the report supports the decision

| Decision | Power BI experience |
|---|---|
| Where should we look? | Compare geographic trends with a UK benchmark and drill through to a local profile. |
| Why did this market rank highly? | Inspect five weighted factors and switch between balanced, growth-focused and risk-averse presets. |
| Could the purchase fit our budget? | Compare mortgage payments, cash flow and equity under three scenarios. |

## Project files

| Location | Contents |
|---|---|
| [Documentation](documentation/) | Approved brief, KPI definitions and test cases |
| [Python](python/) and [tests](tests/) | Collection scripts and independent validation |
| [Data](data/) | Validated refresh files, geography lookups and release metadata |
| [Power BI](powerbi/) | Report and version-controlled semantic model |
| [Portfolio](portfolio/) | Case study, eight screenshots, captioned video and project download |

## Coverage and availability

The target is January 2000 onwards where reliable series exist. Discovery confirmed headline price coverage in the [UK House Price Index](https://www.gov.uk/government/publications/about-the-uk-house-price-index/quality-and-methodology). [Check coverage by measure](data/metadata/coverage.csv).

The brief, data source register and [Python setup guide](documentation/python-setup.md) are available now. [Power BI input files](data/) and [refresh instructions](documentation/refresh.md) are available. [GitHub Actions](documentation/automation.md) checks the data weekly. All eight report pages passed [Desktop QA](powerbi/qa.md). No investment recommendations have been issued.

[Data sources, coverage checks and screening rules](documentation/data-sources.md)

[Run the UK House Price Index collector](documentation/hpi-collection.md) · [Python source](python/fetch_hpi.py) · [Offline tests](tests/test_fetch_hpi.py)

[Run the Bank of England rate collector](documentation/bank-rate-collection.md) · [Python source](python/fetch_bank_rate.py) · [Offline tests](tests/test_fetch_bank_rate.py)
