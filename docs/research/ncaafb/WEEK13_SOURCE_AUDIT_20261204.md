# Week 13 source, coverage and frozen Shadow replay audit — 2026-12-04

## Objective and hypothesis

Continue from head `1d094459d074b4b938c3648591e97da718c8f04a` on draft PR #26, after reading VERIFICATION_LEDGER_EVALUATOR.md and the latest PLAN_B.md. Do not repeat completed Week 12 finals verification or evaluator integration.

Hypothesis: the saved Week 13 replay can be linked to the exact frozen Shadow V3 mathematics, recovered feature values and original saved quotes, with enough timing evidence to admit a second supported prospective week.

**Finding:** all 100 Shadow side probabilities on 50 quoted games reproduce exactly. Recovered slopes, offered lines/odds and EVs match exactly. However, the reviewed quote/feature files lack exact capture/build cutoff evidence. This is numerical retrospective replay evidence, not newly validated out-of-sample or prospective performance. Zero games are newly admitted to a verified prospective sample in this audit.

## Exact data sources, population and inclusion

Recovered original saved project artifacts, not Git alone:

| Artifact | Persistent source ID |
|---|---|
| NCAAFB_WEEK13_SHADOW_V3_REPLAY_COMPLETE_20261125.xlsx | libfile_ab02499afeac8191bbf2aa65dc47a7c5 |
| NCAAFB_WEEK13_SCORING_GATE_REPLAY_20261125.xlsx | libfile_002a28f867dc8191986b8d4942f96ecf |
| NCAAFB_WEEK13_CERTIFICATION_ALL_SCORED_20261124.csv | libfile_208a5886e04c81919d678e9dacd587fe |
| NCAAFB_WEEK13_QUOTES_TO_ARCHIVED_EVENT_IDS_20261125.csv | libfile_bc9790724e8c819198fcba0a93fab42d |
| NCAAFB_20261125_EVENING_BOVADA_CURRENT_QUOTES_50G.csv | libfile_a7cf962080b88191a74a576176995c6f |
| NCAAFB_20261125_WEEK13_REBUILT_SLOPE_Z_PARITY.csv | libfile_e10e079dae3481919da684a6254dcef9 |
| NCAAFB_BETSHEET_20261125_WEEK13_SLOPE_Z_PARITY_PASSED.xlsx | libfile_d26862dae9c88191a8cb193135a769b2 |
| NCAAFB_20261125_WEEK13_RECONSTRUCTED_DESCRIPTIVE_FEATURES.csv | libfile_d4b3153c2c748191b0c42d72a98313b0 |
| NCAAFB_20261125_EVENING_QUOTES.csv | libfile_7e4054ec4310819196ca54ba07418f4f |
| NCAAFB_WEEK13_REPRODUCIBLE_RESEARCH_RUN_20261124.zip | libfile_530cc34c79508191a6e0f7fa4d86e048 |

Use the previously recovered V3 freeze script, manifest and parameter audit from [artifact recovery](SHADOW_V3_ARTIFACT_RECOVERY_20261204.md). Their exact bytes and the three numerical Week 13 dependencies are checksum-pinned by the [research verifier](../../../scripts/research/ncaafb_week13_shadow_source_audit.py). Hashes of the materialized Week 13 copies are in [the aggregate receipt](evidence/20261204_week13_source_audit/week13_source_audit.json). Saved workbook bytes/metadata are not themselves a bookmaker timing attestation. Raw sources stay outside Git.

Analyze the entire All Model Sides tab, not just Research Review or positive estimates. The roster has 69 matchups and 690 model-side records, five model/component labels each with 138 side rows. The reconstructed feature CSV has 65 unique event IDs. The exact saved Nov25 board has 50 matchups; both Shadow sides are available for those 50.

