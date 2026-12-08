# NCAABB November 28 final research acceptance

Research only. No promotion, registry changes, wagering authorization or database integration. Original quote times unverified.

## Evidence

- 58 identified matchups, one anonymous quote block retained unscored.
- 708 contract rows, 44 positive-EV research rows at original capture, 680 independently recomputed refund-adjusted EV values, zero Excel error cells, zero production-authorized rows.
- Prior standalone replay log: byte-identical features, V4, T-Rank, all-contract and positive-snapshot CSVs. V5 numerical outputs identical; timestamp and settlement-status provenance corrections only. T-Rank moneyline forecast from Nov 26, not contemporary quote verification.
- Historical tier audit adds evidence to 514/708 rows and 44/44 positive snapshot rows. Exact segment evidence remains partial. Actual segment P&L unavailable; V5 Adjusted Kelly unavailable. V5.1 research reconstruction is not a substitute.

## Immutable transfer evidence

Final workbook `NCAABB_BETSHEET_20261128_FINAL_RESEARCH.xlsx`, SHA256 `16e582f1be2cd754a84dfe25463976b0649b709557cdfbed83396d02bcde2392`.

Private transfer package `NCAABB_20261128_FINAL_HANDOFF.zip`, 23239438 bytes, SHA256 `2759964410cbc9ae10556b03e949bd3890a52a22dbd9369dd1fba1fc472a6931`. All 24 manifest entries verified and ZIP integrity passed in research workspace. Original source archive preserved intact inside. Binary archive and private attribution evidence must remain outside public Git.

## Reproduction

Extract nested original archive, overlay `overlay/` onto extraction root. Portable feature, T-Rank, V5 and workbook scripts plus historical tier audit and final acceptance script are supplied in overlay. Replay log and immutable expected outputs supplied. Final acceptance script retains `/mnt/data` paths and expects the tier-audit workbook; historical audit requires original platform archive. Not a one-command final workbook rebuild. Repo CI not executed. No source bytes or scripts uploaded in this documentation commit. Import and database reconciliation deferred to separate plan per user instruction. Keep historical releases unchanged.

## Remaining engineering work

Review portable scripts from private transfer, parameterize paths, package tier enrichment step and run repository CI before integration. Do not treat this research acceptance as live scoring certification.
