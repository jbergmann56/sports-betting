# Do season openers belong in the training sample?

December 29, 2026 from 8:23:04 a.m. Central. [Research PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 0085338da5b64f6832fb96339465948ccd990e83. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Pregame watch](2026-12-29-nhl-prospective-watch.md).

**Excluding games with an empty team history from training changed log loss by +0.000054 on 142 decisive games.** The block interval spans zero. Every eligible game in the comparison had at least ten prior games per team. These results tell us little about scoring early-season games themselves. Day-0 remains champion.

## What the historical releases required

Revisited the [Gambling cleanup and progress chats and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Verified the release files and original inputs separately.

- **V2.** NHL-OU-AUTH-V2-2026-10-07 used the previous league season for its champion reference. The [frozen 2024–25 records](2026-12-29-nhl-original-v2-totals.md) agree on 633 of 1,400 prior totals above 6.5 across all 1,398 target games. It needs no current team game for that reference. The 59 price-specific entries and their challenger values are distinct. Package SHA-256 2ee416d4e51e6d70ef0bcd49982484b01b7ebe4abb192e1bf1480d310148eecd.
- **Training.** For NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22, 81 of 5,599 training games had a team opener. Six missing features on exactly those records used the binary's fitted medians. Combined scoring environment 6.2, acceleration 0, home and away matchup means 3.1 each, rest difference 0 and back-to-back count 0. [Frozen training recovery](2026-12-29-nhl-v15-count-training.md). Binary SHA-256 88dde89dcd47d4264e455bbc313cc79571eaf4be3547faf9ef7ce6fd4f1166ff.
- **Daily V15.** The original score_next_slate.py (SHA-256 9068f17e2248aa5d658a8b2fef9beb33bf4645bdccf3aee5665d27908bd8d2ff) builds all team states before scoring. An empty history for one team stops that submitted slate. It rejects current or later dates but relies on the supplied file for the season boundary. It uses available shorter windows, fixed team priors and a 49-day early-season flag. Six historical dates covering 23 selected games would encounter an opener in a full same-season slate. This is a dependency check, not a claim about historical execution.
- **Frozen check.** Independently rebuilt all 12 inputs per game from the 167 supplied September 29–October 23 results, 32 team priors and October 24 frozen market fields. [All 12 goal means](../reproduction/nhl-2026-12-04/opener_features.csv) matched exactly. Five games had a team with fewer than ten earlier results. Minimum eight. This checks file consistency without certifying original bookmaker receipts.

## Did another quote solve the input timing gap?

Verified 1,584 archived sides for ML, PL and OU across 39 responses using [the original market records](../reproduction/nhl-2026-12-04/edition_market_pairs.csv). Matched each of [264 totals snapshots](../reproduction/nhl-2026-12-04/opener_clocks.csv) on 218 games to the prior team IDs and end minutes. Require the entire end minute to have elapsed. Evaluate availability of the results used by the date-based inputs. A game in progress is different from a season opener. Separate features such as league strength still require their own timing checks.

| Team inputs | Selected | Alternatives |
|---|---:|---:|
| Both populated and complete | 190 | 9 |
| At least one opener only | 16 | 29 |
| Pending result only | 9 | 4 |
| Opener and pending result | 3 | 4 |

All 46 alternatives on 32 games preceded the selected snapshot. None changed team-history eligibility. The wider inventory adds 32 snapshots to the earlier 232-edition search.

[Compared the original V2 archived price fields directly](../reproduction/nhl-2026-12-04/opener_v2_terms.csv) with all 146 retained 2024–25 totals snapshots. The 31 selected 6.5 totals expand to 48 snapshots on 32 games with prior-season inputs available. Exact matches to the line and both V2 prices at any line expand from 10 selected games to 34 observations on **20 games**. At 6.5 the count rises from three games to 14 observations on **nine games**, sharing only three responses. Winnipeg at Edmonton on October 9, 2024 illustrates the change. The October 7 18:11:30 UTC snapshot shows 6.5 at −105 / −115. Both October 9 snapshots show 6.0. Preserve each observation. None of the 20 had complete, nonempty team inputs at capture. That limits V15-like history tests. V2's prior-season league reference does not face that constraint, but the model release came later and no contemporaneous issuance was verified.

## Fixed training comparison

[Protocol](2026-12-29-nhl-opener-protocol.md) pinned before refitting, SHA-256 d27e3c9ebccdf63c770c52afe2bab39b354165b83ed95c5511ae98c9232a8ed0. Reproduced all [parent structural predictions](2026-12-29-nhl-count-forward-results.md). NHL-COUNT-STRUCT-HISTORY-v1 retains the same ten structural features, Poisson penalty and expanding seasons from 2021–22, omitting opener training rows. No market fields used for fitting. [Fit records](../reproduction/nhl-2026-12-04/opener_fits.csv) retain 2,759 games through June 13, 2023 after excluding 42 and 4,140 through June 24, 2024 after excluding 61.

From 218 boards, 175 pass team and league completion checks. Exclude 12 observations from the season ending 2023 by design and 16 openers from the remaining 163. The [147 game forecasts](../reproduction/nhl-2026-12-04/opener_predictions.csv) span November 28, 2023 to June 4, 2025, 25 dates and 24 responses. Exclude five pushes from conditional Over scoring. Seasons were previously inspected, including the original holdout ending 2025. This is retrospective season-forward research. No native prospective outcomes accessed.

| Conditional Over | Mean forecast | Observed | Brier | Log loss |
|---|---:|---:|---:|---:|
| Normalized Bovada | 50.18% | 49.30% | 0.25167 | 0.69650 |
| Expanding parent | 50.36% | 49.30% | 0.25348 | 0.70024 |
| Excluding openers | 50.31% | 49.30% | 0.25351 | 0.70030 |

[Paired log-loss differences](../reproduction/nhl-2026-12-04/opener_tests.csv) use one game per observation and 17 Monday-based blocks linked by common response. HISTORY minus EXP 95% interval −0.000195 to +0.000304. Omitting a block ranges from −0.000020 to +0.000110. HISTORY minus market +0.00380 (−0.02045 to +0.02805). EXP minus market +0.00375 (−0.02043 to +0.02792). All three Holm-adjusted p-values are 1.00. The small blocks and prior inspection limit inference.

[Calibration](../reproduction/nhl-2026-12-04/opener_metrics.csv) varies by season. HISTORY forecast 48.87% against 40.58% observed on 69 decisions, then 51.66% against 57.53% on 73. The pooled slope is only 0.041. In the [highest market band](../reproduction/nhl-2026-12-04/opener_bands.csv) the observed Over rate was 13.27 percentage points below the market across 38 decisions. HISTORY tracked the market within 0.02 points on average there. No subgroup test or promotion.

Next evaluate games with one to nine prior results on the full historical schedule using goals alone. The [October 7 v0.1 replay](2026-12-29-nhl-champion-registry-lineage.md) and discovery stay blocked for missing original dispatch, boundaries, missing-input rules and matched pregame issuance. No production or sizing change, price substitution, cash inference or new authorization.

## Verification

The first summary stopped on an empty short-history stratum. Added an explicit zero denominator and blank statistics, preserving the sample and design. Ran [python opener_history.py](../reproduction/nhl-2026-12-04/opener_history.py) twice from the reproduction directory with the original Gambling/outputs, recovered authority ZIP, Downloads and receipt caches. All eight output hashes repeated. Prediction SHA-256 578cffade6c2aac0916ea6f1ff2ea4811e0eb10c047f7f33c9932a7a798566a6. [Seven focused tests](../reproduction/nhl-2026-12-04/test_opener_history.py) passed with `python -m unittest test_opener_history -q`.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 387 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 8:31 a.m. Central.
