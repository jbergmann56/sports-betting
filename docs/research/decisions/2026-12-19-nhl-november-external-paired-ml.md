# November matched moneyline benchmark recovery

Base c336ba55fc109c6a1869e6e28693f82c6fd6ed41 on PR #80. Recovered both exact archives identified in the migration chat from the ChatGPT Library. The [original](https://chatgpt.com/space/file/libfile_d1aa3a614580819192df72788eb5fb05) and [graded update](https://chatgpt.com/space/file/libfile_ecf6f19685588191a063e60d63438fef) passed ZIP integrity checks. The update contains a byte-identical copy of the original. The earlier source audit confirmed final goals and ordered teams against [official results for both dates](2026-12-19-nhl-migration-chat-november-baselines.md).

| Date | Publisher | Physical games | Publisher / Day-0 Brier | Publisher / Day-0 log loss | Leave-one-game range, publisher minus Day-0 log loss |
|---|---|---:|---|---|---|
| Nov 14 | MomentumNHL pure unblended | 14 | .253528 / .254314 | .699496 / .700920 | −.015150 to +.008993 |
| Nov 17 | PuckCast v2.0 live | 11 | .248092 / .251869 | .689053 / .696353 | −.018455 to +.004065 |

One home probability per game. Each publisher has one date and one calendar block. Both point differences favor the publisher but change sign under single-game omission. These ranges describe sensitivity, not between-week uncertainty. The dates were previously studied in the source chat. No fitting, multiplicity test, independent holdout, price-relative scoring or promotion decision applies.

The [verifier](../reproduction/nhl-2026-12-04/november_external_paired_ml.py) accepts the directory containing the two ZIP files and the December 18 results CSV. It pins both archive hashes and the result snapshot hash, joins by date, ordered matchup and exact model, checks the external forecast CSV against the original prediction ledger, and compares original probabilities and outcomes with the graded update. All 25 pairs reconciled. The original ledger labels the comparator Day-0 Champion and cites frozen parameters from the October 27 rollout. The separate binary release replay and independent pregame capture times are unverified. In particular the MomentumNHL archive records a November 17 snapshot check after the November 14 slate. Keep both cohorts retrospective and distinct from December and from the three independently timed publisher-only games.

The saved verifier reproduced the four published moneyline log losses to four decimal places. All 24 NHL research tests passed. Wider-suite exceptions remain as previously recorded. Next check the construction of MomentumNHL totals probabilities against the underlying publisher fields before scoring that separate market. Original frozen v0.1 segment identity remains outstanding.
