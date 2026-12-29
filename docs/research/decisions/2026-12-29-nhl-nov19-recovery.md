# November 19 boards and the original November 6 replay inputs

December 29, 2026 from 6:00:12 a.m. Central. [Research PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at c9b607f5ad87938d0ea27e682c630eba1d56f165. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Pregame watch](2026-12-29-nhl-prospective-watch.md).

**The November 19 source files separate the original unscored V15 entries from a later replay.** They also identify the prices used in all three failed November 6 comparisons. The original afternoon-price explanation is now supported by the archived comparison file. This changes historical evidence only.

## Which prices did the November 6 comparison use?

Compared the recovered NHL_V15_NOV6_ARCHIVE_PARITY.csv against the [previous reconstruction](2026-12-29-nhl-nov22-parity.md). With 261 earlier games fixed, the price-derived no-vig input alone changes. Both prices in every comparison match the afternoon control. The old script queried rolling total prices by event and market, without a morning timestamp condition. This establishes the input values, not the specific receipt used.

| Game | Morning Under display | Rebuilt with morning prices | Archived replay with later prices | Difference from display in points |
|---|---:|---:|---:|---:|
| Anaheim at Calgary | 55.45% | 55.4456% | 54.7954% | −0.655 |
| Columbus at Buffalo | 58.20% | 58.2046% | 58.3960% | +0.196 |
| San Jose at Minnesota | 59.34% | 59.3441% | 58.4010% | −0.939 |

[All three historical replay probabilities](../reproduction/nhl-2026-12-04/nov19_parity.csv) reproduce within 1e-12. The morning probabilities match at the two decimals published in percent. Original unrounded morning generation and bookmaker receipt remain unavailable.

## November 19 source and model comparison

