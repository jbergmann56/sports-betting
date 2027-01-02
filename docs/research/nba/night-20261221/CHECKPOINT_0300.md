# 03:00 checkpoint — night beginning December21, 2026

Recorded December22 at03:02 America/Chicago. NightID20261221; PLAN unchanged. Resumed verified5bb2ebe6db0b1e4cf57e2422f2383d5f66f0a6e3. Both previous-head CI checks passed. Protocol committed before sensitivity calculation atf77958e29bfc53bf5e86ad2dbb0f84719c98db70. Existing draftPR60/research/nba-oos-metadata-20261208.

## Objective, hypothesis, baseline and method

N21-03 tests whether December14 R3/R4 error rankings survive removing any single game from the fixed eleven-game cohort. Reproduce the complete02:00 baseline exactly, then evaluate all11 leave-one-game-out subsets of10 with equal game weights and no refitting. These overlapping subsets are diagnostics; they are not110 independent games or new selected validation populations. The primary result retains every original game.

Measure R3-minus-R4 marginMAE/RMSE and structuralML Brier/logloss. Negative deltas favorR3, positive favorR4. Also reconcile sums of per-game absolute error, squared error, Brier and logloss differences to full mean differences. Bias remains prediction minus actual. Full-cohort neutral controls remain0home margin and0.5home-win probability. No date-deletion result is estimable because the cohort has one date.

## Exact sources, date range and coverage

All11 December14 games retained, zero outcome exclusions, zero aliases.22model-game pairs,66structural forecast values and616distinct features were independently reproduced earlier. Three repeated market rows per game are collapsed after equality checks; the physical game is the unit.

Pinned GitHub manifests:
- DEC14_SOURCE_2200.json SHA25670b85f6b0c9e09a14acbd08a956bcd1f65eff03a7b5c11f7b1cf2dced2ad7d95.
- DEC14_OUTCOMES_0100.json SHA2563375c742e2d2b1a41b38cab85f04929b8ab615f710029f41066b60f978a7e7be.
- DEC14_COMPARISON_0200.json SHA2567402082c20892438c4108f9b527e44929dd62bb2a1205f496fe013554a82c372.

Original Drive run20261214T130253Z/slates/2026-12-14:
forecasts_r3.csv ID1f1lxARF71-Jn0ixv3dS17G_F8ofnGacY SHA2565a641ad60a404c3f9a51a1b18cdf929b11c5fb323def7e59e105b3d4c7b3a032;
forecasts.csv ID13NqF9sg9_mKdh8tv1EFWYPxiku_TdBQE SHA256753e84e3dc691c172debfbe668344f69300ebf90ed0e8640a63803f62f1307cd;
features_r3.csv ID1mT67R-GrPIqc0T44W5nssVG_Y7wQ-Zmk SHA256c3ea4222a964084c17491b73d53f9fbadd472eac4104103ba4f67204483c3941.

Private model snapshot recovered from December15 backup previously, SHA2560e903234109cf8f44f04fcbdde4b5b7b720ba1483b3c1e18c2a29735e742dc0f. Exact local snapshot still present this run; no recovery needed after workspace maintenance. Exact dependency and all three manifest contents checked against GitHub. Read-only/query_only official_game_results/espn_result_captures only. No account queries, DB changes or fresh web fetch.

Retained ESPN December14 response SHA2565c5ba953bcf67df83c39ccd58d854844c045a874b6b39325a946963b794e65f5,261318bytes,retrieved2026-12-15T13:00:02.989573Z. URL https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261214. Every final/receipt/source/start/date check re-executed through pinned evaluator before sensitivity.

## Model identity and chronology

NBA_R3_20261029 versus NBA_R4_V27_20261030; NBA_V3_FULL_MARKET_20261122 not evaluated. Original producing commit32fcbd0a2783e46eb5bcb0baad3761b6e6581e00. History10594 games2018-10-16–2026-12-13; selected teams23–26 current-season prior games. Quote snapshot2026-12-14T13:02:37Z, received13:02:51.162801Z, R4 frozen13:02:58.077092Z, R3 frozen13:03:02.249628Z, before all selected starts. Original run finish equals start. R3 recorded SCORED_UNCERTIFIED and wrapper UNVALIDATED_GENERALIZED_WRAPPER. Original fit/selection and clock/input-availability gates unresolved.

## Baseline carried forward, no new primary metrics

Full11games R3/R4 marginMAE10.745265535/10.856089238,RMSE13.748373590/13.871781465,marginbias-5.723024679/-5.400989162. Totals identical:MAE14.779929744,RMSE19.248681713,bias-7.904803202. ML Brier0.196603472/0.224207528,logloss0.577353494/0.634897834. Neutral marginMAE12.545454545,RMSE16.056717654;ML Brier0.25,logloss0.693147181. R4 has lower individual absolute-margin error in7games,R3 in4. Seven home wins.

## New sensitivity findings

| Metric | Full11 R3-minus-R4 | Minimum deletion delta | Maximum deletion delta | R3 lower / R4 lower |
|---|---|---|---|---|
| MarginMAE |-0.110823703|-0.518726905|+0.267208364|8 / 3|
| MarginRMSE |-0.123407875|-0.601696352|+0.245829940|9 / 2|
| ML Brier |-0.027604057|-0.032628868|-0.017738436|11 / 0|
| ML logloss |-0.057544340|-0.070371695|-0.034825843|11 / 0|

