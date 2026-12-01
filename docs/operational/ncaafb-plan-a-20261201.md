# NCAAFB Plan A verification on December 1

The starting draft PR head was a86fb01bb05512026fa80b545122ee810626d16e. This change is limited to daily presentation, workbook serialization, archive path validation on Windows, and test gating. It changes no model predictions, tiers, cash P&L, release registrations, or wagering authorization.

- The discovery patterns in the NCAAFB operational workflow ran locally with 47 tests passed, zero skips. The daily integration test round-tripped the Excel workbook and compared the HTML model data to the JSON projection using a synthetic ledger. A Node control check exercised EV and kickoff sorting, combined filters, and reset.
- Run `python -m tests.golden.replay --fixture NCAAFB_20261102 --require-execution`. The first local invocation reported missing SciPy and exited 1. The workflow runs this command under its pinned environment.
- The local workspace, referenced chat attachments, and exact-name Drive searches did not yield the December 1 board or pinned R13 ZIP. The 51 frozen runtime tests and exact R13 daily replay require that ZIP. The November 2 golden fixture uses the earlier Week 8+ frozen adapter and cannot certify the R13 daily pipeline.
- Week 90, 91 and 92 routing to the original postseason Champion remains blocked on the recovered executable, calibration and tier authority. December 1 export reconciliation also requires the original Bovada board and corresponding point-in-time inputs. SP+ and historical cash fields require their own verified sources.
