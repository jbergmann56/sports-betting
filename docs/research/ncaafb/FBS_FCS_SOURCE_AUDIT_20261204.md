# FBS versus FCS source audit — 2026-12-04

**Question:** Can the archived NCAAFB workbook support a clean FBS-versus-FCS segmentation?

**Finding:** The workbook contains a mixed population, but it does not identify division. A division comparison cannot be scored without an external, time-aware team classification map and canonical team IDs.

## Archive inventory

| Measure | Result |
|---|---:|
| Source worksheet columns | 52 |
| Deduplicated season/week/away/home game tuples | 3,229 |
| Raw unique team labels | 238 |
| Explicit division fields | 0 |
| Stable team ID fields | 0 |
| Venue or neutral fields | 0 |

The raw labels clearly mix FBS teams with FCS opponents. Examples include FBS programs such as Alabama, Clemson, Nebraska, Oregon and Texas alongside FCS-type labels such as Abilene Christian, Alabama A&M, Alcorn State, Austin Peay, Bryant, Bucknell, Campbell, Chattanooga, Colgate, Delaware State, Fordham, Furman, Grambling State, Holy Cross, Jackson State, Montana State, North Dakota State, South Dakota State, Towson, Villanova, Wagner and Wofford.

The list also has unstable naming variants, including `Air Force` / `Air force`, `Washington` / `Washington state`, `Sanford` / `Samford`, `Central Conneticut State` / `Central Connecticut`, and `Arkansas Pine Bluff` / `Arkansas-Pine Bluff`. These variants make a name-only division join unsafe.

```mermaid
flowchart LR
    A["3,229 game tuples"] --> B["238 raw labels"]
    B --> C["Mixed FBS and FCS names"]
    C --> D["No division or stable ID"]
    D --> E["Segmentation blocked"]
```

## Why this is not a model result

- A game cannot be assigned to FBS–FBS, FBS–FCS or FCS–FCS from this workbook alone with reproducible certainty.
- Division membership can change over time; the classification must be tied to the season and exact team identity.
- The workbook's `Away Est %`, SRS, slopes and outcomes are not connected to immutable release IDs or verified quote timestamps.
- Missing or ambiguous team mapping must remain an explicit coverage state. It must not be silently treated as FBS, FCS or an excluded game.

## Decision

- **B1 FBS versus FCS status remains Partial.** Mixed-population evidence and mapping blockers are now documented.
- Do not fit a division-specific adjustment or exclude apparent FCS games from operational scoring based on raw names.
- The next valid experiment requires a canonical team registry with season-level division membership, exact event IDs, timestamped quotes, point-in-time features and complete final outcomes. Then score frozen Champion, Challenger 1/2 and Shadow V3 on identical FBS–FBS, FBS–FCS and FCS–FCS cohorts with uncertainty intervals.
- No model, probability, eligibility rule, tier, sizing method or betsheet output changed.
