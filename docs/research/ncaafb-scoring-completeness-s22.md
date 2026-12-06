# S22 — Portable scorecard export and cash cohort packaging (2026-12-06)

## Result

Regenerated the Dec. 5 research-only scorecard package from the recovered 50-row workbook and the captured SP+ forecasts. The output has 50 all-record rows, one positive internal-EV row, a 7-tab Excel workbook, complete CSV and JSON exports, and the interactive all-record HTML. The records were matched to the Dec. 6 integrated retrospective scorer by all 50 contract/model keys. For shared numeric fields (P, push, EV, Full Kelly and conditional EV), there were zero differences above 1e-12.

The export header collision discovered by a case-insensitive CSV consumer is fixed in the synchronized renderer. The complete CSV now imports as 50 rows × 79 unique case-insensitive columns. The JSON carries a concise run manifest, field coverage and historical cash cohort provenance. The actual reconciled cash ledger is included as separate CSV and JSON files. No cash amount is attached to a Dec. 5 score row.

## Population boundary

| Measure | Coverage | Meaning |
|---|---:|---|
| Internal EV | 10/50 | Existing frozen/research row values; one positive |
| Full Kelly | 10/50 | Existing row values |
| Published SP+ forecasts | 50/50 | Source observations remain time-unverified |
| Retrospective SP+ ML EV | 10/50 | Research comparison only |
| Certified SP+ baseline EV | 0/50 | Quote/forecast chronology is unverified |
| Adjusted Kelly | 0/50 | Not supplied by the frozen release; no calibration inferred |
| Historical cash P&L joined to score rows | 0/50 | No verified pre-bet model/segment join |

The separately reconciled Nov. 24–Dec. 1 account cohort is 2 settled bets, $39 risk, -$39 actual P&L, and -$19.50 per bet. The attachment SHA-256 is `F77DAE0D962630AD4E35AEE9EF87D86D6193A47C2AFD57C5C8ADD767DE9460AB`. It remains historical actual cash, not hypothetical model P&L.

The separate archive-to-account timing audit still contains 36 links totaling -$185.54; only 2 archives precede placement and all 36 account rows remain independently unverified. This audit is clearly separated from the reconciled -$39 cohort.

## Verification

- Focused local suite: 46 passed, zero skipped.
- GitHub Actions NCAAFB operational regression and required Week 10 golden replay: passed on `bfbe775959a01d99c7358f1945a6d3f7d3c369cf`, run 47642148707.
- CSV readback: 50 rows, 79 case-insensitively unique headers.
- JSON readback: 50 rows, one positive row, provenance and missing-coverage metadata preserved.
- Excel export/readback: 7 tabs; 50 score rows; portable headers unique; cash/P&L cohort visibly separated; the source score ledger is unchanged.
- Workbook SHA-256: `C9C93AC5F66E1987C16B433360650886A36C8D06EF9F42CFCD029F1A83F5688A`.
- Complete CSV SHA-256: `30C8AA938FD30B2CE69884D04BEE3A95A04695EB21A0C4B844D82172A454C9D1`.
- Complete JSON SHA-256: `F7C68755901BF0787A29A13E7EAA24A0A4BF53907CCA255BAFD9D5BBF4EACE97`.
- Interactive HTML SHA-256: `B06D4266CD659080DBA8DA739AFA444436D08DFC360D019672500D1DCC9AC02A`.

## Plan position and limits

Formal progress is 24/52 (46.2%): A 3/11, B 3/7, C 6/10, D 3/9, E 1/6, F 8/9. S22 maps two more original tasks to completed: F6 (cross-model comparisons carried into the all-record view and exports, including negative values and explicit missing states) and F8 (fully regenerated and reconciled 50-row scorecard package). No model scoring authority changed. F9 daily repeatability remains open.

The latest manually supplied board is still Dec. 5. The replay used retrospectively captured features, and the pasted odds have no authenticated raw response, market-side quote IDs, or capture timestamp. Therefore the run remains research-only and `production: NO`. Point-in-time SP+ EV, Adjusted Kelly, and score-row historical cash attribution remain unavailable. Plan B statistical research remains separate. PR #29 remains draft/open/unmerged; no model promotion or merge was performed.
