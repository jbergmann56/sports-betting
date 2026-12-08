# S23 — Separate the $1 control wager (2026-12-06)

## Result

Completed D5 by identifying the reconciled $1 Tulsa -1 wager as the separate control and retaining the $38 Arkansas +14.5 wager in the primary historical cohort. Created append-only, derived cash-classification CSV and JSON exports and added the cohort-role label to the Historical cash P&L sheet in a new version of the Dec. 5 workbook.

The combined actual settlement totals remain two bets, $39 risk, -$39 P&L, and -$19.50 per bet. Split totals are one primary wager, $38 risk, -$38 P&L, and one $1 control wager, $1 risk, -$1 P&L. Both remain separate from the Dec. 5 score rows: verified joins are 0/50. No wager is attributed to an original model or tier.

## Verification

- Classified CSV/JSON readback: two rows; exactly one primary cohort record and one $1 control; amounts and P&L agree with the reconciled source; no board-row join.
- Excel readback: 50 score rows unchanged, 10 internal-EV rows unchanged, 0 historical cash rows joined to scores; both role labels and actual amounts preserved.
- Formula error scan: zero matched errors.
- New workbook SHA-256: `5b08325d5ee9247ffa6298563f85453a1079bc8e133492ea2ac196195f281a99`.
- Classified CSV SHA-256: `440561b3d6c5389cb55c951b1df08b40bec6b889a8654a2640b0384ad6ed1440`.
- Classified JSON SHA-256: `1c91aa0344e3d7d86da9c9801c2b0b007d55ec7a3f63e6d96d86b05cbbb88d20`.
- Full test discovery: 219 passed, 1 skipped, 0 failures, 0 errors. The skip is the NCAABB golden replay requiring the unavailable `GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip`. Strict zero-skip gate remains open.

## Plan position and limits

Formal progress is 25/52 (48.1%): A 3/11, B 3/7, C 6/10, D 4/9, E 1/6, F 8/9. Newly complete: D5, separate $1 controls.

The two saved repeatability runs still have byte-identical outputs, but their bundle contains retrospective features and unauthenticated pasted-board inputs. This does not satisfy F9's authenticated point-in-time repeatability acceptance condition; F9 remains open. Internal EV and Full Kelly remain 10/50, published SP+ forecasts 50/50, retrospective SP+ ML EV 10/50, certified SP+ EV 0/50, Adjusted Kelly 0/50, and historical cash joined to current score rows 0/50.

The latest board remains the user-pasted Dec. 5 10:01 AM CT board. Production remains NO. Frozen R13 authority and Plan B separation are unchanged. PR #29 remains draft/open/unmerged; no model promotion or merge was performed.
