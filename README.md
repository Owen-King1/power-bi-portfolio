# Whitfell Analytics

**Independent data and automation consulting**

I help teams decide where to focus, explain the numbers behind a decision and automate repetitive work. My practice covers Python, Power BI, Microsoft Fabric and Power Automate.

## [UK Property Market Intelligence](01-property-market-intelligence/portfolio/)

**Which five markets should a residential investment team investigate next?**

For this illustrative engagement, I built an eight-page Power BI report that screens 349 Great Britain districts and compares housing trends across the UK. The choice of strategy matters. In the reviewed snapshot, Falkirk led the balanced shortlist. When the committee put more weight on price growth, East Ayrshire moved to first place.

[**Read the case study**](01-property-market-intelligence/portfolio/) · [**Download the 69-second walkthrough**](https://github.com/Owen-King1/power-bi-portfolio/raw/refs/heads/main/01-property-market-intelligence/portfolio/walkthrough.mp4) · [**Download the Power BI project**](https://github.com/Owen-King1/power-bi-portfolio/raw/refs/heads/main/01-property-market-intelligence/portfolio/UKProperty.zip)

[![Executive Overview showing Leeds prices, UK growth and the five shortlisted markets](01-property-market-intelligence/portfolio/screens/01.png)](01-property-market-intelligence/portfolio/#report-gallery)

### How the analysis holds up

- **Data collection** — [Python collectors](01-property-market-intelligence/python/) retrieve public datasets. [GitHub Actions](.github/workflows/refresh-property-data.yml) runs the weekly update.
- **Modelling** — [Power Query](01-property-market-intelligence/powerbi/functions.md) standardises source files. [DAX measures](01-property-market-intelligence/powerbi/project/UKProperty.SemanticModel/definition/tables/Report%20Measures.tmdl) align reporting periods, calculate rankings and model mortgage payments.
- **Verification** — [Independent Python calculations](01-property-market-intelligence/powerbi/tests/reconcile_strategy.py) reproduced 2,079 ranking results across three strategies and two sales-volume settings.

[Explore the project files](01-property-market-intelligence/) · [Review the QA findings](01-property-market-intelligence/powerbi/qa.md) · [Consulting services](brand/) · [Reusable Power BI theme](brand/theme.md)
