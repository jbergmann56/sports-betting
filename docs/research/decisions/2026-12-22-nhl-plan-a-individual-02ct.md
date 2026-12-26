Tonight’s analysis plan

`nhl-plan-a-individual|2026-12-21|PR99|02-CT` · NHL individual games only · A3–A5 · December 21 night

Verified starting state: draft PR #99 remained open on `research/nhl-plan-a-20261219` at `6350d9f3638901e92e68f5efd7e2a0960911371b`, two commits after the required anchor `be3b064c4c928f353aa5e68e3e071edb9c23ed8f`. Read-only heads were PR #80 `bf1e776a5178f8ef94205c76c76dc2e7c50686b5` and PR #94 `11fb180c156017dc3cb6550335093af48223acc0`. The latest verified own receipt was `nhl-plan-a-individual|2026-12-21|PR99|00-CT`, result SHA-256 `321f8073157704940b41af7f8a142acc1f5043b80a4cf8190b489b4cdae186fa`. PR #94 is referenced only for routing status. No aggregate work is credited here.

1. **A3 new-date intake.** Preserve eligible pregame individual-game forecasts before the first scheduled start. Score only after verified official finals. Keep Week 8 Structural as the Week 8+ baseline, Day-0 as comparator, and V15 restricted to totals.
2. **A4 evidence recovery.** Advance only with new original approval, exposure, market-timing and independent-validation evidence.
3. **A5 validation readiness.** Quantify how much of the recovered historical price population survives chronology, exact contract, price-track and issuance gates. Keep the holdout sealed until independently dated v0.1 rules and eligible matched prices exist.
4. **Delivery.** Record sources, hashes, evidence class, numerical findings, blockers and next action on PR #99, then verify remote readback and CI.

Hypothesis: new PR #80 evidence will improve A5 coverage accounting but still yield zero eligible segment-validation rows because forecast issuance and the dated v0.1 dispatch remain absent. For A3, the December 22 external forecasts should be preservable prospectively, while native Day-0/V15 comparison remains pending.

## Completed before this slot

The five December 21 games are closed and counted once. Games `2026020588` and `2026020589` were already verified final in the 00 CT receipt, so the fallback check is resolved and no duplicate score was added.

Current one-date descriptive baseline:

| Market/model | Games | Brier | Natural log loss | Log-loss change vs Week 8 |
|---|---:|---:|---:|---:|
| ML Week 8 Structural | 5 | .369908 | .952497 | — |
| ML Day-0 | 5 | .339870 | .881228 | −.071268 |
| ML PuckCast | 5 | .334820 | .868502 | −.083995 |
| ML MomentumNHL | 5 | .304842 | .806625 | −.145872 |
| PL Week 8 Structural | 5 | .222126 | .635617 | — |
| PL Day-0 | 5 | .205051 | .599829 | −.035789 |

All ML and PL omission checks retained their directions, but this remains five games from one date. Totals settlement remains one Over at 6.0 and, at 6.5, one Over and three Unders, with no pushes. The fixed totals windows remain sealed.

## A3 | December 22 prospective enrollment

PR #80 froze an early PuckCast ML pair for each of 11 official games at 06:08:10.762 UTC. All 11 game IDs, ordered teams, date and scheduled starts matched the official schedule. The earliest start is December 23 at 00:00 UTC, so the edition preceded first puck by about 17 hours 52 minutes. Six home teams were favored, with favorite probabilities ranging from 50.43% to 69.49%.

A separate pre-outcome receipt at 06:12:33.535 UTC froze two complete-slate goal baselines:

| Forecast | Input population | Point forecast |
|---|---|---:|
| Previous slate | December 21, 5 games and 33 goals | 6.6000 goals/game |
| Previous seven dates | December 15–21, 54 games and 336 goals | 6.2222 goals/game |

The 11 target IDs are `2026020590` through `2026020600`. No target outcomes were retrieved. No native Day-0 or V15 export was found in the checked locations, so no native pair or game-total evaluation was enrolled. The early PuckCast edition remains frozen while the explicitly game-day edition is sought before first start.

