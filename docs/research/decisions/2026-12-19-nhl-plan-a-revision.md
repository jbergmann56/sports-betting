# December 18 night | Plan A A3, December 19 05:00 CST (11:00 UTC)

Follow the [04:00 decision](2026-12-19-nhl-plan-a-influence.md). Test whether later December 12 forecasts reduce three-state Brier and log loss relative to each model's earlier forecast. Before scoring, require identical game, scheduled start, market, side, line and release. Compare each challenger with Day-0 within each version. Use one away or Over vector per game, fixed NHL finals and no price filter. Check mean predicted vs observed, changes above 1e-12, and leave-one-game-out stability. Treat a decrease in both losses as a descriptive improvement only. One slate cannot establish temporal generalization. No new games, model tuning, price validation or authority changes.

## A3 result | December 19 05:00 CST

[Locked input](../results/2026-12-19-nhl-plan-a-market-calibration.json) SHA256 85cf11e5a5684d6dd90e37e0ce556cf58bea087bf0cb397121f4e007d9adcd16. NHL final manifest e4d527d80ce320e4ba74f01aad265134198f2aa90e2a39fce3e640d704498745. Use December 12 games 0514–0526 only. No new games added to the 21-game research population.

| Archive | SHA256 | Start UTC | Minutes to first scheduled game |
|---|---|---|---:|
| NHL_RUN_EVIDENCE_2026-12-11_12.zip | edb3865a060a70d07014c72c202ee927b99c6367f91d133ff1b7104b71574de1 | Dec 11 19:30:57 | 1349.04 |
| NHL_RUN_EVIDENCE_2026-12-12_UPDATED.zip | 0c453375630f7493179b942963522fc60e3ead68fe9b28a8c77dd635db23e5ba | Dec 12 17:42:23 | 17.61 |

Both use Dec 12 exclusive features. Latest team histories across the two slates were Dec 10 and 11 respectively. These are offline run starts. Issue times and source quote capture times lack independent verification. Saved user-pasted Bovada input is SAVED_INPUT_UNVERIFIED. Exclude new FLA at DET and VAN at LAK, plus totals PIT at TBL (6.5 to 6) and EDM at OTT (6 to 5.5). Exclude GS, external comparators and unsupported V15 ML/PL. No price, exposure or return analysis.

Day-0 NHL-{ML,PL,OU}-DAY0-V1-2026-10-25, Week 8 Legacy SegmentChampion (research), V15 NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22. Same 11 games, 31 market contracts, 71 paired model forecasts. Three-way Brier sum and natural log loss, later minus earlier. Negative favors later.

| Model | Changed / paired | Brier | Log loss | Omit-one Brier delta range |
|---|---:|---|---|---|
| ML Day-0 Champion | 9/11 | 0.452007 → 0.434294 (-0.017713) | 0.643554 → 0.624917 (-0.018636) | -0.022190 to -0.013731 |
| ML Week 8 Structural | 9/11 | 0.447446 → 0.420725 (-0.026721) | 0.638356 → 0.609965 (-0.028390) | -0.032091 to -0.018946 |
| OU Day-0 Champion | 7/9 | 0.484159 → 0.482595 (-0.001564) | 0.699401 → 0.697489 (-0.001912) | -0.006274 to 0.004519 |
| OU V15 Conditional Count | 7/9 | 0.461601 → 0.460968 (-0.000633) | 0.693778 → 0.693114 (-0.000664) | -0.001941 to 0.001458 |
| OU Week 8 Structural | 7/9 | 0.507533 → 0.505516 (-0.002017) | 0.744511 → 0.742512 (-0.001999) | -0.006500 to 0.003406 |
| PL Day-0 Champion | 9/11 | 0.493677 → 0.483945 (-0.009733) | 0.687175 → 0.676648 (-0.010527) | -0.013514 to -0.007856 |
| PL Week 8 Structural | 9/11 | 0.487989 → 0.474960 (-0.013029) | 0.682470 → 0.668617 (-0.013853) | -0.015987 to -0.011384 |

The later Week 8 minus Day-0 Brier differences are −.013568 ML, −.008984 PL, +.022921 OU. V15 minus Day-0 OU is −.021627 vs −.022558 earlier. Both ML and PL revision gains hold on both metrics across every single-game omission. Each totals revision range crosses zero. Among nine fixed totals only market_no_vig_over_p changed in the V15 feature table (seven games). This does not identify a causal feature effect or verify quote timing.

Away wins and covers each 7/11 vs later Day-0/Week 8 forecasts 49.42/50.26% and 51.23/50.29%. Overs 5/9 vs 49.27/51.73/44.36% for Day-0/Week 8/V15. Zero pushes vs 2.66/5.65/5.15%. Only one date, no independent cluster interval, reliable calibration curve, multiplicity-controlled conclusion or prospective timing advantage. No model, probability, sizing or tier change.

[Script](../../../scripts/research/nhl_plan_a_revision.py) SHA256 fc4dd233bea9c8265ad045a662b4faef86cc25fb8f3b35aebf1b5e1fb3360da2. From the directory holding the two archives run python3 /path/to/scripts/research/nhl_plan_a_revision.py. [Result and eight member hashes](../results/2026-12-19-nhl-plan-a-revision.json) SHA256 a6d0fb13ef958fcda8903afe72aae44c4e9816ce4c8cdad0ed6452132969dba2. Byte-identical replay and independent home/Under verification across 142 sides and 28 aggregate scores within 1e-12.

## Full plan and handoff

A1 manual GS chronology and A2 sensitivity complete descriptively. Direct same-book timing, historical V15 ledger and spread evidence still gate validation. A3 revision test complete, larger verified dates and authenticated external forecasts pending. A4 original posterior joint solver, approved reference, exposure and dependence calibration unresolved. A5 frozen v0.1 and eligible historical prices missing. Holdout and promotion gates open. Next at close, test whether the pooled challenger-versus-Day-0 ranking survives swapping only these fixed-contract rows to their earlier version, holding all other rows constant. No new games or tuning.