Each deletion subset has10games,11comparisons total, no ties within1e-12. R3 margin advantage reverses under3MAE deletions and2RMSE deletions. Its ML loss advantage survives every single-game deletion. Totals remain equal per game and therefore for all subsets.

MAE reversal omitted candidate hashes:
152eada2d21f3d22f9be39f4dc5c69b1edfaefaf3c2bd7bf8260b16fae2a9fe6;
1eb24693cf5419531805086d44e4bca638b57185e913850f199459374cdeeb99;
7470b707febac015b44a614713ea1da004b1d4eedaf83b25189efd3da53e6883.
The latter two also reverseRMSE. All omitted-game metric values are retained in the aggregate manifest.

Net paired absolute-error difference totals-1.219060732points across11games. Largest absolute single-game contribution is+3.968208322points (favoringR4) for opaque93a24bce7ad0d9cbaa4be1ba529db41740b264697c1cc915de90376f74ce8cf9. Net squared-error difference is-37.493990958; largest absolute contribution+123.822706917 foropaquea2def59ef1a77e1184c272b7ffbaa471c32b685a38efe680bb07f40937ca79b6. Opposing contributions are larger than net differences, showing cancellation.

Net paired Brier difference-0.303644623; largest absolute contribution-0.126260261. Net logloss difference-0.632987739; largest absolute contribution-0.284729313. Both largestML contributions come fromopaque7470b707febac015b44a614713ea1da004b1d4eedaf83b25189efd3da53e6883. Removing that game still leavesR3 lower Brier by0.017738436 and lower logloss by0.034825843. Thus no single game alone explains the sign of the ML ranking in this cohort.

## Interpretation, uncertainty and decision

Research-only conclusion: the small full-cohort margin edge is sensitive to game composition; the ML ranking is stable to this bounded perturbation. This does not establish cross-date stability, fitted calibration or a general model winner. EarlierNovember17 favoredR4 onRMSE/ML losses and earlierDecember28 had mixed ML rankings. Keep those cohorts separate; no pooling.

No new evaluation identities or reconstructed values added. Across prior disjoint cohorts56retrospective games,3136features and336forecasts remain the same totals; certified untouchedOOS0. Overlapping deletion subsets are counted once as11diagnostic comparisons, not new games. Date sensitivity, confidence intervals, significance, prospective validation, fitted calibration, returns, portfolio/Kelly and actual cashP&L unavailable/notestimated. Original selection/fit provenance and historical input/clock authentication still constrain interpretation.

## Tests, artifacts and reproduction

Script scripts/research/nba_dec14_sensitivity.py SHA2568f197594f3876186ccce6393e9d236802725fdef24703d9b7c8323622f00dd3e, commit72fca5896655ff6bc4ab8440adadc925bd2f531f. Uses previously audited paired-loss/deletion arithmetic adapted to single-date data and pinned December14 evaluator SHA256f7df8651aeb80978f86784d060baca1a6dbc6295c9f3a1054583d6d867d19d02.
Aggregate DEC14_SENSITIVITY_0300.json SHA256de0a33d108c23b248271e64fc9772fa4f1c276873ee2826763bff0ed900b7ff0, commit0a0ee4d0a9ee60a26ac750acc1cb4db197565dde.

Full baseline exactly reproduced, deterministic repeat passed,4analytic sensitivity fixtures and5negative guards passed. Four additive loss reconciliations passed with maximum mean residual1.3322676295501878e-15. Guard tests cover insufficient games, duplicate/malformed keys, nonfinite loss and altered baseline. Database unchanged. Inherited evaluator reruns source/dependency/coverage checks and16 independent primary-metric crosschecks.

Reproduce with validate(database,files,source_raw,coverage_raw,baseline_raw) in scripts.research.nba_dec14_sensitivity. files is the same three-file byte map used at02:00. Manifests are exact pinned research JSON; database private exact snapshot. JSON serialize sort_keys=True,indent=2,final newline. No CLI/runner or raw-data publication. Public readback/path comparison and new-head CI checked after publication separately from local tests.

## Full plan, blockers and next task

N21-01 bounded original-source admission complete; fullOOS pending.
N21-02 all11 feature/forecast reconstruction complete.
N21-03 official finals, retrospective comparison and game-deletion sensitivity complete.
N21-04 next priority: inspect recorded unresolved33of47 Nov6–11 bridge identities and exact evidence requirements, then attempt a bounded corroboration from retained official receipts without changing historical model inputs. If unavailable, document the named missing receipt/identity and advance another independently eligible provenance/early-season check.
N21-05 reconcile all verified work at06:00December22. Verified slots22:00,23:00,00:00,01:00,02:00,03:00; no missing slot identified. Same opening plan across midnight.

Formal39-task PlanB remains MOD-01 in progress;FEAT-01 partial;EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09 pending. No formal task declared complete by these subgates. Exact blockers remain final-fit/selection record tied to frozen coefficients,33bridge corroborations,historical clock/input availability and representative real zero-day/first10coverage. No user input required now.

No promotion/merge or change to PlanA scoring,frozenR3/R4/V3,roles,tiers,sizing or original authority. Public edits onlydocs/research andscripts/research; raw/private/account bytes stay outside Git. Standing detailed user-facing reporting remains in canonical docs/engineering-policy.md.
