# Plan B — NFL Model Research and Calibration

Recorded November 29, 2026 (America/Chicago). User-supplied scope, priority order and statuses.

**Objective:** Improve predictive accuracy, probability calibration, out-of-sample profitability and portfolio allocation through independently validated research.

Plan B is the separate NFL research workstream. Plan A remains the operational scoring, intake, bet-sheet and delivery workstream. Research does not delay or silently modify Plan A.

| Priority | Research workstream | Status |
|---|---|---|
| 1 | Champion and Challenger prospective performance evaluation | Pending |
| 2 | Probability calibration by market and segment | Partial |
| 3 | Integer-spread push calibration | Promising candidate |
| 4 | Integer-total push calibration | Unresolved |
| 5 | Moneyline tie probability calibration | Unresolved |
| 6 | Joint score and outcome distribution modeling | Pending |
| 7 | Adjusted Kelly optimizer defect correction | Identified |
| 8 | Probability uncertainty and Kelly adjustment | Pending |
| 9 | Same-game and cross-game exposure modeling | Pending |
| 10 | Comparative nfelo predictive performance | Pending |
| 11 | Feature engineering and alternative model research | Ongoing |
| 12 | Tier and segment profitability reassessment | Pending |
| 13 | Walk-forward and prospective validation | Pending |
| 14 | Champion–Challenger promotion evaluation | Pending |

## Research rules

- Preserve original model results and releases.
- Prevent look-ahead bias and data leakage.
- Evaluate models using chronological out-of-sample testing.
- Separate actual realized performance from backtesting.
- Require evidence before modifying tier thresholds or model probabilities.
- Never automatically promote a research model into operational scoring.
- Register research code, model artifacts and validation evidence in GitHub.

A successfully validated research improvement becomes a new versioned model release that can subsequently be integrated into Plan A. Validation, release registration, code merge and operational/wagering authorization remain distinct recorded decisions under the [existing handoff protocol](../../handoff/RESEARCH_TO_DEVELOPMENT.md).

## How to read the statuses

The table preserves the user's planning statuses. “Promising candidate” is not validation or operational authorization. “Identified” for the Adjusted Kelly optimizer records reported defects; the pinned checkpoint 47 evidence and research guard are linked below, without claiming a corrected optimizer. Existing capture, nfelo input validation, feature-cutoff or delivery code does not establish prospective predictive performance.

The November 28 segment study already provides retrospective evidence for workstreams 2, 6, 11–13. It does not turn priority 1 or priority 13 into completed prospective validation. No completed prospective cohort or current performance result is asserted by adopting this plan.

## GitHub and data connection

Use [SOURCE_INDEX.json](SOURCE_INDEX.json) for pinned branch/commit pointers, archive identities and explicit import/verification states. GitHub is the shared record for code, specifications, research decisions, model/artifact manifests and validation evidence. A branch or archived report is not merged production authority.

The existing `gambling/modeldata` store remains the shared data authority. Working SQLite stays on local disk and consistent backups go to OneDrive; do not run it from a synced folder or create a parallel research database. Account transactions, wagers and actual realized cash P&L stay in the separate accounts store. New imports produce reconciliation reports covering files, new objects, duplicates, conflicts, dependencies and checksums. Imports never promote models.

Keep private source bytes and large datasets outside this public Git repository. Register reproducible identities, paths and hashes where verified. The archive entries in this registration are pointers; this change does not claim that their full contents were imported into the repository or shared store.

## Immediate research sequence

Priority 1 begins with identifying a genuine pregame paired Champion/Challenger cohort under approved frozen releases and the shared store. No postgame retrieval or retrospective reconstruction becomes prospective evidence.

The prior finding of 196 incompatible independent-calibration target vectors belongs under priority 6. A constrained target-reconciliation candidate must preserve original forecasts and carry a new research identity. Reproducing the reported optimizer defect belongs under priority 7 and requires a failing example before any correction is described as complete. These are separate investigations.

