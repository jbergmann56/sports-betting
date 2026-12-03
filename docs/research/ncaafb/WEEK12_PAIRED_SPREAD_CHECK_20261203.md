# Week 12 paired spread check — 2026-12-03

**Status:** Small, pregame-stamped two-game comparison; descriptive only.  
**Models:** Champion `NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028`; Challenger `FROZEN-CONTINUOUS-v1-20261023`. No Shadow V3 score exists in this batch.  
**Authority:** Research only. No model, tier rule, betsheet, or wager authority changed.

## Scope and provenance

The local authoritative-history archive contains canonical batch `NCAAFB_20261117_134423Z_WEEK12_RESEARCH`. It records 66 Bovada pregame events, 396 market-side quotes, and 792 model-score rows (Champion and Challenger). All 792 `scored_at_utc` timestamps are 2026-11-17 13:48:06.485673 UTC, before the earliest event kickoff at 23:00 UTC that day. All quote rows are marked pregame and were captured at 13:44:23.846721 UTC. The batch was ingested at 13:51:25 UTC, also before the first kickoff. Features report a cutoff through completed Week 11 games (Nov. 15); the feature-source manifest is dated 13:46:40 UTC.

The `model_probability_asof_utc` field is null on these score records; the point-in-time evidence is the scorer write timestamp plus the quote timestamp and declared feature cutoff. This supports pregame timing, while the missing dedicated probability-as-of field remains a provenance limitation.

An isolated replay of the archived `score_both.py` using its frozen Week 12 inputs reproduced `results/ALL_62_GAMES_BOTH_MODEL_TIERS.csv` byte for byte (97,796 bytes; SHA-256 `db352f048ff2768fc6f0c3ab49fc1cd29491d737458f3d39140860dad2979ebc`). Despite the filename, the input and output cover **66 games** and 198 game-market summary rows. This is the Nov. 17 Week 12 snapshot, distinct from the Nov. 2, 62-game snapshot described by `legacy_models/ncaafb/README.md`.

The archive bundle SHA-256 is `ba8bf259fb105c2cc16e0d61d528315487136dc8bae1edc9d7b7b1402b4b7872`. Key input hashes:

| Input | SHA-256 |
|---|---|
| `quoted_lines.csv` | `277dc4d695ee0f7cb176cc732caadb13f65a081c2c970b7e8761e3984073097c` |
| `authority.json` | `9e5e0678171b31fc595a72d8396aa5437259545b1ba044fb0446dddf36fb96bb` |
| `posterior_quadrature.csv` | `2779e0f259236df43ecd446ba139236006997bfa0cc8d0c24cf2c6faf79828c4` |
| `features_weeks8_12.csv` | `5b8e148037bed2953dd8837cd91b2cf91f8926fd93610e1bfcb090bd5943db04` |
| `score_both.py` | `073cb93e2dc39b35a3fc9ad452cf5e26222943a409ce0e9510ab8ca4c5eb1e64` |

The archived quote and score files remain in the local authoritative-data archive and are not copied into Git. This report preserves their identities and reproducible summary in the GitHub research branch.

## Paired result

The frozen SRS-slope dog rule produced two qualifying spread contracts in this snapshot. The output probabilities are conditional on a decisive settlement. Neither game pushed.

| Game / selected side | Line | Champion P | Challenger P | Final outcome |
|---|---:|---:|---:|---|
| Iowa State at Central Florida — Iowa State | +2.5 | 0.498788 | 0.540457 | Iowa State lost 48–17; selection lost. |
| LSU at Tennessee — Tennessee | +1.0 | 0.498788 | 0.546419 | Tennessee won 27–13; selection won. |

Final scores are cross-checked against the official [Iowa State box score](https://cyclones.com/sports/football/stats/2026/ucf/boxscore/18602) and [Tennessee box score](https://utsports.com/sports/football/stats/2026/lsu/boxscore/29985).

Using one selected side per physical game and the conditional decisive outcomes:

| Model | Games | Brier (lower is better) | Log loss (lower is better) |
|---|---:|---:|---:|
| Champion | 2 | 0.250001 | 0.693150 |
| Challenger | 2 | 0.248915 | 0.690946 |

The Challenger is numerically lower on both metrics in these two observations, with one win and one loss for its two positive-EV contracts. This is too small a sample to estimate reliable model performance, infer a stable difference, or promote the Challenger. The Champion passed both contracts at the quoted prices. No actual wager link or cash settlement is established, so no realized cash P&L is reported.

## Remaining work

- Recover or reconstruct a vetted multiweek prospective cohort with stable game identities and complete pregame feature timestamps.
- Add Shadow V3 predictions on the same exact contracts before comparing all three models.
- Expand probability scoring beyond the two qualifying spread contracts; retain pushes as a separate outcome rather than treating them as decisive wins or losses.
- Keep prospective paper evaluation distinct from hypothetical betting returns and from actual account P&L.

This check advances the existing partial Champion/Challenger task only. It does not complete B2, B5 calibration, or B7 promotion review.
