# Navigation and page templates

**Phase 9 approved** · [Report-wide QA review](qa.md)

**Phase 8 approved** · [Executive Overview approved](overview.md) · [Market Trends approved](trends.md) · [Geographic Intelligence approved](geography.md) · [Phase 9.4 Property Type Analysis approved](property-types.md) · [Phase 9.5 Affordability & Economics approved](affordability.md) · [Phase 9.6 Investment Opportunities approved](opportunities.md) · [Phase 9.7 Investment Simulator approved](simulator.md) · [Phase 9.8 Market Explorer approved](explorer.md) · [Reusable components](components.md) · [Accessibility and design standards](accessibility.md)

Open [UKProperty.pbip](project/UKProperty.pbip). In Desktop edit mode, Ctrl-click the left menu buttons to follow their actions. Alternatively select the button and press Ctrl+Enter. The link text and icons are part of the embedded menu artwork. Native Power BI buttons above the artwork provide the destinations and accessible names.

## Try the layout

1. Go from Executive Overview to Market Trends. Look for the highlighted Trends icon.
2. Use the double chevrons to switch between the 184 px sidebar and the 64 px icon rail. The templates give 120 px back to the main content.
3. Open Methods & sources using the label or information icon. Back to report restores that page with the expanded menu.
4. Select any of the eight destinations. Menu state belongs to each page independently.

The controls use display bookmarks with data capture disabled. Overview and Trends use the native clear-slicers action. Simulator and Explorer use separate reset bookmarks to restore input values without changing the sidebar.

## Template structure

Each 1280 × 720 page retains its original identifier. The report uses the [Pine & Copper theme](../../brand/theme.md). The page title, question, KPI spaces, chart headings, commentary and sources are editable text boxes. The approved wireframes below illustrate the intended finished pages. Executive Overview is approved. Market Trends is approved. Geographic Intelligence is approved. Property Type Analysis is approved. Affordability & Economics is approved. Investment Opportunities is approved. Investment Simulator is approved. Market Explorer and Phase 9 overall are approved. The figures shown in the wireframes are design examples.

![Approved eight-page wireframes](wireframes.png)

| Page | Main layout |
| --- | --- |
| Executive Overview | Four KPI positions, annual growth and GB shortlist |
| Market Trends | Five-year indexed comparison, year, quarter and month drill-down with a dynamic insight |
| Geographic Intelligence | District map beside a comparison table |
| Property Type Analysis | Three KPI positions, budget chart and price gaps |
| Affordability & Economics | Four KPI positions, real growth and household measures |
| Investment Opportunities | Four screening counts, ranked markets and contributions |
| Investment Simulator | Scenario inputs beside projected results |
| Market Explorer | Full-width detail table |

## Editing and verification

The two layouts have separate positions because display bookmarks control visibility. When adding analytical visuals, reuse a visual across states if its position is unchanged. For a resized chart, configure both widths and update the selected visual targets of the page's three bookmarks. Keep data capture off. Keep filters shared or synchronised. Reserve report tooltips for supporting detail and replace the lower guidance strip with a context-sensitive DAX insight during the visual build.

The Desktop review covered navigation between Overview and Trends, menu collapse, opening methods and returning to expanded mode. The [regression tests](../tests/test_navigation.py) verify all eight pages, both sets of destinations, resource paths, bounds, visibility and reset actions. The [bookmark guidance](https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-bookmarks) and [button guidance](https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-buttons) describe the underlying controls.
