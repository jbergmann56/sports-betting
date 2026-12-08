# NFL Plan B run report — December 4, 2026

## Result

The current shared modeldata snapshot and original quote/feature receipt bundle
were not located in the inspected connected folders. B01/B13 remain blocked on
that input. This run performed metadata discovery and repository review, not a
model evaluation, database synchronization or prospective test. No new forecast,
settled result, calibrated probability or account return was produced.

## Objective, hypothesis and sources

Test whether the existing shared sources contain a current immutable export
that can resolve the 19 same-quote role-label candidates identified in the
previous archived-database audit. The hypothesis was an acquisition possibility,
not a claim of predictive improvement.

Repository pins:
- Research starting head: 30056115917a065e918f70c1cca1109e60752985, PR #28.
- Shared modeldata implementation: e72911d6d102b9062394819bd0ac107a74eb1c67, PR #9.
- NFL recovery importer: d84d4cded52a61076e2a96ca0b955a80afbdef04, PR #20.

PR #9's model-data README explicitly describes a reconstructed validation copy
and says migration 0006 was not yet applied to the user's real database as of
its recorded November 25 status. This is a historical repository statement,
not a current PC inspection. PR #20's README describes staging 19 research
tables / 35,638 rows into a populated validation copy while preserving 19
existing tables / 39,379 records. Those are source-reported proof results,
not tests rerun here and not evidence of synchronization of the working PC DB.

## Discovery method and coverage

Use metadata only for shared-folder enumeration, follow every returned page
token, then inspect relevant candidate metadata. The companion JSON receipt
records scope, counts and selected identifiers. No account or wager contents
were opened.

| Folder | Pages | Immediate children | Result |
|---|---:|---:|---|
| migration_files | 2 | 121 | Checkpoint/recovery packages and one standalone historical P&L SQLite; no current modeldata export identified |
| Gambling (parent of migration_files) | 2 | 109 | Historical model files and subfolders; no current standalone modeldata snapshot identified |
| Second Gambling folder | 1 | 45 | Historical model files; no current standalone modeldata snapshot identified |
| gambling_data | 1 | 9 | Older simulation/reference files; no current SQLite snapshot identified |
| Data | 1 | 21 | Older line/reference files and subfolders; no current SQLite snapshot among immediate children |

Folder enumeration was complete at each inspected level. It was not a
recursive inventory of every subfolder, OneDrive, the PC filesystem, or all
connected services. A recently modified file is not automatically a current
prospective dataset. Broad Drive searches were discovery aids, not proof of
global absence.

The only standalone SQLite in migration_files is
gambling_pnl_2026-11-10.sqlite, 5,890,048 bytes, modified November 12.
Its contents were not downloaded or queried: it is not an identified current
modeldata snapshot and belongs to a separate P&L context. CP56's metadata
identifies a 470,701-byte archive modified November 29; metadata alone does
not authenticate bookmaker observations or establish an admitted cohort.

## Model identity, method and quantitative outcome

The required comparison remains the nominated frozen Champion/Challenger
releases in PROSPECTIVE_COHORT.md, on identical pregame contracts with original
unconditional win/push/loss probabilities and independently reconciled quote,
feature and outcome evidence. No release alias was resolved and no feature or
quote cutoff was newly certified this run. No candidate was fitted or changed.

New current-store snapshots obtained: **0**. New paired forecasts admitted:
**0**. New performance estimates: **0**. These are acquisition/run counts,
not a global count of existing prospective evidence. The previous archive
audit's 19 candidates across six game keys remain reconciliation leads.

## Preserved model findings from earlier runs

These values are carried forward from the linked committed reports, not
recomputed in this metadata investigation.

| Branch | Original spread log loss | Projected spread log loss |
|---|---:|---:|
| Independent calibration | 0.843504 | 0.771372 |
| Market adjusted | 0.769373 | 0.769771 |
| Market only | 0.768655 | 0.769424 |

