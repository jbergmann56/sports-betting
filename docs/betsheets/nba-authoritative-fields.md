# NBA betsheet: authoritative fields and integration requirements

- **Adopted:** 2026-12-08 by Berg ("ensure all of these policies are followed in the NBA betsheet").
- **Shared:** Claude (operational) and ChatGPT (research) use this file so both produce consistent results from the same inputs.
- **Scope:** no redesign, no change to frozen coefficients, calibration, thresholds or staking authority, and no new infrastructure beyond the fields below.
- **Audit:** the evidence and findings behind this file are in `docs/reconciliation/2026-12-08-nba-betsheet-requirements-audit.md`.

## Fields

The daily sheet is `master_betsheet_pos_ev` (`.html` interactive, `.xlsx`, `.csv`). It shows positive-EV signals plus signals removed since the previous run. The full record is `betsheet_v1` (`.csv`, `.json`, `.xlsx`). It holds every scored contract, including negative EV, zero EV, Pass and research rows.

| Field | Definition | Source column (`betsheet_v1`) |
|---|---|---|
| Date | Scheduled game date | `start_time_ct` |
| Game Time CT | Scheduled tipoff, Central | `start_time_ct` (`start_time_source` names the source; never invented) |
| Matchup | Away @ home | `away`, `home` |
| Selection | Exact contract, including spread or total | `selection`, `line` |
| Market | Moneyline, Spread or Total | `market` |
| Model | Explicit release. A broad V3 research signal is shown once per contract under the V3 release, not under R4 and R3. | `model_release_id` (registry) / `research_release_id` |
| Model Role | Champion, Challenger or Shadow at quote time | `release_role` |
| Segment/Tier | Original frozen structural segment | `market` + `original_tier`; for a research row, also the broad V3 tier |
| EV Basis | Native frozen-tier probability, or broad V3 calibrated (research) | `ev_signal_basis` |
| EV | Return per $1 risked, push-aware: `p_win·b − p_loss`, with `p_loss = 1 − p_win − p_push` | `ev` (native) or `research_ev` |
| Forecast Card EV | Pregame moneyline comparison at the exact signed Bovada odds, captured before or at the quote | `nba_forecastcard_ev` / `_status` |
| D&T EV | Same formula with documented pregame Dunks & Threes probabilities on the same Bovada contract and price | `nba_dunks_threes_ev` / `_status` |
| Actual Cash P&L | Settled cash of wagers linked before placement to this exact release, market and original tier | `cash_pnl` / `cash_coverage` |
| Cash P&L per Bet | Actual Cash P&L ÷ attributable settled wagers | `cash_pnl_per_bet` |
| Historical Bet Count | Attributable settled wagers behind Actual Cash P&L | `cash_n_bets` |
| P&L Current To | The cutoff of the last weekly P&L summary (the end of the Tuesday Bovada export behind it), in Central time; the same on every row. Blank without an accounts import | `cash_current_to_utc` |
| Full Kelly | Unadjusted single-bet Kelly on the applicable probabilities | `full_kelly` or `research_full_kelly` |
| Adjusted Kelly | The release's own recorded value where one exists. Otherwise an uncalibrated shadow of 1/4 x Full Kelly (user decision 2026-12-09), until a calibrated V3 shrinkage is approved. `Adjusted Kelly Basis` says which. | `adjusted_kelly` + `adjusted_kelly_certification`; shadow in the short sheet |
| Qualification | Production-qualified, Challenger, Research, Shadow or Pass; "Not evaluated" when the frozen rule did not evaluate the side and no research signal exists | `nba_qualification` |
| Bet Status | Actual wager status of this contract from the account ledger: `NOT_BET`, `OPEN`, `SETTLED_<result>` (plus line and price if they differed), or `UNKNOWN: account export ends …` | `nba_bet_status` |
| Signal Status | `NEW`, `EXISTING`, `CHANGED` (line, price or EV basis), `REMOVED`, `NOT_A_SIGNAL` or `NO_PREVIOUS_SHEET`, compared with the previous run of the same slate | `nba_signal_status` |

Qualification, Bet Status and Signal Status are separate fields and are never combined.

The look-back columns (`cash_retro_*`) are retrospective research: settled tickets the current release would qualify today. They appear only under headers marked "(research)" and are never added to Actual Cash P&L.

An unavailable value is shown as a dash. The reason for each unavailable column is printed under the table, and the full ledger carries it in the `*_status`, `*_coverage` or `*_null_reason` field. An unavailable value is never shown as zero.

## Rules

1. **Model authority.**
   - R4 is champion and R3 is challenger. V3 is the full-market research framework.
   - Original segments and tiers are preserved, and native-tier probabilities stay distinct from broad V3 probabilities.
   - Nothing is promoted silently.
2. **Dunks & Threes (retrospective only).**
   - Only documented pregame forecasts with a timestamp are used.
   - Postgame or live values are never substituted.
   - Moneyline uses the published win probability. Spread and total need a validated margin-to-probability conversion.
   - Input: `--dunks-probabilities FILE`.
3. **External research baselines.** Forecast Card is the pregame comparison in the eight-column display. Missing, late or unverifiable values remain unavailable. See [shared delivery](nba-shared.md). It is never labelled as D&T, and it is not a production field without approval.
4. **Removed 2026-12-08 (user decision).**
   - Hoops EV: provider never identified.
   - The hypothetical-unit backtest and paper columns (`Historical Sample Size`, `Historical Backtest Cash P&L`, `Historical Hypothetical Bet Count`, `Historical Evidence Basis`, `Prospective Paper *`).
   - The contract maps these legacy runtime columns as `removed`, and `daily` no longer accepts `--hoops-probabilities`.
5. **Cash.**
   - Actual cash only, never hypothetical units.
   - Original pre-bet attribution and retrospective attribution are reported separately.
   - Missing records are never treated as $0.
6. **Daily execution, whenever lines are supplied:**
   1. Record new finals.
   2. Update history without look-ahead.
   3. Run the frozen scorer on every available market (partial slates are supported).
   4. Use any supplied external forecast.
   5. Join actual cash and exposure.
   6. Write the complete sheet.
   7. Compare with the previous run.

   A missing benchmark or missing ledger never blocks core scoring. Ties and pushes refund the stake.
7. **Bovada lines.** The morning run captures them, scores and writes the sheet (user decision 2026-12-09, superseding the 2026-12-08 manual-only rule). A pasted board (`--board`) can replace the capture. A failed capture stops the run rather than scoring an old board.
8. **Presentation.**
   - The interactive standard of `shared-contract.md` (2026-11-29) applies: role and qualification filters with counts, a new-only toggle, sorting, and the displayed signal count, unique contract count and mean EV.
   - Exports keep every row.

**One sheet per run (2026-12-09).** A run scores every game on the board into one folder named for the run time (`data/daily/NBA/runs/<run date>/<run id>/`). Every row keeps its game date.

## Partial boards and chat output — December 18, 2026

For missing pipe-table cells use a blank, hyphen or em dash. JSON accepts null.
Do not guess which team owns a single unlabeled price. Retain absent sides in the ledger.
A pair needs both offers, the same event and snapshot, a known future tip and
matching total lines or opposing spreads. Live, ambiguous and split-identity games remain excluded.
Use the frozen R4 structural inputs and V3 broad layer for paired partial markets only.
Native R4/R3 stay unscored or blocked. Partial research has no adjusted Kelly.
The archive stores partial_research.csv and reproduction checks it as well as native forecasts.
American Odds follows Selection. See [inline delivery](nba-inline-layout.md).