Record outcomes through the existing decision/implementation handoff. Do not revise tiers, model probabilities or allocations merely by changing this plan.

## Registration validation

This is a documentation and source-index change. The 14 priorities and seven rules were checked against the user's plan, source pointers were checked against the repository tree or artifact metadata, and operational-change flags remain false. No local model tests, archive import, refit, promotion or actual cash-result refresh was performed for this registration.

## Priority 1 admission progress — December 3, 2026

The [prospective cohort protocol](PROSPECTIVE_COHORT.md), [source-limited inventory](2026-12-03-cohort-inventory.json), research admission code and synthetic contract tests are in draft PR #28. The original Pending status remains: no eligible real paired cohort, settled comparison, realized performance or release promotion has been established. Checkpoint 51 and benchmark limitations are documented without extrapolating strict blocked records to all history.

## Priority 7 defect evidence — December 3, 2026

The pinned [Adjusted Kelly defect record](KELLY_DEFECT.md) connects checkpoint 47's reversed exposure and duplicate contract identity failures to a research-only keyed input guard and synthetic tests. The status remains Identified: the recovered optimizer was not patched, no actual allocations were generated and the predictive joint distribution/exposure remain uncertified.

## Priority 1 reconciliation boundary — December 3, 2026

The [modeldata reconciliation contract](MODELDATA_RECONCILIATION.md) now records the authoritative join path and the fields that are unavailable in the historical score table alone. A real cohort remains blocked until immutable feature, receipt, source-hash, unconditional-probability and outcome manifests are reconciled. No reconstructed or conditional probability is promoted to prospective evidence.


## Priority 1 manifest preflight — December 4, 2026

The required immutable modeldata export and independent source evidence were not
available in this run. A research-only modeldata_manifest preflight and
synthetic boundary tests were added to validate the next export's identities,
release links, unconditional probability basis, hashes, outcome links, and
pregame chronology. NFL-B01 remains Pending; no real cohort, performance
metric, release, probability, tier, Kelly allocation, or Plan A change was
created.

    
## Priority 1 linkage guard — December 4, 2026

The research-only preflight now checks cross-manifest identity consistency,
explicit source/feature verification flags, and outcome timing relative to
kickoff. Synthetic tests pass through GitHub Actions. This is additional
leakage protection; it does not admit a real cohort or change any model output.


## Priority 7 source-boundary review — December 4, 2026

The committed REV1 legacy reference exposes a positional existing_returns
boundary in joint_kelly, consistent with the reported identity risk but not
byte-identical to the recovered optimizer. The recovered audit archive remains
external and unavailable in this run. The research guard remains unpromoted;
no allocation, optimizer correction, probability, tier, or release change was
made.


## Priority 10 boundary — December 4, 2026

No committed nfelo benchmark export or independently authenticated source rows
were available. A research-only nfelo input boundary and synthetic tests were
added to reject late evidence, duplicate identities, invalid hashes, and
unpaired comparisons. NFL-B10 remains Pending; no benchmark performance was
computed.


## Priority 2 calibration boundary — December 4, 2026

NFL-B02 remains Partial. The immutable calibration export and independent
source rows were unavailable, so a research-only input boundary and synthetic
tests were added for release identity, probability coherence, source hashes,
cutoffs, outcome chronology, and duplicate observations. No calibration metric,
refit, or probability change was made.


## Priority 3 integer-spread push boundary — December 4, 2026

NFL-B03 remains a Promising candidate, research-only. The source archive and
authenticated integer-spread observations were unavailable, so a boundary and
synthetic tests were added for exact integer lines, push verification, source
hashes, registered releases, and chronology. No push rate, probability,
calibration, or operational result was computed.


## Priority 4 integer-total push boundary — December 4, 2026

NFL-B04 remains Unresolved. The source archive and authenticated
integer-total observations were unavailable, so a boundary and synthetic tests
were added for exact integer lines, push verification, source hashes,
registered releases, and chronology. No push rate, calibration, or probability
was computed.


## Priority 5 moneyline tie boundary — December 4, 2026

