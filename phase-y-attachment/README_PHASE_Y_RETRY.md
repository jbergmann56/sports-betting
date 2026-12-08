# NFL Phase Y Retry — Bovada provider-observed odds adapter

**Status (2026-11-24): READY TO CONNECT / NO API CREDENTIAL ATTACHED / NO AUTHENTICATED LIVE CAPTURE.**

The source-of-truth historical cash ledger remains **82 settled NFL tickets, $2,597.33 stake, $-592.06 net P&L**. The 192 previously frozen research forecasts have not been promoted to authorized bets or current-model P&L.

## What changed

- Selected the documented The Odds API v4 NFL odds endpoint for **Bovada only**.
- Added secure `x-api-key` authentication via the `ODDS_API_KEY` **environment variable**. No API key is embedded in files, command-line arguments, or emitted reports.
- Added provider-event and kickoff matching for the previously archived 16 Week 12 NFL games and all 96 Bovada contracts.
- Uses **market-level** `last_update` in ISO UTC, not deprecated bookmaker `last_update`. This is **when The Odds API last saw the market**; it is **not an update signed/issued by Bovada**.
- Rejects missing or stale markets, missing Bovada book, changed game participants, nonreciprocal spread lines, mismatched totals, ambiguous duplicate events, missing outcomes and invalid prices.
- A valid, complete 96-contract feed can be transformed into the existing Phase Y research scorer's input and rescored as 192 original-model research rows; this still **does not certify the original tiers or staking Kelly**.
- Offline/replay mode is **never treated as a live capture**, even if its timestamps look fresh.

## How to use after obtaining a provider API key

1. Unpack the included `Phase_Y_Existing_Scoring_Dependency_Package.zip` into a directory called `phase_y`, then unpack its nested `NFL_PHASE_O_SECOND_BOVADA_SNAPSHOT_AND_BETSHEET_20261124.zip` **also into `phase_y`** (the nested archive contains `nfl_phase_o/...`). Keep the resulting `phase_y/nfl_phase_o` folder intact.
2. From a trusted shell, set your key, for example on macOS/Linux: `export ODDS_API_KEY='YOUR_PROVIDER_API_KEY'`. Do not enter the key into the Excel workbook or a chat.
3. Run the one-command capture/rescore using paths on **your own machine**:

```
python run_api_to_research_scores.py \
  --phase-y-root ./phase_y \
  --registry-csv ./frozen_week12_public_board_96_registry.csv \
  --out ./captured_nfl_week12
```

If any of the 16 game fixtures or 96 expected contracts is missing/invalid/stale, it writes audit details but **does not create a research scoring input** and exits nonzero. The user can reduce the expected slate if games have already begun, but that requires a new intentionally versioned fixture registry. Never fabricate missing odds to fill a slate.

The research output, if the preconditions pass, is `research_only_192_raw_scores.csv` and `research_scoring_manifest.json`. The scoring features are **frozen from the previous Week 11 reconstruction**; use an independently rebuilt/validated model engine before claiming a current production model. No real wager is placed and no cash settlement is fetched by this provider adapter.

## Offline validation

Run `python test_adapter.py` from the package directory to repeat **18 tests**. It generates a `TEST_ONLY_SYNTHETIC_API_RESPONSE.json` with odds copied from the prior unverified public-page archive and **invented timestamps for testing**. The fixture is never valid evidence of current Bovada odds. The end-to-end parser-to-Phase-Y scorer test produced 96 model input contracts, 192 forecast rows and EV parity within 1e-9 with the prior Phase Y research snapshot.

The `--input-json` mode is always `REPLAY_NOT_LIVE`, permanently quarantined as current data. `--fetch` without credentials exits with `ODDS_API_KEY_REQUIRED` and **does not substitute previous quotes**.

## What remains blocked

- No authenticated provider response in this environment, because no API key was connected.
- Even with access, aggregator `last_update` is not independently authenticated Bovada-issued last modification.
- Real 2026 game-feature engine validation, model code provenance, tiers, adjusted Kelly, correlated exposure sizing and independent release approval are outstanding.
- NFL model-specific **actual** cash P&L requires original ticket evidence and matching **actual Bovada placement + settlement transactions**. Never use forecast paper P&L as cash.

## Public documentation

- https://the-odds-api.com/liveapi/guides/v4/
- https://the-odds-api.com/sports-odds-data/bookmaker-apis.html
- https://www.nfl.com/schedules/2026/by-week/week-12
