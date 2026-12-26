# NFL shared betsheet verification and rollout

Base `f7a5e377af756f093e94e207b3ee84bef5f303b0`. Claude Code traced the scheduled route and implemented the compact publication hook and nfl/5 projection. The integration checks below compare both presentations using private December runs. They do not address the separate November workbook investigation.

## One run, two presentations

| Capability | Scheduled output | Chat and scheduled compact companion |
| --- | --- | --- |
| Scoring, model roles and permissions | One pinned NFL ledger | Same contract and release IDs, checked against the full review, CSV and workbook |
| Model P, nfelo, EV and Kelly | Full review and export columns | Eight-column board with expandable evidence and diagnostic Kelly labels |
| Ticket, signal and settlement history | Original sample, 4W and tracked YTD with coverage | Same nfl/5 snapshot and ticket status, unavailable values stay blank |
| Prices | Opening, change from open and prior quote | Same fields plus observed price history, optional labelled closing comparison |
| Navigation | Full review and additional compact HTML | Same compact HTML with Central start order, filters, sorting, expansion and reset |

After recording and pinning a nonempty nfl/5 run, the publisher calls the same `export_inline` function as the chat command. It writes outside the sealed folder and refuses overwrite. A companion error goes to stderr and leaves the original run intact. Strict verification can replay inputs. No replay prediction replaces a recorded value.

`nfl_view.account_snapshot` and `nfl_v1.apply_account_fields` serve both scheduled production and explicit retrospective review. The default nfl/5 view reads sealed values. The historical nfl/4 path requires a matching Phase 8 digest for cash and uses the original import and link identity for ticket lookup. September 19 CT is the tracking floor and September 20 the first verified date. Never aggregate overlapping release rows.

## Reproduction on December 26 CT

The two inputs carry NFL_REV2_CAL_SLATE_20261208 and NFL_W8_FULL_SLOPE_SLATE_20261208 alongside NFL_REV2_CAL_20261024 and NFL_W8_FULL_SLOPE_20261026. Authorization is unchanged.

| Run | Board SHA-256 | Compact HTML SHA-256 |
| --- | --- | --- |
| 2026-W15/20261220T031425Z | `81b15b6f84f12d1668ee7d6cb2e9ae82463c419479278b8f61a124acc6f681aa` | `218b104721961519d19d22f0545e9ab41f1c1284354d3fcd54d41c04ff0b81ac` |
| 2026-W16/20261225T133107Z | `21d0c163241b93a1a73cab3e608574c616d63252f859adb4deb1c0a8ba51d36c` | `87012a38335b216b7138485261cad26a5e166813b47c1dee9e84d7bbc3f311c6` |

~~~text
python -m scripts.nfl_inline W15 DATA W15_HTML --phase8 REPORT --sha256 635915721d82b3047458117d3e328e29aa7d9bcf18bdf61973e40bb2b16207da
python -m scripts.nfl_inline W16 DATA W16_HTML
python -m scripts.nfl_inline W16 DATA SEPARATE_HTML --retrospective
node tests/nfl_phase11_browser.cjs W15_HTML
node tests/nfl_phase11_browser.cjs W16_HTML
python -m unittest tests.test_nfl_shared_projection tests.test_nfl_inline_bet_status tests.test_nfl_inline_retrospective tests.test_nfl_phase11
~~~

- Week 15 matched 312 contract and release rows, two positive EV. Five rows matched the prior chat cash values using the verified report through December 15.
- Week 16 matched 360 rows, three positive EV. Before correction the compact export missed eight verified entries in each cash window and all 360 scheduled opening comparisons. All matched after correction. The explicit overlay returned identical rows for the same import and link run through December 22.
- Both browser runs passed at 390 and 1366 pixels. The isolated scheduled publisher with the same read-only input and a temporary destination produced byte-identical Week 16 HTML. All 24 focused tests passed.

## Remaining rollout

1. Review and merge the application change. Deploy the reviewed checkout including scripts, the shared template and workbook reader.
2. Check the next recorded and pinned NFL run against a fresh on-demand export. Require equal hashes and both browser widths. If publication fails, retain the sealed run and diagnose the companion error before retrying to a new path.
3. Record the first live verification separately. Do not count archive checks as scheduled certification days. No changes to model authority, timers or phase gates are part of this change.
