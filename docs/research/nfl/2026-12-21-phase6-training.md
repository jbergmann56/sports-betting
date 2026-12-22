# Phase 6 NFL training evidence · December 21, 2026

**Retain both December releases.** The W8 selection and fitted parameters
can be reproduced from the archived 2018–25 reconstruction. The registry
still has no training cutoff for either December release. No prospective
row qualifies on these checks. Preserve the [paired export request](../decisions/2026-12-18-nfl-phase6-paired-export.md)
and the separate October admission protocol.

## What was verified

At 15:46–15:50 UTC, on main 1c3f89b141a2367a383e0f66af3eea3edea7163e,
read the modeldata archive from SQLite in a read-only transaction. Check its
SHA-256 against [the frozen audit](2026-12-18-phase6.md). Both registered
configuration hashes match the corresponding archive members byte for byte.

- NFL_W8_FULL_SLOPE_SLATE_20261208 uses the primary2018 reconstructed file.
  Re-rank the archived inner-season aggregates separately by market, taking
  only completed prior years. Require positive aggregate profit, growth and
  growth difference, then take up to three rules by growth per game. All
  15 recorded selections for 2021–25 match. The 2026 ranking includes the
  2019–25 inner evaluations. It matches the two selected positive relative
  slope rules, spread underdogs and moneylines at +400 or above. No total
  rule qualified. This check takes the archived inner returns as given.
- NFL_REV2_CAL_SLATE_20261208 has a preserved configuration dated October 24,
  2026. Its own source description includes recoverable 2026 snapshots through
  October 24. This is a declared date. No row-level refit or timestamp
  authentication for REV2 is claimed.
- The morning Phase 6 inventory through 20261221T133109Z had 28 public runs,
  27 capture hashes and 945 repeated game-market observations with zero
  identical original forecast pairs. No use of Weeks 16–18 outcomes.

## Independent coefficient check

The primary sample contains 1,273 games in Weeks 8–18 of 2018–25. Preserve
the two signed sides per market and use one canonical home label per game.
Require a feature cutoff week before the game week for the selected markets.
Omit missing binary labels. Using the canonical anchor log odds as offset,
solve the penalized logistic score equations by Newton iteration with ridge
precision 4. Compare the fitted coefficients and inverse penalized Hessian
against the archive's BFGS results at absolute tolerance 0.000001. Check
the slope, structural and global fits for each selected market.

| Market | Decisive games | Missing binary labels | Largest absolute coefficient difference | Largest absolute covariance difference |
|---|---:|---:|---:|---:|
| Spread | 1,234 | 39 | 1.13e-9 | 6.99e-14 |
| Moneyline | 1,271 | 2 | 9.17e-11 | 1.86e-12 |

Values are rounded upward. These are numerical parity checks on shared inputs.
No predictive uncertainty, clustered inference, selection-adjusted performance
or independent calibration follows from them. A week index cannot prove
when source records were available. The archive does not authenticate the
original training execution or final correction chain. Preserve missing refund
mass, conditional probabilities and all original authorities. No change to
scores, tier, EV, sizing, release roles, actual P&L or Phase 5 certification.

## Reproduction

Use [review](../../../scripts/research/nfl_phase6_training.py) with the private
data root. Two evaluations returned equal dictionaries. Keep private evidence
outside Git. The following commands passed locally with 29 tests including
the sealed archive test.

    python -c "import os; from scripts.research.nfl_phase6_training import review; print(review(os.environ['GAMBLING_DATA_DIR']))"
    python -m unittest scripts.research.test_nfl_phase6_training scripts.research.test_nfl_phase6_overlap scripts.research.test_nfl_phase6_refunds tests.test_nfl_phase6 tests.test_nfl_phase6_grades

| Input | SHA-256 |
|---|---|
| Archive | 498536495d1f86e5771862bfa8ff60ee2096f8127463d2bfa90a9e63d45a439f |
| REV2 configuration | eba7e74904c17f0695f31afdc8965bf4d7de90b81f74e68def87332a46c05506 |
| W8 frozen models | 326e78b15462bcd00c38182356a86eb659bea7a8a374510abe5e63a1675dc8bc |
| Reconstructed sides | 3a9ccaf3143af5cd5ce7de71cc3042f11265498b4f33174b7f0880183126ae69 |
| Inner history | ed94e29ef4583b0de6ad770c7cc374a020d086f72e235789b1a54650ee6cd841 |
| Fold selection | 2f5aac9842570f3d90e21b6fb139bc227c152360af6fe5419640fee16eea0f11 |

