# NFL-B07 — recovered optimizer defects and keyed research candidate

Recorded December 4, 2026 (America/Chicago). Starting research commit:
e63605c16210273e80539c9825ec59fa0513e012. Draft PR #28.

## Outcome and hypothesis

Both reported checkpoint 47 defects are independently reproduced from the exact
recovered optimizer. The earlier exact-source availability blocker is resolved.
A separate research candidate now connects the existing identity guard to an
actual joint-log-growth solver; it is more than an input guard. Eleven
mathematical regression cases pass. The frozen optimizer is unchanged and the
candidate is not integrated into Plan A, the release registry or actual sizing.

Hypothesis: explicitly keyed joint scenarios and unique contract identities can
remove positional exposure ambiguity and output-key loss without changing the
correctly aligned joint-log-growth objective. This is a software/mathematical
correctness study, not a new NFL probability fit or profitability test.

## Exact sources and population

| Evidence | Verified identity / scope |
|---|---|
| CP47 ZIP | 25,874 bytes; SHA256 516fa9be722d76a14e2ad7d57702db5a5ea4820d3435d1856cf68e5273d8c6c2 |
| Original audit.py | SHA256 38788a3e960e825f5695f52d82a5f109266e60f94b10421948b775a28c98e48c |
| Recovered nfl_calibration_v2.py | SHA256 9bd4d4535de6af1c8da96ac240d68f12838e22801618fc9862a977e5e8c6b3e2 |
| November 22 recovered source | Byte-identical to the CP47 optimizer module in the byte comparison |
| Prior research guard | research/nfl/kelly_guard.py, unchanged |
| New candidate | NFL_KEYED_JOINT_KELLY_V1_RESEARCH_20261204; research/nfl/keyed_kelly.py |

Private source bytes stay off public Git. Only reproduction code, synthetic
aggregate results and source hashes are registered here.

Execute the original audit's synthetic prefix through both defect assertions.
Exclude its subsequent hardcoded actual-ledger read and validation.json write.
Run all seven bundled sizing tests in an isolated temporary extraction. The
reproduction script checks ZIP/audit/module hashes and verifies the original
ZIP is unchanged afterward. It does not claim to reverify all 83 authority
payloads or rerun the historical actual-ledger sizing gate.

The six original cases use 100,000 draws each, seed 20261122: single refunded
contract, two identical same-game returns, two independent games, correctly
aligned existing exposure, reversed exposure and duplicate contract IDs.
These are synthetic scenarios, not six NFL games or prospective observations.
The base distribution is win/push/loss = .55/.05/.40 at -110, with a separate
case carrying .04 existing same-contract exposure. No feature or quote cutoff
was authenticated; no current quote, frozen production release or account
position was scored.

## Reproduced failures

All seven original sizing tests pass, while both additional defect assertions
also reproduce. Passing the old suite therefore did not cover these failures.

| Check | Original behavior | Consequence |
|---|---:|---|
| Correctly aligned exposure | New fraction 0.0761160982 | Same-sample reference |
| Equal-length reversed exposure | New fraction 0.1164540859 | Accepted despite wrong scenario association |
| Difference | +0.0403379877 | +4.0338 percentage points; about 53.0% above aligned allocation |
| Correct-exposure log growth at aligned allocation | 0.005850808174 | Reference objective on the actual synthetic joint association |
| Correct-exposure log growth at misaligned allocation | 0.005125712292 | Lower by 0.000725095881 |
| Duplicate input contract IDs | Two columns become one returned key | Output sum 0.0580583527 versus internal total 0.1161167055 |

The original scrambled-exposure run reports a different objective under the
scrambled association. Evaluating its fraction on the correct association
exposes the loss above. Do not compare those different objectives as if they
shared the same exposure. The duplicate example loses half the displayed total;
unique IDs and preservation of every output column are required.

## Candidate method and controls

The candidate consumes one explicit joint table:
scenario IDs; unique contract IDs; scenario-keyed probabilities;
scenario/contract-keyed net returns; and scenario-keyed existing net exposure.

The unchanged guard aligns keys before optimization and rejects positional
exposure arrays, duplicate IDs, missing/extra keys, invalid numbers,
incoherent probability sums and nonpositive existing wealth.

The objective is sum_s p_s log(1 + existing_s + sum_j return_sj * fraction_j).
Fractions are nonnegative with total at most 1-1e-8, preserving the original
long-only budget. Push returns are zero. An explicit positive-wealth constraint
covers every scenario; states below a numerical wealth floor are rejected.
SLSQP uses an analytic gradient and validates solver success, finite outputs,
budget and terminal wealth. No extra fractional shrinkage is added.

The original function samples scenarios internally but accepts an external
unkeyed vector. The new solver performs no hidden draws: exposure and contract
returns enter on the same explicit scenario IDs. Reordering keyed mappings or
the scenario sequence cannot silently reverse exposure. It cannot detect a
caller deliberately attaching incorrect values to apparently valid IDs.
Scenario/source authentication and predictive calibration remain separate.

## Numerical comparison and exact references

