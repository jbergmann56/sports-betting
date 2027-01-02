Tonight’s analysis plan

`nhl-plan-a-individual|2026-12-21|PR99|06-CT` · NHL individual games only · A3–A5 · December 21 night close

Verified starting state: draft PR #99 remained open on `research/nhl-plan-a-20261219` at `b449f186c17e7e6c1bdcfee08b8fc8659d87d1e9`, seven commits after required anchor `be3b064c4c928f353aa5e68e3e071edb9c23ed8f`. The verified 05 CT result matched SHA-256 `1e675c581db5ed7b79ac9266e46e34b5c4d99088ff49d05fd8f7beb12401fa17`. Read-only PR #80 was unchanged at `bf1e776a5178f8ef94205c76c76dc2e7c50686b5`. Read-only PR #94 advanced only with two Grand Salami close files to `0bc87f72ac2b99d1d59a8fcb6a7434f01816e148`; they are out of scope and receive no individual-game credit.

The recovered night plan remains:

1. **A3.11** preserve exact pregame individual-game vintages, IDs, releases, starts and cutoffs; score only after official finals.
2. **A3.12** use Week 8 Structural as the Week 8+ lead comparison, Day-0 as comparator, and V15 only for game totals.
3. **A4** advance Adjusted Kelly only with original approval, exposure, timing and independent validation.
4. **A5** keep the segment holdout sealed until dated v0.1 rules and eligible issued price forecasts exist.
5. **Close** reconcile verified work once, identify missed receipts, record limitations and carry forward the next evidence gate.

Hypothesis for the final pre-start test: the December 22 game-day PuckCast edition may be more decisive than its frozen early edition, but forecast sharpness alone cannot establish accuracy. Baseline is one probability per physical game in each edition. Eligible population is the same 11 official games, IDs `2026020590`–`2026020600`, before the first scheduled start at `2026-12-23T00:00:00Z`.

## A3 | Final analysis

### Sources and chronology

- Early PuckCast ledger captured `2026-12-22T06:08:10.7624697Z`, SHA-256 `e0ee11d82048e21877058415b0a5319380e811543847439e306a9f006dfd0c71`.
- Explicit game-day page displayed “Dec 22,” 11 games and update time 2:18 AM ET. It was first recorded at 11:00 UTC and rechecked at `2026-12-22T12:06:25Z` with the same one-decimal probabilities.
- Join requires exact league date, ordered away/home teams, official game ID and scheduled start. Coverage is 11/11, with no exclusions or duplicate physical games.
- Publisher binary, exact feature cutoff and raw game-day HTML digest remain unavailable. The displayed probabilities are rounded to 0.1 percentage point.

The 04 CT season-index values remain excluded from grading. The 05 CT record corrected their release attribution and preserved the earlier record intact.

### Forecast-vintage comparison

For each game, confidence is `abs(home probability - 0.5)`. Compare game day minus early. No final, price or market return enters this calculation.

| Measure | Result |
|---|---:|
| Mean signed home-probability change | +3.26 pp |
| Mean absolute revision | 4.20 pp |
| Median absolute revision | 4.21 pp |
| Early mean favorite probability | 57.91% |
| Game-day mean favorite probability | 59.85% |
| Mean confidence change | +1.94 pp |
| More / less decisive | 7 / 4 games |
| Favorite changes | 2 |
| Home-probability correlation | 0.918 |
| Entropy change | -0.007955 nats |

The two largest revisions were VGK–ANA at 10.28 points and TOR–DET at 8.85 points. They account for 41.4% of total absolute revision; the largest three account for 52.1%. The average confidence change remains positive after dropping any one game, ranging from +1.249 to +2.602 points across all 11 omissions.

Interpretation: the game-day edition is modestly sharper and retains substantial rank agreement with the early edition. This is prospective forecast-vintage description, not calibration or evidence of improvement. December 22 Brier score, log loss, calibration and paired native comparison are unavailable because there are zero target finals and zero verified native Day-0/V15 pairs.

Five metadata searches for NHL, Day-0, V15, 20261222 and PuckCast modified after 11:00 UTC returned zero files. PR #80 and PR #99 added no native December 22 export. The search is metadata-only and cannot prove no private artifact exists.

### December 21 completed comparison

Five games were scored once. Requested fallback IDs `2026020588` and `2026020589` were final and already included.

