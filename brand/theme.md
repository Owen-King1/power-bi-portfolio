# Whitfell Analytics · Pine & Copper

**Phase 8.2 approved · Phase 8.3 approved**

[Download the reusable JSON](https://raw.githubusercontent.com/Owen-King1/power-bi-portfolio/main/brand/Whitfell-Pine-Copper.json) · [View source](Whitfell-Pine-Copper.json) · [Property project](../01-property-market-intelligence/powerbi/)

![Approved palette and typography specimen with Hartlepool and UK annual growth](pine-copper.png)

The image is the approved design study. The property report has the theme embedded and [eight page templates](../01-property-market-intelligence/powerbi/navigation.md).

## Apply to another report

1. Save the JSON file locally. In the tested Windows Desktop build, select **Design → Import theme** and open the file.
2. Check that the current theme reads **Whitfell Analytics | Pine & Copper**. For visuals carrying local formatting, review overrides before resetting individual properties.
3. Apply the **Page heading** or **Section heading** preset to heading text boxes. Add the [logo](README.md) separately when appropriate.
4. Save, reopen and check the report at its intended display size. Use written labels alongside colour and check keyboard order as you build the pages.

## Visual defaults

| Role | Setting |
| --- | --- |
| Page canvas and visual surface | Linen #F6F5F0 and white #FFFFFF |
| Titles, table headers and selected navigation | Pine #123F39 |
| Primary and benchmark series | Teal #006E69 and copper #A34E24 |
| Body and secondary text | Charcoal #1C2525 and slate #505958 |
| Complete, review and error | #176343, #895609 and #A1323C |
| Heading text presets | Georgia 24 pt and 17 pt |
| KPIs and visual titles | Segoe UI Semibold 26 pt and 13 pt |
| Values, filters, axes and legends | Segoe UI 12 pt for values and filters, 11 pt for axes and legends |

The first two colours follow series order. Assign the local series and UK benchmark explicitly when needed. Add a dashed benchmark, endpoint markers and direct labels per chart. Keep status colours for meaningful outcomes. A price increase alone does not imply a favourable result. The six additional series colours support charts with more categories.

## Validation and maintenance

The reusable file and Desktop-saved resource passed the [Microsoft report theme schema for 2.160](https://github.com/microsoft/powerbi-desktop-samples/blob/main/Report%20Theme%20JSON%20Schema/reportThemeSchema-2.160.json). Windows Desktop 2.160.1151.0 accepted the import. Saving the isolated report retained all settings and expanded the eight series colours to 480 entries. Use the compact JSON above for new projects.

Edit the reusable source, reimport it into the property project and save. Run `python -m pytest -q` in the property project. The [theme tests](../01-property-market-intelligence/tests/test_theme.py) check resource registration, colour order, formatting, heading presets and contrast against the two light surfaces. Visual rendering, interaction and export tests follow once the report pages have content.
