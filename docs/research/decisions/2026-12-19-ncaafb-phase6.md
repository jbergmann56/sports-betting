# NCAAFB Phase 6 full-market research decision

December 19, 2026 CT · RESEARCH ONLY · Wager authorization NO

The user requested full-market probability coverage while preserving the original models.
The frozen research release is `NCAAFB_JOINT_ANALOG_P6_20261219_V1`.
It answers whether a single empirical distribution can price all six pregame sides without
relaxing any R13 qualification rule. The 204 available sides all received estimates.
The full-market coverage objective is met for the supplied board. Do not promote this model.

## Evidence and scope

- Research base `b58ff155ae4d4834d7fa13e7b4c01884acfe3a9e`, branch
  `codex/ncaafb-phase6-20261219`. The separate source checkout was
  `a6288bdc23c4c86331f0af99b78d07eebbd52390`. Preflight 7d5d37a9ab3df33a
  flagged pre-existing edits and divergence in the source checkout. No merge or deployment.
- Read the private sealed run `data/daily/NCAAFB/2026-12-19/20261220T034301Z_f480a9cb`.
  Its receipt SHA-256 is `fd46d8063df7f9e805683a952fd54e39d84b74966811f18138ee1a744bab7491`.
  R13 ZIP SHA-256 is `01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247`.
  The R13 ledger SHA-256 remains `1dbde2b4d9a25a13505011c54b80b64bbaf70e5b6afa612ea194697a708a5f77`.
- The December 15 22:18:26 UTC feature cutoff uses 775 completed games from weeks
  1–15. The final inputs are retrospective. All target points remain masked.
  ESPN confirms both participants, venue convention and time. The Bovada capture
  `20261220T034307Z_5c3efd` uses the original main-market prices as of December 20
  03:41:49 UTC. No current or substituted prices. Each row retains event, outcome,
  market, quote, source, raw digest, observation, receipt and scoring time.
- Private results are under `data/daily/NCAAFB/phase6_20261219`. Computation ran
  04:19:51–04:19:54 UTC on December 20. See receipt.json for per-file hashes.
  Frozen model.json SHA-256 is `916c190201ca7d639aaf1ab519c94ead071d2b24283e419aae3a8ec4beb2a461`.
  Freeze reproduces this from the [pinned schedules and finals](../../../scripts/research/ncaafb_p6_inputs.json).
  Changed inputs, a different frozen model or broken provenance fail verification.

## Estimator

Use archived FBS vs FBS games from 2015–19 and 2021–22. Training has 2,577 regular
games in weeks 8–15 and 274 first postseason games. Exclude disrupted 2020,
cancellations and later postseason appearances from historical evaluation. Use
only earlier weeks with at least 24 hours between the prior kickoff and the
first target kickoff of a week. Require three prior games for each team.
Solve least squares on away minus home scores with sum-zero ratings and
2.5 points for non-neutral home advantage. The second coordinate is the mean
of the teams' prior average game totals. Match the sportsbook order even when
ESPN lists neutral teams in reverse order. Current playoff repeat appearances
use regular-season information only and extrapolate beyond the first-game sample.

The [model](../../../scripts/research/ncaafb_p6.py) weights each historical final by a
Gaussian kernel on rating difference and scoring environment, both in points. Reflect
team order, strength and final margin together. Count both orientations as one game
for effective sample size. Use a five-point bandwidth. Four extreme regular-season
evaluation fixtures had fewer than 30 effective games. Before scoring the full
evaluation we added widening to 7.5 and then 10 points based only on feature support.
Block if support remains insufficient. This design looked at evaluation covariates.
The 2023–25 period was also studied previously. It is a season-separated retrospective
check, with no claim of an untouched prospective test.

A single distribution of actual integer scores determines win, push and loss.
Full-game moneylines include overtime. A whole-number spread or total refunds
on equality. Half-points have zero push mass. No imputed probabilities or
unverified outside model enters the calculation. Missing evidence, unsupported
tails, schedule discrepancies and suspended markets stay blank with reasons.
Use the shared pricing module with unconditional EV and refunded pushes. Full
Kelly is a single-contract diagnostic. The candidate explicitly allocates
zero adjusted Kelly. Blocked rows have neither measure. No portfolio sizing,
financial returns, new registry role or changes to historical authorizations.