| Case | Reference | Candidate | Finding |
|---|---:|---:|---|
| True three-state single-contract optimum | 0.115789473684 | 0.115789473519 | Absolute error 1.65e-10 |
| Same contract, .04 already exposed | 0.075789473684 | 0.075788955409 | Absolute error 5.18e-7 |
| Same sampled probabilities as original, no exposure | Original 0.116115020583 | 0.116116629452 | Difference 1.61e-6 fraction; growth agrees within 1.2e-12 |
| Same sampled probabilities and aligned .04 exposure | Original 0.076116098175 | 0.076116098175 | Difference below 1e-15 |
| Reordered mappings and scenario IDs | Original candidate result | Same within floating tolerance | Ordering invariant |
| Duplicate IDs | Ambiguous | Rejected before solver | No overwritten output |
| Two unique IDs with identical returns | Aggregate optimum 0.115789473684 | Aggregate 0.115789548309 | Both identities retained; aggregate preserved |

The analytical refunded single-contract optimum is
(p_win * payout - p_loss) / (payout * (p_win + p_loss)).
The independent two-game even-odds test also has a closed-form symmetric
optimum, giving an independent multivariate reference. Additional tests cover
negative edge, existing-liability solvency, blocked calibration/exposure,
invalid keys/probabilities/bankroll, and input immutability.

Exact-distribution cases remove Monte Carlo error. Same-sample comparisons use
the original sample's .54976/.05067/.39957 marginals, avoiding confounding from
different random draws. The old solver and weighted three-state candidate have
the same objective after grouping identical scenario rows. Small allocation
differences reflect solver tolerance; redundant identical contracts have a
nonunique individual split, so compare aggregate allocation and growth.

No statistical confidence interval or NFL calibration conclusion follows from
these deterministic synthetic examples. Simulated log growth is not actual
cash P&L or observed out-of-sample growth.

## Validation and reproduction

Observed runtime: Python 3.12.16, numpy 2.3.5, pandas 2.2.3, scipy 1.17.0.

- Original bundled sizing suite: 7 passed, zero failures/errors.
- New keyed candidate suite: 11 passed, zero failures/errors.
- Original synthetic audit: all six cases and both defect assertions reproduced.
- Original ZIP hash unchanged. Original source was not patched.
- Repository CI is extended to run test_*.py under research/nfl/tests in the
  existing scientific environment, alongside the existing projection tests.
  See current-head CI for repository regression/frozen-history results.

Commands from the repository, with the private CP47 ZIP available locally:

    OPENBLAS_NUM_THREADS=1 python -m research.nfl.reproduce_kelly_defects --archive /private/path/NFL_ADJUSTED_KELLY_CHECKPOINT47.zip --output /new/path/kelly-reproduction.json
    OPENBLAS_NUM_THREADS=1 python -m unittest discover -s research/nfl/tests -p test_keyed_kelly.py -v

The JSON receipt 2026-12-04-kelly-defect-results.json contains complete synthetic
outputs and actual original-test log. The private ZIP is an external dependency;
the exact-reference candidate tests run without it.

## Newer Plan A evidence

CP64/65 documentation on Plan A commit
945ed359cc02e617b0d8a105cdc387fb190237fd reports recovered source/dependencies,
140 selected tests and a 144-row archived November 29 replay. CP64's current
verification JSON was read. These are inspected source-reported results, not
reexecuted Plan A acceptance here. They establish neither a current prospective
paired cohort nor calibrated Adjusted Kelly. Both documents retain the receipt,
calibration and independent-acceptance limitations. No Plan A branch changed.

## Decision, remaining limits and next step

B07's source recovery and independent defect reproduction are complete; the
separate keyed numerical candidate is implemented and synthetically tested.
The user's overall Identified planning label is preserved. A completed
production optimizer correction or authorization is not claimed.

Next, connect a separately versioned research scenario generator and exposure
adapter to explicit physical-game/contract identities and run reproducible
integration fixtures before proposing application integration. Validate joint
predictive probabilities, uncertainty, dependency assumptions and genuine
existing exposure independently. User-supplied validation flags alone cannot
certify any of these. B08/B09/B01/B13 dependencies remain.

The current private modeldata snapshot and original quote/feature receipts remain
the B01/B13 blocker. Do not use synthetic allocations, archive replay success
or CP64 source recovery as a substitute. No probability, tier, original
allocation, release registry, actual cash P&L or operational output changed.

## Full current plan

| ID | Workstream | Planning status | Current progress / next requirement |
|---|---|---|---|
| B01 | Prospective Champion/Challenger comparison | Pending | Current private snapshot and original receipts needed |
| B02 | Market/segment calibration | Partial | Historical scores reproduced; independent future validation needed |
| B03 | Integer-spread pushes | Promising candidate | Descriptive 24/457 audit; replacement unvalidated |
| B04 | Integer-total pushes | Unresolved | Descriptive 10/410 audit; independent evidence needed |
| B05 | Moneyline ties | Unresolved | Two ties / 974; replacement unsupported |
| B06 | Joint score/outcome distribution | Pending | V1 comparison complete; incremental predictive advantage unproven |
| B07 | Adjusted Kelly optimizer correction | Identified | Exact defects reproduced; keyed solver candidate passes; integration and adoption pending |
| B08 | Probability uncertainty/Kelly adjustment | Pending | Calibrated predictive uncertainty required |
| B09 | Same-game/cross-game exposure | Pending | Joint scenario/exposure identity integration and dependence validation required |
| B10 | Comparative nfelo performance | Pending | Paired predictive benchmark outstanding |
| B11 | Features/alternative models | Ongoing | Independent validation design before more historical tuning |
| B12 | Tier/segment profitability | Pending | Archive recovered; independent validation before threshold changes |
| B13 | Walk-forward/prospective validation | Pending | Retrospective reconstruction complete; prospective evidence blocked |
| B14 | Promotion evaluation | Pending | No validated incremental advantage or prospective promotion basis |