The unchanged V1 projection solves all 2,922 branch/game cases over 974 games.
Projected market-adjusted minus projected control loss differences are
+0.000347 spread, +0.000082 moneyline and +0.000377 total; all paired intervals
include zero. Lower loss is better. The point estimates therefore do not
establish incremental market-adjusted value.
See 2026-12-04-projected-branches-review.md.

Push/no-push loss accounts for 99.86% of the independent spread improvement;
numerical coherence is not proof of better directional prediction.
See 2026-12-04-loss-decomposition-review.md.

Eligible historical populations remain 457 integer spreads / 24 pushes,
410 integer totals / 10 pushes and 974 moneylines / two ties. Those sparse,
descriptive observations do not validate a replacement push/tie calibrator.
See 2026-12-04-push-calibration-review.md.

## Full plan and current status

Planning statuses preserve the user's original labels. Progress and blockers
below explain what those labels currently mean.

| ID | Workstream | Planning status | Evidence and next requirement |
|---|---|---|---|
| B01 | Champion/Challenger prospective evaluation | Pending | Archive audit complete; current store export and original receipts needed |
| B02 | Probability calibration by market/segment | Partial | Retrospective scores reproduced; independent future validation needed |
| B03 | Integer-spread push calibration | Promising candidate | 24/457 descriptive audit complete; validate any calibrator out of sample |
| B04 | Integer-total push calibration | Unresolved | 10/410 descriptive audit complete; more independent evidence needed |
| B05 | Moneyline tie calibration | Unresolved | 2/974 ties; insufficient evidence for replacement |
| B06 | Joint score/outcome distribution | Pending | V1 implemented and three branches evaluated; predictive improvement unproven |
| B07 | Adjusted Kelly optimizer correction | Identified | Identity defects/guard documented; exact recovered optimizer and failing fixtures needed |
| B08 | Probability uncertainty/Kelly adjustment | Pending | Historical uncertainty reviewed; calibrated uncertainty and exposure validation outstanding |
| B09 | Same-game/cross-game exposure | Pending | Dependence and open-exposure inputs outstanding |
| B10 | Comparative nfelo performance | Pending | External source admission reviewed; exact paired predictive benchmark outstanding |
| B11 | Feature/alternative model research | Ongoing | Historical evidence recovered; define an independent validation design before more tuning |
| B12 | Tier/segment profitability | Pending | Segment archive recovered; independent validation needed before changing thresholds |
| B13 | Walk-forward/prospective validation | Pending | Retrospective reconstruction complete; current prospective evidence blocked |
| B14 | Promotion evaluation | Pending | No validated incremental advantage or prospective basis for promotion |

## Decision, validation and next action

Decision: retain V1 as research only and preserve the retrospective findings.
Do not tune further to these same outcomes merely because the prospective
input is missing.

Next required input is a consistent private snapshot of the existing working
data/gambling.sqlite, its SHA256 sidecar, and original linked capture/feature
manifests and payloads. A precise accessible location for that existing bundle
is sufficient. Do not upload a personal/account database or raw private data
to public GitHub. If the working store has not received the modeldata migration,
report that state rather than silently applying it. An export may expose the
same missing fields; obtaining it is not automatic admission.

Once available, hash and inspect the snapshot read-only, reconcile the 19
candidate identities against original releases and source evidence, apply the
existing admission gate, and only then compute paired performance. Do not
invent a push mass, receipt timestamp or pregame cutoff.

This commit changes documentation and a metadata receipt only. Code-mode JSON,
plan-status parity and changed-path/link checks are recorded in the handback;
repository checks are inspected on the new head. A local shell verification
attempt did not execute because the executor transport disconnected. Earlier statistical and
archive test counts are historical results, not newly executed model tests.

The standing comprehensive reporting requirement is recorded in
../../handoff/MODEL_ANALYSIS_REPORTING.md and linked from the research handoff.
Existing overnight NFL/NCAAFB/NCAABB/NHL tasks already carry the detailed
analysis requirement; no schedule or enablement change is needed.

No production model, release registry, original forecast, tier, allocation,
operational scoring or actual cash P&L was changed.
