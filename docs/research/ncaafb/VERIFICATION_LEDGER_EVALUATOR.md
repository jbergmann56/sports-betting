# External verification ledger: evaluator integration

The research evaluator now consumes the consolidated 61-game source-review ledger instead of hard-coding two verified games. The full-cohort probability metrics, paired conditional metrics and bootstrap results are exactly unchanged. Coverage now correctly reports **61 primary-verified games and zero secondary-only games**.

## Behavior

`--verification-ledger PATH` supplies reviewed rows. Each primary row must match the frozen game ID, normalized away/home names, game date and archived final scores, with a valid HTTPS source URL. Duplicate/extra IDs, invalid statuses, malformed scores, reversed identities, score conflicts, date conflicts and missing primary source URLs fail explicitly. Aggregate count fields in the JSON are not trusted.

Omitted rows have MISSING_VERIFICATION_ROW status; SECONDARY_ONLY and UNVERIFIED rows remain unverified. With no ledger, primary coverage is zero. `--require-primary-complete` refuses incomplete coverage. These checks validate supplied review evidence; they do not fetch or authenticate a source website.

The verifier records the ledger SHA-256 and each game's verification state. Source URLs and review statuses come from the supplied ledger. Original probability, tier, price and settlement calculations are preserved. This is a research CLI change, not a production scorer change.

## Reproduce

With the eight recovered original sources in SRC, and the repository ledger:

```sh
python3 scripts/research/ncaafb_shadow_v3_outcomes.py --source-dir SRC --settlements SRC/NCAAFB_WEEK12_FORWARD_SETTLED_61_20261124.csv --audit SRC/NCAAFB_WEEK12_20261125_FINALS_ID_MATCH_AUDIT.csv --verification-ledger docs/research/ncaafb/evidence/20261204_shadow_outcomes/all61_primary_verification.json --require-primary-complete
python3 scripts/research/check_ncaafb_shadow_v3_outcomes.py --source-dir SRC --settlements SRC/NCAAFB_WEEK12_FORWARD_SETTLED_61_20261124.csv --audit SRC/NCAAFB_WEEK12_20261125_FINALS_ID_MATCH_AUDIT.csv --verification-ledger docs/research/ncaafb/evidence/20261204_shadow_outcomes/all61_primary_verification.json
python3 -m unittest discover -s tests -p test_ncaafb_verification_ledger.py -v
```

## Validation and quantitative result

Local validation passed **12 validator unit tests and 5 external-data golden/corruption checks**. A full replay confirms:

| Check | Result |
|---|---:|
| Matched games / primary verified | 61 / 61 |
| Secondary-only games / score conflicts | 0 / 0 |
| Away covers / home covers / pushes | 26 / 31 / 4 |
| Positive Shadow side results | 7 wins / 3 losses |
| Market three-category Brier / log loss | 0.5575199981620997 / 0.8768354323816853 |
| Shadow three-category Brier / log loss | 0.5501385966199028 / 0.8693440674764848 |

The complete full-cohort result dictionary (including bootstrap intervals) and the two-game conditional comparison dictionary compare exactly equal to the prior summary. The primary-verified cohort now equals the full 61-game cohort. Ledger SHA-256: 73a17b125ab5847d07eba7c8f0c993cb2d9b93164fcd2ce3ebcc871e06e19078.

The append-only replay artifact is [summary_primary61.json](evidence/20261204_shadow_outcomes/summary_primary61.json); the old summary.json is preserved as its original two-primary-game checkpoint.

## Evidence limits and next task

This is the same fixed Week 12 research cohort, with the same model release, original quotes, declared Nov. 15 feature cutoff and Nov. 19 freeze. Game-bootstrap log-loss gain remains 0.007491 with 95% interval [-0.000786, 0.015329], including zero. No predictive-superiority or promotion decision follows.

Historical training feature/quote chronology is still unverified. The next research task is to examine the recovered training/feature source lineage and independent timing evidence, followed by multiweek supported-model comparisons. No modeldata import, account settlement or actual cash P&L calculation occurred.