Reopened the [Gambling project sources](2026-12-29-nhl-original-training-sources.md), including Cleanup NHL Dataset Modeling, Continue NHL Model Progress and the separately archived NHL Model. Used [NHL Betsheet OLD](https://chatgpt.com/c/6afdbaed-7a00-83ea-98a5-12a8db688a02) for the contemporaneous displays. Item b4dd3cff identifies an attachment without accessible response bytes here. The saved message extracts fdb99022, dba07e1f, 0e6aa290 and a52077a0 precede all listed book starts. Item 997e0b2f at 04:05 UTC November 20 follows every listed start. These are message times only.

- [Board difference ledger](../reproduction/nhl-2026-12-04/nov19_changes.csv) compares the earlier webpage and the later user-supplied API transcription by matchup, market and side. Of 24 prices per market, 12 ML, 14 PL and six OU changed. Six of the 32 also changed lines. Islanders–Jets and Blues–Penguins switched puck-line favorites. Philadelphia–Ottawa went from 5.5 to 6. All five 6.5 pairs match the chat.
- The transcription has 12 event IDs, 36 market IDs, 72 outcome IDs and 72 price IDs. Event modification times span 16:01:53 to 16:07:43 UTC. The fixture and derived board are byte-identical. These copies share a source. Neither provides the full raw response and independently recorded receipt time. Keep all 72 sides outside the verified quote cohort. No missing field imputed.
- Verified the October 25 Day-0 V1 scorer hash and parameter archive against the API model ledger. Compared by event, market, side, model, line and price, ignoring the legacy wrapper's fixed date label. All 72 Day-0 and 24 ML V3 populated rows reproduce within 1e-12. The other 58 are unscored, including 24 V15, 24 PL V1 challenger and ten Grand Salami rows.
- Linked 216 Week 8 rows to the same selections and checked original authorization and cutoff. The archived SegmentChampion challenger had 23 positive estimates. All 17 shown in the later pregame display match price and rounded EV, comprising 12 totals and five moneylines. The six remaining positives are puck lines. The two shadow models are excluded. This is a ledger check, not a new Week 8 fit or independent validation.
- [V15 replay comparison](../reproduction/nhl-2026-12-04/nov19_features.csv) uses the October 22 Conditional Count V6 archive. Verified all 346 prior scores against the independent history through November 18, then rebuilt 12 inputs per game and both win/push/loss distributions. Maximum input error 1.78e-15 and maximum probability or mean error 8.89e-16. All five 6.5 Over comparisons agree at displayed precision across the three models. The originally unscored entries stay unscored.

| Archived positive Over estimates | 5.5 (1 game) | 6 (6 games) | 6.5 (5 games) | All games |
|---|---:|---:|---:|---:|
| Day-0 V1 | 0 | 6 | 0 | 6 |
| Week 8 Structural | 1 | 6 | 5 | 12 |
| V15 retrospective | 1 | 1 | 0 | 2 |

The split is sensitive to model and line. It gives no success rate or ranking. This is one already inspected slate with shared inputs. No prospective pairs added, no outcome test, return, Kelly, calibration claim, tier update or new model. Confidence intervals, clustered inference and multiple comparisons do not apply to deterministic file checks. No holdout outcomes opened. Day-0 authority, original decisions, daily application and sealed prospective records remain unchanged.

## Reproduction and limitations

Run [nov19_recovery.py](../reproduction/nhl-2026-12-04/nov19_recovery.py) from its directory with Python 3.11 and the private Gambling outputs, Downloads and project data paths. The program pins the archive and nested member hashes, uses the frozen Day-0 reconstruction, reads the original count coefficients without loading executable model objects and refuses to overwrite differing results. It also needs the November 22 audit's prior evidence. [Five regression tests](../reproduction/nhl-2026-12-04/test_nov19_recovery.py) check identities, timing, line and price changes, replay precision, original exclusions and the feature cutoff using synthetic future scores.

```powershell
python nov19_recovery.py "$HOME/Documents/ChatGPT/Gambling/outputs" "$HOME/Downloads" C:/Github/Sports-Betting/data
```

- V11 in data/nhl_inline/v11 and the authority copy inside NHL_POST_DEC05_RUN_EVIDENCE_2026-12-06_to_10.zip agree at SHA-256 9a07e822a91341d8a4f48825e48bba278ca67a7af401f8a69953f88c35ef879a. The three nested November 19 ZIP hashes are pinned in the script. The Phase 1/2 report agrees with Gambling's settings export after newline normalization.
- Gambling/outputs/NHL_NOV19_LINEAGE_20261229T120350Z/messages.json SHA-256 95bce6758ed66e053f4fb75d7aad2bd9b23f71c989b4c0ef490408b160ebb170. The ledger reports pasted-source SHA-256 be28fe9137b76d12a148cba56fd0d022c6a500d206d18ab41086adf9bb267519. No member in the three recovered archives hashes to this value.
- The 42 members of those archives contain no literal match for either previously identified segment name, segment_router, v0.1 or v0_1. This bounded check cannot rule out an alternate name or compressed content. Frozen v0.1 and dependent discovery stay blocked pending the complete dated registry, dispatch and qualifying observations. Next inspect the November 21 and 23 source archives for raw receipts and matching model clocks. Continue checking before the first 6 p.m. Central starts.

An initial assertion treated 0.5820000000000001 and 0.582 as different. The comparison now tolerates 1e-15 for that conversion. Two successful executions produced identical output hashes. No source values were changed.

A separate bounded hash search at 6:04-6:10 a.m. Central checked 22,237 file or member occurrences across Downloads, Gambling and project data with no exact raw response match. No md_source_files SHA-256 matched in gambling.sqlite. Checked text-like files and eligible ZIP members between 5,000 and 30,000,000 bytes. Traversed 157 archives and 15,880 entries with nested ZIP depth limited to five, child size below 170 MB and repeated size/CRC pairs skipped. Excluded SQLite, parquet, joblib, workbook, pickle and PDF members from the member hash scan. Five ZIP opens failed, covering two November 7 snapshot files, support.zip and two encounters with the V3 ML package. This search cannot establish absence beyond those limits.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 290 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 6:11 a.m. Central.
