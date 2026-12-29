# November 7 and 12 pregame prices and historical forecasts

December 29, 2026, from 6:39:54 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 5cda509f513bf01f30c211ea498549b0fbd75049. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Prior protocol](2026-12-29-nhl-earlier-november-protocol.md) · [Pregame watch](2026-12-29-nhl-prospective-watch.md)

**Keep Day-0.** The two models split the two dates on conditional totals loss. V15's .00021 lower loss across 23 games is smaller than the change from omitting either date. Day-0 scored better on both dates when including push probabilities. Neither result establishes superiority. There were no new verified pregame pairs.

## Historical comparison

One observation per physical game in each market. The normalized two-sided Bovada price supplies the market benchmark. Lower log loss and Brier scores are better. Bias is mean forecast minus event rate in percentage points. Home teams won 11 games and covered 11 signed puck lines. Fourteen totals went Over.

| Target | Forecast | Mean | Bias | Brier | Log loss | Equal date loss | Nov 7 only, 12 | Nov 12 only, 11 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Home win | Market | 52.98% | +5.16 | .20880 | .60519 | .60793 | .54479 | .67108 |
| Home win | Day-0 | 53.34% | +5.51 | .20802 | .60252 | .60585 | .52926 | .68245 |
| Home cover | Market | 52.22% | +4.39 | .19261 | .57455 | .57614 | .53940 | .61289 |
| Home cover | Day-0 | 52.00% | +4.18 | .19522 | .57994 | .58151 | .54533 | .61769 |
| Over given no push | Market | 49.17% | −11.70 | .25398 | .70112 | .70080 | .70810 | .69351 |
| Over given no push | Day-0 | 50.30% | −10.57 | .24825 | .68962 | .68899 | .70356 | .67442 |
| Over given no push | V15 | 46.37% | −14.50 | .24822 | .68941 | .68882 | .70249 | .67515 |

Day-0 beat the market on moneyline loss only on November 7. The market had lower puck-line loss on both dates. Both totals models underestimated the Over rate of 60.87%. There were eight six-goal lines and one seven. No pushes occurred. Day-0 expected .893 pushes, V15 1.422. Over/push/Under loss was .73071 versus .75670, or .73055 versus .75660 weighting each date equally. Two-sided prices cannot identify the market push probability. The seven in Vancouver at Edmonton finished 2–4. Its push probabilities were 2.10% and 14.28%. A single result cannot validate either estimate.

[All 28 comparisons](../reproduction/nhl-2026-12-04/earlier_november_metrics.csv) label omitted dates, so the November 7-only column above uses rows omitting November 12. Only two calendar dates, both inspected previously. No hypothesis selection, independent week inference, model tuning, tiers, stake sizing or cash results. Keep separate from [20 later games](2026-12-29-nhl-direct-day0.md), the 26-game PuckCast benchmark and prospective outcomes. No game ID overlap with either historical group.

## Evidence and limitations

- Revisited the [Gambling chat and training source register](2026-12-29-nhl-original-training-sources.md). Used the Day-0 V1 October 25 release, frozen K200 controls through 2025 and [verified scorer, controls and coefficient hashes](2026-12-29-nhl-direct-day0.md). V15 is October 22 Conditional Count V6, SHA-256 88dde89dcd47d4264e455bbc313cc79571eaf4be3547faf9ef7ce6fd4f1166ff. Verified the 32 frozen priors and binary across the original archive and later replay. This does not recover the original training rows.
- Reverified the [November 7 retry](../reproduction/nhl-2026-12-04/november_receipts_sides.csv) at 05:59:41.179098 UTC. Excluded two live listings and the separate fallback. The [November 12 coupon](../reproduction/nhl-2026-12-04/nov12_delivery_identity.csv) was as of 13:41:00 UTC and received at 13:41:09.511069 UTC. No November 6 file clocks. [All 138 sides](../reproduction/nhl-2026-12-04/earlier_november_sides.csv) retain event, quote, market, outcome and price identifiers, URLs and full response hashes. Every bookmaker start equaled the NHL start. All saved Day-0 win probabilities agreed within 5.56e-17. November 12 has zero native score rows for that batch. Score exports do not prove pregame issuance.
- [Nine prior game reports](../reproduction/nhl-2026-12-04/earlier_november_history.csv) verify completion including a minute allowance before the respective cutoff. NHL venue offsets resolve three Alberta time labels. The two stale live listings had ended by 03:39 and 03:44 UTC. This verifies completion only. Historical availability of every original feature snapshot is unproven.
- [Twelve inputs per game](../reproduction/nhl-2026-12-04/earlier_november_features.csv) use 264 and 298 strictly earlier results respectively, checked against the 372-game staging file and official schedules. The [69 market rows](../reproduction/nhl-2026-12-04/earlier_november_games.csv) include separate official score URLs, receipt times and hashes. The reconstruction leaves V15 source blanks unchanged. No v0.1 dated definitions, endpoint rules or dispatch recovered. Replay and dependent discovery remain blocked. No application, model authority or historical authorization changes.
- Next check the historical line-seven training counts against the original total-line groups and prior calculation before considering any challenger. Continue independent pregame checks through January 17.

## Reproduction

Use the private source folders, including Gambling/outputs/NHL_EARLY_BOARD_20261229T124103Z and the original November 7 retry archive. From the [research folder](../reproduction/nhl-2026-12-04/earlier_november.py) run

```powershell
python earlier_november.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data "$HOME/Downloads"
```

Initial checks exposed different spread labels in quotes and scores, a separate Alberta time label, two score bodies alongside eleven receipt files and abbreviated team names on the score feed. Checked signed selections explicitly, used the venue offsets and joined the full names through NHL schedule IDs. No source edits. Two runs reproduced identical hashes for all five output files, including the 132-row November 12 golden check and six archived Day-0 comparisons. [Five additional tests](../reproduction/nhl-2026-12-04/test_earlier_november.py) cover evidence, chronology, market signs, conditional probabilities, rejection of contract changes and loss calculations.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 315 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 6:49 a.m. Central.
