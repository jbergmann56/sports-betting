# NFL Phase Y — public-page observation and prospective *research* repricing

**Work date:** November 24, 2026

## Delivery

- `NFL_WEEK12_PHASE_Y_PUBLIC_OBSERVATION_RESEARCH_REPRICE_20261124.xlsx` — Phase X historical cash tracker with 9 new, clearly separated Phase Y research sheets.
- `NFL_PHASE_Y_PUBLIC_BOARD_96_UNVERIFIED_20261124.csv` — 96 Bovada public-page values, transcribed from the displayed source. No independent bookmaker market-level `last_updated` is present.
- `NFL_PHASE_Y_SCORING_INPUT_96_20261124.csv` — normalized scorer input, separately marked research-only.
- `NFL_PHASE_Y_MODEL_RESEARCH_192_20261124.csv` — 192 rescored contracts (96 champion and 96 slope challenger) with current/previous EV, full Kelly and current probabilities, including push probabilities.
- `NFL_PHASE_Y_MARKET_OBSERVATION_MANIFEST_20261124.json` — evidence, hashes, counts and hard blockers.
- `phase_y_reprice_observed_board.py`, `test_phase_y.py` — reproducible scoring/validation code.
- `NFL_PHASE_O_SECOND_BOVADA_SNAPSHOT_AND_BETSHEET_20261124.zip` — original frozen research scorer dependencies needed for reproducibility.

## Findings

- 16 official NFL Week 12 games and kickoff times independently matched against <https://www.nfl.com/schedules/2026/by-week/week-12>.
- 96 public-page Bovada quotes were observed from <https://www.bovada.lv/sports/football/nfl>. The browsing layer may cache the page, and it did **not** provide Bovada's own market-level update timestamp. The recorded compilation time is only the output-assembly time. This is **not** an independently authenticated live quote.
- Relative to archived November 24 Phase O: **26 changed handicaps**, **22 odds-only changes**, **48 unchanged contracts**.
- The model recalculated p_win, p_push and p_loss for all changed handicaps using the saved empirical discrete outcome distribution; unchanged handicaps retain the frozen probabilities and reprice the payoff only.
- All 192 rows rescored; **52 research EV >0** (25 champion, 27 challenger). **6 newly positive** and **6 no longer positive** relative to Phase O. Every EV crossing involved changed handicaps.
- Original tiers remain `NOT_ASSIGNED_NEW_WEEK`; no adjusted Kelly / approved staking rules; **0 authorized bets**. These scores are not betting recommendations or validated production predictions.
- No newly settled Bovada NFL tickets were provided; historical cash truth remains **82 tickets**, **$2,597.33 staked**, **-$592.06 realized P&L**. The quoted research rows do not generate real cash P&L.
- Model features were **not** refreshed from games/players after the frozen earlier forecast: the source forecast is the Phase O November 24 13:23 UTC research as-of with its historical earlier-game training. Scorer re-execution is verifiable but its original deployment hash is not independently certified.

## Running the tests

From the release archive root:

```bash
unzip -q NFL_PHASE_O_SECOND_BOVADA_SNAPSHOT_AND_BETSHEET_20261124.zip
python -m unittest discover -s . -p test_phase_y.py -v
python phase_y_reprice_observed_board.py
```

The scorer does **not** retrieve new Bovada lines; the `BOARD` mapping in the Python file is a point-in-time **public observation**, not a persistent API connection. A subsequent permitted/approved odds provider export must be captured as a new immutable source. Do not overwrite prior model forecasts, previous market observations or the historical cash ledger.

## What prevents certification

Independently timestamped market-level bookmaker updates, verified current event-state timestamps, current complete feature inputs and executed model version/code hash, independently approved calibration, original tier policy, risk sizing/adjusted Kelly, and traceable release approval are unavailable. None are inferred from headline EV or the existence of a public webpage.

## Future architecture

A licensed/provided quote file with **market ID, event ID, source market update, retrieval time, official event status and source version** should be validated before sending its distinct contracts through the exact same research rescoring engine. Separately freeze and approve model forecasts *prior to placement*, then use the Phase X/W transaction importer for realized, stake-weighted P&L. Preserve shadow challenger forecasts separately from real originating-model wager profits.