NFL-B05 remains Unresolved. The source archive and independently
authenticated moneyline tie observations were unavailable, so a research-only
boundary and synthetic tests were added for Moneyline identity, Home/Away side
identity, verified tie evidence, source hashes, registered releases, and
chronology. No tie rate, calibration metric, probability, or operational result
was computed.


## Priority 6 joint target boundary — December 4, 2026

NFL-B06 remains Pending. The incompatible target-vector archive and
independently authenticated source rows were unavailable, so a research-only
boundary and synthetic tests were added for target-schema compatibility,
unique target identities, probability mass, source hashes, registered
releases, and chronology. No joint distribution or probability change was
computed.


## Priority 8 probability-uncertainty boundary — December 4, 2026

NFL-B08 remains Pending. Independently calibrated uncertainty estimates and
an authenticated uncertainty archive were unavailable, so a research-only
boundary and synthetic tests were added for coherent unconditional
probabilities, explicit intervals and method, calibration sample size, source
hashes, registered releases, and chronology. No uncertainty calibration,
Kelly adjustment, or probability change was computed.


## Retrospective archive recovery and arithmetic audit — December 4, 2026

The November 22 workspace outputs are available. Earlier broad claims of
unavailable historical research evidence were inaccurate. The [performance
review](2026-12-04-archive-performance-review.md) and [audit receipt](2026-12-04-archive-scorecard-audit.json)
record independent reproduction of 42 scorecard groups, 39 paired means and
224 hypothetical policy groups across 70,718 rows and 974 games. The archived
module's 24 tests were rerun and passed. The source games hash matches the saved
run summary. Historical publication times and identity with the November 28
packages remain unverified. Bootstrap confidence intervals were inspected,
not recomputed. No new fit or prospective game was added.

B02/B06/B08/B11/B12/B13 now have locally recovered retrospective evidence;
original planning statuses remain. Market-adjusted performance does not
establish improvement over the market control. Next: reconcile the exact
November 28 segment/optimizer artifacts and recover the 196 incompatible target
vectors. Full performance findings and uncertainty belong in each run report.


## Priority 6 exact target recovery and feasibility reproduction — December 4, 2026

The exact November 28 segment archive is recovered; all 43 manifest members
pass SHA256 checks. Its 70,718-row source ledger is byte-identical to the
November 22 ledger. The [diagnosis](2026-12-04-target-conflict-diagnosis.md) and
[receipt](2026-12-04-anchor-feasibility-recheck.json) document independent
reconstruction of all 196 calibration target vectors (maximum error 9.80e-17)
and independent broad-grid LP verification of all 345 flagged model/game
vectors. All are infeasible on the 0–100-point grid. In 71 calibration cases,
a half-point underdog containment inequality also proves incompatibility
without score bounds. The archived 13-test suite and two independent LP controls
pass. No refit, forecast replacement or prospective game was added.

NFL-B06 remains Pending overall; diagnosis recovery and reproduction are
complete. Next: define and test a separate constrained target-reconciliation
candidate, preserving all original forecasts and comparing identical contracts.
The 196-vector archive is no longer a blocker. Exact recovered optimizer/audit
fixtures for B07 and prospective receipts remain separate outstanding inputs.


## Priority 6 projection candidate evaluated — December 4, 2026

The fixed-push projection candidate was implemented and evaluated across all 974
archived independent-calibration games (2,922 market comparisons). All games
solve. Seven targeted tests pass. Spread log loss improves from 0.843504 to
0.771372, while the market control remains better at 0.768655. Moneyline and
total losses also remain worse than control. No superiority or promotion is
established. [Full method, new block-bootstrap intervals and limitations](2026-12-04-target-projection-review.md)
and [aggregate results](2026-12-04-target-projection-results.json) are recorded.
NFL-B06 remains Pending overall; candidate V1 numerical implementation and
initial evaluation are complete. Next: evaluate the same projection on the
market-adjusted and control branches before further objective changes.


