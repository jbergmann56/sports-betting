# NBA historical reconciliation — December 3 finals

**Run date:** 2026-12-04 (America/Chicago)  
**Branch:** `codex/nba-environment-sync` tracking `origin/feature/nba-r3-consolidated`  
**Scope:** append authoritative ESPN finals to the existing NBA history; no scoring, tier, model-release, quote, or cash-P&L changes.

## Authoritative refresh

The existing ESPN collector fetched the NBA scoreboard for December 3, 2026:

- URL: `https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261203`
- Retrieved: `2026-12-04T06:07:50.488773+00:00`
- Capture ID: `d9de5214d35d49845444ffa56dee1e3abdab526a1c997fe893ed4444266a293d`
- Raw response SHA-256: `3b7f9f52f9753903d838ddba439b5cabdfaf4bad1f1ac24c179bebdfe53daa69`
- Result: 3 events, 3 finals recorded, 0 conflicts, 0 previously recorded.

The newly recorded finals are:

| ESPN game | Away | Home | Final |
|---|---|---|---:|
| `401910086` | Washington 121 | Miami 125 | MIA 125–121 |
| `401910087` | Cleveland 116 | Chicago 104 | CLE 116–104 |
| `401910089` | Utah 109 | Portland 118 | POR 118–109 |

`python -m gambling results conflicts` returned an empty list. The live SQLite
database received only the append-only ESPN capture/observation/final records;
existing score, quote, cohort, wager-link, and modeldata rows were not rewritten.

## Derived history

The existing base history through December 2 was passed to the unchanged history
builder, producing a new file through December 3:

```text
data/daily/nba-history-20261204/nba-history-through-2026-12-03.csv
```

The builder reported 3 new rows, no unknown teams, and no duplicates. Output
SHA-256: `2c3c1cc18468cd5895c66e28631ea973ba85f34ba0fe0d95d65c19b3b7ea6d86`.
This is postgame history for future runs only; it must not be substituted into
the December 1 09:32 CT retrospective or any other earlier point-in-time run.

## Verification and remaining state

- The December 3 finals are now available for the next NBA slate's history
  cutoff.
- No outside Dunks & Threes or Hoops probability source was found or inferred.
- The Bovada export still ends before later boards, and the strict wager-tier
  requirement still prevents release/market/tier cash attribution for the two
  tier-missing wagers.
- Plan A remains at 24/33 certified milestones; this advances the existing
  historical-reconciliation work without changing model authorization.