| Market | Forecast | Brier | Log loss |
|---|---|---:|---:|
| ML | Week 8 Structural | 0.369908 | 0.952497 |
| ML | Day-0 | 0.339870 | 0.881228 |
| ML | PuckCast | 0.334820 | 0.868502 |
| ML | MomentumNHL | 0.304842 | 0.806625 |
| PL | Week 8 Structural | 0.222126 | 0.635617 |
| PL | Day-0 | 0.205051 | 0.599829 |

Day-0 minus Week 8 Brier was −0.030038 for ML and −0.017075 for PL. This is one-date descriptive evidence. Historical labels remain unchanged.

Totals settlement is one Over at 6.0, plus one Over and three Unders at 6.5, with zero pushes. Keep exact-line push and conditional direction separate. The registered Day-0 versus totals-only V15 endpoints remain sealed through January 17 and February 14.

## A4 and A5

A4 is unchanged. Original production approval, exposure state, market timing and independent validation remain missing. Production Adjusted Kelly is unavailable.

A5 is unchanged. Among 405 history-safe contracts, 270 match the outcome contract and two match exact line plus both prices. Independently verified issuance and timely complete-slate delivery remain zero. No dated v0.1 rules appeared. The holdout remains sealed. EV, ROI, cash P&L and segment validation are unavailable.

The standing detailed-reporting requirement already appears in the authoritative engineering policy and ROADMAP. No policy edit was required.

## Validation and delivery

Machine-readable result: [2026-12-22-nhl-plan-a-individual-06ct.json](https://github.com/jbergmann56/sports-betting/blob/f4038d0c36d4f19332ff9cc2dd2fa8dc39d7039a/docs/research/results/2026-12-22-nhl-plan-a-individual-06ct.json), SHA-256 `d872ec41c383a1b04808b5ee035e6f599d4769062fa6d681d821d19823fec59a`.

Deterministic checks confirmed 11 unique IDs, 11/11 matchup/start joins, unchanged game-day display probabilities, the displayed 59.9% average favorite after rounding, and positive mean confidence change in all 11 single-game omissions. No outcome, price-return or cash metric was computed.

Pinned evidence includes:

- 05 CT result: `1e675c581db5ed7b79ac9266e46e34b5c4d99088ff49d05fd8f7beb12401fa17`
- 04 CT result: `e4d482b9845eb01fa68ebde79d7b29ddeb8ccb82c6c9b9ee32b89876f817752d`
- early PuckCast ledger: `e0ee11d82048e21877058415b0a5319380e811543847439e306a9f006dfd0c71`
- December 21 score fixture: `b9374e7a91833910d809c33010d1cdf608ba2b97ee78d950577ae4be1dbe056e`
- five-game influence report: `6c753c296362e451d2b03293d4afdb7b9e0a47c8f0776254a03d5b392dc60f0e`
- shared checkpoint: `8312bd6dafa43bcba6a0e1d5d354b14f0f23ad52f3ee5c45afcdfd238b9f0450`
- recovered night plan: `bc0a138cc0246c0848e05e1e46c51d77fea3ec4aaa39dfcb0fec6a300c4a5fa2`

No release, role, tier, sizing, registry, frozen V11, application, database, betsheet or wagering authorization changed.

## Overnight summary

1. **Opening and recovery.** The scheduled 22 CT opening receipt is unverified. The plan was reconstructed at 23 CT under a legacy night key. Preserve the gap.
2. **A3 December 21.** Completed five-game ML and PL scoring once, including games `2026020588` and `2026020589`. Day-0 descriptively beat Week 8 on both markets. Totals settlements were recorded without opening either fixed-window study.
3. **A3 December 22.** Enrolled 11 early external ML forecasts and 11 explicitly identified game-day displays before first start. Corrected the 04 CT season-index attribution at 05 CT. Game day is 1.94 points more decisive on average, with two favorite changes. No target outcomes or native pairs exist yet.
4. **A4.** No new original Adjusted Kelly evidence. Remains blocked.
5. **A5.** Quantified the provenance funnel, but zero rows satisfy issuance and chronology gates. Holdout remains sealed.
6. **Receipt coverage.** Exact keys exist for 00, 02, 04, 05 and this 06 CT close. The 01 and 03 CT receipts are missing. The 22 CT opening is unverified; 23 CT contains a legacy-key plan. The 04 CT record is JSON-only and corrected by 05 CT. Count every verified observation once.
7. **Carry-forward.** Before the December 22 first start, prioritize an original-hash game-day capture and exact pregame Day-0/V15 exports. After verified official finals, score early and game-day external editions separately. Keep V15 restricted to game totals and keep both totals studies sealed.
