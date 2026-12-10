# NCAABB Plan B source recovery

Recovery verified December 6, 2026 Chicago time. This checkpoint supersedes the
earlier blanket claim that completing an archival Plan B run requires a new
December 7 pasted board and missing frozen feature reference.

## Located sources

| Slate | Board evidence | Matching input evidence | Verified scope |
|---|---|---|---|
| Dec. 3 | NCAABB_20261203_RESEARCH_INPUT_ARCHIVE.zip, source_paste.txt | source_reference.csv, board.csv, original V4/V5 CSVs and archive hashes | 24-game research source pair; all 8 manifest member hashes pass |
| Dec. 5 | Pasted text(4).txt and NCAABB_BETSHEET_20261205_RESEARCH.json | The JSON embeds all 102 board rows and 55 input fields per row | Every pasted team, line and price matches the embedded board; frozen V4/V5 replay verified |
| Dec. 5 later updates | Pasted text(5).txt and Pasted text(6).txt | Matching complete input references not found for these expanded boards | Each parses as 113 matchup blocks with changed prices; not substituted for the 102-game board |
| Dec. 6 | NCAABB_BETSHEET_20261206_RESEARCH.json | No full embedded board or original standalone feature CSV recovered | Saved 28-game, 336-contract output exists; Marist-Iona remains incomplete in this saved version |

The Dec. 5 CSV was extracted from the JSON's original embedded board values.
It preserves the exact values of all 55 fields but is not asserted to have the
same bytes as an unrecovered original standalone CSV.

The later Dec. 6 chat update naming NC State-Tennessee, Tulsa-Missouri State,
and Vanderbilt-California is present in conversation context. The saved
Dec. 6 JSON preserves the earlier board prices; a later quote update must
remain a separately versioned input.

## December 5 replay verification

- Original paste: 102 matchup blocks.
- Paste against reference: 1,122 team/line/price fields compared; zero differences.
- Frozen V4 artifact SHA-256:
  0f5f198fdc448755fd4dd0be48e32434097d14635aa9b868f093d1c402e4fd90.
- Frozen V4 execution: 102 inputs, 306 market predictions.
- Frozen V5 execution: 306 market predictions, 600 priced-side opportunities.
- Saved betsheet inventory: 1,224 model-side contracts.
- Compared priced rows: 300 V4 selections and 600 V5 side opportunities.
- 5,100 comparisons cover probabilities, pushes, EV, Full Kelly, V4 Adjusted
  Kelly, original tiers and structural segment labels. No differences above
  1e-12; maximum absolute numeric difference 2.220446049250313e-16.
- V5 EV comparison preserves the original sheet's recorded V4 push proxy.
  V5 Adjusted Kelly remains unimplemented and unavailable.
- Runtime: Python 3.12.7, numpy 2.5.5, pandas 3.1.1, scipy 1.18.1,
  joblib 1.6.0, scikit-learn 1.8.0. The first attempt used the minimal
  repository venv and lacked model dependencies; replay succeeded using the
  existing preserved dependency folders. No packages or model bytes changed.

## Source identities

| Source | Saved file ID |
|---|---|
| Original Dec. 5 paste | libfile_88b576aa06a4819188542852571cc325 |
| Dec. 5 JSON with embedded features | libfile_863b648da1cc8191ae98298915490f56 |
| Dec. 3 original input archive | libfile_a11e4634e220819189135131a19b7ef9 |
| Frozen model handoff | libfile_92ccf0055dd88191bf35b94ee8eb80c2 |
| Dec. 6 saved JSON | libfile_334547a1df94819198e5f5bb757fafb7 |

A reusable private bundle contains the original Dec. 5 paste, exact recovered
feature values, unchanged frozen V4/V5 runtime files, original saved JSON,
replayed CSV outputs, verification script and hashed receipt.

Saved bundle: `NCAABB_RECOVERED_BOARD_AND_FROZEN_REPLAY_20261205.zip`,
1,612,138 bytes; saved file ID `libfile_647cb962381c819181ba6a8f5f9bb390`.
SHA-256: `2f68726dcd341720298208a4b37e1a2148bdc6b8bedb071f16f8002c9a623069`.
All 16 source/output member hashes passed before saving.

## Effect on Plan B

The source-availability blocker is cleared for the original Dec. 5 archival
research board. Its cash refresh, workbook and display integration can proceed
from these recovered inputs without asking the user to paste that board again.
The matching Dec. 3 source pair is also available.

Fresh pregame input certification remains incomplete: these archival references
retain their recorded stale-history, inferred-week, venue and quote-time
limitations. The saved Dec. 6 board is available, but its exact standalone
feature snapshot was not found. Those limitations must not be described as
the complete absence of all board/reference pairs.

No application code, frozen source evidence, SQLite data, model authority,
recorded wager attribution or actual cash accounting changed in this recovery.
No commit, PR, or merge was created.

