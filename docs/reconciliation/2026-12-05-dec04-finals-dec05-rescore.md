# December 4 NBA finals and December 5 manual-board rescore

**Run:** 2026-12-04 23:52–23:56 CT (2026-12-05 05:52–05:56 UTC)  
**Branch:** `codex/nba-environment-sync`, tracking draft PR #24 branch `feature/nba-r3-consolidated`.

## Official results and history

The existing ESPN collector fetched `https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261204` at `2026-12-05T05:55:42.686218+00:00`. Its full response is stored in the local SQLite history as capture `6343735291520f35e9b1204be2d172c74353fc383e7ee2726a9cc31d4a5f000c` (body SHA-256 `6864740e780bf5bf82a5357b3b5a552212c2aebf5750265511e179caa851172a`). Two events were final, two new finals were recorded, and no conflict occurred:

| Game | Final |
|---|---:|
| Philadelphia at Atlanta | ATL 107–98 |
| San Antonio at Dallas | SA 129–122 |

The existing history builder appended these two finals to the published December 3 master. All 10,549 earlier rows remained byte-identical; the new live master has 10,551 rows through December 4, SHA-256 `545573c5e0db5f05594cd19b2fbcad32fca2bfa8df275e03ca4d530c7a37e55a`. The manual scorer's separate ESPN capture produced the same game keys, scores and model fields; only the two capture-specific `source` tokens differed.

Before the live write, an SQLite online backup was saved outside Git at `Documents/ChatGPT/Gambling/backups/nba-plan-a-20261205/gambling-pre-dec04-finals.sqlite` (SHA-256 `2210aec9469c6e969950ddd949b952a374484680567559d6e225ee1fcc9197fa`), with integrity `ok` and zero foreign-key violations. A working copy proved that the unchanged modeldata append stores only two new rows, verifies all six versions losslessly and reproduces the live-derived history byte-for-byte. The live store then published version 6, `nba-history-through-2026-12-04`, parent version 5, source SHA-256 `a438ceb9b4f5f01e2967fb5d8230f9b358b804e6c90a887669a5d8a05cc78ae1`, created `2026-12-05T05:56:29.034423+00:00`, with source availability fixed to the verified ESPN retrieval time. After import, integrity is `ok`, foreign-key and ESPN result conflicts are zero, and original `model_scores`, `market_quotes`, `capture_batches`, `quote_cohorts` and `wager_links` row hashes match the post-ESPN, pre-modeldata copy.

## Saved manual lines and two scoring cutoffs

The December 5 board is the user's saved, manually pasted 12-contract BOS–DET and MEM–POR board, JSON SHA-256 `7cbd6171c03609d1e5d646ca2563453f09634cd3fa7d799dbebf613b7c4c2dfe`. The estimated quote time is `2026-12-04T23:19:17Z` (17:19 CT). No sportsbook was fetched and no later price was substituted. ESPN lists BOS–DET at 18:30 CT, ten minutes earlier than the pasted 18:40 time; both are after the quote time, and the input remains as pasted.

Two separate runs use the same saved prices:

| Run | History | Workbook SHA-256 | Meaning |
|---|---|---|---|
| Reconstructed pre-December 4 baseline | Through December 3, 10,549 rows, SHA-256 `2c3c1cc1…` | `49d11126bb7ff12e40735af2770fd95d64ed0676112bd3037d8025cd2beed36f` | Reconstructs the earlier feature cutoff; no December 4 results. |
| After-finals rescore | Through December 4, 10,551 rows, scorer-capture SHA-256 `37add76f…` | `32e9f869f3c9acc709caa44484ead6d4139f7b75a54e5149bf0e17dbd812fb87` | A later forecast evaluated at the older saved prices. Research comparison only; not a contemporaneous live quote. |

Both runs are `PROVISIONAL`. The Dec 4 quote-time modeldata as-of query still selects 10,546 rows because version 5 was published after that quote, although the Dec 3 ESPN results were already available and the earlier operational run separately refreshed them before scoring. The reconstructed baseline uses the separately verified Dec 3 history; it is not mislabelled as a modeldata version available at the quote instant. Neither run rewrites the original December 4 pregame sheet.

## Model comparison and missing evidence

Both runs have 26 model rows, two positive-EV rows on one distinct contract, and zero native tier mismatches. The positive contract is Detroit +4.5 at −110: frozen R4 B and R3 challenger B each have P(win) 54.5886076%, EV +4.2146145%, Full Kelly 4.6360759%, and shadow Adjusted Kelly 4.6360741%. R4 meets its frozen production rule; R3 remains research-only. Across the before/after comparison, all positive-row EVs and tiers are unchanged. Eight negative-EV broad V3 total rows shifted by at most 0.000263 percentage points of EV; no tier or production qualification changed. Memphis–Portland has no positive-EV row.

The after-finals rescore is **not** a fresh wager recommendation at those prices. The preserved manually pasted quote preceded both December 4 finals and the new forecast. Dunks & Threes' public Dec 5 `win_prob` and projected scores were still `null` when checked at `2026-12-05T05:54:31Z`; no documented Hoops probability source exists. Their EV fields remain unavailable. The separate Bovada account export ends `2026-12-02T02:06:23Z`, before this board's quote time, so open exposure is `UNKNOWN_COVERAGE`. Actual release/tier cash P&L and per-bet cash remain unavailable under the strict recorded-wager-tier requirement. No hypothetical quote outcome is presented as user cash.

The frozen December 4 positive quotes had hypothetical results only: Atlanta +1 covered in the 107–98 final; Dallas ML +265 lost in the 129–122 final. There is no evidence that the user placed either wager, so their actual dollar P&L is unknown.

No model coefficient, release authorization or original archived evidence changed. Plan A remains 24/33 certified.

## Verification

The first parallel test attempt exhausted the nearly full local C: drive and caused two modeldata setup errors and one portable-runtime ZIP extraction error. Those were operating-system `No space left on device` failures, not assertion failures. Two temporary SQLite copies were removed after the off-repo backup and the copy-first hashes had been verified; the run-local results database was preserved as a checksum-verified ZIP. Sequential reruns then passed: modeldata 28/28, ESPN results 11/11, and NBA runtime 22/22 (one expected skip). The earlier full 299-test suite had passed after the December 3 append, before this data-only update. `python -m gambling audit` returned integrity `ok` and zero foreign-key errors. The frozen November 11 replay remained 41 games, 269 Pass, 11 production-qualified and nine research-positive rows. No scoring or importer code changed.
