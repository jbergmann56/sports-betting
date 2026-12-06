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

## Reconciled historical cash cohort — 2026-12-03

- The Gambling P&L chat contains the authoritative Nov. 24–Dec. 1 transaction
  export, SHA256
  `F77DAE0D962630AD4E35AEE9EF87D86D6193A47C2AFD57C5C8ADD767DE9460AB`.
- It contains two uniquely settled NCAAFB singles: Arkansas +14.5 for $38.00
  risk and Tulsa −1.0 for $1.00 risk. Both settled as losses.
- Reconciled actual cash result: 2 bets, 0–2, $39.00 risk, −$39.00 P&L,
  −$19.50 per bet, −100.0% ROI.
- This cohort is now included as historical cash evidence in the integrated
  output receipt and companion cash report. It is not assigned to any Dec. 1
  Week 90 board row or model tier because the pre-bet forecast join is not
  verified.

## Late-season scoring scope — 2026-12-03

- The unavailable postseason Champion is excluded from the current run by
  explicit user direction; it remains deferred, not deleted or promoted.
- The projection uses the available late-season regular-season model rows as
  research challengers: the frozen continuous spread model, the Shadow V3
  late-season research model, and the approved Week 8+ partial-pooling spread
  release where its existing eligibility rules apply.
- No late-season model is promoted to production, and no missing probability,
  EV, SP+ value, or Adjusted Kelly is fabricated for rows that do not meet its
  evidence and eligibility gates.

## Complete interactive ledger — 2026-12-05

- The committed daily renderer now emits `all_records_display.json` and
  `all_records_display.html` from the same `all.csv` scored ledger. The page
  opens on all rows and has an All records / Positive EV control. The existing
  `chat_display` remains the concise positive-EV view.
- Verification: `python -m unittest tests.test_ncaafb_daily tests.test_chat_display
  tests.test_ncaafb_workbook -v` in the local pinned environment ran 27 tests,
  all passed, with zero skips. The test checks all three EV states and embedded
  HTML/JSON parity. No historical score, model tier, EV, or real P&L changed.

## Week 90 published SP+ input recovery — 2026-12-05

- Read the five Dec. 5 matchup rows directly from the cited `2026 SP+` Google
  Sheet, tab `FBS Week 14` (sheet ID 2052151302). Captured the published
  projected winner, probability, margin, matchup and kickoff in
  `data/benchmarks/ncaafb/spplus_20261205_week90_source_capture.csv`.
- The spreadsheet metadata reports last modification
  `2026-11-30T16:52:21.852Z`; the source row observation time is not proven by
  that metadata. Keep the comparison status `RETROSPECTIVE_UNVERIFIED` and the
  certified `baseline_ev` empty. The manual Bovada quote capture time also
  remains unverified.
- A regression test runs the existing SP+ normalization and pricing path for
  both moneyline sides on all five games. This enables numerical research EV
  values without changing R13 EV, tier, Kelly, or wagering authority.
- Reconstructed the 50-row display ledger from the existing Dec. 5 workbook
  (SHA-256 `c19b446d878156344be889389e8444e9fcccf6bca3eec37286b62bfae17e973a`)
  and ran it through the existing presentation renderer with the captured
  forecasts. This populated 10/50 `published_spplus_ml_ev_research` values,
  retained both positive and negative comparisons, and left certified baseline
  EV, Adjusted Kelly, and cash P&L empty. This was not a fresh R13 scoring run.
- Generated and read back the complete research-only Excel workbook, CSV,
  JSON, and interactive HTML from that projection. Workbook SHA-256
  `7f9176f29453b64594c7c6cf9055e9db5884bb5aa170607506947ed3e2fe248a`;
  complete CSV SHA-256
  `e404eb6a8bdbd1f38832632c5fe3d4b77ba1e9f0e937b0816d42e17bd71ca9c0`.
  The workbook readback has three sheets, all 50 model records, one row in the
  positive internal-EV view, and a separately labeled SP+ research EV/status.

