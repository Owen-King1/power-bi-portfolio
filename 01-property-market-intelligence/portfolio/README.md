[Whitfell Analytics](../../) / [Property market intelligence](../) / Case study 01

# Choosing five markets for further research

**UK Property Market Intelligence** · Illustrative consulting engagement · Power BI, DAX, Power Query, Python and GitHub Actions

A residential investment committee has time to investigate five markets each quarter. Its analysts need to defend each choice, explain what would change the ranking and check whether a purchase could cover its monthly costs.

I built a report that lets the committee challenge those assumptions during the review. It covers all four UK nations for market analysis. The shortlist covers Great Britain because the scoring model needs monthly histories and Northern Ireland reports quarterly prices.

[**Download the walkthrough · MP4 · 1:09**](https://github.com/Owen-King1/power-bi-portfolio/raw/refs/heads/main/01-property-market-intelligence/portfolio/walkthrough.mp4) · [View all eight pages](#report-gallery) · [**Download the Power BI project · ZIP**](https://github.com/Owen-King1/power-bi-portfolio/raw/refs/heads/main/01-property-market-intelligence/portfolio/UKProperty.zip) · [Opening instructions](#open-the-project)

[![Executive Overview with Leeds growth and a five-market shortlist](screens/01.png)](screens/01.png)

## What changed the decision?

### 1. A change in priorities changed the first call

Of 349 districts, 348 had enough evidence to qualify. The balanced strategy gave 30% to five-year growth, 25% to affordability, 20% to sales growth, 15% to price stability and 10% to one-year growth. Falkirk led with **91.74 points**. Its price-to-earnings ratio was 4.35× and its annual price growth was 5.90%.

The growth-focused strategy raised the two growth weights to a combined 65%. East Ayrshire moved from second to first with **94.09 points**. Growth alone contributed 61.92 points. The committee can inspect that trade-off before choosing which market to research first.

| Review question | Evidence from the recorded snapshot | Implication |
| --- | --- | --- |
| How sensitive is the shortlist to thin markets? | Excluding districts with fewer than 500 sales reduced the eligible pool from 348 to 345. The balanced top five stayed the same. | The first five research calls were robust to this particular exclusion. |
| What could £180,000 cover in Hartlepool? | Three of four property types averaged below the budget. Semi-detached homes averaged £152,860. | Start with comparable local listings. A district average cannot value an individual home. |
| Did Leeds prices keep up with inflation? | Nominal annual growth was 2.7% in October 2026. Real growth was −0.96%. | Consider purchasing power alongside the headline increase. |

### 2. A higher mortgage rate changed the cash requirement

For a separate illustrative £200,000 purchase, I held the deposit at 25%, the term at 25 years, monthly rent at £1,000 and monthly costs at £250. The simulator recalculates one case at a time.

| Annual mortgage rate | Monthly repayment | Monthly cash flow after five years |
| --- | ---: | ---: |
| 5% | £876.89 | −£126.89 |
| 6% | £966.45 | −£216.45 |

A one percentage point increase required **£89.56 more cash each month**. The price-growth assumption was unchanged. This distinction matters because equity can rise while the property still needs cash each month. The example excludes tax, transaction fees and overpayments.

## Report gallery

Open any full-size image below. The screenshots and [captioned video](https://github.com/Owen-King1/power-bi-portfolio/raw/refs/heads/main/01-property-market-intelligence/portfolio/walkthrough.mp4) show a fixed [reviewed data snapshot](https://github.com/Owen-King1/power-bi-portfolio/tree/e1da8eedcc463fa46782916f4c927b1b49213aa7/01-property-market-intelligence/data). The interactive filters run in Power BI Desktop.

### 01 · [Executive Overview](../powerbi/overview.md)

Compare Leeds with the UK and inspect the five highest-ranked markets. Prices end in October 2026 and rolling sales end in August.

[Open the full-size overview shown above](screens/01.png)

### 02 · [Market Trends](../powerbi/trends.md)

Compare cumulative price growth and drill from annual outperformance to quarters and months.

[![Market Trends — Compare cumulative price growth and drill from annual outperformance to quarters and months.](screens/02.png)](screens/02.png)

### 03 · [Geographic Intelligence](../powerbi/geography.md)

Compare districts on a common quarter-end and drill through to a five-year district profile.

[![Geographic Intelligence — Compare districts on a common quarter-end and drill through to a five-year district profile.](screens/03.png)](screens/03.png)

### 04 · [Property Type Analysis](../powerbi/property-types.md)

Test a £180,000 budget against four types of home in Hartlepool.

[![Property Type Analysis — Test a £180,000 budget against four types of home in Hartlepool.](screens/04.png)](screens/04.png)

### 05 · [Affordability & Economics](../powerbi/affordability.md)

Compare pay, rents, inflation, Bank Rate and the real change in house prices.

[![Affordability & Economics — Compare pay, rents, inflation, Bank Rate and the real change in house prices.](screens/05.png)](screens/05.png)

### 06 · [Investment Opportunities](../powerbi/opportunities.md)

Inspect the five underlying factors, change their weights and test a low-volume exclusion.

[![Investment Opportunities — Inspect the five underlying factors, change their weights and test a low-volume exclusion.](screens/06.png)](screens/06.png)

### 07 · [Investment Simulator](../powerbi/simulator.md)

Compare three purchases side by side and test how debt, equity and cash flow change.

[![Investment Simulator — Compare three purchases side by side and test how debt, equity and cash flow change.](screens/07.png)](screens/07.png)

### 08 · [Market Explorer](../powerbi/explorer.md)

Choose from 12 metrics and check the underlying observations, dates and data gaps.

[![Market Explorer — Choose from 12 metrics and check the underlying observations, dates and data gaps.](screens/08.png)](screens/08.png)

## Open the project

1. [Download UKProperty.zip](https://github.com/Owen-King1/power-bi-portfolio/raw/refs/heads/main/01-property-market-intelligence/portfolio/UKProperty.zip) and extract it to a short Windows path such as `C:\BI`. Keep the report and semantic model folders together.
2. Open **UKProperty.pbip** in Power BI Desktop. Choose **Home → Refresh**. The download excludes the local data cache. An internet connection is required for refresh.
3. If prompted, choose anonymous access for the public GitHub files. Leave privacy checks enabled. The default source is the repository’s main branch. For the recorded figures, set `pGitHubRef` to `e1da8eedcc463fa46782916f4c927b1b49213aa7` before refreshing.
4. In Desktop edit mode, Ctrl-click **Opportunities** in the left menu. Switch Strategy from Balanced to Growth focused. Then open **Simulator** and change only the base mortgage rate to 6.00%.

No Python installation or paid Power BI workspace is needed for this Desktop demonstration. [Read the walkthrough captions](walkthrough.vtt) or [browse the unpacked project](../powerbi/project/).

## Engineering examples

| Stage | Implementation | Why it matters |
| --- | --- | --- |
| Collect | [House prices](../python/fetch_hpi.py), [Bank Rate](../python/fetch_bank_rate.py) and [ONS data](../python/fetch_ons.py) | Each public source has its own collection and validation rules. |
| Automate | [Weekly workflow](../../.github/workflows/refresh-property-data.yml) and [integrity checks](../python/verify_data.py) | GitHub Actions updates the source bundle. Desktop refresh imports it into the model. |
| Transform | [Power Query M functions](../powerbi/project/UKProperty.SemanticModel/definition/expressions.tmdl#L44) and [star schema](../powerbi/relationships.md) | Shared functions retrieve files, validate schemas and preserve missing values. |
| Analyse | [DAX measures](../powerbi/project/UKProperty.SemanticModel/definition/tables/Report%20Measures.tmdl#L336) and [scoring rules](../powerbi/dax/screening.md) | A like-for-like UK benchmark and visible weights make the ranking explainable. |
| Verify | [Independent ranking model](../powerbi/tests/reconcile_strategy.py), [mortgage schedule](../powerbi/tests/generate_simulator.py) and [live DAX runner](../powerbi/tests/Test-Report.ps1) | An independent calculation checks the report against the published inputs. |

For example, this measure reports the local growth premium in percentage points. If either side is missing it leaves the result blank.

~~~dax
UK Performance Gap pp =
VAR _Local = [Annual Growth %]
VAR _UK = [UK Annual Growth %]
RETURN
    IF ( NOT ISBLANK ( _Local ) && NOT ISBLANK ( _UK ), ( _Local - _UK ) * 100 )
~~~

The clean Desktop refresh loaded **1,331,117 fact rows**. QA covered 607 live DAX results across 27 suites and 129 automated regression tests. [Review the checks and remaining limitations](../powerbi/qa.md).

[Source register and attribution](../documentation/data-sources.md) · [Business requirements](../documentation/business-requirements.md) · [Back to Whitfell Analytics](../../)

This fictional case study demonstrates market screening and scenario analysis. Scores are relative, historical figures can be revised, and no client outcome or future return is claimed.
