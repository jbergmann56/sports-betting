# V4 parlay research checkpoint | December 3, 2026

Status: RESEARCH ONLY / SIZING BLOCKED. This checkpoint extends PR #31 at
72f71d49bbd1c2bba03b37e4763434a2042681f8. V1/V2 source bytes and the V3
dependence scenarios are preserved. No sport champion, score, or authorization changed.

## Historical coverage

A read-only inventory of the local `data/gambling.sqlite` authority export found
404 sport/game observations across 10 UTC start dates outside the Nov 10 and
Nov 11 research dates. Counts are per sport and UTC start date, for discovery.
Repeated captures and opposite sides count once per game. The prospective
protocol uses Central Time slate boundaries.

| UTC date | Physical games | Games with graded singles quotes | Games with graded quotes and matched pregame scores |
| --- | ---: | ---: | ---: |
| Nov 6 | 7 | 0 | 0 |
| Nov 7 | 137 | 0 | 0 |
| Nov 8 | 75 | 29 | 18 |
| Nov 9 | 16 | 16 | 12 |
| Nov 12 | 61 | 0 | 0 |
| Nov 13 | 36 | 0 | 0 |
| Nov 14 | 43 | 0 | 0 |
| Nov 15 | 27 | 0 | 0 |
| Nov 16 | 1 | 0 | 0 |
| Nov 17 | 1 | 0 | 0 |

The two graded dates contributed 259 matched pregame score rows across 30
games. Zero matched rows had a direct frozen release ID. Counts inventory
candidate evidence and do not certify release artifacts, score-time feature
cutoffs, full raw response lineage, or independent validation samples. The
script matches source batch, cohort, event, quote, line, odds and side. It
excludes file-modification timestamps as score-time proof.

The public Bovada sportsbook page and help material were accessible. Bovada
documents that combined prices are shown in the dynamic Multiples bet slip.
No timestamped exact-leg offer receipt was verified in this session. Public
board prices, payout examples and later offers do not establish a historical
point-in-time combined quote. The database has no combined-offer evidence
table. No synthetic price was used to fill that gap.

- [Bovada sportsbook](https://www.bovada.lv/sports)
- [Bovada bet slip help](https://www.bovada.lv/help/sports-faq/how-does-the-sports-bet-slip-work)
- [Bovada general rules](https://www.bovada.lv/help/sports-faq/general-betting-rules)

## Remaining checkpoints

1. **Forward capture and freeze.** Start with distinct-game main-market
   candidates under a rule fixed before each slate. Retain the full Bovada
   response for every pull, URL, actual UTC receipt time, event/market/outcome
   and quote IDs, physical-game mapping and release/artifact hashes. Preserve
   exact ordered leg set, combined odds, offer receipt and rules context.
   Screen time, quote time, and score time must all precede the earliest
   start. Record failed or unavailable offers in the coverage denominator.
2. **Calibration and dependence.** Verify release lineage and feature cutoffs
   first. Use forward date blocks for train, calibration and evaluation.
   Compare held-out win/push/loss reliability, Brier and log scores
   against unchanged release forecasts. Compare an independent joint baseline
   with a dependence challenger fitted on earlier dates only. Evaluate
   joint win frequencies and proper scores, with uncertainty clustered
   by slate and chronological blocks where serial dependence matters.
   Keep V3 as stress sensitivity while joint estimates lack support.
3. **Portfolio comparison.** Freeze both policies before outcomes with a
   common candidate population, gross exposure and per-game concentration
   cap. Count a ticket's full stake toward each of its game limits and report
   exposure by game. Use actual quoted combined payouts and verified
   push/void settlement. Evaluate paired hypothetical net and log returns,
   loss probabilities, expected shortfall and chronological drawdown.
   Report sample size in days and games alongside paired uncertainty.
4. **Bonus accounting.** Compare cash-only first. Bonus-credit metrics remain
   blocked pending the applicable qualifying amounts, price thresholds,
   eligible markets, caps, push/void rules and deadlines. Actual credited
   turnover and actual P&L require reconciled account evidence.
5. **Research decision.** No independent forward cohort or verified offer
   qualified in this increment. Calibration, dependence estimation,
   offered-price portfolio comparison and bonus conclusions remain blocked.
   Promotion and sizing require separate evidence and explicit authorization.

## Reproduce

Run `python research/parlays/v4/cohort_inventory.py data/gambling.sqlite` on
the stable authority export. The aggregate JSON records the source SHA-256,
migration fingerprints and actual UTC run times. It carries no account
data. Use the source hash when comparing reruns. The report is an append-only
research result, outside the original evidence directories.

Verification on the PR #31 tree with cached IANA timezone data and a workspace
temporary directory on Windows:

- `python -m unittest discover -s tests -v` passed 64 tests, including V1/V2
  source hash checks and the V4 timing, matching and deduplication fixture.
- `python -m unittest discover -s research/parlays/v3/tests -v` passed 4 tests.
- `python -m gambling audit` reported integrity OK and zero foreign-key errors.
