# NHL GradientResidual outcome replay: full-precision input requirement

**Research only.** No release, probability authority, original bet authorization, tier, sizing rule, quote, or betsheet changed. This finding concerns outcome-track replay, not historical market value.

## Objective and evidence

Reproduce the archived `GradientResidual` walk-forward predictions for ML, PL, and OU outcome tracks in season ends 2023–2025. The source is the private `NHL_MODEL_CURRENT_AUTHORITATIVE.zip` (SHA-256 `4e0861ff5003608f8373d7b1ae8f3c26dbea2ef587dfb3f0814733dca4735255`). Its saved prediction member `outputs/nhl_segments_2025/NHL_WALK_FORWARD_SEGMENT_PREDICTIONS_2023_2025.csv` has SHA-256 `d79c2470637b94667948698c4dabd824ee230636d16ea4121b34d651aadcf902`. The archived `nhl_validation/segment_nhl.py` supplies the reviewed `bucket`, `track_frame`, and `GradientResidual` definitions; the archived manifest supplies features and parameters. Private source bytes are not committed here.

The local replay script is `NHL_RESEARCH_20261213/gradient_fullprecision_parity_v1.py` (SHA-256 `0985b642600e85c29126e160d81903f5c95173a29d79be498506d5eca85ccd51`) under the user's `Gambling/outputs` directory. It checks the archive hash, reconstructs full-precision base probabilities with the previously verified `base_fold_parity_v1.py` (SHA-256 `c5801d5cea969a3e181ca1d72f70925e9987516ddaf2af24447e1fb8160fc95f`), then fits each track using strictly earlier season-end rows. It compares predictions by `game_id` to the saved archive at tolerance `1e-8`. The numeric environment was NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0, pandas 2.2.3, single-threaded.

## Result

| Season end | Physical games per track | ML failures | PL failures | OU failures | Maximum absolute difference across tracks |
|---|---:|---:|---:|---:|---:|
| 2023 | 1,400 | 0 | 0 | 0 | 4.996e-11 |
| 2024 | 1,400 | 0 | 0 | 0 | 5.000e-11 |
| 2025 | 1,398 | 0 | 0 | 0 | 4.997e-11 |

Across all nine track/year cells, **12,594 of 12,594** predictions matched; maximum absolute difference was `4.9996728979095906e-11`. The append-only local result `gradient_fullprecision_parity_20261214T031533355149Z.json` has SHA-256 `f599387f019a479495c62d83796514232538b612859e7f36e965dd3dd676aa3a` (UTC filename; December 13 in America/Chicago). A prior refit from the rounded base CSV failed 12,405 of 12,594 comparisons, with maximum difference `0.14511099864570634`. Thus the rounded serialization is insufficient for this tree-based replay; rebuilding the full-precision base closes the observed discrepancy.

This is numerical reproduction of archived outcome predictions on historical rows already used in the archive's season-forward procedure. It is **not** a new untouched holdout, a check of pregame quote availability, or evidence of profitable bets. No original model binary was deserialized.

## Decision and remaining gates

Retain current NHL probability authority. The exact historical v0.1 segment registry and provenance-complete 2022–25 Bovada ML/PL/OU quote cohorts are still absent. The later registries and market ledgers cannot replace them. Therefore the unchanged v0.1 replay, market-relative segment discovery, calibrated value tiers, and Kelly certification remain unverified. Continue independent source audits; if original artifacts are recovered, pin their hashes and run the unchanged registry before any candidate selection.

**Verification:** archive SHA gate; all nine finite prediction arrays matched at `1e-8`; no repository scorer or frozen evidence changed. The source-dependent replay is reproducible only with the named private archive and local prior script. This decision record is documentation; no production tests are implicated.
