# Dec15 feature parity and Dec19 input-drift attribution — December19,2026

Checkpoint: 23:00 America/Chicago slot, night beginning December19. Parent `9dfc4db06146a8d17320f15c37694acaf2fa2062`. N19-2b, N19-3a and N19-3b complete. Opening plan was recorded before analysis in [NIGHT_20261219.md](NIGHT_20261219.md). These are subdivisions of the existing source/feature and new-packet priorities; approved scope is unchanged.

## Objective and hypothesis

Determine whether the exact original Dec15 compatibility input reproduces its48 target features, then screen a newly saved Dec19 packet and explain any feature drift under unchanged R13 feature mathematics. Baseline is the original Dec15 frozen output, not an operational probability or betting return. Four added prior games may explain later feature differences without a code change.

## Sources, population and exclusions

All source bytes were recovered from saved artifacts, with no live sportsbook retrieval. Original files remain external and unchanged. Hashes are recorded in the three result JSONs and [selected-file manifest](evidence/20261219_dec15_features/packet_manifest.json).

| Source | Exact reference / coverage |
|---|---|
| Model-only archive | Library `libfile_480e9b6317b48191bbeefbd85cc4f172`, NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip; SHA256 `01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247` |
| Original feature implementation | src/sports_platform/models/cfb_features.py SHA256 `855ca8bb81c1d119b26d59bfda02564b6d2226ecbd09db22ace5abe4955a5ab4`; contracts.py `0d3a4efaa53d204713e588830dec704aeccbd327d9c6234c5f22bf8a3d330565` |
| Dec15 original folder | [Drive](https://drive.google.com/drive/folders/1mR3A8sJsg-mzgFDFbTOf1G9qxcH6Ssii); compatibility `1svrNC4Wiv5XMThNV9P2vLqp4lG4uF3-P`, features `1EIpkmybbhbQb55-dH3Uacli39A67lSrx`, receipt `1lpL0mVB_UZ8pCVsFRxxGexukJ6bSg-5K` |
| Dec15 input/output | 819 schedule rows across2026 weeks1–16;48 incomplete target games; input SHA `ba61e2e376501a95657176250b0b93d4dea3e5c46d0ad6f9aabb9f0288fc556b`; features `ad36c3bb248a68737550b2a353af2669ef07d3019ba6136215690edfa704416d`; receipt `2549dd996bcd9d69fa8676aff7b1dab505b103fa156605bd256bfd558b1f57a9` |
| Dec19 discovered packet | [Drive run20261219T130003Z_c48912d6](https://drive.google.com/drive/folders/1189Sv118dy2Obg6BcpT60eaN_-gklWaa); receipt `4573a271ad460d7cae3596f8cd8730bacb7632f9ab026fc03c158f658db2f0b2`; input `df354741739a4d114e28494d97562b7bc97f164cf77d04d319d05c3b4ddfd681`; features `3a3ba4c4aab61432daaea72a0654e22962fb987577cff3c1b4b9dfd7133a4849` |
| Dec19 selected files | Receipt, features, cohort, board_input, postseason, sources, model_input and4 original ESPN responses:11 recovered files. All10 payload hashes match receipt; all4 raw source hashes also match source receipts. |
| Raw source coverage | Saved ESPN2026 regular weeks13/14/15 responses contain69/10/1 events; saved postseason response47 entries. Observation Dec19 13:00:03.394355–13:00:03.825338UTC. |

Include all48 original target identities, all original prior rows, and all4 later-added prior games. Exclude account/tracking/cash/paper settlement files, live replacement lines, inferred probabilities, new parameter fitting and repeated finals verification. The same48 games recur across the feature comparisons; they do not become96 independent validation games.

## Identity, clocks and method

This executes only checksum-pinned original R13 feature code and UTC helper, isolated in a temporary directory. The feature routine estimates weekly SRS ratings by least squares, rolling four-week slopes, prior PFPA averages and expanding Week8-through-target sample-SD Z normalization. No probability model or release is fitted or modified. Source-declared domain is regular-season FBS; compatibility to postseason remains explicitly retrospective extrapolation.

Dec15 feature cutoff is **2026-12-15 22:18:26UTC**; receipt observed/generation is **22:45:02.786839UTC**. Its native quote capture20261215T222321Z_e9d24c was already authenticated in the prior night; it was not re-audited here. The Dec19 packet retains that same Dec15 cutoff while sources were observed Dec19. Its receipt declares quote-as-of **Dec19 12:59:52UTC**, selection **13:00:09.917052**, score **13:00:14.116281**, capture20261219T130007Z_7bc66d. Native quote bytes, forecast rows and exact start alignment remain for N19-3c. Recorded schedules do not establish source observation time.

Compare exact IDs/week/team orientation, all144 numeric target cells, and full Dec15 feature receipt at absolute tolerance1e-10. Compare new48 features against their own unchanged-code reconstruction. Then delete exactly the4 added prior IDs in a temporary counterfactual input and compare against original Dec15 features. Original input/output files stay immutable.

## New quantitative findings

| Check | Dec15 original / replay | Dec19 saved / replay |
|---|---:|---:|
| Schedule rows |819|823|
| Target feature rows |48|48|
| Expanding W8–16 feature population |431|435|
| Target rows with blank original scores |48|48 retained by replay validation|
| Slope sample SD |2.2833940535629194|2.276085039127052|
| Max slope replay error |5.96e-14|5.73e-14|
| Max PFPA replay error |7.11e-15|7.11e-15|
| Max Z replay error |2.62e-14|2.53e-14|
| New probability-model fits / performance games / prospective admissions |0 /0 /0|0 /0 /0|

Dec15 feature counts by nominal week8–16: **56,56,62,67,66,65,10,1,48**, totaling431. These intermediate rows establish the normalization population; only the48 archived target rows were compared to original stored target output.

| Dec19 change against Dec15, same48 IDs | Rows changed above1e-10 | Maximum absolute change |
|---|---:|---:|
| Raw slope difference |48|0.6404829921|
| PFPA |6|0.8712121212|
| Z |48|0.2813779948|

All819 original IDs remain. All shared nonclock fields agree.65 retained start strings change, of which44 represent different instants and21 serialization differences; all prior starts remain before the declared cutoff. No original clocks are repaired. The4 additions are:

| Archived ESPN ID | Prior matchup | Archived final |
|---|---|---:|
|401860926|Boise State at Colorado State|49–28|
|401860927|Oregon State at Fresno State|38–10|
|401860928|Texas State at Utah State|31–37|
|401860929|San Diego State at Washington State|14–20|

Exact raw source IDs, short-name mappings, orientation, scores and starts match those four new input rows. This is provider-response corroboration within a later-captured packet; independent canonical-ID authority and earlier possession remain separate.

**Deleting these four additions restores all48 Dec15 target features**: maximum slope/PFPA/Z errors **5.85e-14 /7.11e-15 /2.57e-14** and normalization population431. Thus the four added prior games suffice to explain observed feature drift under fixed R13 code. The deletion is a diagnostic sensitivity, not a recommended schedule or hindsight-certified freeze.

The preliminary new-packet screen has48 cohort rows:35 confirmed,6 excluded-started/special,6 pending playoff opponents,1 unresolved;39 archived board rows. Receipt-declared390 model rows remain unverified until the actual output audit. No coverage/performance conclusion is inferred from that aggregate.

## Uncertainty, decision and remaining evidence

Numerical parity supports reproducibility at documented precision. It does not establish historical source/training possession, appropriate postseason probability calibration, native quote correctness or prospective admission. All4 source receipts occur after the retained Dec15 cutoff. Strict original timing mode rejects the Dec15 later-observed input. These remain retrospective feature/provenance diagnostics; deletion checks are synthetic input sensitivities. They add no held-out evaluation games, prospective games, Brier/log-loss/calibration/return metrics or actual cash evidence. Those metrics are unavailable for this run.

Independent original training chronology, wider held-out/common-model support, and new native forecast/quote/start evidence remain open. Historical provider candidates in older canonical records are not automatically overwritten. Challenger2 identity and R47 native-ledger recovery remain separate blockers. No frozen role, tier, eligibility, sizing, betsheet, authorization or modeldata state changed.

## Validation and reproduction

**12 focused test methods passed**:6 original-feature parity/integrity/identity/finite-value tests,4 selected-packet tests and2 input-attribution tests, including corruption subcases. All three JSON outputs compare byte-identically on repeat execution. An initial packet test assumed PFPA unchanged; independent CSV comparison found6 changed rows, and the expectation was corrected before the final12-test pass. No remaining failed test. No full application regression-suite claim.

From external-input scratch with `inputs/Sports-Betting/NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip`, original Dec15 files under `origin/` and11 selected Dec19 files under `newpacket/`, put this evidence directory on PYTHONPATH:
```sh
OPENBLAS_NUM_THREADS=1 python3 -m unittest test_dec15_feature_parity test_dec19_packet_screen test_dec19_feature_drift -v
OPENBLAS_NUM_THREADS=1 python3 dec15_feature_parity.py --archive inputs/Sports-Betting/NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip --origin origin --output dec15_result.json
python3 dec19_packet_screen.py --folder newpacket --baseline origin/features.csv --output packet_result.json
OPENBLAS_NUM_THREADS=1 python3 dec19_feature_drift.py --archive inputs/Sports-Betting/NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip --folder newpacket --origin origin --output drift_result.json
```
Output files use exclusive creation; use fresh names for repeat execution. Environment numpy2.3.5/pandas2.2.3, OPENBLAS_NUM_THREADS=1.

GitHub branch readback and available workflow/status results are checked after publication and reported in the user-facing checkpoint. PR26 remains closed/unmerged historical context.

## Full plan status and next action

| Plan | Current status |
|---|---|
|N19-1 originals|Complete at opening|
|N19-2a phase/raw-source parity|Complete at opening|
|N19-2b Dec15 target feature replay|Complete this run|
|N19-3a new packet screen|Complete this run|
|N19-3b fixed-code input-drift attribution|Complete this run|
|N19-3c archived forecast/native quote/start audit|Pending, next|
|N19-4 tests/evidence/sync|Current checkpoint;6AM reconciliation remains pending|
|B1 segmentation;B2 spreads;B3 ML;B4 totals;B5 validation;B8 coverage/eligibility|All Partial|
|B6 portfolio/sizing;B7 promotion/release|Pending|

Next exact task: recover Dec19 `all.csv`, `frozen_output.json`, `event_audit.json` and linked original native capture20261219T130007Z_7bc66d. Verify original file/quote IDs, probability-support counts and forecast/quote/feature/start chronology within this release domain, retaining48/39/34/35 denominator distinctions. Do not infer earlier capture, fill missing probabilities, score retrospective replacements, or fetch live lines. No new user authorization is currently required for this bounded archive audit.
