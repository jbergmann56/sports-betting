# NHL Grand Salami | Night of December 18, 2026 CT

## 22:00 opening protocol, before testing

Continue [the approved plan](2026-12-03-nhl-grand-salami.md) from #39 at 64fdbce059c4434024304c5911db089a96a080b2, retained through #55. Base 8a35d1e74473fd8210cc200f069231e45b000f74. Keep these IDs through 06:00 December 19. The October 25 spread replay is complete except for quote timing. The 728 proxy and 536 clone dates remain separate.

0. Check for an operational receipt and independent SQLite readback. Both required. No imports.
1. Seek NHL_V15_DAY0_RESEARCH_20261106.csv and its issue/feature manifest. Require original bytes, release, pregame time and event parity. Three indexed values alone fail.
2. Audit December 18 recovery evidence. Hypothesis: the V13 schedule can isolate exactly one structurally valid block on some repeated dates. Recheck the 78 date / 581 game descriptive baseline and examine all 67 repeated rows before looking at outcomes. Require one literal total >=10 with contiguous same-date full regular schedule, exact away/home multiset and numeric lines 2–12. Report zero, one and multiple matches separately. Flag conflicting totals, never shift dates or promote duplicates into baseline. No model eligibility without direct same-book timed quotes, contract, prices, constituent coverage and frozen forecasts.
3. If eligible compare paired three-outcome Brier/log loss, calibration and clustered uncertainty versus market-sum Poisson under legal pushes. Require reproducible chronological improvement and protocol gates. No claims on proxy-only results.
4. Retain preregistered train-only sensitivity and prospective manual quote protocol. No tuning to observed finals.
5. Deliver verified counts, evidence hashes, exclusions, source index and dated decision checkpoint. Research only. Preserve V11, authorizations and private data. No operational changes.

## 22:00 checkpoint | P0–P5

P0/P1 remain blocked. Library title searches for modeldata, NHL_V15 (16 results), NHL_20261106 and the exact source name and Drive filename checks for modeldata, NHL_V15, 20261106 and NHL_GS did not locate a relevant receipt/readback pair or November 6 original plus pregame manifest. This does not rule out files inside other private archives. No operational readback claimed.

P2 descriptive audit completed. Reproduced 159 records on 121 dates (2021-03-30 through 2024-12-17) from the original 150 and nine extension entries. All 159 block classifications agreed. Verified the baseline game IDs and sums on 78 unique regular dates (581 games, 2021-04-02 to 2024-12-17). Fourteen other singleton dates failed. The 67 repeated entries span 2021-04-01 to 2024-11-27.

| Valid blocks per date | Dates | Rows | Valid rows | Dates with different stored totals |
|---|---:|---:|---:|---:|
| 0 | 5 | 13 | 0 | 4 |
| 1 | 23 | 52 | 23 | 16 |
| 2 | 1 | 2 | 2 | 0 |

Of the 23 dates (187 games), seven (56 games) have agreeing totals. The two valid blocks on the last date have identical team-line pairs and total (four games). The schedule isolates a block on 79.3% of repeated dates, but cannot identify the intended quote. These are deterministic counts within the workbooks, without a sampling or generalization claim. No finals used in selection. Zero dates added to either baseline or prospective scoring.

P3/P4 pending. This history predates the prospective protocol. There is no verified issue or capture cutoff, frozen forecast, same-book price pair or coverage contract from this recovery. New Brier, log loss, calibration, EV, ROI, Kelly and cash results unavailable. P5 retain research only. Next audit formula references and source-copy identity on seven agreeing dates and the double match separately, without changing eligibility. Accept original V15 evidence or complete prospective quotes first if available.

Verification: unpack the private archive, run `sha256sum -c SHA256SUMS` (7/7), compare the standalone matched CSV (identical), place both original workbooks and V13 CSV alongside the extracts. Run `python ../../../scripts/research/nhl_gs_duplicate_audit_20261218.py` with script path adjusted to checkout, Python 3.12.16/openpyxl 3.1.5. Two runs produced identical stdout via cmp. See [inputs and output hashes](../nhl-grand-salami-source-index.json) and [script](../../../scripts/research/nhl_gs_duplicate_audit_20261218.py). No runtime edits or runtime suite. The all-sport report requirement already appears in docs/engineering-policy.md.

## December 18, 23:00 CT | P2.4–P2.6 extension before outcomes

Continue P2, baseline unchanged. Initial inspection of repeated headers suggests later game dates beneath some headers. Test all 29 groups using contiguous game rows of one date up to the next marker or date change. Check official V13 regular schedule multiset, literal totals, cross-workbook agreement on original rows and exact formula range/cache if present. Never reassign an aggregate to a different date. Analyze seven agreeing dates plus the identical match once each as a separate sensitivity set if verified. Report formula-confirmed subset separately. Keep all conflicting dates in review even if the other blocks have different dates. Keep zero-match groups excluded. No new forecast or pricing cohort. Compare descriptive mean manual minus summed totals and paired absolute error vs actual goals for the baseline and baseline plus verified agreeing dates only. Resample observed ISO weeks with replacement (10,000, seed 20261218). No tuning, ranking or inference on independent future outcomes.

### Plan A linkage | A2 predeclared sensitivities

