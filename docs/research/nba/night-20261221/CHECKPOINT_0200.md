# 02:00 checkpoint — night beginning December21, 2026

Recorded December22 at02:07 America/Chicago. NightID20261221; PLAN unchanged. Resume verified7e7c704e451feba915be521833ed843f509856fd. Both previous-head Research path guard and Verify repository contracts passed. Comparison protocol committed before metric computation at1c96d4faf1d3012407347bfea1df16ec9d827cf3. DraftPR60/research/nba-oos-metadata-20261208.

## Objective, hypothesis and method

N21-03 compares original frozen R3/R4 forecasts against verified official finals on the fixed eleven December14 games. Hypothesis is that R3 and R4 have different paired error behavior on this independently reconstructed candidate cohort. Primary metric marginMAE; secondary marginRMSE/bias, totalMAE/RMSE/bias, structural home-win Brier/logloss. Equal weight per physical game. Bias=prediction minus realized value. Natural log loss without clipping. Neutral controls predict0 home margin and0.5home-win probability. No total neutral control was specified.

Original33 forecast rows per model collapse to11 identities only after confirming the three market rows share identical structural forecast values. Pairing is exact on date/home/away and the already admitted official event ID. All11 included,0excluded,0alias exceptions. No fitting, imputation, parameter changes, calibration adjustment, significance test, data-driven subgroup selection or cross-cohort pooling.

## Exact sources, dates and population

Fixed source manifest DEC14_SOURCE_2200.json SHA25670b85f6b0c9e09a14acbd08a956bcd1f65eff03a7b5c11f7b1cf2dced2ad7d95. Coverage manifest DEC14_OUTCOMES_0100.json SHA2563375c742e2d2b1a41b38cab85f04929b8ab615f710029f41066b60f978a7e7be. Exact source and helper bytes checked against GitHub.

Original Drive run20261214T130253Z/slates/2026-12-14, folder1E2YcfFVuXstr0TtVoJdiezZRfmxT7T6f:
- forecasts_r3.csv ID1f1lxARF71-Jn0ixv3dS17G_F8ofnGacY, SHA2565a641ad60a404c3f9a51a1b18cdf929b11c5fb323def7e59e105b3d4c7b3a032.
- forecasts.csv ID13NqF9sg9_mKdh8tv1EFWYPxiku_TdBQE, SHA256753e84e3dc691c172debfbe668344f69300ebf90ed0e8640a63803f62f1307cd.
- features_r3.csv ID1mT67R-GrPIqc0T44W5nssVG_Y7wQ-Zmk, SHA256c3ea4222a964084c17491b73d53f9fbadd472eac4104103ba4f67204483c3941.

Private December15 backup gambling.sqlite.xz ID1dLBO7tecsyMvcvbOZM8fcxBTW3_z-1aP, compressed39131672bytes SHA25619cc0553af80526d6eca7c9ab7c660ed9bd03c09c49039481ac06a53d77d677f. Private decoded snapshot250294272bytes SHA2560e903234109cf8f44f04fcbdde4b5b7b720ba1483b3c1e18c2a29735e742dc0f. Missing local snapshot recovered from this exact known source and checked against the previously verified pins; no new source substitution.

Original ESPN scoreboard response requested2026-12-14,261318bytes, SHA2565c5ba953bcf67df83c39ccd58d854844c045a874b6b39325a946963b794e65f5, originally retrieved2026-12-15T13:00:02.989573Z. URL https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261214. No new web fetch. Re-ran all11 receipt admission checks before metric evaluation. Only model/results tables queried with read-only URI and query_only; no account queries or writes.

Population is one regular-season date, eleven paired games, seven home wins. History10594 rows2018-10-16–2026-12-13, selected teams23–26 prior current-season games. No late/current outcome substituted into features.

## Releases, feature and quote cutoffs

Protected NBA_R3_20261029 and NBA_R4_V27_20261030; NBA_V3_FULL_MARKET_20261122 not evaluated. Original model-producing commit32fcbd0a2783e46eb5bcb0baad3761b6e6581e00. Quote snapshot2026-12-14T13:02:37Z, received13:02:51.162801Z, run start13:02:53.764276Z. R4 frozen13:02:58.077092Z, R3 frozen13:03:02.249628Z, before all selected starts. History throughDecember13. Original shared coefficient SHA256df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771. Previous gates independently reproduced66 forecasts and616 features, exact feature residual0.

R3 recorded SCORED_UNCERTIFIED, wrapper UNVALIDATED_GENERALIZED_WRAPPER. Recorded run finish equals start; historical input-availability/clock authentication and original final-fit/selection provenance remain unresolved. Classify these results as retrospective, uncertifiedOOS.

## New numerical findings