## REV2 follow-up · 15:52–15:57 UTC

[Calibration consistency checks](../../../scripts/research/nfl_phase6_champion.py)
independently reproduced the spread and total posterior means using the
registered counts. The probability calculation and the underlying training
membership are distinct checks.

### Stored-count calculation

Under the recorded season partial pooling model, integrate the Jeffreys
mixing density by Gauss–Chebyshev quadrature. The two group likelihoods
use rising products of the two beta parameters. Their product has degree
equal to the number of decisive labels. Choosing floor(n/2) + 2 nodes
integrates both normalization and first moment in exact arithmetic.
This avoids reliance on the original 240-node Legendre implementation.
All four shared means agreed with the saved grids within 1e-13.
The fitted group means below are conditional on a decisive observation.

| Market | Historical Weeks 1–7 | Historical Week 8+ | Updated Weeks 1–7 | Updated Week 8+ |
|---|---:|---:|---:|---:|
| Spread | .487765 | .530711 | .470437 | .525307 |
| Total | .553954 | .514386 | .553451 | .514249 |

No additional shrinkage was applied. These are configuration checks.
They do not validate refund rates or ex ante forecast accuracy.

### Training population discrepancy

Use the same W8 archive, restricting both context files to 2020–25.
The 293 early rows each joined to one regular-season game. Check week,
season, ordered side and outcome against the archived schedule. All labels
agreed, including seven refunds excluded from the decisive denominator.
For Week 8 onward apply the archived fixed REV2 side qualifiers to the
reconstructed sides. Compare aggregate training counts before any 2026
updates. Each cell shows decisive observations / wins.

| Market | Early context | Late reconstruction | Combined | Stored historical | Difference |
|---|---:|---:|---:|---:|---:|
| Spread | 112 / 52 | 109 / 60 | 221 / 112 | 220 / 112 | +1 / 0 |
| Total | 141 / 79 | 136 / 68 | 277 / 147 | 275 / 147 | +2 / 0 |
| Moneyline | 33 / 14 | 42 / 12 | 75 / 26 | 73 / 25 | +2 / +1 |

Spread and total late counts match their stored group summaries. Moneyline
has no equivalent group counts, so its differences cannot be localized.
These are net differences between reconstructions. Counts alone cannot
identify exclusions or prove an error in the original calibration. No rows
were removed to fit the target. The historical moneyline offset and the
updated training population remain unverified. Request the original REV2
row identities, inclusion and exclusion rules, pregame input hashes, moneyline
anchors and the separately identified October additions. Keep both release
cutoffs unresolved until that evidence is authenticated.

Additional input hashes in the pinned archive follow.

| Input | SHA-256 |
|---|---|
| champion_early_context.csv | d6911f1df1085a7ad018371844a241211927acb647d980b484a3f098620b5955 |
| nflverse_games.csv | 718858fdde22b00d54b906c98f610d02a2e5f353527093b4daec59b3a7d2f643 |

The reproduction commands above passed 31 tests after adding the analytic
mixing check, modified-weight rejection, early schedule and refund fixtures
and private discrepancy checks. Two evaluations matched exactly. The W8
outputs remained identical to the prior review.

## Moneyline diagnostic · 15:57–15:59 UTC

The [same audit](../../../scripts/research/nfl_phase6_champion.py) additionally
checks the moneyline fitting equations. The source in the W8 archive matches
the REV2 registry entry for production_calibration.py, SHA-256
ae07d6a896b595a0815d8b23882dbf527af690b6d5402751ac5ff2131c0e275b.
For the 75 decisive 2020–25 selections, recheck game, season, week, team,
underdog price, outcome and normalized two-sided market probability against
the archived schedule. All matched to within 1e-12 on probability. The
schedule and reconstructed rows share lineage.