Evidence class: prospective external ML enrollment and descriptive pre-outcome baselines. Calibration, Brier, log loss and error metrics are unavailable until official finals. No market prices enter this enrollment.

## A4 | Adjusted Kelly

No new original Adjusted Kelly evidence appeared in the 51-path PR #80 delta or the unchanged PR #99 branch. The prior shadow optimizer reproduction remains research evidence only.

Open blockers remain original production approval, exposure state, market timing and independent validation. Production Adjusted Kelly stays unavailable.

## A5 | Historical price-to-forecast eligibility funnel

### Data and inclusion rules

The starting price ledger contains 30 complete league dates from April 3, 2023 through June 4, 2025, 168 physical games and 504 two-sided main markets. It selects the latest complete six-side Bovada edition for every scheduled game strictly before the date’s earliest league start.

A date enters the chronology-safe complete cohort only when both teams’ preceding in-season games had finished before every selected quote, or the team had no prior in-season game. This retains 25 dates, 135 games and 405 game/market contracts. Dropping only affected games would break complete-slate membership.

For every retained game, the structural forecast was joined by official game ID, date and ordered teams. The modeled side and exact line were then compared with the archived market. Price-specific tracks were checked separately by game and market, requiring exact line and both American prices. No outcome or holdout score entered this audit.

### Numerical funnel

| Gate | Dates | Games | Contracts | Retention |
|---|---:|---:|---:|---:|
| Complete archived ML/PL/total prices | 30 | 168 | 504 | 100% starting set |
| Entire date clears history timing | 25 | 135 | 405 | 83.33% dates; 80.36% games |
| Structural outcome contract matches exact side/line | 25 | 135 | 270 | 66.67% of retained contracts |
| Any price-specific track row | — | — | 8 | 1.98% |
| Exact line and both prices | 2 | 2 | 2 | 0.49% |
| Independently verified forecast issuance | 0 | 0 | 0 | 0% |
| Eligible A5 holdout row | 0 | 0 | 0 | 0% |

Exact outcome-contract coverage by market:

| Market | Matches | Denominator | Coverage |
|---|---:|---:|---:|
| Moneyline | 135 | 135 | 100.00% |
| Puck line | 86 | 135 | 63.70% |
| Total | 49 | 135 | 36.30% |

The other 135 structural rows describe different contracts: 49 puck lines and 86 totals. Applying those probabilities would score a different event.

Only two price-track rows match the archived line and both prices:

| Game ID | Date | Matchup | Total | Stored Over/Under | Workbook row |
|---|---|---|---:|---|---:|
| 2024020005 | 2024-10-08 | Chicago at Utah | 6.0 | −122 / +102 | 2599 |
| 2024020007 | 2024-10-09 | NY Rangers at Pittsburgh | 6.0 | −115 / −105 | 2601 |

The original Excel cells contain numeric or shared-string values but no formula, hyperlink, comment, revision, external link, connection or query-table evidence that dates their input. Neither the workbook capture time nor the model issue time is independently verified. Numerical equality therefore cannot establish the original book, forecast issuance or release chronology.

### Delivery and representativeness checks

The broader quote-time chronology audit identified 206 history-safe games across all archived editions. All 17 accessible first-sheet workbook revisions were screened. Their latest parsed game date was November 27, 2022. None supplied a timely row for the 203 eligible games beginning February 20, 2023, while the other three October 2022 games predated the earliest listed workbook revision. The complete-slate cohort begins April 3, 2023, so timely first-sheet delivery coverage is 0/135.

The complete cohort has broad regular-season ML and PL club representation in 2023–24 and 2024–25. Totals are thinner: six clubs are absent from exact totals matches in 2023–24 and ten in 2024–25. Across all 13 recovered playoff-total editions, only one line matches the structural 6.5 target, and it has no price-specific forecast or verified issuance. This population cannot validate a season-forward playoff totals segment.

### Interpretation

A5 has substantially better coverage accounting, but the decisive gate remains zero. The two numerical price matches are leads for provenance recovery, not eligible validation rows. The original dated v0.1 rule release is still missing, and the named authority ZIP and original conversation attachment yielded known registries rather than the requested dispatch.

