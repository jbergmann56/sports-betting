# College Football Playoff source audit — 2026-12-04

**Question:** Can the historical NCAAFB workbook isolate CFP games for a postseason probability comparison?

**Finding:** A small candidate cohort is recoverable by cross-matching team pairs to official CFP schedules. It is not yet a valid model-comparison sample: model release identity and point-in-time quote capture are missing, and the archived score fields cover only two games.

## Method and sources

- Workbook: [NCAAFB_DB_Excel.xlsx](https://drive.google.com/file/d/1QDLivpcr4fWFCnBcIyE1sgzW7kyMvmDS/view), updated 2026-09-11. Used first-sheet rows keyed by season, special week code, away team and home team.
- CFP membership and final scores were cross-checked against the official [2021–22 CFP recap](https://collegefootballplayoff.com/sports/2025/3/20/cfp-recap-2122), [2022–23 CFP recap](https://collegefootballplayoff.com/sports/2025/3/20/cfp-recap-2223), and [2024–25 CFP recap](https://collegefootballplayoff.com/sports/2025/3/20/cfp-recap-2425).
- The season/week codes are retained as raw source fields. The matching itself uses official opponent pairs and CFP round membership, not an assumption that a code such as 91 or 92 means CFP.
- Duplicate workbook rows/updates were collapsed to one game matchup per season and round. The 2024 first-round matchups appear in both weeks 91 and 92, with two different spread/price snapshots for SMU–Penn State and Tennessee–Ohio State.

## Candidate coverage

| CFP season | Official CFP games | Matchups in workbook | Archived score pairs | Spread + ML prices | Source probability field |
|---|---:|---:|---:|---:|---|
| 2021–22 | 3 | 3 | 2 | 3/3 | Present on 3; no frozen release ID |
| 2022–23 | 3 | 3 | 0 | 3/3 | Present on 3; no frozen release ID |
| 2024–25 | 11 | 4 (first round only) | 0 | 4/4 per captured update | Present on 4; no frozen release ID |
| **Total** | **17** | **10** | **2** | **10/10 matchups** | Unverified legacy field |

```mermaid
xychart-beta
    title "CFP candidate games and archived score coverage"
    x-axis ["2021–22", "2022–23", "2024–25"]
    y-axis "Games" 0 --> 12
    bar [3, 3, 11]
    line [2, 0, 0]
```

Bars show official CFP games in the season; the line shows candidate games with both scores in the archived workbook. In 2024–25, the four recorded first-round matchups have no later-round matchups in the inspected workbook.

## What the archive contains

- 2021–22: Cincinnati–Alabama, Georgia–Michigan and Georgia–Alabama have spread lines, moneyline prices and an `Away Est %` value. The first two have workbook score pairs; the title-game score cells are blank.
- 2022–23: TCU–Michigan, Ohio State–Georgia and TCU–Georgia have lines, moneyline prices and `Away Est %` values, but no workbook score pairs. Slope fields are blank for these three rows.
- 2024–25: Indiana–Notre Dame, SMU–Penn State, Clemson–Texas and Tennessee–Ohio State are present as first-round candidates with lines, prices and `Away Est %` values. They appear in two workbook updates with changed lines for SMU–Penn State and Tennessee–Ohio State. No final scores are recorded, and no quarterfinal, semifinal or title-game candidate rows were found.
- The workbook's date/time fields identify scheduled game date/time for the 2024 rows. They do not document when the displayed market prices were captured. The older rows have no populated event date/time.

## Interpretation and next evidence

1. **CFP population audit: Partial.** Official cross-matching recovers 10 candidate game matchups across three historical CFP seasons, but 2024–25 coverage stops after the first round.
2. **Probability comparison: Blocked.** `Away Est %` is a source column, but it is not connected to an immutable model release, feature cutoff or reproducible scorer in the repo. Do not treat the field as Champion, Challenger 1/2 or Shadow V3 without that identity.
3. **Quote-time validation: Blocked.** The game kickoff time is not the quote capture time. Distinct 2024 line values show that price snapshots changed, but their capture times cannot be reconstructed from this workbook.
4. **Scoring: Not performed.** Official CFP recaps can supply final outcomes where workbook scores are blank, but supplying outcomes alone does not repair forecast provenance or remove selection/availability bias.

No probabilities were recalibrated, no model was modified, and no CFP/postseason adjustment was promoted. The next useful archive artifact is a timestamped, release-linked historical prediction snapshot for the exact CFP matchups, followed by a complete later-round/season population and identical out-of-sample comparisons.

