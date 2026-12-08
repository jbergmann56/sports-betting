# NBA research authority validation — November 29, 2026

Scope: documentation, source inventory and recovered research evidence, based on main commit `734d44c7dd7b53d16e43cccc682628e4361a6f34`. No production source, frozen artifact, migration, observed score, EV, tier or account P&L was changed.

| Check | Actual result |
| --- | --- |
| `python -m unittest discover -s tests -v` | 58 tests passed |
| `python -m gambling audit` | Passed; archived counts: 28 batches, 39 cohorts, 1,156 events, 6,936 quotes, 10,173 scores, 148 settlements |
| `python -m gambling db init` | Initialized a disposable local baseline database for registry verification |
| `python -m gambling models verify` | all_verified true for registered available artifacts; baseline still explicitly reports missing/partial releases |
| `python -m gambling replay --date 2026-11-11` | Completed successfully against frozen evidence |
| Feature source package verification | All 12 manifest members matched SHA-256 and byte counts |
| `python3 research_feature_audit.py` at extracted package root | Passed: 8,909 games, all 28 feature columns/missing masks within 1e-10 |
| Fresh versus saved research outputs | audit.json, feature_parity.csv and frozen_candidate_sensitivity.csv matched byte-for-byte |
| Source catalog | 526 distinct source IDs; no duplicate source IDs |
| Plan B | 39 tasks; all pending except partially established FEAT-01 |
| Local research Markdown links | Resolved successfully |
| `git diff --check` | Passed |

The first registry verification attempt correctly reported that the fresh clone had no local SQLite database. It passed after the disposable baseline database was initialized. That database is ignored and is not an import of the user's live state.

These checks validate the documentation baseline and recovered feature evidence. They do not run or certify every pinned development branch, authenticate all 526 source contents, complete modeldata migration, or authorize a new model. No large/raw source dataset or personal/account record is committed.
