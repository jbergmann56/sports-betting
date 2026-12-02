# NCAAFB Plan A verification on December 1

The starting draft PR head was a86fb01bb05512026fa80b545122ee810626d16e. This change is limited to daily presentation, workbook serialization, archive path validation on Windows, and test gating. It changes no model predictions, tiers, cash P&L, release registrations, or wagering authorization.

- The discovery patterns in the NCAAFB operational workflow ran locally with 47 tests passed, zero skips. The daily integration test round-tripped the Excel workbook and compared the HTML model data to the JSON projection using a synthetic ledger. A Node control check exercised EV and kickoff sorting, combined filters, and reset.
- Run `python -m tests.golden.replay --fixture NCAAFB_20261102 --require-execution`. The first local invocation reported missing SciPy and exited 1. The workflow runs this command under its pinned environment.
- The exact pinned R13 ZIP has since been recovered from the project Library and verified locally at SHA256 `01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247`. Its untouched Week 11 replay passes with 67 games / 201 market records and sub-1e-16 numeric drift. The import is sanitized research-only evidence, not a postseason authority package.
- A 10-game Week 90 SP+ source capture is now committed under `data/benchmarks/ncaafb/`. It records provider week 14, model week 90, retrieval time and both source URLs. Its probabilities are rounded secondary-publication values, so it remains a benchmark input and is not converted into model EV without the missing board and quote crosswalk.
- Week 90, 91 and 92 routing to the original postseason Champion remains blocked on the recovered executable, calibration and tier authority. December 1 export reconciliation also requires the original Bovada board and corresponding point-in-time inputs. SP+ and historical cash fields require their own verified sources.

