# MOD-01 / N28-04 • Selected December source verification complete

December 28, 2026 Central, manual goal continuation after the 11 PM scheduled checkpoint. [Protocol](ALL_CAPTURE_PROTOCOL.md), [aggregate](ALL_CAPTURE_RESULTS.json), [verifier](../../../../scripts/research/nba_all_capture_receipts.py) at ef727c05b30512683483a1b139e346fad8ef0340, [PR60](https://github.com/jbergmann56/sports-betting/pull/60).

## Finding

All 93 preselected December forecast pairs now have original-provider contract matches, sealed forecast-content matches and pre-tip registration checks. Coverage advances from 16/93 to 93/93. This completes the source-content verification substep of MOD-01. The overall chronological validation, model-selection and profitability requirements remain open. Do not rerun these source checks without new evidence.

No new outcome was read or scored. The previously graded 89 December 15–27 games and four pending December 28 games remain the same. Together with 65 earlier captures the graded retrospective total remains 154, separate from 2,632 historical replay pairs. No new certified untouched validation.

## Population and method

Use [the pinned December 28 backup](CAPTURE_PROTOCOL.md), snapshot SHA256 cc5c0384e97f20b293f0605986ec1574f509c1830a4845d107215337165a2056. The unchanged first-capture selection chooses 93 unique date/away/home identities from 228 paired observations across 36 NBA LIVE runs, ordered by input cutoff and run ID. Sixteen source runs contribute selected games. Original target dates December 15–28, 2026. Duplicates removed before checking outcomes. The first 16 pairs had already been examined; 77 acquire original-response verification here.

For each selected run retrieve an original saved slate index and both forecast CSVs from Drive, compare all three to the exact model-data chunks, lengths and digests. The original index binds seven model-only files: manifest, both feature CSVs, both forecast CSVs, captured quotes and exact history. Their pinned bytes match every seal entry. Features/history are not repeatedly transferred. The 48 original-file comparisons are three per source run, using one copy. Earlier checks of duplicate copies remain corroboration.

Match selected physical, nonlive game contracts to exact raw-provider event, market, outcome and price identifiers, side, full-game open status, line, decimal and American prices, scheduled start and snapshot. Six per pair. Original metadata matches ten fetch_attempts fields. EVEN normalizes only to +100, with decimal prices checked too. Receipt precedes scoring; frozen forecasts precede registration and registered archive/run insertion precedes original scheduled start. Run with Python 3.12.16 standard library, no database writes. Function run(snapshot, private_root) uses only model/source records and imports the first receipt helper.

Frozen NBA_PREVIOUS_PRODUCTION_R4_20261030 baseline, NBA_AUTHORITATIVE_R3_20261029 challenger, V3 preserved. Only structural forecast and original quote provenance tested, no tier or policy change.

|Measure|Verified|
|---|---:|
|Selected games|93/93|
|Contributing source runs|16|
|Original saved index/forecast file matches|48/48|
|Seal entries|112/112|
|Provider response bodies|16/16|
|Provider response bytes|10,788,884|
|Full-game open contracts|558/558|
|Reused input-file references traced|5/5|
|New target outcomes/evaluations|0|

## Dates, timing and input reuse

|Source run|Target slate|Selected games|History age in days|Minimum time from archive/run registration to tip, seconds|
|---|---|---:|---:|---:|
|20261216T015112Z|2026-12-15|1|1|7712.715|
|20261216T130314Z|2026-12-16|12|1|39390.808|
|20261217T182236Z|2026-12-17|3|1|20216.103|
|20261218T130307Z|2026-12-18|11|1|39397.616|
|20261219T035607Z|2026-12-19|2|2|72215.799|
|20261219T130321Z|2026-12-19|2|1|35782.995|
|20261220T130321Z|2026-12-20|9|1|24982.614|
|20261221T041651Z|2026-12-21|4|1|70960.660|
|20261221T130322Z|2026-12-21|5|1|39381.441|
|20261222T130317Z|2026-12-22|3|1|39388.800|
|20261222T180004Z|2026-12-25|5|4|255565.609|
|20261223T130355Z|2026-12-23|14|1|39334.822|
|20261226T130423Z|2026-12-26|7|1|17718.322|
|20261226T223008Z|2026-12-27|1|2|79158.349|
|20261227T130354Z|2026-12-27|10|1|35748.315|
|20261228T130346Z|2026-12-28|4|1|41157.867|

History date is strictly earlier than target date in all cases, and no more than seven days old. The five December 25 forecasts were recorded December 22 with history through December 21; this is a four-day-old input relative to the target date. They pass the existing wrapper criterion. Preserve that limitation in interpretation, rather than substitute a later capture.

An initially strict same-run provenance check rejected five previously registered, identical input files. It was narrowed after inspection. Forecasts and archive index must identify the selected run as their first source. A reusable history, feature or quote input may identify an earlier or sibling run only if a matching model-data input pin proves that provenance and its first registration and run insertion precede the selected run's recorded insertion. All five references passed that explicit trace. Hash equality alone does not override a foreign untraceable source. The changes affect only the research verifier. Original records and timestamps remain unchanged.

The prior eight missing/tampered/late/foreign-source controls are in the per-batch verifiers. Here all source checks passed on the preselected complete cohort, with no exclusions or later replacement. The aggregate accounts for reused inputs, not additional games. Test the saved source again before claiming reproducibility.

## What remains for MOD-01 through MOD-09

The 36-run completion timestamp problem was explained previously: finish and seal reuse wrapper start. File registration is a separate application clock. Original provider content and indexed forecasts support recorded pregame existence. They do not independently authenticate the host clock or establish every original training, selection and feature-availability fact. Recent December history already has 93 raw-score matches in [the prior review](DEC17_RECEIPTS.md); that is a different population from 93 forecast pairs.

The model registry independently retains training_cutoff=None for NBA_R3_20261029 and the text history through 2026-10-29 for R4. Those fields do not supply original statistical fitting membership or a selection cutoff. Recorded release-local dates and November registration dates require corroboration before they serve as model-selection evidence. This inventory reads metadata only and does not alter the registry.

The December 89-game error, calibration and signal tables remain in [CHAMPION_REVIEW.md](CHAMPION_REVIEW.md). Descriptive R3 minus R4 margin MAE is −0.05683 points, day-cluster 95% interval [−0.535,+0.487], with no firm winner. Those values are earlier evidence, not recomputed here. No new Brier, log loss, calibration, EV, paper return, ROI or actual cash P&L. All betting-account data remain outside the work. Keep R4 champion and R3 challenger, preserve V3 and Plan A.

Next, assess model-selection timing from original release-authority messages, source-file metadata and dated repository pins already associated with R3/R4. Before any new outcome review, distinguish evidence of a release being selected before December 15 from exact original statistical fit execution membership. Identify which of these the declared validation gate still lacks. Do not request the historical database again. If the evidence proves a remaining condition, update that condition specifically. Continue independent MOD-02–08 research only where its source and eligibility requirements permit.

N28-01 and N28-03 complete. N28-02 original fit/selection evidence open. N28-04 selected-cohort source verification complete, chronological certification pending. N28-05 closes at 6 AM December 29 Central. This manual work adds no scheduled slot. Full Plan B remains 0 complete, MOD-01 in progress, MOD-02–05/MOD-07–08/FEAT-01 partial, and MOD-06/MOD-09/EXT-01–10/FEAT-02–11/SIZE-01–09 pending. Keep all 39 tasks and both Page summaries.
