# NCAAFB scoring completeness — S01 (2026-12-04)

Operational betsheet presentation/release work paused at 15/19 milestones. Remediation targets existing scoring authority and data coverage, not automatic model promotion or new calibration.

## Reproducible findings

Latest updated ledger SHA-256 `d637237cd726f9208f558c5837cc622b166e443b2090f1c2dd3bb2da124bae32`: 90 model rows, 18 unconditional EV (Shadow V3), 2 additional conditional EV (Champion and Challenger on same integer spread), 70 with neither. 34 original spread eligibility exclusions, 17 ML eligibility exclusions, 1 ML probability explicitly withheld, 18 PFPA Under eligibility exclusions. Full Kelly 20 (including 2 conditional); adjusted Kelly, baseline EV, historical cash P&L all zero populated rows. Preserve null versus zero.

Pinned R13 archive SHA-256 `01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247`, tools/score_all.py: eligibility precedes forecast calculation for original spread and PFPA models; ML authority is expressly withheld. Champion has only Moderate and Strong calibrated groups. Challenger continuous function exists but extension outside original training/eligibility domain requires evidence and separate authority; do not equate conditional probability/EV with unconditional. No invented probabilities, recalibration or promotion.

## History and feature refresh

Schedule SHA-256 `fce369d41d9a63edd18d8e8a537010128a9d2a2cb73cb43cb57496018e670d08`: 764 completed prior games (weeks 1–13), 69 week 13. Finals SHA-256 `a3d0d31574f4df54d8024b9b016f2f56e799248f17cf7c16c9d4d8fc9b3`: 69/69 exact game IDs, teams and points versus schedule. Independently transcribed PFF's Nov 29 published Week 13 roundup (https://www.pff.com/news/college-football-scores-and-recaps-for-every-week-13-game), normalized seven explicit name aliases plus punctuation/diacritics, compared unordered team/score pairs: 69/69 matched, no unmatched pairs either direction. This validates scores, not home/away orientation, kickoff chronology or complete Weeks 1–12. Four week 13 and ten week 14 IDs locally assigned; no provider crosswalk authenticated. Official NCAA schedule search corroborates Louisiana Tech kickoff and NDSU matchup, but full page blocks access.

Executed original public R13 `tools/refresh_features.py --schedule SCHEDULE --week 14 --cutoff 2026-12-04T18:00:00Z --source-observed 2026-12-04T23:57:57Z --retrospective --output NEW_FILE` with unchanged archived schedule. 386 historical feature rows, 10 target rows, 10/10 target game IDs, max absolute difference zero for slope_diff, z, pfpa versus prior archived feature snapshot. This is retrospective recomputation with updated cutoff, not independent authentication of a pregame freeze or a new provider feed. No added game results. No scoring/model changes.

## Next gate

Recover exact original ML, spread and PFPA model evidence (including probability domain and original sizing). Classify each exclusion as eligible for unchanged numerical scoring, conditional only, unsupported or missing authority. Add persistent coverage tests that distinguish missing and zero, conditional and unconditional, scoring and eligibility. Verify Weeks 1–12 coverage and provider IDs, then investigate SP+ and cash/adjusted Kelly evidence. No daily betsheet release until separately resumed by user.