PR #30 at 8148635d5225db641566ada1e15fa2e9f35aae52 and its Plan A decision, carried through #55. The separate private 22:00 Plan A patch (SHA-256 ff3e84a8b7acae2a31a3b8e6dd0ee64ac92bca60b158beb512d9c0e650d57069) records A1 on 78 dates. Use that unchanged cohort for A2. Before running comparisons fix 5/10/20 prior-date warmups, half-point round-half-up versus continuous expanding mean, original-only versus extension and prior slate-size bins 1–3, 4–6, 7–9, 10–12, 13+. Compare paired line and goal MAE against the raw constituent sum. Primary 10-date half-point model. Require lower line error and a wholly negative paired 95% goal-error interval with seasonal persistence for outcome support. Use 20,000 week resamples, seed 20261218, nominal exploratory intervals. Never select a winning specification from the grid. Duplicate sensitivity stays separate. No operational work.

### 23:00 results | A2, P2.4–P2.7 and A3 eligibility

The primary retrospective series uses 78 unique dates and 581 games April 2, 2021 to December 17, 2024. The first ten dates are warmup. The evaluation spans May 7, 2021 through December 17, 2024 (68 dates, 509 games, 31 observed weeks). Release context NHL-OU-DAY0-AUTH-V5-2026-10-08, NHL-GS-DAY0-AUTH-V1-2026-10-12, NHL-MODEL-AUTHORITY-V14-2026-10-12. These are descriptive line adjustments, without replay of production scoring. Earlier dates only for expanding mean of manual minus summed game lines. Quote and feature issue times unknown. Use V13 regular finals only after selection. Negative MAE changes favor adjustment.

| Prior dates | Rounding | Dates | Line MAE change | Goal MAE change | Goal 95% interval |
|---|---|---:|---:|---:|---|
| 5 | half | 73 | -0.534 | -0.014 | -0.296 to 0.283 |
| 5 | none | 73 | -0.501 | 0.003 | -0.296 to 0.313 |
| 10 | half | 68 | -0.529 | 0.029 | -0.247 to 0.323 |
| 10 | none | 68 | -0.497 | 0.050 | -0.239 to 0.357 |
| 20 | half | 58 | -0.569 | 0.103 | -0.190 to 0.385 |
| 20 | none | 58 | -0.535 | 0.125 | -0.184 to 0.418 |

Primary line MAE 1.191 to 0.662, goal MAE 4.779 to 4.809. Removing five extension dates leaves line and goal changes −0.492 and +0.016 on 63 dates. Goal differences by season end 2021/22/23/25 are −0.333/−0.018/+0.600/+0.200 (3/55/5/5 dates). All five size bins improved line reconstruction, only three improved goal error. Unadjusted exploratory intervals, overlapping windows, sparse and selected observations. No reliable goal gain.

P2.4–6 reviewed 67 headers on 29 dates. All 63 original block fingerprints agreed across copies. Of seven agreeing dates, six verified. May 5, 2021 contained 12 contiguous game rows for nine matchups, so exclude. The identical October 25, 2024 pair counts once. Five formula-confirmed additions (38 games) alone have +1.400 premium and +0.600 manual vs raw goal MAE difference. All 16 conflicting and five no-valid-block dates remain excluded. 38 headers precede later dates, 32 of those match later schedules. No reassignment.

P2.7 manual vs raw on 78 dates is −0.038 MAE. Secondary 85 dates, April 1, 2021 through December 17, 2024, 632 games and 38 weeks yield +1.112 premium [0.917,1.298] and −0.018 MAE [−0.323,0.283]. Seven added dates alone give +0.214 MAE. No baseline change.

A3 December 15 partial file coverage only. Group allContracts by Market and Model and count non-null P(win). Each of ML/PL/OU has 22 legacy Day-0 probabilities, 0/22 Week 8 and 0/22 V15. Four GS rows unscored. No verified PuckCast capture time, matched MomentumNHL issue or official outcome pairing here. Zero qualifying comparisons. No Brier, log loss, calibration, price, EV, ROI, cash or sizing conclusions.

Run `python scripts/research/nhl_gs_block_review_20261218.py` with absolute script path from the private input directory. Python 3.12.16/openpyxl 3.1.5, seven archive digests passed, five inputs pinned, prior-only perturbation assertions passed across 68 dates and two outputs byte-identical. [Results](../reproduction/nhl-gs-2026-12-18/a2_block_review.json) use arrays [raw, adjusted, change] and CI order [line, goal]. [Source hashes](../nhl-grand-salami-source-index.json) include the coverage-only file. No changes to ROADMAP or scoring.

A1 complete per patch and primary replication. A2 complete for specified grid. A3 next check other archived pregame issue manifests and official results by market. If blocked, A4 seek the original approved joint posterior draw procedure and non-null reference solution. A5 requires the exact frozen v0.1 registry and eligible quote evidence. P1 exact issued V15 and spread timing remain open. P2.8/P3–4 await timed matched quotes and frozen forecasts. P5 research only.

## December 19, 00:00 CT | December 18 night, P1 / P2.8 / P3 audit protocol

Carry forward #39 and the 23:00 checkpoint. Test previously unverified native December 11–13 snapshots including both December 12 versions. P1 asks if V15 game features, Poisson means and win/push/loss vectors can be reproduced from archived pregame inputs, frozen prior SRS and the exact pinned coefficient bytes. P2.8 checks source timestamps, receipt hashes, schedule certification and official ID evidence separately. P3 checks V15 independent Poisson GS sums and both sides against archived research outputs, with market-sum Poisson as descriptive control. Require exact ID sets, one contribution per game, legal tie mass and maximum absolute numerical error <=1e-10. Decompose the December 12 revision by additions vs shared games. Describe current-vs-prior SRS input sensitivity only as a mechanical substitution, no fitting, tuning, outcome comparison or release change. Count each game once in distinct coverage. Exclude untimed inputs and unverified official results from prospective and calibration evidence. Do not access account files.

### 00:00 results | P1, P2.8, P3, A3 and A4