## Segment visibility in the complete ledger — 2026-12-06

- Added a visible structural Segment column to the interactive complete ledger
  and NCAAFB presentation schema. A missing segment remains blank and exposes
  the row's existing status/reason on hover; no tier-to-segment substitution is
  performed. Model, Segment, Tier, and Status now appear together in the table.
- This improves delivery clarity but does not populate structural segments or
  change the historical cash join. Numerical scorecard coverage and the formal
  S20 plan count therefore remain unchanged at 22/52 (42.3%).
- Focused NCAAFB display, daily, workbook, and SP+ regression suite: 44 passed,
  zero skipped. The frozen NCAAFB golden replay reproduced all eight expected
  artifacts with `IDENTICAL` status under the pinned model environment.


## Fresh Dec. 5 board execution and source audit — 2026-12-06

- Executed the integrated R13 research scorer against the manually supplied
  Dec. 5 Bovada board: five matched games and 50 model/market rows. The run is
  `COMPLETE_RESEARCH_ONLY`, retrospective, and production `NO`; the board's
  raw response, market quote IDs, and capture timestamp remain unavailable.
- The complete ledger contains 10 unique Shadow V3 spread comparisons (one
  positive, nine negative) with Full Kelly on those ten rows. Published SP+
  forecasts and margins appear across all 50 rows; 10 retrospective SP+ ML EV
  comparisons are shown (four positive, six negative). Certified baseline EV,
  Adjusted Kelly, and current-board cash joins remain empty, with missing
  reasons preserved.
- Rehashed the original R13 import container at
  `C:/Github/Sports-Betting/.local_archive/NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip`:
  463,703 bytes and SHA-256
  `01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247`, matching
  the approved archive. The prior run's extracted 55-member manifest check also
  remains recorded in its local execution receipt.
- Located the read-only historical cross-sport store in the Gambling project
  (`CROSS_SPORT_WITH_PNL_REV5_20261118.sqlite`, SHA-256
  `45AB1AE0091FAEE771F73F3ECFAB60AEB32868FD6B6BE72F8E2A16910EFF87FD`). It
  contains 6,846 NCAAFB model-score rows across 188 games, with its latest game
  on Nov. 22. Its 36 non-null NCAAFB Adjusted Kelly fields are attached to
  zero-allocation research totals; the current-date spread and moneyline rows
  have no supported Adjusted Kelly. It supplies no Dec. 5 score/quote joins, so
  it does not fill current-board values. No private database or account rows
  were copied into Git.
- A focused local suite covering the interactive display, workbook time
  handling, frozen adapter, and R13 adapter/bridge ran 52 tests: all passed,
  zero skipped. The separate daily workbook integration test still requires
  `openpyxl`, which is absent from this shell. The remote PR code at
  `7c71850a5f2c4ebdb6672f358b3a0de498800af6` also passed both pinned GitHub
  Actions jobs: golden replay and offline operational regression.
- This evidence does not change the formal S20 count of 22/52 (42.3%). The new
  execution evidence has not yet been mapped line-by-line to the 52-task ledger.
  Plan B research stays separate; no model authority or wagering status changed.

## Side-by-side model EV display — 2026-12-06

- Added the available Champion, Challenger, Shadow V3, Shared ML, and Shared
  PFPA EV comparisons as separate columns in the interactive all-record view.
  Conditional EV remains separately labeled; certified SP+ EV remains distinct
  from retrospective SP+ moneyline EV.
- Negative and zero values remain numeric; unsupported comparisons remain blank
  and carry their source row status reason. No model, EV, tier, Kelly, cash-P&L,
  or wagering authorization values were changed.
- Verification on the current implementation: focused NCAAFB daily, display,
  workbook, and SP+ suite ran 46 tests with zero skips; the NCAAFB golden replay
  matched all eight artifacts. Full repository discovery ran 219 tests with no
  errors or failures and one unrelated NCAABB external-input skip.
