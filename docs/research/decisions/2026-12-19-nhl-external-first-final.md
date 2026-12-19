# First official final in the paired December 19 cohort

Scheduled run December 19 at 19:54 UTC. Open PR #80 base 0341546688c5a2a86f638eb9f1f2b33b0bff5f8d. The previous check found no December 19 final. At 19:54:57 UTC the official NHL score response showed Boston 2, New Jersey 5 (2026020567) as the sole completed game. Calgary at Florida was live and seven games were future. Grade one physical game under the predeclared moneyline and total-goal protocols. All eight other contracts remain pending.

| Displayed publisher forecast | P(NJD win) | Binary Brier | Natural-log loss | Projected goals | Signed / absolute error |
|---|---:|---:|---:|---:|---:|
| PuckCast | .6289 | .137715 | .463783 | 5.60 | −1.40 / 1.40 |
| MomentumNHL | .6220 | .142884 | .474815 | 6.64 | −.36 / .36 |
| Neutral moneyline | .5000 | .250000 | .693147 | | |

PuckCast assigned the winner slightly higher probability; MomentumNHL more closely estimated the seven total goals. One game on one calendar date offers no between-week uncertainty estimate. Exact publisher binary versions are unverified. No multiple-testing inference, independent Day-0 comparison, cohort-level ranking or model authorization follows. Grade the remaining eight as official results become available and report aggregate scores on the fixed cohorts.

## Verification and reproduction

GitHub recorded PuckCast ML at 14:56:53 UTC (29ffcc8), MomentumNHL ML at 15:53:10 UTC (4ca5cd1), and total projections at 16:55:34 UTC (12d5c86), before the 17:00 UTC scheduled start. Run the [pinned grader](2026-12-19-nhl-external-grading-check.md) at 9aedb28 with the private snapshot NHL_MOMENTUM_20261219_1552/score_1954_check.json under Gambling outputs. Its [official source](https://api-web.nhle.com/v1/score/2026-12-19) response SHA-256 is 255ee6013e3d4c3a2e8381057fc418fc33981349b0698f1b08ed2edbdc0ec1e3. The grader checks the schedule state, ordered teams, start time and enrolled identities before scoring. It reproduced the two score rows above. All 30 scoped tests passed with `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q`. Previously recorded wider-suite exceptions remain open.
