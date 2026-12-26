# RC1 prospective shadow approval · December 18, 2026 CT

The owner approved NBA_R4_V27_LAC_20261218_RC1 for 30 paired pregame observations in this conversation. This supersedes the pending shadow decision in the [original proposal](2026-12-18-nba-lac-rc1.md) only. The candidate manifest remains immutable with authorization false. No registered role, production authorization, original forecast, price, Kelly, sheet, data migration or scheduler for production changes. NBA_R4_V27_20261030 stays champion. The production split guard stays active. This research approval does not permit promotion.

## Collection protocol

Start December 19 CT at zero pairs. This device's Codex heartbeat checks daily at 08:10 local Central time following the 07:00 job. Keep the device and Codex available and preserve the active nba-lac-validation worktree. The local analysis function uses the research worktree and reads the operational checkout's data. It creates no command entry point or application task. Do not mix the two worktrees. The forecast collection folder is under the user's Documents/ChatGPT/Gambling/docs/research/NBA_R4_V27_LAC_20261218_RC1, outside Git.

From C:/Github/.worktrees/Sports-Betting/nba-lac-validation the scheduled action is

~~~powershell
& 'C:/Github/Sports-Betting/.venv/Scripts/python.exe' -B -c "from scripts.research.nba.lac_shadow import analyze; print(analyze())"
~~~

- Accept only a successful explicitly daily attempt on the same Central date, during 07:00–11:59 CT. Require sealed run and slate, matching public feed receipt and quote hashes, an unambiguous pregame event on that date, offered main-market evidence within 900 seconds of run start, verified history and parent hashes and matching official identity evidence. Use only prior game dates. Reject started games at both evaluation and freeze. A delayed check can only use the original morning input. No alternate quotes, manual archives, intraday substitutions or retroactive forecasts.
- Save one exclusive SHA-256 checked JSON file per date under pairs with event ID, price IDs and times, source hashes and both structural forecasts. A second attempt cannot overwrite a pair. All attempts create distinct audit records. Missing scheduled days are detectable through subsequent official finals coverage. A missing game on the board is not evidence of a day off. Exclude misses and extend observation. No R3, V3, market probability, EV, wagers or account analysis.
- At 30 unique pairs stop writing forecasts. Wait for 30 distinct official finals matching the scheduled date and teams. Escalate postponements, stale evidence and contradictions for review. Preserve unmatched records, never silently remove or replace them. After completion stop the heartbeat and report results. No early promotion or repeated significance testing.
- Follow the original decision's prespecified Brier primary gate. Use paired candidate minus parent losses, one per game. Resample consecutive seven-day blocks from the first paired game with replacement using 50,000 draws and seed 20261218, percentile 95% limits. Require the upper Brier limit below zero and no worse mean margin MAE, total MAE or log loss. Report coverage and sensitivity to individual weeks. A favorable result still requires separate review and approval.

## Verification and roadmap

Research base 2c5e3a8011aa1c7c033d7df7872b8c3caf4f2322, original integration 8a35d1e74473fd8210cc200f069231e45b000f74. Initial SQLite inspection SHA-256 932433e0a7d4ff1fe7530c7fadb905b873bb75af51bda6d664b67d28b0b92454.
The pinned candidate SHA-256 is d335199c22047bb74f62daa18c9f2ee9c2890d5ec9ad438239d1c7593a49c3b8.

- Repeated the original evaluate command in a temporary folder. All 131 historical rows matched paired.csv byte for byte. The separate Dec 18 archive 20261218T130307Z simulation at 08:10 CT reproduced R4 home margin +2.637684 vs +9.762689. Neither rehearsal entered the prospective ledger.
- python -m unittest scripts.research.nba.test_lac_shadow scripts.research.nba.test_lac tests.test_nba_intraday passed 16/16 including first daily selection, duplicate, late, tamper, 30 cap and daylight time checks.
- Initial check Dec 19 04:27:42 UTC returned ARMED, 0/30. No prospective accuracy, uncertainty or returns available. The next step is the first eligible sealed Clippers morning. Morning certification remained 3/7 with unchanged morning log.
