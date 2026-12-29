# NHL price identity and November 12 delivery evidence

December 29, 2026 from 5:10:33 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) base 3ef7a9ae4a2ecb1a600d92706d90bfb16b086a17, main a49a4a255f3df1a775e8b55cc466081980d8decd.

**Recovered a dated Gambling attachment for a full 11-game November 12 board.** Its bytes match the local capture and original fixture input. The full Bovada receipt and SQLite records establish all 66 market sides. All 22 V15 totals entries are unscored. Zero new Day-0 and V15 pairs. The separate historical audit explains why a matching number alone cannot establish the source of an old prediction.

## A verified quote and an unverified forecast time

From [Score Bovada Sports Games2](https://chatgpt.com/c/6aee4c2e-a480-83ea-b720-b9dc2e05b679) in Gambling, the quotes.csv attachment has 167,687 bytes, SHA-256 e26bb3286884d680b8b66880313e7c48fe02b5dd05cca77744ebc687a578381d. It matches both data/captures/20261112T134056Z_68f7ec/quotes.csv and tests/golden/fixtures/NHL_DAY0_20261112/inputs/20261112_quotes.csv byte for byte. Only NHL rows were examined. The message reporting the model migration (70defedf-91e8-4fa5-9201-6c96016afb2b) belongs to a turn completed November 12 at 16:16:16.566 UTC. First scheduled start was 17:00 UTC. The message dates the migration summary. It does not authenticate a row-level issue time for the separately retained forecasts.

Rechecked the [Bovada source URL](https://www.bovada.lv/services/sports/event/coupon/events/A/description/hockey/nhl?marketFilterId=def&preMatchOnly=true&lang=en) against the saved receipt, without requesting new prices. Attempt 20261112T134056Z_68f7ec:0023 was requested 13:41:09.380318 and received 13:41:09.511069 UTC on November 12. The server timestamp of 13:41:07 minus seven seconds of cache age yields the earlier snapshot time of 13:41:00. All 11 games were listed pregame and all 33 full-game main markets were open. Reconciled each event, market, side, outcome ID, price ID, handicap, price, quote ID and start against the original 30,644-byte response and the local read-only SQLite transaction. The live database held 11 events, 66 market quotes and zero model_scores rows for this NHL batch at check time.

The [saved fixture](../../../tests/golden/fixtures/NHL_DAY0_20261112/MANIFEST.json) has 132 rows identical by role and side to the NHL subset of its retained source CSV. The quote timestamp appears on the rows. There is no score issuance timestamp. Do not attribute all rows to the snapshot time.

| Market | Day-0 V1 sides populated | Challenger | Populated / total |
|---|---:|---|---:|
| Moneyline | 22 | ML V3 | 22 / 22 |
| Puck line | 22 | PL V1 | 0 / 22 |
| Totals | 22 | V15 Conditional Count | 0 / 22 |

The saved V15 status cites missing certified current-season features. A named challenger record alone cannot establish an issued probability. Preserve the original research-only records. No retrospective enrollment, including for games that started after the migration summary.

## Cross-book comparison in the 2022–23 through 2024–25 archive

Extended the [Day-0 training overlap](2026-12-29-nhl-day0-overlap.md) using the [Gambling cleanup and original training records](2026-12-29-nhl-original-training-sources.md). Reverified the 39 [Bovada response bodies and receipts](2026-12-29-nhl-edition-blocks.md), keeping 218 selected games separate from 46 earlier observations. Compared both ordered moneyline prices for equality only. The separate SportsbookReview ledger holds 28,604 rows and six named books. Of those, 1,300 rows on 47 page hashes cover 217 of these games. All 1,300 matched ID, teams, date, start and source metadata. Chicago at Buffalo on January 18, 2024 lacks a paired secondary record. Its independently verified Bovada edition does not fill the original source fields. No substitutions.

| Season | Selected games | V3 chosen pair equal | Any book and stage equal | Multiple books equal | Both opening and latest represented |
|---|---:|---:|---:|---:|---:|
| 2022–23 selection | 21 | 2 | 10 | 4 | 2 |
| 2023–24 forward | 93 | 4 | 22 | 8 | 6 |
| 2024–25 inspected test | 104 | 4 | 27 | 19 | 8 |
| Selected total | 218 | 10 | 59 | 31 | 16 |
| Earlier observations only | 46 | 0 | 11 | 9 | 2 |

Each column counts observations once. Columns overlap. Search both source stages for every available book without optimizing or changing the chosen V3 observation. Across all editions, 70 observations on 63 games gave 135 equal pairs by book and stage. The SportsbookReview entries came from final pages. The labels opening and latest are publisher fields with no verified delivery clock. The source flags are kept as metadata. No historical sportsbook response was inferred from the page hashes.

The ten selected V3 matches were seven BetMGM, two DraftKings and one bet365. Six of those ten matched more than one book. On January 4, 2024, the Islanders at Arizona pair agreed with four named books in five book-stage combinations. Even the eight matches that [cleared the earlier input checks](../reproduction/nhl-2026-12-04/v3_exact_pair_clocks.csv) still lack verified common receipts and forecast issuance. Neither source identity nor contemporaneous model performance follows from price equality. No results, return estimates, test statistics, inference or tier selection enter this deterministic inventory.

## Registry search and scope

Revisited the original Gambling cleanup and continuation chats, plus archived NHL Model. Also searched seven additional Gambling threads through their terminal cursors, 67 turns and 138 message items in total, using ten turns per page and up to 20,000 characters per item. Looked for the two composite prefixes, segmented routing and registry references, Phase 2 package wording and the saved Phase 2 file ID. None of the returned mentions established the [October 7 proposed rules](2026-12-22-nhl-original-chat-rule-evidence.md).

- [Find and download file](https://chatgpt.com/c/6b071eac-5698-83e9-abc8-590d4de4f9c1) describes a 3,892,818-byte V9 authority ZIP. The local package has that size, SHA-256 d085f66a6b28f809aa5746b9c13c9d6219ccd79e61a8611c236fb30caa4f3d48. Size agreement alone does not authenticate an original freeze. Keep the [damaged member limitation](2026-12-21-nhl-ml-v3-damaged-zip.md).
- [Gambling Audit Progress](https://chatgpt.com/c/6af4c265-0d14-83e9-bb15-d97d96382f00) mentions calibration. Score Bovada Sports Games2 describes the later migration and supplied the attachment above.
- [Scoring Archive Snapshot](https://chatgpt.com/c/6af602d2-4eb0-83ea-93b5-6dd8e347318e), [Assess Scoring Plan Status](https://chatgpt.com/c/6afceaaf-7764-83e9-bee6-2dc55e220b1d), [Export project settings](https://chatgpt.com/c/6b0b1fb3-b1b0-83e9-8022-1e6396bab967) and [Definitions](https://chatgpt.com/c/6a93c6b9-e884-83ea-ac9c-6fd4c8ae8516) provided no matching references.
- [Betting Model Overview](https://chatgpt.com/c/6a93c637-8c68-83ea-8ea0-5cdef385d70a) could not be read on either attempt and is excluded. The project-filtered archived listing also failed. This is a bounded search. The [separate October 28 Phase 2 archive](2026-12-29-nhl-day0-overlap.md) remains unverified.

Frozen v0.1 rules, range endpoints, missing-input policy, dispatch order and pre-quote issuance remain missing. No replay or dependent discovery, model changes, wagers, P&L, sizing, daily app or authorization changes. Next follow the migration evidence to other November board receipts and check whether independent issued forecast records survive. Keep the pending December–January pairs sealed. [5:10:53 a.m. Central check](2026-12-29-nhl-prospective-watch.md) found 0/11 new pairs, five verified earlier pairs and no missed start. First scheduled games at 6 p.m. Central.

## Reproduction

Run from docs/research/reproduction/nhl-2026-12-04. The November command takes an optional second argument pointing to the downloaded chat attachment for the additional byte comparison. Both runs included that comparison. The pinned fixture input retains the same bytes. No external API fetches are needed.

```powershell
python ml_book_identity.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python nov12_delivery_identity.py C:/Github/Sports-Betting/data
python -m unittest test_ml_book_identity -q
```

Both audits reproduced twice. The first November checks stopped on spread selection suffixes and two EVEN prices. The corrected check requires the signed spread suffix and compares EVEN to +100. Five focused tests passed. Input and output SHA-256 values follow. Source ZIP and raw response hashes are byte based. Reproduction CSV hashes use LF.

| Evidence | SHA-256 |
|---|---|
| ML reconstruction ZIP | 508bde322897706e25da16e6ccc4f13c4c863caa06382a3cee9e6be10ac65bd2 |
| Multi-book observation ledger | a09cb6ab0922afb225cb2112595bba50672807638cf215f1699482fed8243278 |
| November 12 response | 1deea1d700746610686af84c8dbc1dc390526198855a3af177ba8e130e31d202 |
| November 12 receipt | 0ba987ece7c8a5f5ac5ab50ce85f4a2c75e340af9ee1f53f227ba31e7ce981c4 |
| [November 12 side identities](../reproduction/nhl-2026-12-04/nov12_delivery_identity.csv) | 272405f6ccd9ca91908d3129409dcff3061bacb942432e6a39aca83bcf3813ec |
| [Every ML capture](../reproduction/nhl-2026-12-04/ml_book_identity_captures.csv) | 872b8ab8411530fbd864213d86c0644245d023293d7b2814492f3c047fd6d4b9 |
| [Every equal book and stage](../reproduction/nhl-2026-12-04/ml_book_identity_equal.csv) | f3d019a6decb9f5aa0f8ecbcd753479cb498e8ad0cf6309cd1e6fae1a6eeb398 |
| [ML counts](../reproduction/nhl-2026-12-04/ml_book_identity_summary.csv) | 840d286f7550bdad1af739e0c0bbd62828c8fee52ef5723fc008a8de16fe0bf1 |

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 268 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. The registry suite passed 10 tests via `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q`. A repeated training heading stopped the first dashboard update. Matching the full dated entry resolved it. No test failures. Verification completed at 5:21 a.m. Central.
