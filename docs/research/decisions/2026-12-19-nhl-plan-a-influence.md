# NHL Plan A | December 18 night, December 19 04:00 CST slot (10:00 UTC)

Continuation of [Plan A](2026-11-29-nhl-plan-a.md) and [03:00 evidence](https://github.com/jbergmann56/sports-betting/commit/4de742fdef818bec11f800e1d7542e89db1ccc71). No priority change. Correction to the previous report — an opening record exists in NHL_PLAN_A_20261218_2200_LOCAL_COMMIT.patch (SHA256 ff3e84a8b7acae2a31a3b8e6dd0ee64ac92bca60b158beb512d9c0e650d57069, local commit 14d732f7349e2247d8c9f609f10462c79217f0f4). Its absence on the PR branch did not establish a missed opening. Retain the original A IDs alongside the reconstructed P IDs.

## A3 / P1 coverage

No new games admitted. NHL_POST_DEC05_RUN_EVIDENCE_2026-12-06_to_10.zip (af27aaf8e37191e5322386473f5496abcf6cc5f9e30401864bd37bc4d7b68f5f) RUN_INDEX.csv (3c7fd36ca68b79c4ccada145d6deab94bf1ee499ba026b26032be75ec589c3b7) has nine runs, five recorded starts, four missing, zero original run folders or matching original pregame_features.csv members. Recovered receipts cannot establish equivalent feature lineage. December 15 partial replay (a4fcceb14572011cc0e44c72e795f8bcf1db0bdf33cefafa949c2fae580f0d78) lacks paired native forecasts. No new matching NHL_RUN_EVIDENCE titles beyond December 11–13.

## A3 / P1 paired influence test

Does the observed advantage survive removal of one date or the sole push? Exploratory after seeing outcomes. Preserve all 21 games in primary results. [Pinned input](../results/2026-12-19-nhl-plan-a-market-calibration.json) SHA256 85cf11e5a5684d6dd90e37e0ce556cf58bea087bf0cb397121f4e007d9adcd16 contains archive/member hashes, forecasts and NHL summary references 0510–0530. Latest runs December 11/12/13, 2026 (4/13/4 games, 147 model rows), date-exclusive team history, recorded starts 269.19/17.61/24.59 minutes before first scheduled game. Issue times independently uncertified. Saved Bovada input lacks verified quote time. Exclude superseded Dec 12, GS, unsupported markets and external forecasts lacking authenticated provenance.

Away ML, away PL and Over. Day-0 NHL-{ML,PL,OU}-DAY0-V1-2026-10-25 versus Legacy SegmentChampion (research) Week 8, plus OU NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22. Full three-class Brier sum and natural log loss. Below each pair is challenger minus baseline Brier / log loss. Lower favors challenger.

| Comparison | Prior 21 | Omit Dec 11 (17) | Omit Dec 12 (8) | Omit Dec 13 (17) |
|---|---|---|---|---|
| Week 8 ML | −.009621 / −.010258 | −.015513 / −.016816 | +.004408 / +.006738 | −.010331 / −.011697 |
| Week 8 PL | +.000927 / +.001832 | +.008175 / +.009547 | +.002197 / +.003155 | −.006919 / −.006507 |
| Week 8 OU | +.011808 / −.044779 | +.010989 / −.064327 | −.021272 / −.207160 | +.028194 / +.051184 |
| V15 OU | −.026381 / −.085239 | −.029506 / −.106429 | −.039798 / −.221627 | −.016943 / +.000134 |

The [Anaheim 4–3 Toronto final](https://www.nhl.com/scores/htmlreports/20262027/GS020529.HTM) pushed at 7. Day-0, Week 8 and V15 assigned 2.10%, 16.55%, 14.30% push probability. Excluding that one result leaves Day-0 0.498596 / 0.731117, Week 8 0.530771 / 0.787406 and V15 0.486009 / 0.737607. This outcome-selected sensitivity retains the original unconditional scores. It must not replace the primary population.

Split log loss into push vs no push plus direction conditional on no push (zero direction contribution on pushes). V15 pooled delta −.062685 plus −.022554. Week 8 −.063545 plus +.018766. V15 Brier changes −.036319 on 11 half lines, +.035102 on eight sixes and −.217656 on two sevens. One push and three dates cannot establish calibrated reliability. Overlapping subsets, no multiplicity adjustment, no independent holdout. No EV, ROI, CLV, sizing, cash inference or promotion.

[Script](../../../scripts/research/nhl_plan_a_push_influence.py) 20d671ee9f3f53a1814fa7034bca3507d6df0a89aaf4f3195f4bb3dab0fbc9d9. Run python3 scripts/research/nhl_plan_a_push_influence.py and compare stdout with [output](../results/2026-12-19-nhl-plan-a-influence.json) 878da63e98d172c0c1458ccfda37f4b2ce43e40ca392d427712f7efecc5beaba. Verified exact replay, contract matches, score decomposition, and independent score recomputation using final margins and 1 + sum(p²) − 2p_observed across 26 comparisons × two models × two scores.

## A4 / P4 dependency check

October 29 NHL_FORWARD_VALIDATION_ADJUSTED_KELLY_SHADOW_FROZEN_20261029.zip d30fd82fce5b87602219f73be3e7cb23d6d0e16e0c97a1e466a684f53cb7da92 SOURCE/run.py e7f65687571197e61df7e8442fd7cd18a81c738ea5221e9aae267d8128f0c771 searches its base and nhl_upgrade_2026_10_28 for portfolio_kelly. Checked NHL_FORWARD_SCORE_AND_FREEZE_2026_10_28.zip 5fcfd939ea528a281ab315c03023e6e3db786bf35c96120021b95b05f09c8ddf and nested Oct 27 freeze 1556d79fe14d9b2ab685f20d7265c3cd1ddddea736baaac35dafdc6939b8acda (40 + 10 entries). No module. Git history exact filename hits resolve to unrelated NBA copies at d9e9e5f4c350534cd25379f5187977b720c9f615 (identical 09476d0eaa2d8a7435fe5db092bc69a5aff4f3a14e24e44520424cf742fe546a). Zero of build_returns, optimize and full_kelly_from_return defined there. No substitution or solve. Shadow evidence on October 27–28 outcomes cannot certify original approval, solver, reference output, calibrated draws, dependence, prices, exposures or out-of-sample risk.

## Carry forward

A1/A2 (P2) manual chronology and sensitivity complete as diagnostics. GS spread and dependence validation await exact scorer, historical V15 ledger and simultaneous verified prices. A3 (P1) active. Next test the earlier December 12 forecast vintage on matched unchanged contracts as a separate revision sensitivity, counting zero additional games. Continue seeking new cutoff-verified dates and authenticated external forecasts. A4 (P4) partial pending original dependency and approval. A5 (P3) blocked pending frozen v0.1 and eligible prices for replay, clustered discovery and untouched holdout. Preserve all scoring and authorizations.