| Coverage population | Games | Shadow sides | Interpretation |
|---|---:|---:|---|
| Full saved roster | 69 | 138 | Includes missing quotes and unresolved identities |
| Rebuilt feature population | 65 | Not additional forecasts | Four roster matchups lack archived IDs/features |
| Saved Nov25 board and numerical Shadow replay | 50 | 100 | Both sides retained, including nonpositive EV |
| Roster outside saved board | 19 | 38 | NO_SNAPSHOT_QUOTE, not losses or 0.50 estimates |
| Feature-covered roster outside saved board | 15 | 30 | Features alone do not supply a quoted contract |
| Newly admitted verified prospective games | 0 | 0 | Timing gate remains open |

Four roster matchups have no Event ID: Boise State–Colorado State, Oregon State–Fresno State, San Diego State–Washington State and Texas State–Utah State. All 50 numerically replayed games have IDs and match the 65-game feature table. Do not collapse four missing IDs into one physical game merely because their ID cells are null.

## Model identity, cutoffs and method

Shadow release remains `NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119`, beta 0.3930206998877582, sigma 15.803, key-3/key-7 multipliers 3.091/2.853. No training or release change occurs.

The verifier compiles only five named original mathematical definitions (mass, cover, center, implied, profit), with fixed parameters and an empty center cache. It never executes the original entry point, fitting function, freeze clock, scorer or original writer. For each saved contract:
- join quote matchup through six explicit exact aliases and the saved model row's exact event ID to its rebuilt feature row;
- solve the original market center from paired spread prices and add frozen beta times recovered SlopeDiff;
- compare away/home win, push and loss probabilities, line, odds, slope and EV to the workbook;
- retain both sides and every nonpositive result.

Aliases are recorded in the receipt: Miami (FL)/Miami Florida; Middle Tennessee/Middle Tennessee State; Louisiana-Monroe/UL Monroe; UCF/Central Florida; Louisiana/UL Lafayette; Sam Houston/Sam Houston State. No fuzzy matching is used.

The comparison baseline here is the archived workbook output versus frozen source mathematics at identical saved prices. It is not an outcome-accuracy comparison. The 50 kickoff fields span Nov26 19:00 CT to Nov28 14:30 CT; these are event times, not capture timestamps.

## Quantitative results and model coverage

| Numerical check | Result |
|---|---:|
| Unique quoted/replayed games | 50 |
| Shadow side rows / three-category probability comparisons | 100 / 300 |
| Maximum absolute probability error | 0.0 |
| Maximum absolute EV error | 0.0 |
| Maximum saved-line/odds difference | 0.0 |
| Maximum saved-raw-slope difference | 0.0 |
| Maximum probability-sum deviation from 1 | 3.33e-16 |
| Integer-line games with explicit push estimates | 27 |
| Half-point-line games | 23 |
| Positive / nonpositive Shadow sides | 5 / 95 |
| Production-approved rows across all models | 0 |

The five positive estimates are not wagers or eligibility approvals. Both-side observations do not double the independent-game sample.

| Saved label | Numeric P(win) sides | Conditional-only sides | Key limitation |
|---|---:|---:|---|
| Key-aware Shadow v3 | 100 | 0 | Numerically reproduced; quote/feature timing incomplete |
| Frozen Continuous v1 | 1 | 0 | LSU–Arkansas home side only; original selective gate retained |
| W8+ Spread Champion v2 | 1 | 0 | Same LSU–Arkansas home side; no new opposite-side extrapolation |
| Shared W8+ ML | 1 | 0 | Buffalo–Akron home side; published SRS timing unverified |
| Existing OU Research | 0 | 1 | Conditional Under value; push calibration unavailable |

These are emitted-value counts, not declarations of broader model support. Across the saved Champion/Challenger/Shadow spreads, common emitted-side coverage is one game/side. No distinct Challenger 2 identity is recovered. Workbook labels are not a replacement release registry.

## Timing and source provenance findings

| Evidence | What it establishes | What remains unknown |
|---|---|---|
| 50-game board CSV | Saved event times, sides, lines and prices | No quote_as_of, native event/market IDs, source URL or capture receipt |
| 65-game rebuilt feature CSV | Event IDs, SlopeDiff/Z, normalization SD 2.4260393184964273 | No feature-build UTC, exact input cutoff or raw-observation manifest |
| Replay workbook | Saved numeric outputs, research-only authorization and explicit timing warning | No per-row score time or verified capture-to-build sequence |
| Nov24 reproducible-run ZIP | Eight internal members match its manifest hashes | Manifest asof is a date only; it does not attest the separate Nov25 50-game board |
| 240-row / 40-game evening-quote CSV | Text source URL agentbets.ai/odds/bovada/ncaaf/ and reported Nov25 16:00 CT | A secondary attribution is not a direct Bovada capture receipt for the 50-game board |