| Metric, n11 | R3 | R4 | R3 minus R4 | Neutral control |
|---|---|---|---|---|
| MarginMAE |10.745265535|10.856089238|-0.110823703|12.545454545|
| MarginRMSE |13.748373590|13.871781465|-0.123407875|16.056717654|
| Marginbias | -5.723024679|-5.400989162|-0.322035517|not specified|
| TotalMAE |14.779929744|14.779929744|0|not specified|
| TotalRMSE |19.248681713|19.248681713|0|not specified|
| Totalbias |-7.904803202|-7.904803202|0|not specified|
| StructuralML Brier |0.196603472|0.224207528|-0.027604057|0.25|
| StructuralML logloss |0.577353494|0.634897834|-0.057544340|0.693147181|

R3 lower aggregate marginMAE/RMSE and ML losses on this date. R4 has lower absolute margin error in7games; R3 in4, ties0. Larger errors therefore matter to the aggregate ranking; do not infer a consistent per-game advantage. Both models have negative home-margin bias and identical negative total bias on this date. Both improve on the specified neutral controls. This is descriptive evidence from eleven selected games, not a promotion criterion.

Comparison with earlier distinct cohorts remains qualitative and unpooled:
- November22–23 n17: R3/R4marginMAE7.843268/8.328054,RMSE11.076992/10.419073,Brier0.231197/0.214647,logloss0.644948/0.609856.
- December8–13 n28: marginMAE13.583007/13.631843,RMSE16.898746/16.891659,Brier0.272226/0.272618,logloss0.755830/0.754517.
The R3/R4 ranking varies by metric and cohort. December14 favorsR3 on all four listed comparative error/loss measures; earlierNovember favorsR4 onRMSE andML losses. EarlierDecember ML ranking is mixed. These observations do not establish a general model winner.

## Change, uncertainty and decision

Previous checkpoint had11 eligible final joins and0new accuracy evaluations. This iteration adds11 retrospective evaluated identities. Across the three disjoint cohorts56 unique game identities now have reconstructed features/forecasts and retrospective metrics, while3136 feature values and336 forecast values remain the same verified reconstruction totals. Do not count repeated market rows or hourly reruns as new games. No pooled metric computed. Certified untouchedOOS remains0; prospective and actual cash evidence unchanged/unavailable here.

Small single-date sample, selected retained captures, possible original selection overlap and unresolved chronology limit inference. No confidence intervals, significance, fitted calibration, return metrics, portfolio/Kelly or actual cashP&L computed. Brier/logloss are raw structural forecast scoring rules, not proof of calibrated wagering probabilities. Next safe step is game-deletion sensitivity on this fixed cohort before any broader recommendation.

## Tests, artifacts and reproduction

Script scripts/research/nba_dec14_retrospective.py SHA256f7df8651aeb80978f86784d060baca1a6dbc6295c9f3a1054583d6d867d19d02, commit281551fad43a9ff0cbdd120ff20cafcb20ff0937.
Aggregate DEC14_COMPARISON_0200.json SHA2567402082c20892438c4108f9b527e44929dd62bb2a1205f496fe013554a82c372, commit977f87db69a6ccfb686b1c36b6ea0e2a8b4a1dce.

Deterministic repeated full evaluation passed. Eight analytic loss checks,15negative rejections and16 independent direct metric aggregation checks passed. Guard tests include invalid probability boundaries/NaN/infinity/out-of-range, nonfinite margin/total, changed source/coverage manifests and each input, missing market row and unequal repeated structural forecasts. Database SHA unchanged. Research dependencies match pinned GitHub files. Original model outputs and original raw evidence were not modified.

Reproduce by calling validate(database_path,files,source_raw,coverage_raw) in scripts.research.nba_dec14_retrospective. files maps exactly features_r3.csv,forecasts_r3.csv,forecasts.csv to original bytes. Source/coverage raw bytes are the two pinned research manifests. JSON serialize sort_keys=True,indent=2,final newline. All input/dependency hash checks and receipt verification execute before metrics. No CLI, network capture or DB write. Exact public readback, path diff and new-head CI checked after publication separately.

## Full plan and next task

N21-01 bounded source admission complete; fullOOS remains pending.
N21-02 all11 December14 feature/forecast reconstruction complete.
N21-03 all11 official finals and paired retrospective comparison complete; sensitivity validation next.
N21-04 remaining provenance/coverage conditions pending.
N21-05 whole-night reconciliation pending06:00December22. Verified slots22:00,23:00,00:00,01:00,02:00; no missing slot identified. Plan unchanged.

Formal39task PlanB remains MOD-01 in progress,FEAT-01 partial;EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09 pending. Formal tasks are not marked complete by bounded subgate progress.
Blockers remain original final-fit/selection record,33remaining Nov6–11 bridge corroborations,historical clock/input availability and representative real zero-day/first10coverage. No user input needed for the next sensitivity test.

Decision is research-only; no promotion or merge. FrozenR3/R4/V3,PlanA scoring,roles,tiers,sizing and original authority preserved. Only docs/research andscripts/research changed. Raw/private/accountdata stay outside Git. Standing detailed reporting already preserved in canonical docs/engineering-policy.md.
