# KPI cards and reusable visual components

**Phase 8.6 approved** · [Phase 8.7 accessibility and design standards](accessibility.md)

Open [UKProperty.pbip](project/UKProperty.pbip) and refresh if prompted. The two live examples use the same Pine & Copper theme as the six remaining templates. The two extra tabs in Desktop are hidden report tooltip pages.

## Review in Desktop

1. On **Executive Overview**, search for Leeds in the Area dropdown and compare it with the UK. The four cards show price, annual growth, the gap in percentage points and rolling sales. Price and sales can end in different months. The sales colour follows the year-on-year change in volume.
2. Choose a year and a property type. Select a second type without Ctrl. Check the equal-weight label, the local and UK growth series and the rescored shortlist. The fourth card gives the selected price change when supported, with sales labelled for all types. Hover over the line and a shortlist row for the detail pages.
3. Ctrl-click the double chevron. The same slicers should retain their values. Open Methods & sources and return. Ctrl-click Reset filters to clear the page, including the initial Leeds selection. With no area selected the chart shows the UK series and the commentary explains the overlap.
4. Open **Market Explorer**. Compare monthly price, growth, benchmark, gap and sales. Change property type to see the coverage explanation. These filters belong to this page independently.
5. The shortlist uses the model’s five-market screening rule. A sales band of **<500** and a copper score flag low volume. Colour on the cards describes direction, not investment suitability.

## Reuse in the report

| Component | Native Power BI implementation | Adaptation |
| --- | --- | --- |
| KPI | Card with a text value, measure-driven subtitle and optional label colour | Duplicate the card and change the value, caption and colour together. Use numeric source measures for calculations. |
| Filter | Dropdown slicer | Use one control in both sidebar states. Keep data capture disabled in the three display bookmarks. |
| Comparison | Line chart with a continuous month axis | Keep the local series solid teal and the UK benchmark dashed copper. Match period and segment. |
| Shortlist | Table with rank, name, price and score | Preserve blank values outside the top five. Pass property types through to the ranking. Isolate area, year and chart clicks. |
| Detail | Matrix by month with conditional formatting | Keep the coverage label alongside colour and suppress aggregate totals across months. |
| Commentary | Text measure on a pale green card | Provide an action when data or comparisons are missing. |
| Hover detail | Growth detail and Market detail | Keep both hidden from reader navigation. Check context after changing a chart or table. |

The [measure table](project/UKProperty.SemanticModel/definition/tables/Report%20Measures.tmdl) contains 20 presentation measures in **09 Visual components**. V01–V04 format values, V05–V07 select directional colours, V08–V11 provide captions, V12 writes the market reading, V13–V16 support the shortlist and V17–V19 explain coverage. V20 adds an annual sales band to the shortlist. The 87 analytical measures retain their original definitions.

When copying a component, update its accessible name, both sidebar layouts, bookmark targets and interactions. Check [navigation](navigation.md) and run the [component tests](../tests/test_components.py) after changes.