## Evaluation

The [evaluation](../../../scripts/research/ncaafb_p6_check.py) compares with
the unconditional training distribution using the same mirrored score support.
The baseline ignores team features. Spread thresholds test margins at ±3, ±7,
±14 and totals at 40 to 65 by fives. They are diagnostic cutoffs, never quoted lines.
Average thresholds inside each game. Brier is half the three-outcome squared
error sum, which equals conventional binary Brier on moneylines. Lower is better.

| Cohort | Games | Brier baseline → Phase 6 | Log loss baseline → Phase 6 | Range of season-resampled Brier change |
|---|---:|---:|---:|---:|
| Regular win | 1,187 | .2500 → .1910 | .6931 → .5611 | −.0646 to −.0515 |
| Regular spread | 1,187 | .2354 → .1897 | .7602 → .6419 | −.0523 to −.0418 |
| Regular total | 1,187 | .2294 → .2170 | .7197 → .6914 | −.0166 to −.0082 |
| Bowl win | 119 | .2500 → .2449 | .6931 → .6809 | −.0292 to +.0143 |
| Bowl spread | 119 | .2224 → .2122 | .7286 → .7010 | −.0312 to +.0098 |
| Bowl total | 119 | .2310 → .2227 | .7060 → .6847 | −.0141 to −.0016 |

All 27 ordered resamples of three season clusters are included. These are
descriptive ranges. There are too few clusters for strong inference and six
exploratory comparisons without multiplicity correction. Mean bowl away win
probability was 46.12% versus 38.66% observed. Mean modeled versus observed
pushes were 4.31% vs 3.78% for bowl spread thresholds and 2.13% vs 1.40% for
totals. Stronger performance against a team-blind baseline cannot establish
an edge over a sportsbook.

### Eight completed games with actual historical prices

Use 48 verified pregame main-market sides in `20261215T222321Z_e9d24c` and
the eight completed, matched finals in the December 19 snapshot. Grade the
book's team order. Compare decisive probabilities with normalized two-sided
implied odds once per game per market. All eight decisions were decisive in
each market. Assume one hypothetical unit per positive-EV side, no compounding.

| Market | No-vig Brier | Phase 6 Brier | Positive sides | Hypothetical net units |
|---|---:|---:|---:|---:|
| Moneyline | .1587 | .1613 | 5 | −2.25 |
| Spread | .2536 | .2669 | 7 | −1.12 |
| Total | .2468 | .1776 | 6 | +5.36 |

This is a retrospective reconstruction using later data. Same-game markets overlap.
The sample cannot validate returns, growth or sizing. No actual cash is attributed.
The separate `phase6_20261219_paired.json` matches 14 frozen Shadow V3 spread
records on exactly the same event, side, quote ID, source clock, line and odds.
Across seven games the decisive Brier was .2517 for Shadow V3 vs .2898 for
Phase 6. This uses the original prediction clocks, which differed from December
15 in four games. No common priced champion outcomes were available here.

## Current board and decision

| Market | Original unique sides with EV | New scored | Positive research EV | Blocked |
|---|---:|---:|---:|---:|
| Moneyline | 0 | 68 | 30 | 2 |
| Spread | 68 | 68 | 26 | 2 |
| Total | 1 | 68 | 31 | 2 |

There are 87 positive candidate sides. Seven exceed +50% model EV, including
six moneylines. Material disagreement with the market is a calibration warning.
All 62 whole-number sides carry push probability. Miami Florida–Utah remains
suspended. The live Texas Tech game was outside the pregame ledger.
The one original positive total also meets the research filter, leaving 87
distinct positive contracts across 88 signals. R13 keeps its own 268 passes,
13 unscored rows and 69 EVs. The spread champion, continuous challenger,
Shadow V3, shared ML and shared PFPA rows retain all original settings.

