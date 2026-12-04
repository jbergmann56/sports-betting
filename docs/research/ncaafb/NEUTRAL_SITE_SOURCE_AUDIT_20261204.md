# Neutral-site source audit — 2026-12-04

**Question:** Can the archived NCAAFB records support estimating a neutral-site performance effect?

**Finding:** Only selected official cohorts can be labeled. The broad historical workbook does not carry venue or neutral-site information, so a population-level adjustment cannot be estimated from it.

## Coverage checked

| Source | Records / cohort | Neutral-site information | Pregame provenance | Usable for a broad effect? |
|---|---:|---|---|---|
| Archived `NCAAFB_DB_Excel.xlsx` first worksheet | 4,993 season/week/team rows | No venue, stadium, location or neutral column among 52 headers | Older rows lack event date/time; newer dates are schedule fields, not quote-capture timestamps | No |
| Supplied 2023 conference-championship snapshot | 10 candidates | 6 labeled neutral, 4 nonneutral in the supplied inventory | Numeric lines present; bookmaker side prices and capture timestamps not verified | No; selected cohort only |
| Official CFP schedules/recaps | 10 archived matchup candidates cross-matched; 17 official games across the three inspected seasons | Official game locations are available for the identified CFP games | Official kickoff/location does not establish when workbook prices or model inputs were captured | No; selected cohort only |

The workbook header was checked directly. It contains fields such as `Away`, `Home`, spread/price columns, SRS and slope inputs, scores and result fields, but no `venue`, `stadium`, `location`, `site` or `neutral` field. A text scan of the exported workbook found no such field name.

```mermaid
flowchart TD
    A["Broad archive: 4,993 rows"] --> B["Venue / neutral field: absent"]
    C["2023 championship snapshot: 10 games"] --> D["6 neutral labels"]
    E["Official CFP schedule"] --> F["Locations known for selected games"]
    B --> G["Population effect: blocked"]
    D --> G
    F --> G
```

## Why the known labels are not enough

The six neutral labels in the supplied championship inventory can support a future descriptive check if their exact game IDs, quote snapshots, feature cutoffs and final results are recovered. The official CFP pages similarly establish locations for playoff games, including the 2021–22 and 2022–23 semifinals and championships and the 2024–25 first round through championship. Those pages do not repair missing historical quote timing or attach the stored `Away Est %` values to an immutable Champion, Challenger or Shadow release.

Classifying every regular-season game from team names or week codes would be unsafe. Some games are played at neutral venues without a neutral indicator in the archive, and special week codes in the workbook are undocumented. Treat missing classification as an explicit coverage state.

## Decision

- **B1 neutral-site performance effects: Partial.** Field coverage and the recoverable official cohorts are documented.
- No neutral-site coefficient, adjustment, separate model or tier rule was fit.
- No operational model, authorization rule, betsheet output or frozen release changed.
- The next valid experiment requires a stable event ID, official venue/neutral label, point-in-time feature cutoff, exact quote snapshot and final score for a multi-season sample containing both neutral and nonneutral games. The comparison should score the frozen Champion, Challenger 1/2 and Shadow V3 on identical rows, with uncertainty intervals and season stability reported.
