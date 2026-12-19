# Paper origin authentication and night close

December19,2026,06:00 Central. Night beginning December18. N18-3b and closing reconciliation, parent `72ab18471a087579c5fad31959cc1fb4c44011dd`. Read evaluator integration, live PLAN_B, probability contract and reporting instructions first. [Opening plan](NIGHT_20261218.md) remained in effect across midnight.

## Final analysis objective and inputs

Test whether six saved paper-side records match original Dec15 forecasts and native quotes, with pre-kickoff generation times. This is link/provenance validation; no paper-return or cash metric is calculated.

Recover [postseason_research_20261215_v4](https://drive.google.com/drive/folders/1mR3A8sJsg-mzgFDFbTOf1G9qxcH6Ssii) and its [original capture](https://drive.google.com/drive/folders/1GRl4dDSMcOapjOyoTFbOW7EWKISUbzr2). [Manifest](evidence/20261219_paper_origin/manifest.json) retains ten selected source file IDs/hashes and archive metadata. Verify original all_model_rows.csv, features.csv and model_compatibility_schedule.csv against their receipt hashes. The actual-phase schedule declared by hash456f8dfae41886df54a564dcc1119ef291bd20af220daf17e7f0f8c1393ea580 is not among this origin folder's eight files; its raw final-source dependencies remain a recovery target. Do not substitute the compatibility schedule for that original actual-phase artifact.

The original archive contains480 rows over48 listings, with97 unconditional scored rows, production=NO and R13 model archive01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247. Only six paper links from the later hash-verified paper_settlements.csv are in this audit's target. They are the two Shadow spread sides for three distinct events, not a selected positive-EV cohort. The original first Kennesaw State–Tulsa target is outside these three links and its scoring was after its kickoff; do not make an all48-game pregame claim.

## Exact reconciliation

All six sides match event, release, market, side, native price ID, line, odds, probability, push mass, EV and Kelly fields. Blank fields match only blanks, not zero.42 compared value fields match across six rows. Source response SHA256 b68811d2556d697c229ba6c73b4bf2984840fe42330027cfb086d68e6fbadc8b matches its capture receipt.

Native HTTP Date December15,22:23:21UTC minus295 seconds of CDN Age gives22:18:26UTC. Local receipt is22:23:21.741861UTC. Original generation is22:45:02.786839UTC. Source rows retain full market/outcome/price identifiers and both spread sides. All six linked native markets are pregame Game-period spreads. Every pair has opposite lines, equal push mass and win+push+opposite-win=1.

| Physical game | Original away line | Retained start UTC |
|---|---:|---|
| North Texas at Buffalo |−13.5 |Dec16,02:00 |
| Fresno State at South Alabama |−4 |Dec17,00:30 |
| Connecticut at Florida Atlantic |−2 |Dec18,16:00 |

Original generation precedes all three retained starts. Drive original creation metadata is22:45:04.754 for all_model_rows.csv and22:45:05.218 for run_receipt.json, corroborating the archive sequence. This metadata is not immutable historical revision evidence.

The feature receipt declares cutoffDec15,22:18:26UTC and source_observedDec15,22:45:02.786839UTC with retrospective=true. The original analysis report explicitly calls it a retrospective as-of reconstruction and documents an authorized research-only legacy regular-season-to-postseason input transform. It does not certify contemporaneous possession at the earlier declared cutoff. Historical training availability remains unresolved. Preserve these facts with the pre-start recorded generation evidence. Do not automatically upgrade the three records to independently validated prospective performance.

[Result](evidence/20261219_paper_origin/result.json) records the six links, three physical games, exact clocks and source hashes. Five focused tests pass for missing-value preservation, complementary side coverage, original links, changed origin and changed raw body. Complete JSON replay is byte-identical. [Audit](evidence/20261219_paper_origin/paper_origin_audit.py), [tests](evidence/20261219_paper_origin/test_paper_origin_audit.py), standard library only. Restore original origin/ and origin_capture/ files plus later forecast/run_receipt.json and paper_settlements.csv, then run python3 paper_origin_audit.py origin origin_capture forecast and python3 -m unittest -v test_paper_origin_audit.

This completes N18-3b origin-link authentication in the bounded six-row scope. Zero new performance/prospective admissions, fits, reconstructed forecasts, wagers, modeldata imports or cash calculations. Original probability estimation and eligibility remain distinct.

## Overnight summary

Opening priorities were source recovery, independent eligible validation, new pregame evidence and synchronized reporting. All eight earlier checkpoints completed with their corresponding verified GitHub commits; the closing work is recorded here. No missing or failed checkpoint is identified in this night. Closing readback/check results are reported after publication in the accompanying run report.

| Opening item | Once-counted verified outcome | Remaining |
|---|---|---|
| N18-1 Original postseason recovery | Exact archive, parameters,274 training/119 holdout rows, schedules and receipts recovered | Original timing proof remains |
| N18-2 Independent validation | Source-feature393 rows reproduced from160 approved responses;119 holdout outcomes/predictions reproduced; calibration,site,composition,ranking and point-error diagnostics complete | Broader independent/prospective validation |
| N18-3 New pregame/archive evidence | Dec18 run71 vectors/35 games and native capture lineage recovered; Dec15 six paper-side origins authenticated as3 games | Raw Dec15 actual-phase schedule/final-source chain and timing qualification |
| N18-4 Reporting and synchronization | Plan recorded before analysis; evidence,code,tests and plan updates per checkpoint | Final readback/check result in run report |

The393 reconstructed feature rows include274 training observations and119 historical holdout games. All later slices reuse those119. They are not additional independent samples. Dec18's35 recorded-pregame archive games and Dec15's3 paper games are distinct inventories and are not pooled into that holdout. Prior130 verified regular-season finals and111 paired regular-season games preceded this night and are not counted as new work.

### Most important model findings

Historical119-game candidate versus original baselines:
- Margin MAE13.1868 vs13.5321, improvement.3452 points.
- Total MAE14.0693 vs13.8962, deterioration.1731 points.
- Away-win Brier.243390 vs.244856, improvement.001467.

All original equal-season loss ranges include zero. Candidate expected55.64 away wins, observed46. Its pooled calibration gap+8.10pp has conditional interval[−.64,+16.69]. The high band went6/16 vs10.61 expected; these are exploratory cells.

The small win Brier advantage comes from11 non-neutral games;108 neutral games score worse (.251525 candidate/.245449 baseline). Changed site mix accounts for only−.432pp of the−8.790pp observed training-to-holdout away-win decline at the point estimates, with broad intervals. On neutral games, candidate AUC.543470 [.432916,.651887] barely exceeds SRS.541682; paired gain+.001789 [−.003220,+.007156]. Its ranking gain reverses when2025 is omitted.

The margin candidate improves neutral MAE by.642 points but worsens non-neutral MAE by2.566. Neutral improvement reverses in2025. The total candidate worsens in both site groups. Retain the decision against replacing PFPA totals and require additional independent margin/win evidence. No promotion or new calibration/eligibility/sizing rule follows.

### Tests and evidence

| Checkpoint | Focused test methods passed | Commit |
|---|---:|---|
| Opening recovery/outcomes |3 |c2c960112a507d9028eb11c04a110f128fb08f9b |
| Source/feature reproduction |4 |21aa4dca8e0322a26d1b5f310c2b373a49cba55d |
| Calibration uncertainty |5 |656b17f28a0e5648bf562f37d32df8ea0c77ce39 |
| Site composition |6 |d7df9f9352e93691f00e9221365707c3d0156818 |
| Training/holdout mix |6 |0694a247683bf07071bcb41011112ecfe885602a |
| Neutral ranks |6 |7f2c3faf2247fac377d77a7ca0c6c2846ad6c693 |
| Point residuals |5 |5385ae91c59d651f2f295720d045f28706f62313 |
| Dec18 receipts |5 |72ab18471a087579c5fad31959cc1fb4c44011dd |
| Closing paper-origin audit |5 |This checkpoint |
| Total distinct reported test methods |45 |No full application-suite claim |

Complete artifact replays were deterministic within each checkpoint. Each earlier change set passed GitHub readback; GitHub returned zero workflow runs/status contexts. These empty check lists are not a CI pass. PR26 stays closed and unmerged. No promotion or production changes.

### Current full plan and carry-forward

B1 segmentation Partial; B2 spread Partial; B3 moneyline Partial; B4 totals Partial; B5 validation Partial; B6 portfolio/sizing Pending; B7 promotion Pending; B8 probability coverage/eligibility Partial. All night items above are complete in their bounded scopes. Independent prospective qualification remains open, with no new qualified admissions.

Exact carry-forward priority is recovering the Dec15 actual-phase schedule (456f8d…580) and raw final-source receipt chain, then checking whether independently captured timestamps can support the preserved forecast inputs. Continue new pregame packet screening, without live sportsbook retrieval or rebuilding historical forecasts. Other unresolved dependencies include four provider crosswalks, distinct Challenger2 and original R47 ledger/input/run receipt. No immediate additional user authority is needed for the next read-only recovery.

Market EV/ROI validation, calibrated Kelly, actual cash P&L and modeldata import remain unavailable. Preserve original models, tiers, eligibility, sizing and operational authority. The broader recurring Plan B research remains unfinished; keep its continuation active.
