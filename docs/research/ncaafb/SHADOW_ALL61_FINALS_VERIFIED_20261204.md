# Shadow V3 full-cohort final verification — 2026-12-04

## Result and decision

**All 61/61 finals are now primary-source verified.** The final 31 school-source checks agree with the saved settlement table, with no score conflicts. This closes the outcome-source coverage blocker for the fixed Week 12 cohort. It does not resolve historical feature chronology or establish model superiority.

The consolidated [61-game verification ledger](evidence/20261204_shadow_outcomes/all61_primary_verification.json) supersedes prior 2-, 10- and 30-game coverage counts. Earlier reports and summary.json remain preserved historical checkpoints.

## Objective, sources and method

Verify the remaining 31 game finals against official school box scores, game centers, and school-hosted game recaps. Each record links its source URL and preserved matchup/date/away-home mapping. Recaps published Nov. 22 may describe the Nov. 21 game; game dates, publication dates and overtime finals are not conflated.

The comparator is the saved NCAAFB_WEEK12_FORWARD_SETTLED_61_20261124.csv, persistent source ID libfile_2775bf7a81e081918775e0d196715b4f. Its SHA-256 was recorded in the original outcome report; this run compared current extracted rows rather than asserting a new verification of raw bytes.

The new 31 records are disjoint from the initial two official Challenger games, the eight positive-selection follow-ups and the prior twenty-game chronological batch. All 61 game IDs occur once in the consolidated ledger and once in the archived roster. Every final matches numerically. School pages use their own event IDs; the ESPN-format IDs are the original archived mapping, checked by matchup, orientation and date.

## Coverage and frozen settlement

| Check | Result |
|---|---:|
| New primary-source finals checked this run | 31 |
| Total distinct primary-source-verified games | 61 |
| Games still secondary-only | 0 |
| Missing/duplicate game IDs in consolidated roster | 0 |
| Final-score conflicts with archive | 0 |
| Away spread covers | 26 |
| Home spread covers | 31 |
| Spread pushes | 4 |

The four pushes are Wake Forest–Georgia Tech (50–29; away −21), Arizona–Kansas State (35–28; away −7), SMU–Notre Dame (3–24; away +21), and Oklahoma State–Arizona State (30–27; away −3). They remain refund outcomes, not wins or losses. The ten positive-EV Shadow selections remain 7 wins, 3 losses and no pushes.

## Fixed-cohort probability comparison

Model release remains NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119. No quote, forecast, parameter, cutoff, eligibility policy or training population was changed.

The full-precision three-category scores from the prior reproducible evaluation are:

| Estimate | Games | Brier, sum over three classes | Log loss |
|---|---:|---:|---:|
| Key-aware paired-price market anchor | 61 | 0.557520 | 0.876835 |
| Frozen Shadow V3 | 61 | 0.550139 | 0.869344 |

The existing game-bootstrap intervals remain: Brier improvement 0.007381, 95% interval [-0.000811, 0.015151]; log-loss improvement 0.007491, interval [-0.000786, 0.015329]. Both include zero. Resampling used 20,000 replicates, one row per physical game, seed 20261204. It did not model cross-game or parameter uncertainty.

As an additional arithmetic check, re-averaging the archived per-game log-loss columns yields market 0.8768354328693687 and Shadow 0.8693440674764847. The market value differs by approximately 4.9e-10 from the prior full-precision reconstructed-anchor value because the historical settlement evaluator used rounded market probabilities. This is within the documented 1e-7 per-game parity tolerance; the original full-precision metric remains the comparison authority. No original table was overwritten.

No new bootstrap or Brier calculation was run during this source audit. Verified finals match the inputs of the existing evaluation, so its results stand unchanged.

## Limits, validation and next step

Structural and arithmetic checks passed for 31 new IDs, exact archived score agreement, disjoint prior groups, unique 61-game union, complete roster coverage, and 26/31/4 settlement accounting. No application/scorer code changed.

This is one archived week. Historical training quote/feature chronology remains unverified (0/762 training rows have those timestamps), while the saved freeze declares its feature cutoff through Nov. 15 and predicts before kickoff. Primary verification of finals does not validate the training chronology. The paired Champion/Challenger comparison still covers only two stored-probability cases; both Champion tiers are Pass. A broad identical supported population remains unavailable.

No raw HTTP byte archive, shared modeldata import receipt or actual-account settlement was created. The consolidated verification ledger is a research evidence record, not a modeldata import or model promotion.

Next: replace the evaluator's hard-coded two-game primary-source coverage with a validated external verification-ledger input, preserving numerical parity and explicit missing/conflict states. Then proceed to historical feature chronology and multiweek supported-cohort validation. B2/B5/B8 remain Partial; B6/B7 remain Pending.
