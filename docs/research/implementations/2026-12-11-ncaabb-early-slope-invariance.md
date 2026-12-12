# NCAABB early-season 28-day slope sensitivity check

**Plan A:** A8/A9. **Evidence class:** synthetic perturbation of archived pregame rows; not independent historical slope reconstruction.

## Question and hypothesis

Can the two missing 28-day SRS slopes in the saved November 10, 2026 week-2 cohort affect frozen V4 pregame feature construction or the tested structural spread segment fields? Hypothesis: the frozen early-season branch masks them.

## Inputs, population and chronology

Read-only `data/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip`, SHA-256 `a6ab7b0a36a0bedf6c55a769396034208b1fc98fe83edf4e6ced00b81effa9e1`; member `NCAABB_20261110_132610Z_UPDATE_CANONICAL_IMPORT.json`. All 56 embedded `events.raw_board_json` rows dated November 10 are included, with no outcome, saved-score or account fields in the test. The capture timestamp is 2026-11-10 13:26:10 UTC. This is one capture cohort, not 56 independent date blocks. Its week 2 was inferred from the November 2 opening; original WEEK source is missing. Original feature-build cutoff and full bookmaker capture provenance are not independently certified. Frozen V4 source: `legacy_models/ncaabb_v4/ncaabb_models.py` `week_early` and `feature_table`; `legacy_models/ncaabb_v4/ncaabb_matchup.py` `prepare`.

## Method and results

Parse the 56 rows to a DataFrame, set `model_week=season_week`, `model_early_season=True` and `model_postseason=False` consistently with recorded week 2. Compare the original missing slope fields against a synthetic copy with away slope +1000 and home slope -1000. No frozen code, saved row or archived data is changed. Use exact DataFrame/Series equality; the baseline is the unmodified archived row, not another model or bookmaker quote.

| Tested output | Rows | Original vs synthetic |
|---|---:|---|
| Spread `feature_table` | 56 | Exact equal; 56/56 `slope_gap` missing |
| Moneyline `feature_table` | 56 | Exact equal; 56/56 `slope_gap` missing |
| Total `feature_table` | 56 | Exact equal; 56/56 `slope_gap` missing |
| Spread `core_segment`, `full_segment`, `structure_cover_edge`, `slope_agreement` from `prepare` | 56 each | Exact equal; `slope_agreement` has one class |

The frozen functions mask `slope_gap` under `week_early`; `prepare` labels early spread slope agreement `Unavailable/flat`. This establishes only that these tested outputs are invariant to the two slope columns **conditional on the recorded early-week branch**. It does not establish original slope values, season-week correctness, full model probability/tier/EV/Kelly invariance, or a week-8 transition. The perturbation is synthetic, not an alternative historical feature snapshot.

## Decision and limits

A8 remains pending for slope reconstruction and later-season validation. A9 remains partial because the original week source and historical week-8 inputs are absent. No new V4/V5 model comparison, calibration, error, return, out-of-sample/prospective validation or actual cash P&L is supported. Earlier named-cohort frozen replay parity remains separate. No model, score, tier, authorization, wager or private account record changed.

To reproduce: run an in-memory Python check using the named archive member, `feature_table` for Spread/Moneyline/Total and `prepare(..., 'Spread', 3)`; compare the unmodified and perturbed copies with `.equals`. The archive's pinned SHA and cohort checks remain protected by `tests/test_ncaabb_research_checkpoint.py`. Next obtain the original week source and dated later-season pregame snapshots before testing whether slopes matter after week 8.
