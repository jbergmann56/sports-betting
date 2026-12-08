# Bowl segmentation source audit — 2026-12-04

**Question:** Can the archived NCAAFB workbook support an out-of-sample comparison of bowl-game spread probabilities against the regular-season population?

**Current answer:** Not yet. It has broad historical spread lines and outcomes for some seasons, but the fields needed to define the postseason sample and establish a point-in-time forecast are not sufficiently documented.

## Source inspected

- File: [NCAAFB_DB_Excel.xlsx](https://drive.google.com/file/d/1QDLivpcr4fWFCnBcIyE1sgzW7kyMvmDS/view)
- Provider metadata: updated 2026-09-11; 3,433,567 bytes.
- Parsed first worksheet exported through Drive's file reader. No data were imported into Git or the scoring database.
- A row was counted once per `season + week + away team + home team` tuple. This is a coverage inventory, not a verified immutable game-ID roster.
- Spread availability means an away-line value was present. Market-price availability means both moneyline odds were present. Score availability means both team score cells were present.

## Season coverage

| Season | Team/week rows | Spread line | Both ML prices | Both scores | Date field present |
|---:|---:|---:|---:|---:|---:|
| 2018 | 236 | 236 | 213 | 235 | 0 |
| 2020 | 202 | 202 | 186 | 202 | 0 |
| 2021 | 763 | 763 | 654 | 755 | 0 |
| 2022 | 870 | 870 | 762 | 846 | 0 |
| 2024 | 852 | 851 | 777 | 619 | 180 |
| 2025 | 306 | 299 | 290 | 152 | 306 |

These rows do not represent a continuous season panel: 2018 begins at week 8, 2020 starts at week 1 and ends at 12, and 2025 is partial. The workbook has no 2019 or 2023 rows. A populated event-date field in newer rows does not identify when the displayed price was captured.

```mermaid
xychart-beta
    title "Archived season rows and complete score coverage"
    x-axis ["2018", "2020", "2021", "2022", "2024", "2025"]
    y-axis "Rows" 0 --> 900
    bar [236, 202, 763, 870, 852, 306]
    line [235, 202, 755, 846, 619, 152]
```

Bars show all season/week/team rows; the line shows rows with both final scores. The visual is coverage-only, not model performance.

## Postseason classification check

The workbook uses numeric week codes 90, 91 and 92 in some seasons. No codebook or explicit bowl/CFP/conference-championship indicator was found in the inspected table.

| Season | Week 90 | Week 91 | Week 92 | Special-code rows total | Rows with both scores |
|---:|---:|---:|---:|---:|---:|
| 2021 | 35 | 3 | 0 | 38 | 36 |
| 2022 | 39 | 15 | 0 | 54 | 30 |
| 2024 | 9 | 5 | 37 | 51 | 0 |
| **Total** | **83** | **23** | **37** | **143** | **66** |

Rows under these codes look like team matchups and have spread values, but the codes' semantics are undocumented. Treating them as bowls, CFP rounds, or conference titles would be an unsupported assumption. Some seasons have no such code rows even though postseason games existed.

## Why this does not yet validate bowl adjustments

1. **Population labels are ambiguous.** There is no documented mapping from week 90–92 to bowl, CFP, or championship games. No neutral-site flag is available.
2. **Price timing is not proven.** The workbook has spread values, but no trustworthy bookmaker quote capture timestamp, source/side price pair, or linkage to a point-in-time snapshot.
3. **Historical outcomes are incomplete.** The 2024 later-week rows have no scores, and the available 2025 rows are partial with only 152/306 team/week rows containing both scores.
4. **Season coverage is fragmented.** Missing seasons and partial early/late weeks prevent a clean season-stability or walk-forward comparison.
5. **Rows are not yet linked to frozen predictions.** The workbook's stored estimated spreads and win percentages are not tied to an immutable release ID, feature cutoff and reproducible scoring artifact in the active GitHub research record.

## Decision and next evidence needed

- **B1 bowl segmentation status: Partial.** The Drive inventory and coverage profile are now recorded; a bowl-versus-regular-season model comparison remains blocked.
- Do not fit a separate bowl model or apply a postseason adjustment from this workbook.
- Recover a documented event taxonomy, exact point-in-time market quotes, point-in-time feature bundles, complete final results, and stable event IDs. Then freeze the cohort before scoring Champion, Challenger 1/2 and Shadow V3 on identical game rows.
- Preserve missing predictions or missing source values as explicit coverage states; do not treat them as misses, losses or neutral 50% predictions.
- No operational models, authorization rules, tiers or betsheet outputs were changed.

