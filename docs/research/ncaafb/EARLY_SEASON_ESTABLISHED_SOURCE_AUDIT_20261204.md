# Early-season versus established-season source audit — 2026-12-04

**Question:** Does the archived NCAAFB workbook support one shared feature policy from the opening weeks through the established season?

**Finding:** The archive has enough rows to show a structural break in feature coverage, but not enough provenance to estimate a calibrated early-season adjustment. The most consequential gap is the slope pair: it is absent from every weeks 1–4 row in this workbook.

## Population and feature coverage

The source is [NCAAFB_DB_Excel.xlsx](https://drive.google.com/file/d/1QDLivpcr4fWFCnBcIyE1sgzW7kyMvmDS/view), updated 2026-09-11. Rows were deduplicated by season, week, away team and home team. "Early" means ordinary weeks 1–4; "established" means ordinary weeks 5–12. Special week codes 90–92 are excluded.

| Population | Games | Both SRS | Both slope fields | Estimated spread | Estimate percent | Both final scores |
|---|---:|---:|---:|---:|---:|---:|
| Early weeks 1–4 | 841 | 838 | 0 | 793 | 600 | 746 |
| Established weeks 5–12 | 2,245 | 2,245 | 1,103 | 2,245 | 2,144 | 1,997 |

```mermaid
xychart-beta
    title "Archived game coverage by season phase"
    x-axis ["Early weeks 1–4", "Established weeks 5–12"]
    y-axis "Games" 0 --> 2400
    bar [841, 2245]
```

The bar chart shows the number of archived games. Feature completeness is shown in the table, because the fields have different denominators.

## Season coverage

| Season | Earliest ordinary week | Latest ordinary week | Early games (1–4) | Established games (5–12) |
|---:|---:|---:|---:|---:|
| 2018 | 8 | 13 | 0 | 236 |
| 2020 | 1 | 12 | 71 | 131 |
| 2021 | 2 | 14 | 204 | 521 |
| 2022 | 0 | 13 | 269 | 547 |
| 2024 | 1 | 15 | 202 | 599 |
| 2025 | 1 | 8 | 95 | 211 |

This is a fragmented archive, not a continuous six-season panel. It has no 2019 or 2023 rows, and 2018 begins at week 8. The 2025 season is partial.

## Interpretation for model research

1. **Slope availability is phase-dependent.** No weeks 1–4 game has both slope fields. A scorer that requires slope must emit an explicit unsupported or alternate-feature state early in the season; silently treating the missing slope as zero would change the model.
2. **SRS is broadly available but not fully complete.** Both SRS fields are present for 838/841 early games and all 2,245 established games. This does not prove the SRS values were calculated from only information available before each quote.
3. **Estimated spread and estimate percent are not release-linked.** Their presence in the workbook does not identify a frozen model version, feature cutoff or bookmaker quote time.
4. **Outcome coverage is incomplete.** Early rows have 746/841 score pairs and established rows 1,997/2,245. Missing scores are coverage gaps, not losses or neutral outcomes.
5. **Season and phase are confounded by archive availability.** Because 2018 contributes no early rows and later seasons are partial, a phase coefficient would mix model evolution, season effects and source availability.

## Decision

- **B1 early-season versus established-season status remains Partial.** Coverage evidence is now documented.
- Do not estimate a phase adjustment, refit the slope feature, or promote an early-season model from this workbook.
- The next valid experiment requires chronological, quote-timestamped snapshots with identical feature definitions and a predeclared early/established boundary. Compare frozen Champion, Challenger 1/2 and Shadow V3 on the same games, report coverage separately from accuracy, and use uncertainty intervals by phase.
- No operational probabilities, eligibility rules, tiers, sizing or betsheet output changed.
