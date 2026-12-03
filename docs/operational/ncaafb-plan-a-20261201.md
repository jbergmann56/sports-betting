# NCAAFB Plan A verification on December 1

The starting draft PR head was a86fb01bb05512026fa80b545122ee810626d16e. This change is limited to daily presentation, workbook serialization, archive path validation on Windows, and test gating. It changes no model predictions, tiers, cash P&L, release registrations, or wagering authorization.

- The discovery patterns in the NCAAFB operational workflow ran locally with 47 tests passed, zero skips. The daily integration test round-tripped the Excel workbook and compared the HTML model data to the JSON projection using a synthetic ledger. A Node control check exercised EV and kickoff sorting, combined filters, and reset.
- Run `python -m tests.golden.replay --fixture NCAAFB_20261102 --require-execution`. The first local invocation reported missing SciPy and exited 1. The workflow runs this command under its pinned environment.
- The exact pinned R13 ZIP has since been recovered from the project Library and verified locally at SHA256 `01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247`. Its untouched Week 11 replay passes with 67 games / 201 market records and sub-1e-16 numeric drift. The import is sanitized research-only evidence, not a postseason authority package.
- A 10-game Week 90 SP+ source capture is now committed under `data/benchmarks/ncaafb/`. It records provider week 14, model week 90, retrieval time and both source URLs. Its probabilities are rounded secondary-publication values, so it remains a benchmark input and is not converted into model EV without the missing board and quote crosswalk.
- Week 90, 91 and 92 routing to the original postseason Champion remains blocked on the recovered executable, calibration and tier authority. December 1 export reconciliation also requires the original Bovada board and corresponding point-in-time inputs. SP+ and historical cash fields require their own verified sources.

## Consolidated completion execution — 2026-12-03

- The existing Plan A work and the approved operational completion request were
  consolidated without reopening frozen work or adding Plan B scope.
- The surviving user-supplied Week 90 workbook was projected into complete
  research-only HTML, CSV, JSON, and Excel outputs. The projection contains 10
  board games and 100 all-record rows and preserves every unavailable value and
  reason. Source workbook SHA256:
  `74c35c8c3ea21920285d2c34df6acda2131cb9b0741eff4dede43a32b1153aa1`.
- The output is explicitly `COMPLETE_RESEARCH_ONLY` / production `NO`; the
  quote timestamp is unverified, and no standalone Dec. 1 schedule/board
  capture, postseason authority package, or reconciled NCAAFB account cohort
  was available to promote the projection to an authenticated daily run.
- Fresh targeted verification under the pinned local environment ran 31 tests
  with 31 passed. A full discovery run recorded 145 passed, two unrelated
  environment errors (temporary SQLite history and NHL registry), and one
  external-input skip.

