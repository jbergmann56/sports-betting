# October 29 Kelly experiment and the 14 games used for fitting

December 29, 2026, 2:26–2:32 a.m. Central. [Research PR #80](https://github.com/jbergmann56/sports-betting/pull/80), starting head affed07e68c0bc322db37fbe2604612c90aa26f8. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Pregame watch](2026-12-29-nhl-prospective-watch.md).

**All three published Brier differences reproduce from the archived forecasts. Each reverses direction between dates.** The [October 29 report](https://chatgpt.com/c/6adfd6ea-a168-83ea-97ca-49b504cbeaa4) identifies these games as training inputs for an experimental posterior. Keep them out of independent tests of that fitted version. The reconstruction validates the underlying model comparison. The posterior and portfolio calculation have not been reproduced.

## Results

Day-0 loss minus challenger loss. Positive favors the challenger. Use each game's mean over the two sides, with the original three-class Brier sum for win, loss and push. On markets without pushes this is twice the binary Brier score. Log loss uses natural logs with the archived 1e-12 floor. Preserve the one realized totals push. No prices, EV, sizing or account outcomes were used.

| Comparison | Oct 27 Brier gain, 10 games | Oct 28 Brier gain, 4 games | Day-0 Brier | Challenger Brier | Pooled gain | Equal-date gain | Pooled log gain |
|---|---:|---:|---:|---:|---:|---:|---:|
| ML joint | +0.01076 | −0.00269 | 0.47661 | 0.46969 | +0.00692 | +0.00404 | +0.00684 |
| PL joint | −0.02634 | +0.02949 | 0.42323 | 0.43362 | −0.01039 | +0.00157 | −0.01212 |
| OU Conditional Count | +0.05032 | −0.04449 | 0.54573 | 0.52250 | +0.02323 | +0.00291 | +0.03143 |

[Per-game loss pairs](../reproduction/nhl-2026-12-04/october_cohort_games.csv) · [Six comparisons](../reproduction/nhl-2026-12-04/october_cohort_scores.csv). All three October 27 Brier and log gains also reproduce the earlier archive within 1e-10. The two-date pooled Brier gains round to the October 29 message values +0.0069, −0.0104 and +0.0232. The archived October 29 bootstrap draws and settings were unavailable. No claim of interval replication.

All six metrics change sign between dates. Equal weighting by date changes the puck-line ranking. For sensitivity, flip whole-date signs on the game-weighted differences and enumerate the four assignments. Two-sided sign probabilities are 1.0 before and after Bonferroni adjustment over six comparisons. This is descriptive under a symmetry assumption. Two adjacent dates cannot support reliable block uncertainty, a season-forward claim or certification. The joint model labels also differ by date. These are observations of the archived comparison, without proof of an identical joint implementation across dates.

## Chronology and coverage

1. October 27 at 16:18:20 UTC, the archive records 140 model-only rows over ten games. First scheduled start 23:00 UTC. Buffalo at San Jose was absent. Use this ten-game set, excluding the [later eleven-game communication and the separate BetUS set](2026-12-29-nhl-oct27-delivery.md). All seven source digests and the nested archive digest match. All ten archived finals match the newly fetched league feed.
2. October 28 at 18:42:29 UTC, the next ledger was registered before the 23:30 UTC start. Its digest and manifest match. The saved schedule and final feed match on all four game IDs, ordered teams and scheduled starts. The joint rows have blank game IDs. Identify each by the unique ordered matchup on that date and check the side and handicap against Day-0. Only 16 joint ML/PL rows require this derivation in the comparison. Preserve the blank IDs in the original. Eight PL V1 rows among the 72 have no forecast. They are excluded. The separate 40-row seasonal shadow file and six source digests also match.
3. October 29, the [Gambling Model overview](https://chatgpt.com/c/6adfd6ea-a168-83ea-97ca-49b504cbeaa4) messages 88e8c697 and bbb35ced report 64 scored rows plus 40 shadows for October 28 and 198 frozen rows for October 29. The documented counts sum to 450 with the October 27 rows and all 72 October 28 rows, **including eight unscored rows**. This arithmetic cannot prove the missing master file's contents. The 198 rows and 156 matched quote-side records still require direct evidence.
4. The new replay uses 168 model-side records, matching Day-0 against one alternative by game, market, side and line, without checking or using the original prices. These collapse to 42 game-market comparisons across 14 games. It excludes ML V3, PL V1, joint totals and seasonal shadows. The joint labels are V15_JOINT_SCORE_RESEARCH on October 27 and V15_JOINT_ANCHORED_RESEARCH on October 28. Day-0 V1 dated October 25 and V15 Conditional Count V6 retain their archived identities. Count model SHA-256 88dde89dcd47d4264e455bbc313cc79571eaf4be3547faf9ef7ce6fd4f1166ff matches across dates. Nine of ten October 28 manifest inputs match the package. The absent joint engine has expected SHA-256 240db4cd6a868296a223148de7ce0bd4bc1f66b7b00020688267319bb6ca4472. Forecast scoring is reproducible without recreating that engine.

## Adjusted Kelly evidence

| Requirement | Recovered evidence | Outstanding |
|---|---|---|
| Approved method | Reverified the original [V13 specification and package](2026-12-06-nhl-adjusted-kelly-method-recovery.md). The October 26 user instruction agrees on joint portfolio optimization with posterior uncertainty and no repeated haircut. | Original approved implementation, parameters and numeric reference solution. |
| Joint uncertainty | The October 29 message 83e018ea reports 2,500 whole-slate simulations over 14 candidate contracts, correlated markets within games and shared calibration draws. Those 14 contracts are separate from the 14 fitting games. | Original simulations, sampling method, dependence beyond shared parameters, calibration and stress tests. The October 28 scoring source explicitly distinguishes its total marginals from a joint portfolio distribution. |
| Uncertainty and sensitivity | Reported prior sensitivity and eight nominal PL sign reversals in ten remain unverified. The [earlier reference optimizer](2026-12-06-nhl-adjusted-kelly-method-recovery.md) alone cannot prove this experiment used it. | Reproduce the posterior, payout and push logic, exposure constraints, prior sensitivity and solver tests from the original files. |
| Independent evaluation | Message 46a1c943 confirms the reported model comparisons. The October 29 plan feb9bdaf calls for forward comparison and stress testing. | Verified bookmaker identity, original quote clocks, pre-quote model delivery, independently frozen trial, out-of-sample log growth and drawdowns. No authorization. |

The [Gambling cleanup, model progress and NHL Model references](2026-12-29-nhl-original-training-sources.md) were revisited. Searching Gambling, Downloads and repository data for ZIPs, including nested ZIPs up to depth four and 120 MB per nested archive, found 113 outer paths. There were 197 readable archive instances across all levels and five failed reads, including two occurrences of the unreadable V3 ZIP. Examined 17,852 file entries and hashed 9,934 Python or JSON entries below 1 MB against the V13 spec, October 24 solver and acceptance file, and missing joint engine digests. Only the V13 spec matched, in five instances. This is a scoped negative search, not evidence of deletion. The unchanged registry replay and dependent discovery remain blocked. No production probabilities, tiers, stakes or daily behavior changed.

## Reproduction

The [audit](../reproduction/nhl-2026-12-04/october_cohort.py) uses private Gambling/outputs/NHL_RESEARCH_20261204/NHL_FORWARD_SCORE_AND_FREEZE_2026_10_28.zip, SHA-256 5fcfd939ea528a281ab315c03023e6e3db786bf35c96120021b95b05f09c8ddf, the [message extract](2026-12-29-nhl-oct27-delivery.md) and the original V13 history nested in Gambling/GAMBLING_RECOVERED_AUTHORITIES_EXISTING_MODELS_20261117.zip. The league responses in NHL_OCT_KELLY_COHORT_20261229T082757Z have separate receipts.

- [October 27](https://api-web.nhle.com/v1/score/2026-10-27), received 08:27:57.836444 UTC. SHA-256 9f02f092aaf99db74be260a213fb960a6fa116236fe7625fa9a994a7ef654e60.
- [October 28](https://api-web.nhle.com/v1/score/2026-10-28), received 08:27:58.360389 UTC. SHA-256 4f9b4bbf6fe5531ffb3daf953cf69c58a1628bb75c3c0a2316e40832bea5e7a6.

From docs/research/reproduction/nhl-2026-12-04 both outputs reproduced.

```python
from pathlib import Path
from october_cohort import reports
for name, body in reports(Path.home()/"Documents/ChatGPT/Gambling/outputs").items():
    assert Path(name).read_text(encoding="utf8") == body
```

LF SHA-256 for game comparisons and summary scores respectively.

```text
103e35ef5a983284d88e315ff65f6bd1e0cd1e4dbfc9a02757c99e2cb348f087
ad8ebd61c363e88292c2ee4d46bf7c365f7a708b93dca979a3e40127b68054a0
```

The first scope check stopped because an editing error left the progress documents out. After correction, the 11-file scope, new links, watch ledger and whitespace checks passed. The [five new tests](../reproduction/nhl-2026-12-04/test_october_cohort.py) cover pushes, team and handicap orientation, restricted missing-ID joins, both sides and date sensitivity. From the checkout, 154 reproduction tests and 34 scoped NHL research tests passed without failures.

```text
python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"
python -m unittest discover -s scripts/research -p "test_nhl*.py"
```

Next verify the October 28 seasonal shadow predictions against their archived parameter and feature files, including whether T0 reproduces V15. Keep all October fitting games separate from evaluation of the experimental posterior.