[Replay and source pins](../reproduction/nhl-gs-2026-12-18/replay.json) and [model overlap and shadow pins](../reproduction/nhl-gs-2026-12-18/overlap.json). Research-only continuation of #39 and #30 through #55 and draft #94. Reporting policy already in docs/engineering-policy.md. No ROADMAP or runtime changes.

**Numerical replay.** Four archived input versions December 11–13, 2026, including both Dec 12 versions, total 32 game observations, 21 distinct games. Read the pinned V11 authority from the Dec 6–10 archive only for model evidence. Built the 12 features per observation from archived pregame columns, board and prior NHL-2026-27-PRIOR-V1-2026-10-07. Read fixed numeric offsets from the exact SHA-256 V15 PoissonRegressor bytes, without deserialization. NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22 features, means, win/push/loss and V15-INDEPENDENT-POISSON GS probabilities all agreed within 1e-10. Worst errors 1.78e-15, 8.89e-16, 3.89e-16 and 5.56e-16 respectively (rounded up). No recovery of the original November 6 ledger, certified original GS CDF or game dependence.

| Date | Games | Lead minutes at run start | Sum | V15 | GS line | Sum Over | V15 Over |
|---|---:|---:|---:|---:|---:|---:|---:|
| Dec 11 | 4 | 269.2 | 25 | 25.0763 | 25.5 | 44.71% | 45.31% |
| Dec 12 early | 11 | 1349.0 | 69.5 | 68.8836 | absent | N/A | N/A |
| Dec 12 update | 13 | 17.6 | 81 | 81.5109 | 82.5 | 42.68% | 44.92% |
| Dec 13 | 4 | 24.6 | 25.5 | 25.0755 | 25.5 | 48.68% | 45.31% |

Date-exclusive feature cutoffs, prior team history and pre-start run times passed, but all four lack observed quote times and independent schedule certification. No official ID coverage in state receipts. No verifiable paired external outcome cohort. No retrospective replacements. All three aggregate lines are half-goals with zero equality mass. Using current SRS instead of frozen prior SRS changes the latest 21 means by 0.01683 goals on average in absolute terms (max 0.04272), with no efficacy claim.

Dec 12 revision +12.62730 goals includes +12.52386 from two additions and +0.10344 on the common 11. Exploratory attribution averaged all 24 feature-group orders. No-vig over probability changes contributed +0.18621, line changes −0.08277 and other features zero.

**A3 extension.** Latest version per date, home ML/home PL/Over matched within identical selection, line and price. Day-0 releases NHL-{ML,PL,OU}-DAY0-V1-2026-10-25 vs Week 8 Legacy SegmentChampion (research), package 88002c603be3a74feb3b0f3e3d5b1fa891a0a45b7c369ee72a8ddb347c19f3e0. Mean absolute win probability differences 1.60, 1.96, 3.26 percentage points respectively. V15 only scores OU, 5.61 points. Ten integer totals average push probabilities 9.14%, 16.95% and 15.65% (Day-0, Week 8, V15). Eleven half totals all zero. Symmetric product decomposition of unconditional Over win probability into non-push probability times conditional Over shows V15 minus Day-0 −6.97 points on integers, −3.13 from push mass and −3.85 from conditional direction. Descriptive only. Zero verified prospective pairs. No valid calibration, performance ranking, ROI, EV, Kelly, cash or uncertainty inference.

**A4 extension.** NHL_POSTERIOR_JOINT_KELLY_SHADOW_RESEARCH_V1_20261029 dated Oct 29 at 18:43:35 UTC before 23:00 UTC first start. Verified 198-row original ledger hash, source and all four shadow pins across frozen/executed bundles. Posterior cutoff Oct 28. V15 joint research uses 14 games Oct 27–28, a three-parameter Laplace approximation shared across games per world and one joint score per game. Archived 2,500 scenarios and 14 shadow candidates. No solver run. Imported portfolio_kelly.py absent from the four inspected packages. The joint research model cannot certify the original Day-0 or V15 Count method. Missing original approval, independently validated dependence, prices and exposure evidence.

**Reproduction.** From the private archive directory, run Python 3.12.16 with absolute paths under scripts/research/ in order: v15_snapshot_replay.py > replay.json, check_v15_snapshot.py (SciPy 1.17.0), plan_a_overlap.py > overlap.json. Repeated outputs byte-identical. 35 two-sided SciPy checks and 3 negative controls passed. Next trace Day-0 integer push calculations and exact October solver dependency. A1/A2 complete, A3/A4 partial, A5 registry blocked. P0 unchanged, P1 partial, P2.8 and P3–4 prospective evidence blocked, P5 research only.

## December 19, 01:00 CT | P3 / A3.7, December 18 night

The midnight push gap suggests a denominator mismatch. Frozen Day-0 groups lines by <=5.5, exactly 6 and >=6.5, estimates pushes over all segment rows and zeroes half-line mass at scoring. Before joining outcomes, test whether half-lines dilute the two mixed bins. Reconcile the pinned historical controls to exact V13 games, sides, segments, line sources and final goals, exclude incomplete, conflicting or inferred rows and retain one observation per game. Report original denominators, integer-only rates and uncertainty. Where feasible use prior completed seasons only to contrast pooled versus integer-conditioned push-event Brier on matched integer lines, with no future fitting. Descriptive, no price claims. Reconstruct all three models' push probabilities and refund arithmetic for December 11–13, keeping the revised December 12 version for unique comparisons. Verify whether individual push rates enter the GS calculation. No new authorized model or tier.

### 01:00 results | December 19, 2026 CT

