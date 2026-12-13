# Fixed61 ML favorite/underdog and odds support — 2026-12-12

## Objective and hypothesis

Determine whether the original fixed61 moneyline source supports favorite/underdog and odds-range analysis without conflating price sign,paired sides,original eligibility or independent sample size. Hypothesis: both sides can be assigned reproducible market roles and price bands while preserving explicit balanced-price cases and unsupported chronology.

**Finding:** all61 games have paired prices,one market favorite and one underdog;four underdogs have negative American odds. The122 side rows represent61 physical games. Complementary-side binary Brier/log loss is mathematically identical,so scoring all favorites versus all underdogs would not create an independent performance comparison.

Read VERIFICATION_LEDGER_EVALUATOR.md and the latest PLAN_B.md at branch head `f71c0e4f0c550666c9f3e40d9bc79aa58a7c643e` before this task. The next source-support task was selected from that plan. Finals verification,ledger integration,prior margin/ML losses and earlier calibration experiments were not repeated.

## Exact source,population and coverage

Original saved `NCAAFB_WEEK12_FROZEN_FORWARD_FUTURE61_V2.csv`,persistent source `libfile_940e7fc113308191ab28389072680782`,SHA-256 `fca61cfa25ede6ca6374ddc1bf7f1de17d09f1d6adba3c3312855a516bb7a70a`. The saved copy exists and was read directly;no original input was reconstructed or declared missing after searching Git. Its workbook lineage is established in [the SP+ source audit](SPPLUS_SOURCE_SUPPORT_20261212.md).

Include every unique fixed61 GameID,November19–21,2026 America/Chicago,regardless of tier,role,price,endpoint or outcome. Both home/away main-market ML prices must be finite valid American prices. The source hash,61 unique game IDs and122 unique game/side keys are asserted. There are no missing-price exclusions or balanced-price games. All61 remain in the original SP+ FBS reference population;no broader multiweek/season coverage is added. No final scores,outcome ledger,settlement or account file is read for this inventory.

| Inventory | Games / side rows |
|---|---:|
| Physical games | 61 |
| Home favorites / away favorites | 33 / 28 |
| Market favorites / underdogs | 61 / 61 side rows |
| Balanced-price games | 0 |
| Games with both prices negative | 4 |
| Original Pass / A existing game labels | 56 / 5 |
| SP+ versus market higher-probability-side disagreements | 2 games |
| SP+ directional ties | 0 |
| Independently certified chronology / new prospective games | 0 / 0 |

The original MLTierShared value is a game-level source label. Copying it alongside a side is **not** an authorization or evidence that the side was the original strategy selection. All five A existing games have market favorite prices in(-1000,-300];this does not identify the originally selected bet direction or justify a new tier rule.

## Model identity,method and comparison baseline

SP+: `NCAAFB-SPPLUS-PUBLISHED-BASELINE-V1-20261117`,published rounded ML benchmark only. Market reference: same-game,two-sided no-vig probability using unchanged shared `gambling.odds.break_even_probability`. No new release,probability fit,eligibility computation or scorer is created. Internal Champion/Challenger full-population ML probabilities remain unsupported where absent;SP+ is not substituted for them.

For the original home and away prices,compute implied probabilities h,a,then q_home=h/(h+a). Market favorite is HOME if q_home>.5,AWAY if q_home<.5;within1e-12 of.5 remains BALANCED. This compares the paired prices rather than defining every negative price as a favorite. Source SP+ home probability is copied,and away probability is its binary complement. A directional disagreement means only that the market and SP+ assign greater than.5 to different sides;it is not an outcome error.

The eight price bands below are a descriptive partition specified for this inventory before subgroup outcome scoring,not optimized thresholds or a prospective preregistration. They have explicit disjoint endpoints;invalid prices in(-100,+100) fail instead of receiving a role or p=.5 substitute.

## Numerical support and dependence

| Original American price a | Side rows | Favorites | Underdogs | Distinct games in band |
|---|---:|---:|---:|---:|
| a <= -1000 | 9 | 9 | 0 | 9 |
| -1000 < a <= -300 | 22 | 22 | 0 | 22 |
| -300 < a <= -150 | 23 | 23 | 0 | 23 |
| -150 < a <= -100 | 11 | 7 | 4 | 7 |
| +100 <= a < +150 | 11 | 0 | 11 | 11 |
| +150 <= a < +300 | 21 | 0 | 21 | 21 |
| +300 <= a < +1000 | 22 | 0 | 22 | 22 |
| a >= +1000 | 3 | 0 | 3 | 3 |
| Total side rows | 122 | 61 | 61 | 61 unique overall |

Distinct-game counts overlap between bands and must not be summed into an independent sample. The(-150,-100]band contains11 side rows from only7 games because four games contribute both sides there. The+1000 tail has only3 games. These counts measure source coverage,not statistical power or a validated segment effect.

| Both-negative-price game | Away price | Home price | Market favorite |
|---|---:|---:|---|
| LSU at Tennessee | -112 | -108 | LSU |
| North Carolina at Virginia | -103 | -117 | Virginia |
| South Florida at Florida Atlantic | -112 | -108 | South Florida |
| Georgia State at Marshall | -103 | -117 | Marshall |

Favorite prices span-3000 to-112;underdog prices span-108 to+1300. SP+ probabilities on market-favorite sides span.45–1.00;on underdog sides0–.55. The100%/0% pair belongs to one game,not two independent endpoint observations. The two directional disagreements are LSU–Tennessee(`401856754`) and Georgia State–Marshall(`401869958`). No result is consulted or interpretation of correctness assigned.

