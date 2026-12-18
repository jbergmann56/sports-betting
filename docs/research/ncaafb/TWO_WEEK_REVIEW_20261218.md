# Two-week outcome audit and paired forecast comparison

December 18, 2026, Central time. Research branch parent `35faf5532aabd52d2d3c3948b976e6e63119058b`. [PR #26](https://github.com/jbergmann56/sports-betting/pull/26) is closed and unmerged. This branch is the research record.

**Decision.** Retain the frozen policies. Shadow's small aggregate probability advantage reverses in Week 13. No game is independently timing-qualified. No promotion, refit, operational change, import, wager, cash attribution or sizing decision follows.

## Outcome and schedule review

Test whether the remaining 12 Week 13 saved finals match the schools' game orientation, scores and event dates. Use the original [batch 19 inputs and checksums](WEEK13_PRIMARY_BATCH19_20261217.md) and the [prior index](evidence/20261217_week13_primary_batch19/review.json). The first 57 IDs were excluded. Review the remaining IDs in retained start/game_id order, without selecting on estimates or results. Preserve four LOCAL_REVIEW identifiers and all original UTC values. This review does not certify the provider mapping, division or exact kickoff. The original undated secondary file remains unchanged.

| Game | Final, away–home | School date | Retained CT date |
|---|---:|---|---|
| [Liberty at Missouri State](https://missouristatebears.com/sports/football/stats/2026/liberty/boxscore/7881) | 52–29 | 2026-11-28 | 2026-11-28 |
| [Sam Houston at Florida International](https://fiusports.com/news/2026/11/28/football-secures-best-home-record-since-2019-with-victory-over-sam-houston-in-regular-season-finale.aspx) | 16–28 | 2026-11-28 | 2026-11-28 |
| [New Mexico State at Middle Tennessee](https://goblueraiders.com/sports/football/stats/2026/new-mexico-state-university/boxscore/15805) | 35–49 | 2026-11-28 | 2026-11-28 |
| [Troy at Arkansas State](https://astateredwolves.com/sports/football/stats/2026/troy/boxscore/8956) | 7–21 | 2026-11-28 | 2026-11-28 |
| [Jacksonville State at Delaware](https://bluehens.com/sports/football/stats/2026/jax-state/boxscore/35228) | 28–14 | 2026-11-28 | 2026-11-28 |
| [Air Force at New Mexico](https://golobos.com/news/2026/11/27/lobos-clinch-mw-title-game-berth-with-42-19-win-over-air-force) | 19–42 | 2026-11-27 | 2026-11-28 |
| [Boise State at Colorado State](https://csurams.com/sports/football/stats/2026/boise-state/boxscore/21978) | 49–28 | 2026-11-28 | 2026-11-28 |
| [San Diego State at Washington State](https://wsucougars.com/news/2026/11/29/cougar-postgame-notes-san-diego-state) | 14–20 | 2026-11-28 | 2026-11-28 |
| [Nevada at UNLV](https://unlvrebels.com/sports/football/stats/2026/nevada/boxscore/17836) | 14–34 | 2026-11-28 | 2026-11-28 |
| [Texas State at Utah State](https://utahstateaggies.com/sports/football/stats/2026/texas-state/boxscore/16764) | 31–37 | 2026-11-28 | 2026-11-28 |
| [Oregon State at Fresno State](https://gobulldogs.com/sports/football/stats/2026/oregon-state/boxscore/19140) | 38–10 | 2026-11-28 | 2026-11-28 |
| [Sacramento State at Hawai'i](https://hawaiiathletics.com/sports/football/stats/2026/sacramento-state/boxscore/31548) | 13–16 | 2026-11-28 | 2026-11-28 |

The [new source supplement](evidence/20261218_two_week/review.json) includes both schools for Air Force and San Diego State. Washington State's postgame note was published Nov 29. The visiting school's Nov 28 recap confirms the game date. The [Air Force preview](WEEK13_OFFICIAL_SCHEDULE_20261206.md) supports Friday Nov 27 at 21:30 UTC. The retained non-TBD start is 24 hours later. Bowling Green's 3:30 local schedule still requires a zone inference. Do not infer actual kickoffs from scheduled times.

| Retained clock | Games | Date agrees | Date differs | Quoted | Quoted dates differing from roster |
|---|---:|---:|---:|---:|---:|
| TBD | 41 | 1 | 40 | 29 | 28 |
| Non-TBD | 28 | 27 | 1 | 21 | 1 |
| Total | 69 | 28 | 41 | 50 | 29 |

All 69 scores matched. [Game-level date crosswalk](evidence/20261218_two_week/dates.csv) compares the Central calendar date of the original schedule instant to the school event date. Every TBD value is 05:00 UTC, 23:00 Central the prior day. For 38 of 41, its UTC calendar date equals the school date. Florida Atlantic–East Carolina and Tulane–South Florida were two calendar days later than retained CT. Tulsa–UTSA already matched CT. A universal one-day correction would introduce errors. Across all 50 quoted games the board's scheduled Central date matches the school date, including 29 disagreements with the old roster. The [workbook six-hour ambiguity](WEEK13_CLOCK_LINEAGE_20261206.md) and exact observation times remain separate issues.

## Forecast question and data

Does frozen `NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119` improve probability scores over an identical-price market anchor across both weeks? Include each quoted physical game once regardless of tier, pass, selection or sign. Exclude 19 Week 13 games lacking the snapshot. No extra rows for mirrored sides. Preserve unsupported states as defined by the [probability contract](PROBABILITY_OUTPUT_CONTRACT.md).

- Week 12, Nov 19–21. Use all 61 games in NCAAFB_WEEK12_COHERENT_SHADOW_V3_PREGAME.csv and NCAAFB_WEEK12_FORWARD_SETTLED_61_20261124.csv, joined on both IDs, line and paired prices. [Frozen source checksums](evidence/20261205_probability_contract/acceptance.json) and [outcome hashes](SHADOW_V3_OUTCOME_COMPARISON_20261204.md). Features declared through Nov 15. Quotes Nov 17 13:44:23.846721 UTC, freeze Nov 19 14:49:08.979391 UTC. Stale prices retained. The manifest reports 762 training rows and beta 0.3930206998877582. Training feature and quote chronology remains unverified.
- Week 13, school dates Nov 24–28, retained roster Nov 23–28 CT. Match [archived Shadow sides](evidence/20261206_week13_contract/shadow.csv) to week13_finals.csv, R13 schedule and the Nov 25 evening board with the [pinned files and aliases](evidence/20261206_week13_contract/summary.json). Match both prices, opposite lines and complementary vectors. R13 declares Nov 24 00:00 UTC, observed Nov 27 03:50 UTC. No verified cutoff for this snapshot. The quote CSV and replay workbook have saved-file creation stamps Nov 26 00:17:51 and 01:10:03 UTC respectively. Export metadata cannot authenticate upstream capture, computation or revisions. Retain null quote/score clocks.
- For the [paired extract](evidence/20261218_two_week/paired.csv), away margin is away points minus home points. Add the away line to grade cover, push or home cover. Normalize paired American implied probabilities by their sum. Reconstruct only the market baseline using the frozen V0 integer margin distribution (sigma 15.803, multipliers 3.091 at ±3 and 2.853 at ±7), solving for the paired decisive probability. The source parameter SHA-256 is `aee4ca9e0623199ce0f823e179a31e3f27e2d4cce12dfc8e724c243b5bc784f3`. Read Shadow vectors unchanged. No model fitting.

## Results and uncertainty

Three-way Brier is the sum of squared probability errors per game. Log loss uses natural logs. Lower is better. The paired gain is market loss minus Shadow loss. For each comparison draw 20,000 paired game bootstrap samples within weeks, keeping week sizes fixed, NumPy seed 20261218. Percentile intervals condition on two weeks and fixed estimates. They do not measure between-week instability, repeated-team dependence or parameter uncertainty.

| Three-way | Games | Pushes | Brier market / Shadow | Log loss market / Shadow | Log gain (95% interval) |
|---|---:|---:|---:|---:|---:|
| Week 12, prior reference | 61 | 4 | .557520 / .550139 | .876835 / .869344 | +.007491 [−.00064, .01555] |
| Week 13 | 50 | 1 | .517694 / .520236 | .753431 / .755999 | −.002567 [−.01050, .00484] |
| Combined | 111 | 5 | .539580 / .536669 | .821248 / .818288 | +.002960 [−.00267, .00853] |

Pooled Brier gain .002911 [−.002628, .008397]. Leave-one-game-out log gains stay positive (.00233–.00382), but leaving out Week 12 reverses the result. Shadow expected 2.179 pushes and the market anchor 2.180 across 62 whole lines (49 half lines cannot push). Five pushes warrant monitoring. Only one occurred in Week 13.

**Decisive sensitivity.** Exclude the five pushes, normalize Shadow by win plus loss and use paired no-vig prices directly. Across 106 games market / Shadow binary Brier .249775 / .248215 and log loss .692697 / .689578. Shadow averaged 49.79% away cover vs 44/106 observed (41.51%), market 49.84%. Mean absolute probability change was 1.26 percentage points. Week 13 log gain remained negative in both TBD (29 decisive, −.002717) and non-TBD (20 decisive, −.002459) groups. Roster flags alone do not account for the reversal. [All metrics and sensitivities](evidence/20261218_two_week/results.json).

**Original positive signal subset.** Keep the frozen Week 12 positive side and Week 13 RESEARCH_POSITIVE label. Week 12 went 7–3, Week 13 went 2–3, total 9–6 with no pushes. Wilson 95% interval 35.7–80.2% assuming independent outcomes. The average conditional estimate was 53.05% vs market 50.07%. Paired three-way log gain .00527 [−.02492, .03343]. The other 96 games gained .00260 [−.00189, .00704]. Week 13's five signals retain Pass (shadow research) and no authorization. [Segment IDs and diagnostics](evidence/20261218_two_week/segments.json). This is an exploratory slice with no tier or Kelly change.

### Selective estimates

Use the original [spread](evidence/20261205_probability_contract/acceptance.json) and [shared](evidence/20261205_shared_component_contract/acceptance.json) Week 12 projection hashes and Week 13 records. Match event, side, line and prices. Only Iowa State +2.5 and Arkansas +14.5 share full three-way support. Tennessee +1 adds one conditional-only comparison. For all three decisive spread selections, binary log losses were .69330 market, .72435 Shadow, .75478 Champion V2 and .76088 Continuous v1. No separately authenticated Challenger 2. No gate expansion.

[Selective rows and loss metrics](evidence/20261218_two_week/selective.json) retain six archived shared ML sides (five Week 12, one Week 13), one win. Market / model binary Brier .14737 / .15082. Week 13's scalar is an archived diagnostic only. Two Week 12 half-point Unders won (Brier .25002 / .20661). Temple–Memphis 35–31 pushed at 66. Its conditional 54/99 remains unsupported as a full vector and is excluded. These samples cannot establish calibration, superiority or optimal prices.

### Independent adjacent work

The [Dec 18 postseason decision](https://github.com/jbergmann56/sports-betting/blob/8d0260f106bf811f649b38fbb04167a84fdd1293/docs/research/decisions/2026-12-18-ncaafb-bowls.md) reports 274 training and 119 held-out games for a separate research candidate. It uses retrospective ESPN inputs, a different R13 archive digest and separate targets. Do not pool with this study or transfer authority. The local historical receipt is needed to independently reproduce that branch's claims.

## Prospective evidence and remaining work

The [read-only screen](evidence/20261218_two_week/pregame_screen.py) checks pregame probability-contract JSONL before grading. Screen every supported estimate independent of eligibility. Preserve the unsupported denominator. For a new manual board retain original source bytes and times separately. Preserve training history and feature availability, exact quote and execution receipts, model identity, both sides, line, prices and kickoff source. Freeze and independently timestamp the complete forecasts before kickoff. Keep outcomes in a later append-only record.

To use this screen supply the probability-contract fields with settlement_status UNSETTLED and the following evidence references or equivalent fields mapped from the source. Use snapshot_saved_utc for the independent forecast save time, quote_receipt, feature_receipt, training_receipt, forecast_receipt and kickoff_source for the supporting records. Run `python3 pregame_screen.py path/to/snapshots.jsonl`. The checker only flags records for human or independent evidence review. It cannot authenticate a receipt or infer pregame availability. Verify the bytes, source scope, release and actual chronology before admission. Retain one prespecified initial snapshot per game/market/release for primary evaluation, preserving later snapshots separately. Report full-population paired losses, push rates and calibration by week before examining selected subsets. No live odds retrieval or automatic wagers.

The 732+828 archived side records include 131+103 supported vectors and 1,326 unsupported. All 234 supported records lack an independently verified feature cutoff. All 103 Week 13 supported rows also lack exact quote and score times. Zero prospective or timing-qualified admissions. Exact historical training clocks, the original Week 13 outcome receipt, four provider crosswalks, distinct Challenger 2 and the original R47 90-row ledger with matching inputs and receipt remain unresolved. Saved originals, current project files, related GitHub branches and connected Drive filenames were checked. No new native receipt identified. No ROI, actual cash P&L, calibrated Kelly, tier optimization or portfolio result.

## Reproduction and run status

From [the evidence directory](evidence/20261218_two_week/) run `python3 -m unittest discover -s . -p 'test_*.py' -v` and `python3 paired_audit.py` (NumPy 2.3.5, SciPy 1.17.0). Ten focused tests passed including independent Week 12 reference values, refund and side symmetry, invalid data, chronology, duplicate and eligibility checks. Output reproduced byte-for-byte. The primary script reproduces results.json. A separate [transformation parity check](evidence/20261218_two_week/parity.json) matched 150/150 archived components on 50 games to within 7.22e−16 using the Nov 25 raw slope difference joined by event ID, frozen beta 0.3930206998877582 and the paired market center. No standardized Z was substituted. This narrows the explanation for Week 13's loss reversal without proving when the slopes were known. The additional source and subgroup tables are separate evidence. Prior 18 review hashes plus batch 19, 69 unique target rows inside 765 schedule entries, the original archive/member, all six Week 13 projections and both regenerated Week 12 projection hashes were checked. No evaluator or operational code changes.

The nine Dec 17 22:00 through Dec 18 06:00 Central scheduled attempts recorded no_update after 0.377–2.191 seconds each. The Dec 17 06:00 successful run took 180.2 seconds. There is no diagnostic trace establishing the cause. Removed the stale checkpoint from the existing task and verified that the revised live-branch instructions and unchanged hourly schedule are active. Delivery still needs a scheduled observation.

## Whole-number spreads

Follow-up at parent `a8c32bf3d87583b8af4fba58901b5f43df737ab7`. Does the excess push count generalize outside Week 12, especially at absolute spreads 3 and 7? Read NCAAFB_SLOPE_SIGNAL_FORWARD_VALIDATION_ROWS.csv with its original SHA-256 `3e9f0027c5e4e5a11aa1d373c07eef0df7712888dad63847ecf67bbf95f1ad30`. Preserve the 762 training, 142 historical holdout and 67 Week 11 rows as distinct cohorts. No refitting. No data outside the saved cohorts. Count pushes when away margin plus spread equals zero. Exclude half lines from the rate. Historical rows contain margins and lines, with no saved full push vectors for this comparison.

| Sample | Games | Pushes / whole | At ±3 or ±7 | Other whole |
|---|---:|---:|---:|---:|
| Training, 2018 and 2020–22 | 762 | 11/405 | 4/82 | 7/323 |
| Holdout, 2024 weeks 10–12 | 142 | 2/66 | 2/22 | 0/44 |
| 2026 Week 11 (retrospective for V3) | 67 | 2/27 | 1/7 | 1/20 |
| 2026 Week 12 | 61 | 4/35 | 2/9 | 2/26 |
| 2026 Week 13 | 50 | 1/27 | 1/10 | 0/17 |

The 2024 holdout has pushes by week of 1/19, 1/25 and 0/22. All 142 rows lack quote_utc, score_utc and start_utc. Its label is a historical split, with no verified prospective or as-of evidence. In the two-week paired sample 3/19 key lines pushed (15.8%, nominal Wilson 95% 5.5–37.6%) vs 2/43 others (4.7%, 1.3–15.5%). Shadow expected 1.227 and 0.952 respectively. Convolving each game's Bernoulli mass under independence gives a 6.56% chance of at least five pushes overall, 12.06% for at least three on key lines and 24.62% for at least two elsewhere. These are exploratory, post-selection sensitivities. The cohorts, weeks and team effects are not interchangeable. The results do not establish a stable push calibration error or justify changing the key multipliers.

Run `python3 push_support.py /path/to/NCAAFB_SLOPE_SIGNAL_FORWARD_VALIDATION_ROWS.csv` in the evidence directory. [Counts and sensitivity results](evidence/20261218_two_week/push_support.json). An independent SQLite aggregation agreed for every historical year. The suite above now passes 12 tests including sign handling and the exact tail on a synthetic pair.

**Next.** Check the next scheduled report and screen new pregame evidence. If none is admissible, follow up the separate Dec 18 postseason research receipt and archived prediction ledger on the bowl branch. Verify whether any original timestamped forecasts, paired benchmarks and outcome-only records can be joined within their own release domain. Keep these separate from regular-season V3. If inputs remain unavailable, report exact missing paths and preserve the frozen release.