**Decision.** Keep all models frozen. The estimand differs between training and scoring for Day-0 low and high totals. No incorrect refund formula found. A model change would require independent validation. [Game results](../reproduction/nhl-gs-2026-12-18/push.json) and [aggregate results](../reproduction/nhl-gs-2026-12-18/gs_push.json) include input hashes. See [source index](../nhl-grand-salami-source-index.json) for exact scripts and result pins.

**Training check.** Pinned [controls](https://github.com/jbergmann56/sports-betting/blob/796e0365b0314ff096a4317833bcb4c54d2fffd0/tests/golden/fixtures/NHL_DAY0_20261112/inputs/OBSERVED_PRICE_ALL_CONTROLS.csv) have no explicit line field. Matched both OU sides for 1,635 unique regular games by ID to NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv, checking teams, date, season, segment, source, prices and final settlement. All six fitted segment-side denominators and push counts matched. Require original NHL_DB_Gamble91.xlsx row, literal total, teams and date for empirical comparison. Excluded one replaced outlier, 13 non-workbook games and six workbook identity discrepancies. The remaining 1,615 span October 12, 2021 to October 23, 2024, with V13 NHL API via SportsDataverse results. No timestamp certification.

| Line | Frozen pushes / segment | Strict pushes / integer | Nominal Wilson 95% |
|---|---|---|---|
| 5 | 1/507 | 1/4 | 4.6–69.9% |
| 6 | 71/651 | 70/644 | 8.7–13.5% |
| 7 | 10/477 | 10/27 | 21.5–55.8% |

Day-0 NHL-OU-DAY0-V1-2026-10-25 uses Over/Under average pooled frequencies at integer lines. Week 8 Legacy SegmentChampion (research) uses the rounded-normal bin normalized above −0.5. V15 NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22 uses Poisson point mass. All zero half-line pushes. Across four December 11–13 archived snapshots with date-exclusive feature cutoffs, reproduced 192 game-side pushes (max error 1.95e-16) and verified win payout minus loss with zero push payoff on those plus six GS total sides. Latest only: eight 6s (10.91/17.00/15.99%), two 7s (2.10/16.75/14.33%) and eleven half lines (zeros). With fixed conditional win chance, push mass scales EV by one minus that mass without changing its sign. No priced performance measured.

**Retrospective test.** Prior completed season data only, one binary push outcome per integer game with available history. October 11, 2022 to October 23, 2024, 19 pushes on 144 games in 45 dates. Re-estimating pooled versus integer-only rates gives Brier 0.118069 vs 0.109918. Paired change −0.008151, nominal 95% date bootstrap [−0.021408,+0.002332], 10,000 draws seed 20261218. All 138 sixes have identical predictions. Only six sevens change (3 pushes, Brier 0.473404 to 0.277778). No 5s eligible. This is an exploratory historical rule comparison, with no independent holdout or validated replacement.

**GS P3 diagnostic.** V15-INDEPENDENT-POISSON sums means directly, without individual push inputs. On the frozen 78 manual dates / 581 games April 2, 2021 to December 17, 2024, four manual thresholds and 28 sums are integers, only one jointly integer. Substitution creates 27 possible ties and removes three. At those respective integer thresholds observed equalities are 0/4 vs 2/28, against 0.241 vs 1.911 expected counts using the same market-sum Poisson. Different targets, no ranking. No official pricing or live release inference.

**Validation.** Python 3.12.16 with openpyxl 3.1.5 and SciPy 1.17.0. Run scripts/research/nhl_push_audit.py > push.json then scripts/research/nhl_gs_push_check.py > gs_push.json from private input folder using absolute script paths. Both reruns byte-identical. SciPy equality check across 156 threshold instances, 36 synthetic refund checks and two negative controls passed. No operational changes.

**Plan.** A1/A2 completed. A3.7 mechanism complete, external and prospective A3 comparisons remain gated by verified forecast times and official outcomes. A4 original solver unresolved after additional filename checks across nine V11 child archives, Library and Drive. A5 requires frozen v0.1. P0/P1 evidence unchanged, P2 historical diagnostic only, P3/P4 direct comparison blocked, P5 research only. Next seek independent 5/7 integer-line observations and test a prespecified partially pooled alternative without fitting to these six games. For GS retain separate recorded and proxy thresholds and investigate paired settlement changes.

## December 19, 02:00 CT | P3 / A3.8 protocol, December 18 night

Continue the 01:00 matched cohort and completed-season chronology; do not search specifications against the six eligible line-7 games. For every evaluation season and integer total, estimate the line-specific push rate from prior completed seasons only and shrink it toward the corresponding prior-season rate pooled across integer 5/6/7 totals. Primary equivalent prior strength is 50 games, fixed before analysis because the existing Grand Salami plan uses the same N/(N+50) shrinkage form. Report 25- and 100-game strengths as sensitivity, together with the frozen mixed half/integer baseline and unpooled integer-only comparator. Use the same 144 games, 45 dates, binary push outcome, paired Brier score and date-cluster bootstrap (10,000 draws, seed 20261218). Decision criterion: no challenger support unless its Brier change versus frozen is negative with a wholly negative nominal 95% interval, consistent direction by observed integer line and no chronology or identity failure. This remains exploratory and cannot change the frozen release.

Separately classify each of the 78 frozen historical Grand Salami dates at the recorded manual threshold and at the sum of constituent game lines as Over, Push or Under using official final goals already pinned in V13. Report the complete 3x3 transition matrix, threshold-type strata and disagreement dates. This is a paired descriptive target-change audit, not model calibration: the two thresholds are different contracts and no market price, quote time, prospective forecast or cash result is eligible. Keep recorded and proxy thresholds separate. Expected outputs are a deterministic JSON artifact, rerun/hash checks, source-index pins and this dated checkpoint. No ROADMAP, runtime, model, tier, Kelly, import or wagering change.

### 02:00 results | P3 / A3.8

**Decision.** Keep NHL-OU-DAY0-V1-2026-10-25 and every other frozen release unchanged. The preregistered 50-game partial pool reduced exploratory Brier from 0.118069 to 0.112990 on 144 integer-total games, but its paired date-cluster interval crosses zero. It therefore fails the support rule. The gain is concentrated in six line-7 games and does not establish generalization. No quote, EV, ROI, tier, Kelly, promotion or cash conclusion is supported.

**Sources and population.** Exact inputs: controls SHA-256 4b6119a04f2b4129b4fda4e3511d5c5b3dc9b083ed5368cf2d52c42a28be8b15; NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12; NHL_DB_Gamble91.xlsx 4a3373161a80740f350b020ad3bf970b63025d9fa4e7e05452a94da161696159; matched_dates.csv 33b86b7ced7a279e000a1efd4f5f56a3fcfcb8c2ee4dbe9c6735b3d0ded10923. The same 1,615 strictly identified regular games span October 12, 2021 to October 23, 2024: 1,257/300/58 in season-end 2022/2023/2025. Excluded one replaced/non-current Day-0 line and 19 missing or conflicting workbook identities. Evaluation includes one binary push outcome per integer 5/6/7 game only when a prior completed-season line sample exists: 144 games, 45 dates, October 11, 2022 to October 23, 2024; 138 sixes and six sevens; no eligible fives. Result source is NHL API via SportsDataverse. Original quote timestamps remain unavailable.

**Method and results.** For each evaluation game, the frozen comparison re-estimates the production bin's push frequency using prior completed seasons only. The raw comparator uses the exact integer line. The challenger shrinks that line rate toward all prior-season integer 5/6/7 games. Equivalent prior strengths 25/50/100 were fixed before results; 50 is primary. Negative paired Brier deltas favor the challenger. Nominal intervals use 10,000 date-block resamples, seed 20261218.

| Prior strength | Brier | Change vs frozen 0.118069 | Nominal 95% interval |
|---:|---:|---:|---:|
| Raw integer only | 0.109918 | -0.008151 | -0.021408 to +0.002332 |
| 25 | 0.112122 | -0.005947 | -0.014601 to +0.000922 |
| **50 primary** | **0.112990** | **-0.005079** | **-0.012256 to +0.000632** |
| 100 | 0.113711 | -0.004358 | -0.010353 to +0.000431 |

For the primary challenger, sixes have 16 pushes in 138 games: Brier 0.102620 frozen versus 0.102604 pooled, change -0.000016, interval -0.000129 to +0.000086. Sevens have three pushes in six games: 0.473404 versus 0.351877, change -0.121526, interval -0.223842 to -0.019211. The line-7 nominal result is not an independent validation; it contains only six dates and all specifications share overlapping completed-season histories. The overall interval fails the preregistered rule. Calibration curves and log loss are not meaningful for this sparse binary subset; prices and return metrics are unavailable.

**Grand Salami target change.** On the frozen 78-date / 581-game descriptive set, April 2, 2021 to December 17, 2024, changing from the recorded manual threshold to the constituent-line sum changes settlement class on nine dates. Recorded settlements are 36 Over, zero Push, 42 Under; summed-threshold settlements are 41 Over, two Push, 35 Under.

| Recorded result \ Sum result | Over | Push | Under |
|---|---:|---:|---:|
| Over | 35 | 0 | 1 |
| Push | 0 | 0 | 0 |
| Under | 6 | 2 | 34 |

The nine changes are six Under-to-Over, two Under-to-Push and one Over-to-Under. The 30 dates where threshold type changes contain six of the nine settlement changes: 27 recorded-half/sum-integer dates include six changes; three recorded-integer/sum-half dates include none. The 47 both-half dates include three Under-to-Over changes; the one both-integer date is unchanged. These are outcomes for different target contracts, not evidence that either threshold or model is superior. No same-book price, quote time, issued forecast or cash result was used.

**Validation and evidence.** [Deterministic output](../reproduction/nhl-gs-2026-12-18/pooling.json) SHA-256 01feb6475f51d009a2ae03e28b767219b8da9368a576cd6cdccb19149fb3a6cc; [research script](../../../scripts/research/nhl_push_pooling_audit.py) SHA-256 9af27a4e93cde611f4ffa6cc28f7ac59d255b4dc6f52033c2d49cc29d3417fe8. Two complete reruns were byte-identical. Assertions pin all four inputs, 1,615-game identity, 144-game chronology, line counts, 78 Grand Salami dates, 581 games and the 47/27/3/1 threshold-type split. Python 3.12.16, openpyxl 3.1.5. No ROADMAP, runtime, test fixture, model, application or operational change.

**Full plan status.** P0 operational receipt plus independent SQLite readback blocked; none claimed. P1 exact November 6 V15 ledger and original spread quote timing remain missing; December 11-13 numerical replay is partial evidence only. P2 manual-block recovery, chronology, A2 and settlement-target diagnostics are complete as descriptive work; timed price eligibility remains blocked. P3 frozen snapshot replay and A3.7/A3.8 mechanism tests are complete; direct model comparison remains blocked without verified matched issue times and outcomes. P4 sensitivities are retained; prospective quote evidence is still zero. P5 pins and checkpoint updated, research only. Plan A A1/A2 complete; A3 partial; A4 original approved solver unresolved; A5 exact frozen v0.1 registry and eligible prices blocked. Next priority is a locked post-control holdout: use only existing V13/workbook rows after October 23, 2024, apply frozen training estimates without refitting to outcomes, and determine whether independent integer 5/7 observations exist. If identity or chronology fails, record zero eligibility and move to the original solver dependency.

## December 19, 03:00 CT | December 18 night, P3 / P4 protocol

Continue the 02:00 test with no refit. Screen V13 regular games after 2024-10-23 outside all OU controls for observed unchanged Day-0 totals, literal workbook team/date/line identity and integer 5/6/7. Compare the prior fixed pool of strength 50 trained on the strict 1,615 with frozen full segment frequencies only when eligible. Report missing coverage. Check solver provenance if blocked.

P3 extension following the nine settlement disagreements. Hold the manual threshold fixed on the same 68 dates after ten warmup dates. Test whether the previously fixed A2 expanding half-point premium, used only as a change to the Poisson mean, improves three-way Brier and natural log loss versus raw game-line sum as mean. Verify regular IDs, goals and line sums first. Equality only at integer thresholds. Resample observed ISO weeks together 20,000 times with seed 20261218. Require both paired upper 95% limits below zero and seasonal consistency for further support. Previously inspected history, descriptive only. No direct price or release inference.

### 03:00 results | December 19 CT, night of December 18

P0/P1 continue blocked. Targeted saved-title checks for modeldata, NHL_V15_DAY0_RESEARCH_20261106, NHL_20261106 and portfolio_kelly.py produced no qualifying NHL source. Default-branch searches for portfolio_kelly and the named V15 CSV returned no hits. Nested archives remain possible. No SQLite receipt/readback, original issue manifest, solver identity or October 25 quote timestamp established.

**Post-control screen.** OU controls end October 23, 2024. All 1,205 later V13 regular games through April 17, 2025 are disjoint by ID but marked inferred_model with blank source and original line. Zero eligible 5/6/7 games. No independent score for the 02:00 50-game pool against NHL-OU-DAY0-V1-2026-10-25. Supplemental inventory only, no outcomes used for matching. Gamble91 has zero later same-date away/home matches with numeric totals 2–12. The extension has four single matches, 407 repeated and 794 missing. Of 402 agreeing repeats, 72/208/121/1 have totals 5.5/6/6.5/7. Five conflict. Cached values do not establish original quote identity or time. Do not backfill.

**P3/P4.** All 78 unique matched regular dates (581 games, April 2, 2021 through December 17, 2024) reconciled to V13 schedule IDs and workbook line sums. Exclude repeated headers and incomplete slates. Warm up ten dates. On 68 dates (509 games, 31 observed ISO weeks, May 7, 2021 through December 17, 2024) verify final goals from V13 NHL API via SportsDataverse. Use recorded manual threshold in both arms. Shift the summed game lines by the expanding mean of earlier manual-minus-sum differences rounded half-up to 0.5. No forecast issue or quote cutoff certified. This descriptive Poisson comparison reuses inspected data.

| Metric | Raw | Adjusted | Change | Paired week 95% |
|---|---:|---:|---:|---|
| Three-class Brier sum | .495389 | .497908 | +.002519 | −.032708 to +.038395 |
| Natural log loss | .692075 | .694551 | +.002476 | −.033394 to +.039203 |

Mean Over 42.42% vs 48.71%, actual 30/68 (44.12%). Under 38, pushes zero on four integer lines. Brier changes by season ending 2021/22/23/25 are −.117681/−.003883/+.080073/+.067504 (3/55/5/5 dates). Both metrics fail the support rule. Nominal intervals with 20,000 week resamples, seed 20261218, conditional on fixed forecasts. Sparse seasons and previously inspected outcomes limit inference. No new validated or prospective comparisons, price, EV, ROI, cash or sizing evidence.

**Verification.** From the private directory containing the six files named in [fixed_threshold.json](../reproduction/nhl-gs-2026-12-18/fixed_threshold.json), run `python /path/to/scripts/research/nhl_gs_fixed_threshold_20261219.py` twice (Python 3.12.16, SciPy 1.17.0, openpyxl 3.1.5). Outputs identical. SHA-256 b013cb82530c13b7d89182ef21bd433a9591ba6e11e88a1bfe19b8ad7cc587f9. Independent Poisson recurrence agreed on both metrics for both arms within 2.23e-16. [Source pins](../nhl-grand-salami-source-index.json) include the script and all inputs.

P2 stays descriptive. P3 and P4 require complete timed same-book contracts and issued forecasts. P5 retain research only. Next trace repeated extension rows to source blocks, literal or formula cells and cached values before any separate eligibility decision. Keep conflicts quarantined. Prioritize verified P0/P1 evidence if it arrives. No changes to V11 or operational systems.

## December 19, 05:00 CST | Night of December 18, P2 source test

Last verified record 03:00 (9b5c6b3). No 04:00 GS record verified here. Continue the same plan. After initial cell inspection, test whether repeated cached totals survive a literal-cell and complete-slate check. Freeze the 1,205 post-control V13 regular games. Compare raw and cached C/L/M/U cells. Split physical blocks at gaps, date changes, aggregate headers or a repeated matchup within a block. Require exact full scheduled team pairs and numeric lines 2–12. Check sensitivity by enumerating every contiguous schedule-length window, including overlaps. Distinguish line-vector agreement from sum agreement. Keep every conflict excluded even if one block matches. No outcomes, date shifts, line imputation or price inference. Report coverage, conflict locations, aggregate-header adjacency and hashes.

### 05:00 results | P0–P5, December 19 CST, night of December 18

P0/P1 remain blocked. Saved-title checks for modeldata, NHL_V15_DAY0_RESEARCH_20261106, NHL_20261106 and NHL_GS found no new NHL receipt with independent readback, exact issued ledger with feature manifest, or spread quote timestamp. This leaves private archive contents unresolved.

**P2.** After October 23, 2024, V13 has 1,205 regular games on 160 dates through April 17, 2025. All have inferred lines with no original source. Read only first-sheet dates, teams and totals for this comparison. Extension C/L/M/U values matched their literal forms. Numeric lines 2–12 yielded 839 exact date and ordered-team matches across 411 games on 56 dates October 24–December 19, 2024. Multiplicity 0/1/2/3/4 corresponds to 794/4/395/3/9 games. Repetition cannot establish quote independence, bookmaker, capture time or intended revision.

Of 116 physical blocks, 110 cover exact schedules (408 games on 55 distinct dates). Two dates have a single complete block, 50 have identical repeated line vectors and three have different sums. All 384 overlapping full windows yield the same 55 dates and three ambiguous sums (one single, 51 agreeing). Eight of nine GS headers immediately precede a complete same-date block. Counts are structural, with zero new admissions.

| Date in 2024 | Literal U rows | Finding |
|---|---|---|
| Nov 7 | 2872/2875/2954/2957 and 2874/2877/2956/2959 | Both game conflicts have 6 in full windows and 5.5 only outside. Source identity unresolved. |
| Nov 15 | 3015/3020 | Complete sums 31 and 30.5 |
| Nov 20 | 3081/3086 | Complete sums 30 and 29.5 at manual 31.5 |
| Nov 24 | 3145/3146 | Single-game sums 6.5 and 5.5 |

**P3/P4 sensitivity added after structural inspection.** Only Nov 20 intersects the previously inspected 78 dates, 581 games, April 2, 2021–December 17, 2024. V13 finals via NHL API/SportsDataverse. Test whether this ambiguity reverses the 03:00 decision. Retain first ten warmup dates, then compare independent Poisson means at a common manual threshold. Adjust the raw constituent sum by the expanding prior manual-minus-sum average rounded half-up to 0.5. Rebuild subsequent history after either edit. No later rounded shifts changed. Equality is a push. No certified issue or quote cutoff. Research formulas only, outside frozen V11 scoring. All scenarios use 31 observed ISO weeks and 20,000 paired resamples, seed 20261218. Positive changes favor the raw control.

| Scenario | Dates/games | Brier raw → adjusted | Change [nominal 95%] | Log loss raw → adjusted | Change [nominal 95%] |
|---|---|---|---|---|---|
| Original 30 | 68/509 | .495389 → .497908 | +.002519 [−.032708,+.038395] | .692075 → .694551 | +.002476 [−.033394,+.039203] |
| Alternate 29.5 | 68/509 | .494644 → .496996 | +.002352 [−.032761,+.038159] | .691270 → .693622 | +.002352 [−.033432,+.039007] |
| Omit date | 67/504 | .498442 → .499229 | +.000788 [−.034289,+.036751] | .695237 → .695928 | +.000691 [−.034916,+.037388] |

No scenario meets the two negative upper bounds required for support. Overlapping retrospective sensitivities cannot validate calibration or prove equivalence. Original mean Over 42.42% raw and 48.71% adjusted vs 44.12% observed. No fresh independent calibration, EV, return, CLV, sizing or actual cash evidence. Quarantine all five conflicts and keep the original dataset unchanged.

**P5.** From the private input directory run python3 /path/to/scripts/research/nhl_gs_extension_blocks.py twice. [Output](../reproduction/nhl-gs-2026-12-18/extension_blocks.json) byte-identical. [Script](../../../scripts/research/nhl_gs_extension_blocks.py) and [source pins](../nhl-grand-salami-source-index.json). XML check confirmed all 14 conflicting cells literal. Independent Poisson recurrence reproduced 12 score means within 1.12e-16. No operational edits. Next prioritize new P0/P1 evidence. Otherwise test leave-one-season-out influence of the dominant 55-date season on the same fixed predictions without refitting or selecting a new model. Preserve the 728 proxy and 536 clone populations separately and keep prospective validation open.

## December 19, 06:00 CST | Overnight close, night of December 18

### Closing protocol, recorded before scoring

Continue P0–P5 without changing priorities. No new P0 receipt/readback or P1 exact issued-ledger evidence is available, so execute the 05:00 next action using only the hash-pinned 03:00 aggregate. Remove one season-end block at a time from the already-fixed paired Brier and log-loss changes. Reconstruct the remaining mean by exact sample-size weighting; do not refit, retune, change forecasts or inspect another model. Stability requires the challenger-minus-raw direction to agree for both metrics under every omission. Preserve the existing 31-week nominal intervals; no new interval may be inferred from aggregate-only season records. Expected deliverables: deterministic script/result, source-index pins, this reconciliation, branch commit and CI. Frozen V11, releases, registry, prices, tiers, Kelly, account data, wagers and ROADMAP remain untouched.

### 06:00 final analysis

**Objective and hypothesis.** Test whether the retrospective expanding-premium conclusion is seasonally stable. Baseline is the raw constituent game-line sum used as an independent-Poisson mean at the recorded manual threshold. Challenger adds the expanding prior manual-minus-sum premium rounded half-up to 0.5. Negative challenger-minus-baseline values favor the adjustment. The hypothesis required consistent negative Brier and log-loss changes across all leave-one-season-out views.

**Sources, population and chronology.** Input is [fixed_threshold.json](../reproduction/nhl-gs-2026-12-18/fixed_threshold.json), SHA-256 `b013cb82530c13b7d89182ef21bd433a9591ba6e11e88a1bfe19b8ad7cc587f9`. It is the verified 03:00 result from six private inputs pinned there, covering 68 evaluation dates, 509 V13 regular games and 31 ISO weeks from May 7, 2021 through December 17, 2024, after ten earlier warmup dates. Season-end counts are 3/55/5/5 for 2021/2022/2023/2025. Outcomes are V13 NHL API via SportsDataverse. Forecast and quote issue times remain uncertified. The 728 proxy and 536 clone populations remain separate and unused. No row, game, price or outcome was added at close.

**Method and result.** Exact weighted subtraction reproduced the committed overall changes to less than `1e-15`; two complete reruns were byte-identical. Positive values favor the raw baseline.

| Omitted season end | Dates omitted / remaining | Brier change | Log-loss change | Direction |
|---:|---:|---:|---:|---|
| none | 0 / 68 | +0.002519 | +0.002476 | raw better |
| 2021 | 3 / 65 | +0.008067 | +0.008303 | raw better |
| 2022 | 55 / 13 | +0.029603 | +0.030413 | raw better |
| 2023 | 5 / 63 | -0.003636 | -0.004055 | adjusted better |
| 2025 | 5 / 63 | -0.002639 | -0.002771 | adjusted better |

The leave-one-season-out range is `[-0.003636,+0.029603]` for Brier and `[-0.004055,+0.030413]` for log loss. Direction changes under two of four omissions. The previously verified overall week intervals also include zero: Brier `[-0.032708,+0.038395]`, log loss `[-0.033394,+0.039203]`. The hypothesis and seasonal-persistence gate fail. This is retrospective influence analysis on previously inspected outcomes, not out-of-sample or prospective validation. It does not prove equivalence and provides no calibration, price, EV, ROI, CLV, sizing or actual cash evidence.

**Verification and decision.** [Result](../reproduction/nhl-gs-2026-12-18/season_influence.json) SHA-256 `94636b0e3c92ddc74ac7f3d799255c45ddbac08261a3e1f948d8bc4e5d62e0ee`; [script](../../../scripts/research/nhl_gs_season_influence.py) SHA-256 `579dc739312cee489b3fa04f961f25045ee21028e45e08f326948c5eee40b73d`. JSON parsed, pinned-input assertion passed, exact overall reconstruction passed and two stdout runs matched the committed result byte for byte. Decision: retain the raw market-sum Poisson as a research control, preserve every frozen release and make no authority or operational change.

### Opening-plan reconciliation and full current plan

| ID | Opening priority | Verified overnight result | Close status / next action |
|---|---|---|---|
| P0 | Require operational receipt plus independent shared-SQLite readback; no import | No qualifying pair found or claimed | **BLOCKED.** Obtain actual receipt and independent readback; never infer synchronization. |
| P1 | Recover exact `NHL_V15_DAY0_RESEARCH_20261106.csv`, manifest and original spread timing | Four Dec 11–13 versions replayed numerically on 32 observations / 21 distinct games; exact Nov 6 issued ledger and spread quote timing not recovered | **PARTIAL/BLOCKED.** Recover original bytes, issue time, release and event parity. |
| P2 | Audit recovery blocks before outcomes; preserve 78-date baseline | 159 manual records classified; 78-date/581-game baseline reproduced; repeated-block, formula, extension and literal-cell audits completed; five game conflicts quarantined; zero new eligible dates | **DESCRIPTIVE COMPLETE; PRICING BLOCKED.** Keep conflicts excluded and baseline unchanged. |
| P3 | Compare only eligible forecasts with legal pushes and paired uncertainty | Exact V15 snapshot/GS replay; push mechanism, partial pool, settlement-target, fixed-threshold, source-conflict and season-influence diagnostics completed. No eligible direct matched price/forecast cohort | **RETROSPECTIVE DIAGNOSTICS COMPLETE; VALIDATION BLOCKED.** Need same-book timed quotes, issued forecasts, complete slate and official IDs. |
| P4 | Retain preregistered sensitivities and prospective protocol | A2 grid, 25/50/100 pool sensitivity, ambiguity scenarios and season influence completed. Prospective qualifying slates remain 0 | **OPEN.** Next evidence-bearing priority is a prospectively frozen, provenance-complete slate; do not tune old outcomes. |
| P5 | Publish hashes, exclusions and decision checkpoint only | Plan, source index, deterministic results and scripts updated; no model or wager authorization changed | **COMPLETE FOR THIS NIGHT; PLAN REMAINS ACTIVE.** Verify GitHub readback and CI. |

Plan A cross-link remains unchanged: A1/A2 complete; A3 partial and externally gated; A4 original approved solver unresolved; A5 exact frozen v0.1 registry and eligible prices blocked. P0/P1 take priority if evidence arrives. Otherwise the next safe task is read-only recovery of the exact November 6 issued V15 ledger or original spread quote checkpoint; if still absent, prepare the prospective paired-slate manifest without importing data. Do not promote models, change frozen V11 scoring, import account data, place wagers or claim operational modeldata synchronization without the required receipt and independent readback.

### Run integrity

The 22:00 opening was verified at `08b87f8`; 23:00, 00:00, 01:00, 02:00, 03:00, 05:00 and this 06:00 close have committed checkpoints. No verified 04:00 Grand Salami checkpoint exists; it is explicitly missing and no work is double-counted in its place. The private source bytes were not required or reread at 06:00 because the close used the hash-pinned aggregate and exact algebra only. No blocker requires an authorization change; user input is needed only to supply approved access to the actual shared SQLite/archive evidence or a provenance-complete prospective slate.