Keep this as an independent, reproducible comparison. The user approved
research coverage, with no production or wager authority. Preserve all original
records. The next test is a forward, timestamped matched-price evaluation
including postseason rematches and extreme disagreements. A production decision
requires independent calibration and explicit approval. The existing morning
task and regular-season app are unchanged. A future operational integration
should consume the separate ledger by quote identity, retain both signals and
remove the comparison if hashes, eligibility or parity fail.

## Calibration details

These descriptive away-win bins were inspected after validation. No tuning
or market selection used them. Bowl away designations can be arbitrary at
neutral sites. The highest group in the postseason is small and poorly
calibrated. All nine score/orientation pairs were checked against source IDs.
No current away moneyline entered that bin.

| Away probability | Regular games | Predicted / observed | Bowl games | Predicted / observed |
|---|---:|---:|---:|---:|
| Below 33% | 345 | 17.91% / 13.33% | 23 | 24.18% / 21.74% |
| 33% to below 67% | 625 | 48.93% / 48.16% | 87 | 49.27% / 44.83% |
| At least 67% | 217 | 78.24% / 76.96% | 9 | 71.74% / 22.22% |

On this board 21 diagnostic Full Kelly values exceed 25%, with a maximum
of 56.86%. The inputs exclude player availability, coaching changes and
late market information. The estimated tails are unsuitable for staking.
Scored research rows have 0% adjusted Kelly. The original allocation rules
are preserved separately. No real return or bankroll recommendation is available.

## Reproduction and acceptance

Use the project model environment from the research checkout. The private data
directory must contain the pinned schedules, ESPN responses, captures and
sealed R13 run. For another supported board replace the run with its exact
sealed R13 refresh path and choose a new result path. Keep the private model
file with the run. Rebuilding must match its digest exactly. No network or
database writes occur.

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:NCAAFB_DATA = 'C:/Github/Sports-Betting/data'
$python = 'C:/Github/Sports-Betting/.venv/Scripts/python.exe'
& $python -B -m unittest scripts.research.test_ncaafb_p6 -v
& $python -B -m tests.golden.replay --fixture NCAAFB_20261102 --require-execution
@"
from pathlib import Path
import os
from scripts.research.ncaafb_p6_report import publish
from scripts.research.verify_ncaafb_p6 import espn, verify, paired_spreads
data = Path(os.environ['NCAAFB_DATA'])
root = data / 'daily/NCAAFB'
history = root / 'research_20261218/validation'
run = root / '2026-12-19/20261220T034301Z_f480a9cb'
out = root / 'phase6_reproduction_01'
print(espn(history))
result = publish(history, data / 'captures', run, out)
print(result['coverage'], verify(out, run))
print(list(paired_spreads(data, run, out)))
"@ | & $python -B -
```

All nine research tests passed, including original pricing, refund treatment,
invalid input blocking, non-neutral reversal, frozen replay and append-only
output. In the source checkout, `python -m unittest discover -s tests -p "test_ncaafb*.py" -v`
passed 247 tests. November 2 golden execution passed in the research checkout.
The raw source check identified 7,766 matching schedule records across
160 ESPN responses. A separate scalar computation using the frozen support
reproduced all 204 sets of probabilities and pricing values. Verification
matched 350 original records including tiers, statuses and production flags,
and all 30 sealed input file digests. Offline reproduction differed only in
new score clocks. The historical evaluation and paper rows were identical.
The shared interactive comparison was tested for 560 rows, 210 distinct
contracts, eight headers, role/status filters, ordering, details and reset.


The final code snapshot was replayed after whitespace cleanup at 04:25:54–04:25:57 UTC.
The second output under `data/daily/NCAAFB/phase6_20261219_verified` has receipt SHA-256
`03804f0ae0dc08335a9c24dd9e028ee104aa3f4acd2aebee0ab81f480890f257`.
All five ledgers matched the first run except the new research scoring clock.
Both copies of model.json have the same pinned hash.

The research checkout ran `python -B -m unittest discover -s tests -v`.
Of 1,483 tests, 1,410 passed, 70 skipped and three existing parlay fixture
hash checks failed under Windows newline conversion. Checked every differing
parlay file for CRLF-only differences. All five tests in test_parlay_research_v3.py
passed in isolation using exact Git blob bytes. No original fixtures were edited.
The full working-tree suite therefore remains red. The research path guard passed.
