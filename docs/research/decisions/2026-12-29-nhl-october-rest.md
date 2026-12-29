# What did the original early puck-line features mean?

December 29, 2026 · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) · base c22ddb49b36c0393ee9fddd1f0a0ace0fa1d215c · [Run and validation](2026-12-29-nhl-regulation-shape-results.md)

**The underlying team fields are reproducible. The v0.1 handling of openers and short histories remains unknown.** Of the 42 selected early games, only 16 had a full ten games available for both teams at capture. This is a coverage diagnostic. No segment was evaluated.

## Dated evidence

I paged through the three [original training conversations](2026-12-29-nhl-original-training-sources.md) and [October betsheet thread](https://chatgpt.com/c/6ac7cf6c-09fc-83e9-a8eb-aa21009499ae) with ten turns per request and up to 20,000 characters per item. Searched the returned text for net goals, B2B, back-to-back, win rate and rest field names, minimum histories and v0.1. All four reached the last cursor. The following evidence helps distinguish editions.

- Cleanup NHL Dataset Modeling, October 6 at 03:52 UTC, b86649ad-a41e-57b2-a867-5e0defe0070f, identifies schedule variables as model inputs and explicitly excludes them as standalone champion branches at that point.
- Continue NHL Model Progress mentions rest effects. The October 8 sheet references prior SRS and pregame rest for a base margin. Neither establishes the rule for an absent previous game. The archived NHL Model, November 30 at 00:37 UTC, 950dd94e-381d-4ed7-8daf-4e6d526a2813, records that the v0.1 registry was still missing.
- In [NHL Bet Model](https://chatgpt.com/c/6ac4f9bb-3918-83ea-8b87-5916eaaf1d5f), the October 6 and 7 descriptions establish that net10 is a recent **per-game** net scoring advantage relative to the opponent, from the selected team's perspective. The directional comparison uses the selected team's net rate minus its opponent's. The October 7 proposal describes the +1.5 side as a team that did not play the previous day facing an opponent that did. The later message separates a −1.5 branch. The later refinement cannot be silently merged into an earlier freeze. The prose does not choose among exclusion, partial means or defaults for an undefined window.

| UTC completion | Message ID | SHA-256 of returned UTF-8 text |
|---|---|---|
| Oct 6 22:22:09.594 | 9d59ab52-0d06-46c5-b418-8a72ff3e2352 | bb0d7ee89d33492f3334589e47aa0b73354b82b1c9feda7c41b8e0609f466f3f |
| Oct 7 00:35:07.408 | 949e6c2b-3651-4929-9cff-de4cad0f5225 | 4f7c05d514e7521367ae80e02ac1533309c576ffad5f48703920f2442d671a91 |
| Oct 7 01:12:33.460 | 13efdc6f-30e7-4831-804a-6868edd0772c | a5b93bb7b8675f945d2a25a3853bf6bbb5e1d418081bf29b83366bb147b7edfb |
| Oct 7 01:43:20.818 | c3953a19-b13b-4299-8a0a-17c19115e0c0 | a7cffec46fd8d62124d9891b1e2c33ff3e3afb91d4087b92c31d95b0cde31302 |

## Reconstruction

[Verification](../reproduction/nhl-2026-12-04/october_rest.py) checked both official team schedules for all 6,551 games. It rebuilt each regular-season team history using only strictly earlier league dates in that season. It kept the [recorded analysis weeks](../reproduction/nhl-2026-12-04/week_source_phase.csv), including 339 games in 2021 where the recorded week restarted later in the season. No phase was reassigned. Dates below use season end year.

[Team inputs](../reproduction/nhl-2026-12-04/october_rest_inputs.csv) across 1,968 games

| End | Team rows | No game | 1–9 games | 10+ games | Consecutive dates | Rest capped |
|---|---:|---:|---:|---:|---:|---:|
| 2021 | 1,336 | 31 | 279 | 1,026 | 220 | 21 |
| 2022 | 644 | 32 | 288 | 324 | 95 | 5 |
| 2023 | 676 | 32 | 288 | 356 | 94 | 3 |
| 2024 | 652 | 32 | 288 | 332 | 77 | 4 |
| 2025 | 628 | 32 | 288 | 308 | 77 | 2 |

All dates, previous game counts, wins, win percentages, days between games, B2B indicators and available five- and ten-game GF and GA means agree with the clean master, V13 history and October 6 base records. The 978 games in 2023–25 also agree with the archived PL outcome track. Earlier seasons have base records only for this comparison. Numerical tolerance 1e−8. The raw means use available games when short. The [earlier fitted form field](2026-12-29-nhl-short-history-results.md) instead uses prior-season rates in this phase.

Rest measures the gap between league dates. One day means a back-to-back. All 159 opener team rows have blank rest and B2B in the master. The original model fills three days and false, and caps 35 gaps above five at five. The separate missing prior-season rating occurs on 21 Seattle team rows in 2021–22. None of these model defaults establishes how the proposed v0.1 segment would treat missing data.

[Capture-time check](../reproduction/nhl-2026-12-04/october_rest_clocks.csv) linked 79 editions to earlier games. Of 42 selected snapshots, 16 have full histories on both sides, three have complete yet short histories, 19 have an opener and four more have pending results. Three of the 19 opener games also have a pending opponent. The other 37 archived editions have no fully populated pair. The clock check uses the pinned common board timestamps. It does not establish a historical forecast receipt.

Ran `python october_rest.py` twice. Clean master SHA-256 9eeb84d9a7a201380aa6118c14bfa03b59330172ee6ddbc351041274c2cb341f, October 6 base efbe22cf54d97d5c88ae32f216ab5df22988371716290c650eb4f64d9b22289b, model source e051d1665616c51e038a73cdc8a38f7c37c976bb4b73f3c8ab5d5aea71f90bfa. Input and clock outputs repeated at 30789a469a9f1965c551f3cd276ed14b982272ffa7f58478a419eac5ed6a3313 and 2cd681d68ba3e2838bb329299b05bd46c13a7bf44bdc30bfe05055d5a2853a0e. This deterministic audit has no fitted tests or confidence intervals. Keep v0.1 and dependent discovery blocked pending the original dispatch, boundary and missing-input rules, and eligible time-matched forecasts.
