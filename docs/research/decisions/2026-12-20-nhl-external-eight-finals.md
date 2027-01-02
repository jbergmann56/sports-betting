# Paired December 19 publisher forecasts through eight finals

December 20, 03:07 UTC scheduled run. PR #80 base 6c1bc811855e020d9cc04441e55d565a843f13a6. Five new finals took the cohort from three to eight. TBL beat TOR 5–1, STL beat WSH 5–2, CBJ beat LAK 6–5, MTL beat MIN 4–3 and WPG beat DAL 4–2. SJS at VAN was live at the cutoff. Its partial score is excluded.

| Displayed forecast | ML games | Mean Brier | Mean log loss | Paired total games | Mean absolute goal error | Mean signed goal error |
|---|---:|---:|---:|---:|---:|---:|
| MomentumNHL | 8 | .224921 | .641864 | 7 | 1.392857 | −.570000 |
| PuckCast | 8 | .242283 | .676257 | 7 | 1.614286 | −.928571 |
| Neutral ML | 8 | .250000 | .693147 | | | |

MomentumNHL's standalone total MAE is 1.266250 on eight games. Its head-to-head total comparison excludes STL–WSH because PuckCast published no score projection there. Signed error is forecast minus actual.

Assuming the ninth game finishes as enrolled, MomentumNHL has lower full-slate moneyline loss under either winner. Enumerate the two winners, append each to the eight fixed outcomes and calculate nine-game means from the frozen probabilities. PuckCast minus MomentumNHL Brier / log loss is +.014244 / +.028137 for an away win, +.017044 / +.033868 for a home win. These are deterministic endpoint calculations; the actual ninth grade remains pending. One calendar date cannot establish cross-week uncertainty. No fitting, multiplicity inference or authority decision. Grade the remaining official final and publish the complete cohort.

## Verification

The [official NHL response](https://api-web.nhle.com/v1/score/2026-12-19) at 03:08:00 UTC has SHA-256 9f1f5f338ee40ca085abe709f7f4d4c5883ba33a5c5889301af2a4b8103b16c8. Private snapshot NHL_MOMENTUM_20261219_1552/score_dec20_0307_check.json under Gambling outputs. Run the [paired grader](2026-12-20-nhl-external-paired-denominators.md) at 6c1bc81 with this file. It reads the pre-start forecasts pinned at 12d5c86, groups by physical game, and checks official identity and final status before scoring. Exact publisher binary versions remain unverified. All 512 sample-membership checks and all 30 scoped research tests passed (`python -m unittest discover -s scripts/research -p "test_nhl*.py" -q`). Previously recorded wider-suite exceptions remain open.