No retrospective segment performance, price-based EV, ROI, calibration or cash result was computed. The historical holdout remains sealed.

## What changed since 00 CT

- **A3 prospective:** 11 December 22 PuckCast ML pairs and two complete-slate goal baselines were frozen before first start. Native Day-0/V15 pairs and outcomes remain unavailable.
- **A3 completed evidence:** unchanged. The five December 21 games, including `2026020588` and `2026020589`, remain counted once.
- **A4:** unchanged and blocked.
- **A5 provenance:** the eligibility funnel is now quantified through exact contract and price-track identity. Two exact numerical price pairs were isolated, but verified issuance remains 0/2 and eligible holdout rows remain zero.
- **Evidence classes:** December 22 enrollment is prospective without outcomes. A5 is retrospective provenance research without performance scoring. Actual cash evidence is unavailable.

## Validation, limitations and evidence

The machine-readable result is [2026-12-22-nhl-plan-a-individual-02ct.json](https://github.com/jbergmann56/sports-betting/blob/1d92f4322a37c79d879764c4424075f5f709a217/docs/research/results/2026-12-22-nhl-plan-a-individual-02ct.json), SHA-256 `d93376db4c4628afe4ca3ee3ef9e65578dfc234b8137c04cd9e9a2f8115c1729`.

Pinned source SHA-256:

- structural contract ledger: `e8612282d05ac1c54a5dd860997ca34c48b65061065c6eb324a1668cf418b41c`
- complete market ledger: `9d2ed95fbef204bf00c4bb0ef6690cc721f1a1c8a10cb514330cd998462a981f`
- price-track recovery decision: `8dd1159b908a48247a884c1435be52bd6f2090c577b833dc7d0c0a89942ab14e`
- delivery-overlap decision: `4c99df9d40ec6f1b9d315c5cdf43facfcf123b5c6f32709b7a19a430569d6bd9`
- complete-date chronology decision: `45b4430c98df478a84cdff265e9f387aaddda4bfc56b2578c46a159800ea910c`
- original Excel-cell decision: `a75a757938d5af3cbdc572cf9c9de80103852334b236b2861001e2df3e8b094b`
- December 22 PuckCast ledger: `e0ee11d82048e21877058415b0a5319380e811543847439e306a9f006dfd0c71`
- December 22 goal-baseline receipt: `e7eff451f652de1f9040f45e531feb19d9b3ab83bb5384ac0cdd15ac452faa4a`

This slot independently reproduced 30 complete dates, 168 games, 405 chronology-safe contracts, 270 exact outcome-contract matches and the 135/86/49 market counts. It reconciled all 11 December 22 external ML IDs. PR #80 reports 34 scoped NHL research tests and 10 registry-audit tests passing. Private raw caches, the workbook bytes and publisher binary were not independently replayed through the repository connector, so their committed hashes and source receipts remain the verification boundary.

Unavailable metrics are December 22 Brier/log loss/calibration, A5 performance and price-return metrics, actual cash P&L, and production Adjusted Kelly.

## Current plan and next action

1. **A3 December 21** — complete, five games counted once.
2. **A3 December 22** — external ML and goal baselines enrolled; native pairs, explicit game-day external edition and finals pending.
3. **A4** — blocked on original approval, exposure, timing and independent validation.
4. **A5** — coverage funnel complete through current evidence; zero eligible holdout rows. Blocked on dated v0.1 rules and original forecast-delivery evidence.
5. **06 CT close** — remaining.

Before the December 22 first start, check only for an explicitly game-day PuckCast edition and native Day-0/V15 exports. Resume A5 only if an independently dated rule release, source export or delivery receipt appears. Do not score a different line, infer a timestamp from a workbook edition, or open the holdout.

Standing reporting standard for the remaining individual-game night: every run must include the objective, exact sources and cutoffs, sample sizes, numerical findings, evidence class, unavailable metrics, tests, blockers, plan status, next action, remote receipt and CI state. This checkpoint preserves that instruction without changing the shared Plan A file.
