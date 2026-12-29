# V15 led on December totals, with little separation outside seven-goal lines

December 29, 2026, started 12:29:41 p.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) base 3777f4eb0fed94afb39c88e6476ad06fc26578f5, main a49a4a255f3df1a775e8b55cc466081980d8decd. **Retain Day-0.** V15's average ranked error was .002986 lower on the same 65 games, but it was .000810 higher in the second week. The difference fell to −.000036 on the 62 games without a seven-goal line. Only two weeks were available and both had already been examined.

## Results on matching contracts

The [registered comparison](2026-12-29-nhl-december-three-model-protocol.md) asked whether the [four-date result](2026-12-20-nhl-ordered-totals-score.md) persisted on [five intervening dates](2026-12-26-nhl-v11-retrospective-totals.md). Each row uses the same contracts for all models. Day-0 OU V1 dated October 25 is the reference. Week 8 is Legacy SegmentChampion (research). V15 is Conditional Count V6 dated October 22. Report one result per physical game, with Over, Push and Under as separate classes. Lower scores are better. The primary ranked error averages squared errors on Over and Under indicators. Full Brier sums all three. Log loss uses the natural logarithm without clipping.

| Population | Games | Day-0 ranked | Week 8 minus Day-0 | V15 minus Day-0 |
|---|---:|---:|---:|---:|
| All, equal games | 65 | .246835 | +.000924 | −.002986 |
| All, equal dates | 65 | .245258 | −.001010 | −.002028 |
| Dec 11–13 | 21 | .246626 | +.008230 | −.010939 |
| Dec 14–19 | 44 | .246935 | −.002563 | +.000810 |
| Native SQLite editions | 35 | .247482 | −.002131 | +.002764 |
| Git forecast records | 30 | .246081 | +.004489 | −.009694 |
| Integer totals | 28 | .251404 | +.004306 | −.008360 |
| Half-goal totals | 37 | .243378 | −.001636 | +.001081 |

The two week rows give both possible estimates when leaving out one Monday week. Both challengers reverse direction. Source groups overlap weeks and differ in dates. Their differences cannot isolate the effect of provenance. The study has no fresh holdout or defensible clustered significance test. No multiplicity or tier claim. [Per-game forecasts, classes and losses](../reproduction/nhl-2026-12-04/december_three_games.csv) · [Scores by date, week, evidence and line](../reproduction/nhl-2026-12-04/december_three_summary.csv).

| Forecast | Expected pushes / 3 observed | Full Brier | Log loss | Push and non-push contributions to Brier difference | Push and non-push contributions to log difference |
|---|---:|---:|---:|---:|---:|
| Day-0 | 2.79 | .537063 | .825902 | Reference | Reference |
| Week 8 | 4.74 | .538414 | .813303 | −.000497 and +.001848 | −.045562 and +.032963 |
| V15 | 4.43 | .530369 | .801869 | −.000722 and −.005972 | −.041369 and +.017336 |

Brier contributions separate the push indicator from the other two indicators on every game. Log contributions separate actual pushes from decisions, with both divided by 65. The three pushes explain more than either challenger's pooled log improvement. This does not establish better push calibration.

## Additional checks after inspecting the comparison

[Omitted each game separately and all sevens together](../reproduction/nhl-2026-12-04/december_three_omit.csv). Anaheim at Toronto on December 13 pushed at seven. The push probabilities were 2.10% Day-0, 16.55% Week 8 and 14.30% V15. Omitting this game reverses the log comparison for Week 8 to +.019488 and V15 to +.005588. V15 retains lower ranked error under all single-game omissions. Removing all three sevens reduces its ranked lead to .000036 and reverses its full Brier and log differences to +.002135 and +.007938. The [prior Day-0 investigation](2026-12-29-nhl-integer-totals-results.md) found half-goal rows in the denominator at seven. No forecast was changed.

