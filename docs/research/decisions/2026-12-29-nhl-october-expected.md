# Which expected total did the October 7 gap use?

December 29, 2026. [Research PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 49395eb8fce37ca1242873977aae22a887b1686f. [Current run](2026-12-29-nhl-tie-offset-results.md).

**The expected-total gap calculation is now documented.** Two dated messages in [NHL Bet Model](https://chatgpt.com/c/6ac4f9bb-3918-83ea-8b87-5916eaaf1d5f) establish the ten-game goals formula before the late Over composite proposal. This narrows the [previous blocker](2026-12-29-nhl-short-history-results.md). Neither message supplies an executable dispatch table.

## Dated record

For each team take the mean goals scored (GF) and conceded (GA) over the last ten games. The corrected definition is

`E(T) = (home GF10 + away GA10)/2 + (away GF10 + home GA10)/2`

`Gap = E(T) − posted game total`

October 6 at 23:52 UTC explicitly fixes the gap formula. October 7 at 00:35 UTC writes the two steps separately. At 01:12 UTC the proposed composite requires two of three conditions. It refers to this gap and independently names a blended expected total. E(T) is the natural candidate for that third input, but no verified field binding or rule payload confirms it. The earlier 50/50 Offset and Skellam discussion concerns puck lines. Do not use those coefficients for totals.

| Message completed UTC | Message ID | SHA-256 of returned UTF-8 message text |
|---|---|---|
| Oct 6 23:52:49.288 | d35bb5fc-f9dd-4ae5-9e00-02f0d47e9cd0 | 861cb7ff31763eef1c6d66d21e816fe844c94cc2d4bff886df7a0101a234c663 |
| Oct 7 00:35:07.408 | 949e6c2b-3651-4929-9cff-de4cad0f5225 | 4f7c05d514e7521367ae80e02ac1533309c576ffad5f48703920f2442d671a91 |
| Oct 7 01:12:33.460 | 13efdc6f-30e7-4831-804a-6868edd0772c | a5b93bb7b8675f945d2a25a3853bf6bbb5e1d418081bf29b83366bb147b7edfb |
| Oct 7 03:33:40.050 | 5be6b662-65be-410a-83e7-f9cab2427ca0 | 4d13113c4f1c384372869ee0e58d3f4825e0e3674de6553c5caaa694ba7911f1 |

Read the original thread, [Gambling cleanup, progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md) and [NHL Betsheet OLD2](https://chatgpt.com/c/6ac7cf6c-09fc-83e9-a8eb-aa21009499ae) in ten-turn pages to the last cursor. A 50,000-character option was rejected. Repeated at the supported 20,000 per item. All four source texts were shorter than 12,000 characters. Inspect the surrounding math including the GF and GA fractions. Searching only for the word blend misses the explicit equation.

A supplemental filename-filtered Gambling and Downloads review checked 7,321 unique text bodies or prefixes, including CSV/TSV prefixes of 4,096 bytes and workbook shared strings. The search for blend, total-gap, net10 and composite identifiers exposed no complete dispatcher. Limited to matching NHL, hockey, archive and betsheet paths, selected formats, archive depth five, 275 MB archive and 10 MB non-tabular text limits. Fourteen large text entries skipped. Two readings of the [damaged V3 moneyline ZIP](2026-12-21-nhl-ml-v3-damaged-zip.md) failed. No claim of exhaustive recovery.

## Independent arithmetic check

[Rebuilt both team histories](../reproduction/nhl-2026-12-04/october_expected.py) on strictly earlier league dates. Verified the original master against both official club schedules. Limited the comparison to the older walk-forward package's regular-season weeks 8–28, with all ten prior games per team available. No opener handling assumed.

[All 2,958 inputs](../reproduction/nhl-2026-12-04/october_expected_inputs.csv) agree with the four source means in the original package, the later V15 unified team fields and the raw ten-game environment from the structural feature code. Season ends 2023, 2024 and 2025 contribute 974, 986 and 998 games. The October 6 fitted total_forecast differs on all 2,958 at tolerance 1e−7, averaging 0.363 goals apart in absolute value. These comparisons authenticate a calculation. They do not identify the missing original release or issue forecasts retrospectively.

[Timing ledger](../reproduction/nhl-2026-12-04/october_expected_timing.csv) links 172 archived totals snapshots to 163 games. The preceding results had finished for both teams on 158 selected snapshots and all nine alternates. Five selected captures were too early. No historical forecast receipt was established. No quote was changed, and the study did not evaluate any thresholds or composite memberships.

**Replay remains blocked.** Need the full original rule payload or equivalently complete dated dispatch, including endpoint treatment, order, missing-input behavior and field identities, plus verifiable forecasts paired to eligible quotes before replay. Keep Champion-independent discovery downstream. Next verify the early puck-line inputs without choosing conventions from observed returns.

Ran `python october_expected.py` twice. Input ledger SHA-256 ae51b444e370af621ce9f235b0a7734c74cf3362e2280c8c0a747fda6b8b0a62 and timing ledger SHA-256 2773969d2cca780edce279cabe64716ec47a139901d86ac4fddc37c7ba524ca6 repeated. [Test results](2026-12-29-nhl-tie-offset-results.md).
