# Investment screening

**Phase 7.5 ready for review.** Open [UKProperty.pbip](../project/UKProperty.pbip) and expand Report Measures → 04 Screening. Five measures are visible. Peer Eligible is the hidden Boolean used to count the comparison group.

## Which areas qualify?

The August 2026 snapshot covers **349 GB local markets** using 2025 pay. Of these, **348 qualify** for comparison. Excluding markets with fewer than 500 sales in the latest twelve months leaves **345**. The threshold comes from [settings](../../python/settings.toml). A market with exactly 500 sales stays in both groups.

| Low-volume market | Sales | Default | Exclude thin markets |
| --- | ---: | --- | --- |
| City of London | 128 | Missing pay | Missing pay |
| Na h-Eileanan Siar | 338 | Eligible | Removed by sensitivity choice |
| Orkney Islands | 327 | Eligible | Removed by sensitivity choice |
| Shetland Islands | 253 | Eligible | Removed by sensitivity choice |

Four markets have a warning. Only three leave the peer group when the switch changes because the City of London already lacks the pay needed for the affordability comparison. Eligibility indicates sufficient data for comparison. Ranking and the shortlist are planned for phase 7.6.

## How to use the measures

- **Screening Period** reads a common sales month and earnings year from the quality snapshot. It verifies that the latest completed pay edition matches and that GB index and volume records exist at the cutoff. Each area must then pass its own history tests. Date and property segment selections do not change the snapshot.
- **Thin Market Flag** exposes the published warning. Use Market Sensitivity[Thin markets] in a single-select slicer. No selection or Include retains complete thin markets. Exclude removes them without changing the data-quality reason.
- **Screening Exclusion** gives the first failure for one area. The checks cover GB membership, snapshot integrity, history, positive pay and the inputs needed for each factor. A blank on a total has no eligibility meaning.
- **Peer Eligible** combines the quality result with the sensitivity choice. **Eligible Peer Count** counts all accessible peers before location and budget filters. A missing common cutoff gives a blank count.
- **Screening Price GBP** returns the all-property price for one GB market at the shared cutoff. Hartlepool stays at £139,620 even when the overview shows a newer price. An excluded district can still show a price for diagnosis.

## Verification

The screening calculation checks 61 distinct consecutive monthly records with positive prices and index levels. This supplies both growth endpoints and all 36 monthly returns. It also checks the twelve pay-year prices, reconciles positive pay to the quality snapshot, and verifies 24 sales months with a positive prior-year total. This permits a reported zero in an individual sales month.

The original calculation evaluated all five factor measures separately for each peer. The final version checks the required observations directly. Both versions agreed on all 349 rows, including prices, warnings, exclusions and eligibility under both settings. The original count took 12.1 seconds in one observed run. Five warm runs of the final count took 74, 68, 70, 72 and 74 ms including client overhead. Cache conditions varied. These are local query timings only.

1. Run [screening.dax](../tests/screening.dax) in Desktop DAX query view. All 16 screening cases and 58 prior cases passed using an isolated project and the existing cache. No role-based security test was performed.
2. Export [screening-areas.dax](../tests/screening-areas.dax) to UTF-8 CSV with the original column order, integer dates and prices, Boolean values and empty blanks. Run `python powerbi/tests/reconcile_screening.py areas.csv` from the property project. The [reference calculation](../tests/reconcile_screening.py) derives all five factors independently from the extracts and checks each row in both sensitivity modes.
3. Run `python -m pytest -q`. Investigate changes to the snapshot before updating expected figures. The model derives membership and dates from refreshed data.