[Independently checked PR #99's exact-six record](https://github.com/jbergmann56/sports-betting/blob/d8243977939c8a58c8b875f738c90d4968343882/docs/research/results/2026-12-29-nhl-plan-a-individual-06ct-week8-exact-six-push-resolution-1233ct.json) against the native vectors. All 39 squared push errors agree within 4.5e−10. For the 12 decided games, divide Over probability by Over plus Under, then score against Over. This supplies the [Week 8 direction comparison](../reproduction/nhl-2026-12-04/december_three_six.csv) unavailable in the other projection. Day-0, Week 8 and V15 respectively scored .072039, .079287 and .077812 for push Brier on 13 games, and .267278, .276231 and .256831 for direction Brier on 12. One push, Rangers at Flyers. No additional games or write to PR #99.

## Evidence and exclusions

- Consulted the [original training records](2026-12-29-nhl-original-training-sources.md). The two official schedules are NHL_V15_SCHEDULE_20261229T1645Z under Gambling/outputs, [December 7](https://api-web.nhle.com/v1/schedule/2026-12-07) SHA-256 646ced5fff1db0a1dee3434b0224e96da71e1d7aeaf402f8fcec4a18218237f0 and [December 14](https://api-web.nhle.com/v1/schedule/2026-12-14?check=20261226T061008Z) f4e7ac8311a12cb28a08e97df3d50a096da5c20914ce3d2bcbcfe07133d390df. Verified 66 official IDs, ordered teams, dates and finals. The remaining-slate archive omitted Chicago at Ottawa, December 18, ID 2026020560. UNSCORED. The nine daily counts were 4, 13, 4, 5, 11, 4, 8, 7 and 9.
- On December 14–18 reassembled the [selected native records](../results/2026-12-26-nhl-v11-output-identities.csv) from read-only SQLite 2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20. Collapsed December 14 duplicates. Excluded superseded December 16 and 17 runs. Matched all 70 sides, lines, recorded prices, opposing vectors, exclusive feature dates, release and file identities. Reconciled all 35 earlier Day-0/V15 and Day-0/Week 8 results. Run starts preceded scheduled starts. No independent issuance or bookmaker timing implied.
- For December 11–13 and 19, the [comparison code](../reproduction/nhl-2026-12-04/december_three.py) pins four Git JSON files at 66d9f2d40e5091ab741f5073bf648354b32c074e. Checked the previously scored totals, complete vectors, published release mapping, official game identities, run starts and the final pending result. December 11–13 include feature chronology summaries. For December 19 the [original verification code](https://github.com/jbergmann56/sports-betting/blob/66d9f2d40e5091ab741f5073bf648354b32c074e/scripts/research/nhl_plan_a_dec19_expansion.py) checks earlier team history and releases. Its saved results provide indirect evidence. The four original ZIPs were unavailable for independent verification of inputs and opposite-side terms. These rows carry the expected ZIP hash and source_rehashed=0. Include them only as archived forecast comparisons. The native rows carry the verified V15 CSV digest and source_rehashed=1. No unverified odds were used to estimate value.

## Recovery and verification

The [17 source hashes](../reproduction/nhl-2026-12-04/december_three_search.csv) had zero matches in either SQLite file index or in 4,067 objects including nested members from 2,043 registered model and public market sources. Local searches in Gambling, Downloads and dated Drive filenames also yielded no original ZIP. The [seven pinned Git histories](../reproduction/nhl-2026-12-04/december_history.py) included main, PRs #80, #94 and #99 and earlier Plan A records. [6,720 distinct file versions](../reproduction/nhl-2026-12-04/december_history_inventory.csv) produced 7,026 checks including members. No exact source digest matched. [543 registry text hits](../reproduction/nhl-2026-12-04/december_history_matches.csv) include 510 Markdown, 20 Python, nine JSON and four CSV versions. The three early composite matches are Markdown references. No verified October 7 executable release emerged. This bounded signature search cannot rule out alternate names, encodings or unexamined storage.

Rechecked the October 6 prospective registry mentioned in the separate Plan A chat. SHA-256 51a7152c44982ed2119e8e457994821b9c2b9c3c5950382f68cefe316c65d9c1 matches the [12-row list](2026-12-29-nhl-champion-registry-lineage.md). It does not establish the [October 7 composite intervals, dispatch or missing-input rules](2026-12-29-nhl-october-registry-delivery.md). Keep v0.1 replay and dependent discovery blocked. No changes to probability, tiers, stakes, authorizations, cash records or the daily application. [Today's watch](2026-12-29-nhl-prospective-watch.md) remains sealed. Next [check whether whole historical slates came from one capture](2026-12-29-nhl-slate-receipt-protocol.md).

From root ran `python scripts/research/nhl_totals_ordinal_replay.py` and reproduced all four date contrasts. From the reproduction directory ran `python december_three.py --save`, `python december_three_search.py --save`, `python december_history.py --save`, and `python december_three_six.py --save`. The main and source-search digests repeated. [Ten focused tests](../reproduction/nhl-2026-12-04/test_december_three.py) passed with `python -m unittest test_december_three -q`. Repeated the [lineage commands](2026-12-29-nhl-champion-registry-lineage.md) and `python market_coverage_registry.py C:/Github/Sports-Betting/data/gambling.sqlite` with unchanged outputs. Four lineage tests passed. From root, `python -m unittest discover -s tests -p "*pre2023*.py" -q` passed four and `python -m unittest discover -s tests -p "test_nhl_run_pins.py" -q` passed eleven.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 580 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 12:42 p.m. Central.
