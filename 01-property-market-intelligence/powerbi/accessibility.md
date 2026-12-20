# Accessibility and design standards

**Phase 8.6 approved · Phase 8.7 ready for review**

Open [UKProperty.pbip](project/UKProperty.pbip) and select Executive Overview. The current checks cover eight pages, 24 bookmark views and two hidden tooltip pages. Six pages still contain layout examples. Repeat the checks as their data visuals are added.

## Reading and keyboard navigation

- Put the page heading and page number first. Follow with filters from left to right, reset, KPIs, charts or tables, commentary, sources, then navigation. The help view reads the guide before Back to report.
- Use a single set of slicers across both sidebar widths. Keep decorative rail artwork and redundant filter backplates outside the tab sequence. Keep the native buttons available and identify the current page.
- Use concise alternative text of 250 characters or fewer. Describe the question, units, direction and any meaningful comparison. Avoid hard-coded data values. Keep visible text and button names consistent.
- In Desktop, move between visual containers with Tab and Shift+Tab. Select a navigation button and press Ctrl+Enter to follow its action. Check that Methods & sources returns to the same report page. Test keyboard navigation again in reading view when published.

## Visual design

Use the [Whitfell theme](../../brand/theme.md) and the existing 1280 × 720 templates. Keep the 184 px expanded and 64 px compact rails. Use Georgia for page headings, Segoe UI for controls and values, and a minimum of 10 pt for authored captions. Keep button targets at least 40 × 40 canvas units. Confirm legibility after scaling.

Use at least 4.5:1 for authored text and 3:1 for meaningful graphical cues against adjacent backgrounds. Ratios below use the source colours and are rounded for display only.

| Pair | Contrast |
| --- | ---: |
| Pine on linen | 10.71:1 |
| Slate on linen | 6.61:1 |
| Teal on white | 6.11:1 |
| Copper on white | 5.72:1 |
| White on selected navigation background | 7.98:1 |
| Active page indicator on selected background | 3.99:1 |

Use the first eight theme series colours for categorical marks. Pair colours with labels, signs or patterns. Do not rely on hover or colour to reveal an essential answer.

- The solid line shows the selected market and the dashed line shows the UK. Market Explorer provides the underlying monthly comparisons for the same selection. Its filters are independent.
- Annual sales bands on the GB shortlist read **<500**, **500+** or **N/A**. Low volume is a warning. It does not automatically exclude a market. The sales column describes a band, not an exact count.
- Keep the signs on directional KPIs, the coverage column in Explorer and guidance for missing observations. Never substitute zero for a missing value.

## Desktop review

On Executive Overview, Tab moved from Reset filters to Average price and then Annual growth. Shift+Tab returned to Average price. The visible sales bands also appeared in the Desktop accessibility tree. In this project the tested forward sequence uses descending PBIR tabOrder values. Repeat the keyboard test after a Desktop round trip or a change to the page layout.

## Verification before release

Run `python -m pytest -q` from the project folder. The [accessibility checks](../tests/test_accessibility.py) inspect visual definitions, tab sequences, authored text, selected colour pairs, button sizes and non-colour indicators. [Navigation checks](../tests/test_navigation.py) verify actions and bookmark membership.

For each new page, test forward and reverse focus, keyboard activation, filter reset, help, compact navigation, zoom, long labels and unavailable data. Repeat with a screen reader, high contrast, the mobile layout and Power BI Service before release. Automated checks do not certify accessibility or measure every rendered pixel.

References include [Microsoft’s Power BI accessibility guidance](https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-accessibility-creating-reports), [WCAG text contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) and [WCAG non-text contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html).