## Priority 6 controlled branch comparison complete — December 4, 2026

Projection V1 is unchanged. Independent-calibration, market-adjusted and
market-only branches were evaluated on 974 identical games. All 2,922
branch/game cases solve; ten targeted algorithm/comparator tests pass locally.
[The review](2026-12-04-projected-branches-review.md) and
[results](2026-12-04-projected-branches-results.json) record exact-contract
comparisons, new 2,000-draw season-week bootstrap intervals and season stability.
Projected market-adjusted minus projected control log-loss differences are
+0.000347 Spread, +0.000082 Moneyline and +0.000377 Total; all intervals include
zero. No incremental value or promotion is established. Next: decompose
three-way loss into push/no-push and conditional decisive terms to explain
mixed effects before considering another projection method. B06 remains
Pending overall; V1 implementation and three-branch retrospective comparison
are complete.


## V1 loss decomposition complete — December 4, 2026

The diagnostic reproduced all prior metrics within 1e-14 and decomposed 17,532
original/repaired probability rows across the same 974 games. Push/no-push
prediction explains 99.86% of the independent spread log-loss improvement.
Market-adjusted spread conditional improvement is offset by worse push loss;
total improvement is almost entirely push-related. Remaining projected
market-adjusted/control gaps are mostly conditional decisive loss, and all
three full-gap intervals include zero. [Full review](2026-12-04-loss-decomposition-review.md)
and [receipt](2026-12-04-loss-decomposition-results.json) record formulas, floor
handling, component uncertainty and outcome-strata diagnostics. Fifteen tests
pass locally. V1 remains research only. Next: advance B03/B04/B05 with an
eligible-population push/tie calibration audit before changing any model.


## Priorities 3/4/5 eligible refund audit complete — December 4, 2026

The first descriptive historical push/tie audit is complete. Populations are
457 integer spreads (24 pushes), 410 integer totals (10 pushes) and 974
moneylines (two ties), with half-point markets separately verified zero.
[Full results](2026-12-04-push-calibration-review.md) and
[receipt](2026-12-04-push-calibration-results.json) report mean predictions,
proper losses, fixed bins and earlier-season reference comparisons. All prior
metrics reproduce; 21 targeted tests pass locally. The projected spread Brier
beats the simple reference in an exploratory comparison, but its log-loss
interval includes zero. No calibrated replacement or promotion is established;
original planning statuses remain. Freeze this retrospective evidence and
prioritize B01/B13 prospective export/quote/feature receipt verification before
another outcome-tuned probability change.


## Priorities 1/13 archive-scoped evidence inventory — December 4, 2026

Four archived databases were inspected and hashed read-only. Each contains 19
same-quote role-label candidates across six game keys; none retains complete
win/push/loss vectors for both original roles. Research/external vectors were
found but are not substitutes for the nominated frozen pair. No shared md_*
run/input tables are present. Newer Plan A docs/code were reviewed at pinned
commit 800ecae3f22f3451da087fe7efc9576bb8c68dce. [Detailed findings](2026-12-04-prospective-evidence-review.md)
and [receipt](2026-12-04-archived-provenance-inventory.json) distinguish source
admission/replay evidence from original prospective forecasts. Three new tests
pass. B01/B13 remain Pending: zero pairs admitted from inspected archives,
not a global zero-cohort claim. Next locate the current immutable shared-store
export and its original quote/feature receipts, then use the existing gate.


## Standing reporting setting and current-store acquisition — December 4, 2026

Comprehensive analysis and the full current plan are required after every run,
including manual, overnight, blocked and no-change work. See the shared
[reporting setting](../../handoff/MODEL_ANALYSIS_REPORTING.md).

The [current-store acquisition report](2026-12-04-shared-store-acquisition-review.md)
and [metadata receipt](2026-12-04-shared-store-acquisition.json) record complete
immediate listings of five connected folders. No current modeldata snapshot or
original receipt bundle was obtained. Historical proof-copy migrations/imports
in PR #9/#20 do not establish the working PC database's state. B01/B13 remain
Pending, with acquisition blocked until the existing private working-store
snapshot and linked original capture/feature evidence can be accessed. No new
performance estimate or model change resulted. Resume from this checkpoint;
avoid repeating the same search or tuning the same historical outcomes.


