# Original puck-line coverage and live archive reconciliation

December 29, 2026 from 2:41:21 p.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 5dfc21be849406e8aea3b7a76620e0adcfaddc8e. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**The historical master supports 312 retained puck-line pairs across the 4,195 games described in the original comparison, by season count.** The other 3,883 (92.56%) had a moneyline and no puck-line pair. The archived [NHL Model conversation](https://chatgpt.com/c/6ada20ea-b618-83ea-8368-8467abee1f54) describes estimating puck-line prices for exactly these counts. This matters for interpreting the historical model-versus-market results. We cannot treat them as validation against observed book prices. No price was estimated or scored in this run.

## Which original inputs explain the counts?

Revisited [Cleanup NHL Dataset Modeling](https://chatgpt.com/c/6ac3c3ed-89fc-83ea-9ed1-6499f435de94), [Continue NHL Model Progress](https://chatgpt.com/c/6ac676b4-1c2c-83e9-a231-0e371361862f) and [NHL Model messages and roles](2026-12-29-nhl-original-training-sources.md). This supplemental source comparison is descriptive. The table uses season-ending years. The last three columns match the historical retained, estimated and missing counts for all five seasons.

| End year | Games | Earlier PL | Direct additions | PL pair in later master | ML only | Neither |
|---|---:|---:|---:|---:|---:|---:|
| 2021 | 952 | 948 | 1 | 949 | 0 | 3 |
| 2022 | 1,401 | 1,393 | 7 | 1,400 | 1 | 0 |
| 2023 | 1,400 | 300 | 0 | 300 | 1,099 | 1 |
| 2024 | 1,400 | 0 | 0 | 0 | 1,398 | 2 |
| 2025 | 1,398 | 12 | 0 | 12 | 1,386 | 0 |
| **Total** | **6,551** | **2,653** | **8** | **2,661** | **3,884** | **6** |

- Joined [both editions](../reproduction/nhl-2026-12-04/pl_cohort_lineage_cohorts.csv) by NHL ID, date, season and ordered teams. All 2,653 existing lines and both prices were numerically unchanged. Eight additional rows have direct recovery flags on all three fields. These are prior repairs. They do not provide new evidence for a Bovada capture.
- In 2023–25, the [three games lacking both pairs](../reproduction/nhl-2026-12-04/pl_cohort_lineage_exceptions.csv) were Ottawa at Detroit on December 17, 2022, Chicago at Buffalo on January 18, 2024 and New Jersey at Buffalo on March 29, 2024. Excluding those rows gives the reported 1,399, 1,398 and 1,398. It does not establish membership of the missing forecast files. The 3,883 moneyline-only records all identify a selected direct book. Twenty use an opening fallback, including 16 in 2025.
- 2025 was the original holdout. Of 1,398 games, 1,386 (99.14%) lack retained PL pairs. The chat also describes fitting on 2021–22 and testing price reconstruction on the 300 retained 2023 pairs before refitting. Historical inspection prevents treating these seasons as fresh tests. The chat's V2 and V3 selection counts reconcile arithmetically (110 + 118 − 36 = 192 unique games). Individual forecasts, exact training code, provenance of estimated prices and historical returns remain unverified.
- Local filename checks on the [prior inventory](2026-12-29-nhl-schedule-id-results.md), eligible SQLite source names, nested archives and Drive title queries found V1 artifacts locally. We did not locate the original PL V2/V3 comparison, predictions or reconstruction tables. Five ZIP errors in this separate nested name search limit coverage. A V1 release or the direct ML master cannot stand in for the missing scorers.

## Did live-only archives identify more games?

**Eight additional schedule IDs resolved.** The [bounded protocol](2026-12-29-nhl-live-identity-protocol.md) restored all 636 IDs including 114 pregame controls and 15 previous live matches. The [result](../reproduction/nhl-2026-12-04/live_identity_events.csv) is now 137 identified, including 23 live-only, and 499 unresolved. No eligibility or quote timing transfers from the live feeds.

| Season | Distinct games in live feeds | Prior IDs confirmed | Newly linked | Outside 636 |
|---|---:|---:|---:|---:|
| 2021–22 | 10 | 0 | 0 | 10 |
| 2022–23 | 10 | 0 | 0 | 10 |
| 2023–24 | 19 | 7 | 6 | 6 |
| 2024–25 | 11 | 6 | 2 | 3 |

[Coverage](../reproduction/nhl-2026-12-04/live_identity_coverage.csv) spans July 15, 2021 to May 31, 2025 UTC. Verified all 13 NHL paths, all three general hockey paths and 42 of 45 mixed paths against original capture time and content digest. After checking 13 local copies including three prior receipts, retained [143 attempts](../reproduction/nhl-2026-12-04/live_identity_attempts.csv) including 79 connection failures or timeouts, four redirects and two 404 responses. Retries recovered 35 more captures after the first 20 successes. No substitute for the December 5, 2023 missing response or the September 7 and October 2, 2024 redirects. All three remain unresolved. The 58 verified receipts contain 49 distinct decoded bodies. Of 20 with NHL games, all had distinct bodies. Retain the 38 zero-entry receipts for completeness.

Checked exact ID, league, ordered teams and unique official start within the existing one-hour bound against 6,551 fixtures. All 52 live observations map unambiguously to 50 games and 50 IDs. Two games had two captures each. Only three observations share the exact book and official start. All captures were 899–9,392 seconds after scheduled start. Of 13 confirmations, 11 reuse prior live sources and two independently confirm pregame controls. The eight additions come from January 10 and December 8, 2024 UTC. None had matching clocks. Zero new ML, PL or totals sides for any season.

## Decision and reproducibility

No new v0.1 dispatcher surfaced in the targeted Drive search, two local file checks since 20:27:05 UTC or the pinned 2,043-object registry audit. SQLite SHA-256 2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20. Preserve [218 historical games and 272 captures](2026-12-29-nhl-market-coverage.md). Still missing October 7 rule definitions, endpoints, order, missing-value behavior and matched issuance before quote. Leave v0.1 and dependent discovery blocked. No outcome test, clustering, multiple comparison inference, tier, EV, Kelly, cash, model change or production action. Keep Day-0 champion and [16 prospective pairs](2026-12-29-nhl-prospective-watch.md) sealed. Next [bound the original PL comparison using independent evidence](2026-12-29-nhl-pl-cohort-protocol.md).

[PL audit](../reproduction/nhl-2026-12-04/pl_cohort_lineage.py) pins the rebuilt CSV 9eeb84d9a7a201380aa6118c14bfa03b59330172ee6ddbc351041274c2cb341f and direct V3 master 17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8. [Live audit](../reproduction/nhl-2026-12-04/live_identity.py) verifies the previous private sources and Gambling/outputs/NHL_LIVE_ID_20261229T2042Z. An initial verification stopped on a changed receipt manifest while retries were arriving. Pinned final manifest b437714c0d5c354882765988787ceb487141971732512476b9812f189247d1c2 after collection finished. From the reproduction directory with the original private files run

```powershell
python market_coverage_registry.py C:/Github/Sports-Betting/data/gambling.sqlite
python market_coverage.py
python -m unittest test_live_identity test_schedule_identity test_archive_residual -q
python -m unittest test_pl_cohort_lineage -q
python live_identity.py --save
python pl_cohort_lineage.py --save
```

All 32 focused tests passed. Two executions reproduced all five output hashes, including live events 6d77653a930de4f8685fe0a28fcca292266fe5524d7f968d46d8d6b6e5a21edc and PL counts 36aec6c32edbbed324f67966c52dafa7b473acf6770699c050f4cbf85f97fa79. Seven market coverage tests, four pre-2023 checks and 11 run-pin checks passed.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 715 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 2:52 p.m. Central.
