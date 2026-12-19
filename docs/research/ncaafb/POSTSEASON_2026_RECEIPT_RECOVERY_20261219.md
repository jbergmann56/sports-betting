# Original 2026 postseason forecast and capture lineage

December19,2026,05:00 Central checkpoint. Night beginning December18, N18-3a. Parent `5385ae91c59d651f2f295720d045f28706f62313`. Read evaluator integration, latest PLAN_B, probability contract and reporting instructions first. Same [night plan](NIGHT_20261218.md). No live sportsbook request, forecast reconstruction or completed finals review.

## Objective and recovered originals

Determine whether original2026 postseason research forecasts retain exact model identities, source prices and timing receipts. Recover run20261218T200049Z_e77ffa13 from [its original Drive folder](https://drive.google.com/drive/folders/1en9QOaMPdi9kZdpkDNAGytJ_pJJpqFBZ), documented by the adjacent refresh handoff. Recover its linked capture20261218T200055Z_435e51 from [the original capture folder](https://drive.google.com/drive/folders/1pkYYVVwlFeOwboeLALch_XArEtlu49bj). No prior historical forecast was regenerated.

The [manifest](evidence/20261219_postseason_receipts/manifest.json) records21 selected original files and IDs/hashes. Fifteen selected forecast-source/output files match the run receipt's digests. Quote CSV matches declared quotes_sha256. Native response body SHA256546a7954c2e32dd47955a6d65b1467d1170e16289c8cf958ed92c23c8487a9b4 matches its source receipt and113744-byte count. Run receipt SHA25641d4cd9a0b8c07e5ba209bfee39c979ac69a75bd73cffb417a50c37bab4c72da.

Scope is R13_2026_BOWL_RESEARCH_V1, not the separately fitted historical candidate. Distinct recorded identities are Champion V2, Continuous v1, Shadow v3, existing shared ML and existing OU research. All420 rows retain production=NO. Do not pool them with NCAAFB_BOWLS_SRS_PFPA_20261218_R1's119 historical holdout games. Account reports and combined presentation exports were excluded from recovery. Cash fields in the all-row schema are not evaluated or exported by this audit.

## Population and coverage

| Layer | Count |
|---|---:|
| Board matchups listed |42 |
| Confirmed physical games |35 |
| Pending-opponent listings |7 |
| Model/side rows |420 |
| Confirmed /pending rows |350 /70 |
| Offered model rows /native unique quote IDs |418 /250 |
| Not-offered rows |2 |
| Probability vectors |71 |
| Evaluated without probability |276 |
| Unscored |73 |

All original rows remain in coverage, including negative EV, Pass, unsupported and pending opponents. Do not count model/side duplicates as independent games. The71 vectors comprise70 Shadow spread sides (35 paired games) and one existing OU research side on a game already in that population. No Champion, Continuous or ML probabilities are filled. Their missing/selective states remain intact. Supported starts span December19,2026,01:00UTC to January3,2027,00:30UTC. All are later than the recorded scoring timestamp.

The raw seasonal scoreboard summary contains47 postseason entries with42 scheduled,4 final and1 in progress at its original observation. These are source coverage states only. No new finals verification or current scoreboard refresh was performed.

## Native quote and forecast checks

All418 offered model rows join exactly to raw event, market, outcome and price IDs from attempt0001. American prices (including native EVEN=+100), handicap, Game period, side and market class match. Each native event is pregame in the original response. The same underlying quote may support multiple model rows, hence250 unique native quote IDs.

All71 probability vectors are finite in[0,1], sum to1, have confirmed identities and match the retained ESPN scheduled start. Verify recorded snapshot<=received<=scored<scheduled start. A scheduled start remains event timing, not capture evidence.

| Clock, December18 UTC | Original value |
|---|---|
| HTTP Date |20:01:00 |
| CDN Age |176 seconds |
| Derived source snapshot |19:58:04 |
| Local response received |20:00:55.839215 |
| Selection |20:00:58.742879 |
| Model scored |20:01:02.824567 |

HTTP Date minus Age exactly reproduces the declared snapshot. Server Date is4.160785 seconds ahead of local receipt. Preserve both clocks; do not infer subsecond synchronization. The capture's other variants span31 seconds, while all420 selected model rows cite attempt0001 and the19:58:04 snapshot.

Drive metadata reports original creation times20:01:00.618 for features.csv,20:01:02.958 for all.csv and20:01:05.219 for run_receipt.json, preceding the retained supported kickoffs. This corroborates the recorded archive sequence. Provider creation/modified metadata is not an immutable revision history or proof of every upstream as-of assertion.

## Feature and domain limitations

The exact model-only R13 digest is01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247. The input receipt declares cutoffDecember15,22:18:26UTC, source observationDecember18,20:00:50.384593UTC, retrospective=true and explicit later-capture status. The forecast file demonstrates a later research execution before its target starts, but this audit does not convert the earlier declared cutoff into independently proven feature availability. Original historical training chronology remains unresolved. The original application labels postseason extrapolation research-only; do not transfer production authority.

Published SP+ source status is UNVERIFIED. It is not used as a validated comparison here. This provenance audit checks saved vectors and source identities, without rerunning the engine or calculating new EV/Kelly. Any later outcome evaluation must retain these exact prices, eligibility, clocks and release/domain labels.

## Paper record independence

The saved paper settlement file has6 rows from origin postseason_research_20261215_v4, representing opposite spread sides of3 games. Three WIN/three LOSS row labels do not establish six independent forecasts or actual wagers. No performance metric, cash P&L or return is calculated from these unauthenticated origin links.

The [original Dec15 origin folder](https://drive.google.com/drive/folders/1mR3A8sJsg-mzgFDFbTOf1G9qxcH6Ssii) was located and its eight file names/IDs inventoried. Its receipt and all_model_rows.csv remain to be checked against the six links. Thus the next task is concrete source authentication, rather than assuming the origin is missing.

## Validation and decisions

Five focused tests passed: EVEN/invalid odds, probability mass, original coverage, changed forecast and changed raw capture. Complete audit output replay was byte-identical. [Result](evidence/20261219_postseason_receipts/result.json), [script](evidence/20261219_postseason_receipts/forecast_receipt_audit.py), [tests](evidence/20261219_postseason_receipts/test_forecast_receipt_audit.py). Standard library only. Restore manifest-listed selected originals into forecast/ and capture/ and run python3 forecast_receipt_audit.py forecast capture, then python3 -m unittest -v test_forecast_receipt_audit. Keep original raw files private, preserving their hashes.

This completes N18-3a source/clock/coverage inspection. It adds71 preserved recorded-pregame vectors over35 games as an archive inventory. It admits zero new independently qualified prospective or performance games. That qualification remains distinct from successful native capture reconciliation. No promotion or modeldata import, probability fills, operational tier/eligibility/sizing change, wagers, cash metrics or price-based return inference.

Full Plan B remains B1 segmentation Partial, B2 spread Partial, B3 moneyline Partial, B4 totals Partial, B5 validation Partial, B6 portfolio/sizing Pending, B7 promotion Pending, B8 probability coverage/eligibility Partial. N18-1/N18-2a–g completed bounded retrospective checks remain prior evidence. Timing, four provider crosswalks, distinct Challenger2 and original R47 ledger/receipt remain separate blockers.

Next N18-3b. Authenticate the original Dec15 v4 receipt and six paper-side links, with one physical-game count per event and exact original forecast clock/line/price. Determine which source clocks are independently supported and report any missing capture/dependency bytes. Do not infer actual wagers or grade new cash returns. At the night close reconcile all completed items once under the December18 plan.
