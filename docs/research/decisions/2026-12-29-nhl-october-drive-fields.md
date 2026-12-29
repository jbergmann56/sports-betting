# Earlier workbook revisions and pre-2023 missing fields

December 29, 2026 · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting at 707e8ee94928b2d074005900eb626fc1053f8dbc · [Run and tests](2026-12-29-nhl-complete-lines-results.md)

**No verified fill.** Two earlier first-sheet exports cover 424 of the 1,009 gap games. Their 435 missing master fields have no new terms in either revision. Another 585 gap games have no mapped original source row. Keep all 1,086 gaps open.

## What changed since December 22

Revisited the [Gambling cleanup, progress and archived NHL Model material](2026-12-29-nhl-original-training-sources.md) and the [original delivery investigation](2026-12-22-nhl-historical-delivery-overlap.md). That check reached November 20, 2022. The connected Drive now exposed older revisions of [NHL_DB_Gamble_2021](https://docs.google.com/spreadsheets/d/1NuuKXsfCao6cbL1b9KbKbD94J8CKqBa4pjjJruqGsis/edit). Revision listings varied from 51 to 69 entries on repeated requests, including requests for 1,000 items. The earliest returned time was October 24 at 02:18:19 UTC. This is a limit of the observed listings. It cannot establish that earlier versions never existed.

| Revision | Modified UTC | Rows including header | SHA-256 of restricted column export |
|---|---|---:|---|
| 24673 | Oct 24, 2022 02:18:19.340 | 2,122 | 58dea08a56e58c3a76235729a91a03dad28f1ae5f1b365df33166fb321a86b7c |
| 25261 | Oct 30, 2022 13:06:42.668 | 2,205 | 74b118fb0aa5180924198d2e1a6303391404c9b6342199bf80169262db3d8de4 |

Requested text/csv for these two revisions only. Preserve the header, row order and string values of C, K, L and O through U. Exclude private financial and settlement columns. Local projections are in Gambling/outputs/NHL_WORKBOOK_FIELDS_20261229T1526Z with revision ID as filename and .json suffix. Each file contains a compact UTF-8 JSON object with fileId, revision, modified, columns and rows in that order. The digests cover these local projections. They do not authenticate every sheet or original binary.

## Source alignment

[Verification code](../reproduction/nhl-2026-12-04/earlier_drive_fields.py) · [Revision-by-game disposition](../reproduction/nhl-2026-12-04/earlier_drive_fields.csv)

Checked both team cells and source dates on rows 2–2097 against the [October 5 payload](2026-12-29-nhl-early-boards.md). Where Drive shows month and day only, compare those components and retain the original row mapping. Seventy-nine rows in the comparison have abbreviated dates. Remaining rows in each export date from October 21, 2022 onward. The original mapping is retained, including two date shifts, two opponent corrections and one inferred event requiring review among the 461 source rows for the gap games. No identity repair was inferred from text similarity.

For each revision, 484 distinct mapped rows cover the gaps and the separate quoted-game checks. Compared 3,388 cells from O–U. Normalize numeric types and surrounding spaces. Standalone EVEN equals +100. Two puck-line cells on rows 208 and 374 use that alternative spelling. All other terms reconcile without changing a quote. No damaged fragments were expanded. In particular, rows 692 and 693 still have no puck-line price pair and Seattle at Vegas row 707 still reads `EVEN/-1`. The separately captured Bovada Under at −120 stays independent.

The [20 earlier games](2026-12-29-nhl-early-boards.md) and three October 20–21, 2022 games all precede both revisions. Winnipeg at Vegas and Tampa Bay at Florida each have two mapped rows. Buffalo at Calgary has none. The latter three games share the October 21 01:05:30 UTC capture. No workbook edit time establishes issuance at or before that capture. Neither revision changes forecast authorization, v0.1 recovery or replay eligibility. The first-sheet market field review cannot exclude evidence elsewhere.

Reproduce from the research folder with `python earlier_drive_fields.py`, the two restricted projections and the original NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip. Input field ledger SHA-256 dc38e3994705f0bcf0df6fde6531d9c69e8933c720768be9daae9a595c0b6974. Output SHA-256 e6f8671c280ae0616cd79cbd06f1209a75cb9956046ba02f1b9dac44e6e20ec0. Deterministic source comparison only. No outcome tests, stake analysis or inferred P&L.