## B07 exact recovery and keyed solver candidate — December 4, 2026

The [full analysis](2026-12-04-kelly-defect-review.md) and
[receipt](2026-12-04-kelly-defect-results.json) resolve the exact-source blocker:
the CP47 ZIP/audit hashes match and the optimizer module is byte-identical to
the recovered November 22 source. Seven original tests pass; both identity
defects independently reproduce. A separate keyed joint-log-growth candidate
passes 11 mathematical cases, preserves the aligned objective and rejects
ambiguous inputs. Original planning status remains Identified; integration,
calibrated joint probabilities/exposure and adoption remain open. No original
optimizer, release, real allocation or Plan A change. Next: research scenario/
exposure identity integration fixtures, with B01/B13 prospective receipts
still outstanding.


## B06/B07/B09 physical scenarios and dependence — December 4, 2026

The [full analysis](2026-12-04-scenario-dependence-review.md) and
[receipt](2026-12-04-scenario-dependence-results.json) record a physical score/
contract/exposure adapter, thirteen new integration/scoring tests and a
2,922 branch/game audit over the same 974 games. Prior marginal scores reproduce
within 1.12e-16. Physical spread/ML dependence helps the market branches, while
rare zero/tiny joint probabilities cause total-pair log-loss failures. Next
trace those failures to prior support versus V1 projection before proposing a
tail repair. Original statuses remain; no model refit, actual allocation or
Plan A change.


## NFL B06/B07/B09 joint-tail support attribution — December 5, 2026

- [x] Inspect the frozen V1 support construction and establish the structural
  distinction between inherited prior-zero cells and projection-created zero
  cells without changing outputs.
- [x] Add a research-only keyed classifier for exact and near-zero joint cells.
- [x] Add an ex-ante prior-only fit/validation boundary with chronological
  leakage guards and synthetic tests.
- [ ] Apply the classifier to the private game-level prior/projected vectors;
  the committed aggregate receipt has no row-level vectors or cell IDs.
- [ ] Fit or tune no tail-support candidate until a disjoint prior-only
  training/validation export is authenticated.

The candidate boundary is C0 (immutable-support diagnostic baseline) followed,
only if justified, by C1 (support generated and tuned from earlier training
data only). No smoothing constant was selected, no candidate was fitted, and
no probability, tier, Kelly, release, operational scorer, allocation or actual
cash P&L changed. See
[2026-12-05-tail-support-boundary.md](2026-12-05-tail-support-boundary.md)
and its JSON receipt.


### Verification update — December 5, 2026

The final corrected head passed GitHub Actions run 47477238725: documentation
gate passed, 128 repository tests passed, frozen-history audit passed, and 53
NFL research tests passed, including all eight new tail-attribution tests.


## NFL B06/B07/B09 row-level tail attribution runner — December 5, 2026

- [x] Add a provenance-checked runner requiring candidate identity, source
  manifest, forecast/feature/quote/outcome cutoffs, keyed prior/projected
  vectors and settlement cells.
- [x] Add synthetic correctness tests for inherited support, projection
  boundary, duplicate IDs and point-in-time failures.
- [ ] Run it on the private game-level export; that export remains unavailable.
- [ ] Fit or tune no tail-support candidate until prior-only chronological
  validation evidence is admitted.

The runner is diagnostic infrastructure only. It does not fit, smooth, score
performance, change probabilities or create allocations. See
[2026-12-05-tail-attribution-runner.md](2026-12-05-tail-attribution-runner.md)
and its JSON receipt.


### Verification update — December 5, 2026

GitHub Actions run 47481457118 passed: documentation gate, 128 repository
tests, frozen-history audit and 58 NFL research tests, including five runner
tests. The private row-level export was not present, so no attribution result
was computed.