Write a for the fitted intercept, b for its period contrast and s for +1
in Weeks 1–7 and −1 thereafter. At the stored coefficients, compute p by
adding a + sb to the log odds of the normalized market probability.
The period residual is sum(p − outcome) within that period plus
(a / 2.25 + sb) / 2. This is half the intercept derivative plus s times
half the contrast derivative of the penalized negative log likelihood.
It should be near zero for each period at an optimum. It measures
consistency with the fitting equation, not out-of-sample calibration.

| Parameters | Reconstructed period | Decisive | Wins | Residual |
|---|---|---:|---:|---:|
| Historical | Weeks 1–7 | 33 | 14 | −0.210998922 |
| Historical | Weeks 8+ | 42 | 12 | +0.000000191 |
| Updated | Weeks 8+ | 42 | 12 | −0.000001224 |

The updated early period cannot be checked without the October additions.
The historical residuals narrow the evidence request **only under a
deletion-only hypothesis**. Suppose the stored historical fit used the
same rows and prices except for two omissions, one win and one loss, and
satisfied each equation to 0.00001. A single late omission would change
the late residual by at least 0.23 in absolute value, since late fitted
probabilities lie between 0.23 and 0.33. Removing both late would change
it by more than 0.34, since the two probabilities sum to less than 0.66
and the outcomes sum to one. Neither can leave the late equation near
zero. Under those assumptions both omissions must therefore be early.

This necessary condition cannot establish the original row set. Different
prices, substitutions, a revised schedule or different source versions
could invalidate the hypothesis. No row search, removal or fitting to
a chosen subset was performed. Prioritize original Weeks 1–7 selection
logs while retaining the request for both periods.

The same reproduction commands passed 33 tests including a finite-difference
check of both derivatives and rejection of price, anchor, score, tie and week
changes. Two reads of the pinned archive produced identical results. No
holdout was used and no admission, sizing or release decision changed.

The [December 21 outcome review](2026-12-21-phase6-outcomes.md) closes
the pending Week 15 grades. Training provenance and prospective pairing
remain open.

## Early selection replay · December 22 UTC

At 05:10 UTC we checked whether the training count differences could arise
from changes between the W8 schedule and the locally retained December
snapshots. The [research check](../../../scripts/research/nfl_phase6_champion.py)
now reconstructs all qualifying Weeks 1–7 game, market, side and price
records for 2020–25. Previously the check verified the outcomes of supplied
rows but could miss omissions.

Use the preceding regular season only. Map Oakland to Las Vegas across
the 2019–20 boundary. Fit team margin ratings from the opponent incidence
matrix with a zero-sum constraint and calculate points scored per game.
Apply the archived 1.5 home adjustment, the absolute spread gap in [5,7),
the under gap in [4,12), and the moneyline underdog price in [250,400)
with an adverse gap strictly above five. Require the other moneyline price
for the two-sided anchor. Current-game scores play no part in selection.

All 293 selections matched, including 114 spreads, 144 totals and 35
moneylines. Seven refunds leave the same 286 decisive rows. Two complete
archive reads returned identical results. Separately compared 1,871
regular-season game IDs from 2019–25 against 29 local schedule files
through 20261222T001603Z, representing 28 distinct file hashes. Zero
differences in season, week, type, teams, scores, spread, total, both
moneylines, under price and both spread prices. Files with identical
historical fields add no independent performance evidence.

These snapshots cannot establish the exact source in use on October 24.
The discrepancy with the stored fit remains one spread, two totals and
two moneylines. Obtain the original REV2 inclusion and exclusion records
and October additions before drawing conclusions about membership.
No reclassification or change to authority.

Private evidence-20261222T051005Z/compare.py DATA produced evidence.json
SHA-256 bf9ebee58e988e46ea00476791ba5cf8672f7d742bdcd00287adc41175ca253d.
Base 34a8326899efd49fb8a8704baf9e1a8fdbc5e544. The initial private reconstruction
missed the Oakland rename. The archived alias resolved it. Tests cover
both side directions, thresholds, current-score independence, duplicate
and omitted games and price changes. After correcting the fractional
spread fixture type, all 52 passed with GAMBLING_DATA_DIR set.

    python -m unittest scripts.research.test_nfl_phase6_training scripts.research.test_nfl_phase6_overlap scripts.research.test_nfl_phase6_refunds tests.test_nfl_phase6 tests.test_nfl_phase6_grades tests.test_nfl_phase9 tests.test_nfl_phase10