The Nov24 run ZIP retains a recovery script based on the existing schedule plus a saved external finals text source. The script uses week-limited SRS construction, but it is distinct from a timestamped Nov25 slope-build execution manifest. Its saved run manifest names thesundayboard.com/cfb/2026/week-12. No new finals checks were performed, and no outcome or account fields from that old report were adopted as new authority.

Saved-file creation metadata places the replay workbook at Nov26 01:10:03 UTC, the 50-game quote file at Nov26 00:17:51 UTC, and the parity workbook at Nov25 23:41:28 UTC—before the quoted board's earliest kickoff, Nov27 01:00 UTC. This corroborates a saved pregame artifact checkpoint, but does not identify the exact capture time of each price or prove when every feature input was observed. It cannot replace the missing native/source execution evidence. Internal XLSX document properties are not used as timing evidence.

## Uncertainty, calibration and limitations

This is a deterministic descriptive audit. It adds no Brier score, log loss, calibration slope/intercept, ROI, drawdown or actual cash P&L. No new outcomes were joined. An exact replay does not provide a confidence interval for predictive performance.

V3's existing Week12 statistical interval remains unchanged and includes zero gain. Historical 762 training/142 holdout feature timestamps and actual generation remain unresolved. Week11 remains retrospective for V3. The Nov25 artifact checkpoint is evidence of saved outputs, not a certified prospective research protocol or untouched model-selection holdout.

The 50-game quote file is not the full 69-game slate. Missing 19 games must not be filled from a different board, price time or sportsbook. Do not equate a saved INELIGIBLE label with absence of a mathematically possible probability, or erase the current implementation's coverage gaps.

## Decision impact and next task

B2/B5/B8 advance in source recovery and numerical reproducibility, but remain Partial. No model promotion or verified second-week accuracy claim follows.

For a future probability-contract adapter, preserve numeric research estimates separately from timing/support and policy states:
- quote_as_of_utc and feature_cutoff_utc remain null with QUOTE_TIME_UNKNOWN / FEATURE_CUTOFF_UNVERIFIED explanations;
- preserve numerical output as exploratory with unreviewed approval, not as a validated probability claim;
- NO_SNAPSHOT_QUOTE and unresolved identities remain explicit missing states;
- production authorization stays false and existing original tiers/eligibility remain unchanged.

Next safe task: inspect complete saved platform/source exports for native capture manifests or original provenance for the exact 50-game board, and the Nov25 feature execution/normalization script and as-of dependencies. Continue searching the actual older historical generator/snapshots. A missing exact artifact in the files reviewed is not a claim that all connected sources are unavailable. Until the timing gate clears, keep this as retrospective numerical replay; no new scope or model authority is needed for further read-only recovery.

## Reproduction and validation

Place the six checksum-pinned inputs named by the script in SRC; optional ancillary inventory files add their hashes to the receipt. NumPy/SciPy/openpyxl required.

```sh
OPENBLAS_NUM_THREADS=1 python3 scripts/research/ncaafb_week13_shadow_source_audit.py --source-dir SRC --out new_receipt.json
```

Output uses exclusive create and cannot overwrite an existing receipt. Two complete runs produced byte-identical receipts. Three corruption cases, independently altering the replay workbook, slope CSV and quote CSV, fail SOURCE_HASH_MISMATCH before computation. Coverage and parity acceptance checks passed. The Nov24 source package's eight member hashes also matched its internal manifest. GitHub checks are inspected for the new commit separately.

Frozen Champion, Challenger, Shadow, tier, eligibility, sizing and operational betsheet authority are unchanged. No wager, model fit, modeldata import or actual cash P&L inference occurred.