For every binary event with forecast p and outcome y:
- favorite-side Brier(p,y) equals underdog-side Brier(1-p,1-y);
- binary log loss is likewise unchanged under simultaneous side/outcome complementation.

This is a mathematical identity,also checked with synthetic probabilities/outcomes. It is not a new predictive finding. Two complete complementary-role loss tables would reproduce the same game-level experiment,not demonstrate a favorite/underdog difference. Useful next diagnostics must instead define different game populations or examine role-specific reliability while acknowledging dependence.

## Timing,uncertainty and unsupported states

All source book labels are NOV17_AUTHENTICATED_BOVADA_ARCHIVED_EVENT_API. Original quote timestamp is2026-11-17 13:44:23.846721UTC;recorded SP+ observation is2026-11-18 03:21:35.780155UTC,13.6199815hours later. All retain PREGAME_NOT_SAME_TIME_QUOTE. The observation derives from file mtime,not independent acquisition evidence. Source publication and SP+ internal training cutoff remain unavailable. The project feature declaration is completed2026Week11 onNov15;historical feature/training observation and execution chronology remains unverified.

The preidentified Texas A&M–Oklahoma225-minute workbook/frozen kickoff conflict remains explicitly flagged in evidence;no clock is repaired. Zero games are newly admitted as independently timed or prospective. Week13 native quote/feature execution receipts and historical independent observation receipts remain exact blockers to genuine multiweek validation.

No new Brier,log loss,win rates,calibration fit,reliability intervals,ROI,EV,Kelly,drawdown or cash P&L is computed. Those metrics are **not estimated in this source inventory**. Existing whole61 ML diagnostics remain in [the prior report](SPPLUS_ML_20261212.md) and are not repeated or relabeled as subgroup results. Coverage counts do not establish calibration or profitable cutoffs. The rare-tail cells,one-week coverage and retrospective selection limit future subgroup inference.

Probability and eligibility remain separate under PROBABILITY_OUTPUT_CONTRACT.md. SP+ spread/total probabilities remain unsupported without a validated conversion;original internal-model gaps are not filled with p=.5. A real balanced-price market may legitimately imply q=.5;that is distinct from a missing-probability substitute. None occurs in this actual cohort.

## Verification,changes and decision

Documentation/derived evidence only;no repository scorer or research CLI code changes. Source hash/identity/key/partition assertions pass. Synthetic checks cover equal-price and-100/+100 balanced cases,both-negative direction swaps,all14 band-boundary values and invalid finite/nonfinite prices. Independent reciprocal-decimal-odds replay reproduces every market role. Synthetic binary-score complement identities pass;they are not outcome validation. A second complete source audit is byte-identical,and a changed-source-byte check rejects explicitly. Shared odds source matches the inspected branch version.

[Per-game and per-side evidence](evidence/20261212_ml_role_odds_support/evidence.json),SHA-256 `61fd4c126b9bf588247764e4d10335ad4c54558e2159151d8fe8baea3ba337e8`,records exact prices,probabilities,roles,bands,original labels,model identity and timing states. No new unit-test or full regression pass is claimed for a documentation-only checkpoint. GitHub workflow state is inspected after synchronization;no new CI success is presumed.

B3 favorite/underdog segmentation advances Pending to **Partial—source/identifiability only**. Odds-range optimization remains Pending:inventory is complete,no threshold has been chosen or tested. This checkpoint prevents misclassification and duplicated statistical evidence;it supports a bounded descriptive next analysis,not a model,policy or promotion decision. Frozen source bytes,Champion/Challenger/Shadow,tiers,eligibility,sizing,betsheet and operational authority remain unchanged. No wager,actual cash inference or modeldata import.

## Full plan and exact next task

| Area | Status | Remaining work |
|---|---|---|
| B1 | All6 Partial | championship,bowl,CFP,neutral,early/established,FBS/FCS source-qualified comparisons |
| B2 | Six Partial;tiers Pending | independent comparisons,calibration,pooling,key/SRS/line segmentation,tier optimization |
| B3 | Evaluation,SRS calibration,favorite/underdog Partial;three Pending | outcome/reliability subgroup evidence remains open;odds optimization,ML/spread coherence,tiers Pending |
| B4 | PFPA evaluation Partial;five Pending | offense/defense,over/under,total calibration,line ranges,tiers |
| B5 | All10 Partial | historical/walk-forward/OOS calibration,scores,coefficients,uncertainty,stability,prospective,SP+,historical returns need independent breadth |
| B6 | All5 Pending | adjustedKelly,jointportfolio,correlation,probability uncertainty,drawdown |
| B7 | Pending | independent validation,Champion comparison,prospective evidence,criteria,explicit approval |
| B8 | All8 Partial | full probability coverage separate from eligibility,Challenger1/2,Shadow,ML,totals,selective policies,common populations;Challenger2 identity unresolved |

Next:descriptive reliability and paired probability-loss diagnostics for the **four already recorded market-favorite price bands**,with9/22/23/7 distinct games. Use one canonical favorite observation per game,original SP+/market probabilities and the existing reviewed ledger;report uncertainty and the dependent complementary underdog view without claiming replication. Keep boundaries fixed,no threshold optimization or probability refit,and label the analysis retrospective. Historical/Week13 independent timing gates remain blocked. Standing detailed per-run reporting requirements already persist and remain intact.
