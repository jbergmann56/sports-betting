# Active postseason packet source audit — December 22,00:00 Central

This checkpoint continues the night beginning December21. Parent62804f0734ba37be431dfd9beab3647452dbb89a. The opening plan remains[NIGHT_20261221.md](NIGHT_20261221.md),recorded before analysis at52b84f4e8396a4d00ddf514be213f547221c6a6a. Required evaluator,latest plan,probability contract andreporting instructions read first. Branch research/ncaafb-plan-b-20261129 is authoritative. PR26 is closed/unmerged historical context.

## Objective and existing priority

N21-2d tests whether the saved active packet supplies exact source/dependency identities and explicit feature/training/quote/forecast chronology. Accept exact receipt bindings and distinguish recorded clocks from independently established historical availability. Baseline is the original34-game P7 lock andprevious source audit. No change to tonight's priorities. Existing finals,ledger integration andpaired performance analyses remain closed.

## Exact sources and scope

Recovered8 original saved files from Drive folder1TmTQJQ4a5koIRIGVw0L1Fma6u3uxWHjr,postseason_w8_active_20261220_v1. Receipt9965e0480e0686632fc46a49f397ba96372d6c58c06bea2f7dc610139bf4ab17 binds all7 payloads exactly. Includes forward.csv,excluded.csv,historical.csv,december.csv,parameters.json,quote_evidence.csv,review.json.

Recovered selected native capture manifest,attempt0001 metadata and95185-byte body from folder1APlLb9s_dgVspo8078UrS4YizeyPKN7G,capture20261220T135038Z_c22375. Body SHAe5aedbc2928a41d6e3d7847ff71faf0711748bc0ebac55ae651f5fc80821cc6f matches all210 quote references andits metadata. Exact IDs/hashes/layout are in[source_manifest.json](evidence/20261222_active_packet/source_manifest.json) and[result.json](evidence/20261222_active_packet/result.json). This reads an archived bookmaker response. No new odds retrieval occurred.

Include all31 forward games,4 excluded games and210 selected quote rows. The119 historical rows and8 December rows are inventoried for identity/chronology only. Stored review performance is neither adopted norrecalculated. Exclude3 locked P7 games absent fromactive forward output fromany common-forward comparison. Four original exclusion states remain BLOCKED_REPEAT_POSTSEASON. Miami Florida–Utah401874299 is outside theP7 roster. Iowa–Notre Dame401874320,Texas–Wake Forest401874321 andBYU–Georgia401874342 are the other3 exclusions andthemissing P7 forward games.

## New quantitative findings

|Measure|Original P7 baseline|New active packet audit|
|---|---:|---:|
|Locked/common forward games|34|31/34(91.18%)|
|Original forward status|P7 locked contracts|31 FORECAST,production NO|
|Separate excluded games|—|4|
|Receipt-bound payloads|Separate prior packet|7/7|
|Selected quote rows/games|204 contracts/34 IDs atoriginal quotes|210 quote rows/35 IDs atlater snapshot|
|Native IDs,American prices,lines,starts matched|Previously audited separately|210/210|
|Stored forward win scalars|P7 vectors remain unchanged|93 across3 named variants|
|Original PP gate onforward/allrows|Preserved|31/35 BELOW_Z|
|Historical population inventoried|Existing studies unchanged|119=41(2023)+39(2024)+39(2025)|
|December population inventoried|Existing studies unchanged|8|
|New outcome games/prospective admissions/model fits|0/0/0|0/0/0|

The210 native records match event,market,outcome andprice IDs,American prices,lines andstart instants. Stored no-vig away-win references for all35 rows reproduce fromtheirown original two-sided ML quotes,maximum residual1.1102230246251565e-16. Stored book margin matches negative away handicap. This tests quote/reference integrity only. The selected native response has35 events. Onlyattempt0001 was audited. Other3 capture attempts andthemanifest's broad variant claims remain unverified here.

Probability estimation remains separate fromeligibility. All31 forward games have r1,strength andactive stored win scalars despite BELOW_Z gate labels. These93 archived binary scalars pass finite/bounds checks. They are not generalized three-outcome spread/total probabilities. No missing values orpush probabilities were synthesized.

## Model identity,training andchronology

Separate release NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220,production NO. Parameters name R1 NCAAFB_BOWLS_SRS_PFPA_20261218_R1 andthree variants r1,strength,active. Declared method is R1 margin/win fits withlast4 played weekly SRS observations,FIRST_POSTSEASON_ONLY. Parameters bind SHA ffd560d67c42378ec1385fa12b986bf9d4cac4a43991d72458812ee35f6f2577. Declared training population274 rows across2015–2019/2021–2022. This declaration doesnot establish exact training membership orfeature construction.

|Recorded stage|UTC|
|---|---|
|Feature cutoff|Dec15 22:18:26|
|P7 original quote /seal,forcomparison|Dec20 03:41:49 /04:48:29.002828|
|Active selected quote snapshot|Dec20 13:45:26|
|Native serverDate /Age|Dec20 13:50:37 /311seconds|
|Active quote received|Dec20 13:50:38.607544|
|Active frozen /sealed|Dec20 17:56:59.454892 /17:56:59.870634|
|First forward start|Dec21 16:00:00|

All210 selected rows satisfy recorded feature-cutoff→quote→receipt→freeze→seal→start ordering. Native Date-minus-Age equals thequoted snapshot. All210 active quotes postdate P7seal. Thus this active packet cannot replace theoriginal P7 quote/model commitment. Lead fromactive seal tofirststart is79380.129366seconds,22h03m00.129s.

All119 historical stored cutoffs precede their stored starts. Cutoffs are2023-12-13 06:00UTC,2024-12-11 13:30UTC and2025-12-10 13:00UTC. Declared training years are disjoint fromthese evaluation years. Historical possession,actual training tuple membership andavailability of each weekly feature remain unverified.

Three already recovered source texts correspond exactly tothis active packet's pins underan explicit CRLF representation: ncaafb_p6.py,ncaafb_p6_report.py,ncaafb_p7_forward.py. Retrieved LF bytes remain unchanged. The full[representation evidence](evidence/20261222_active_packet/source_representation.json) retains both hashes. No module was executed. These active-packet pins are distinct fromtheunresolved original P7-linked P6 runtime pins. bowl_candidates.py andtheactive producer,source/history andR1 input pins remain unresolved.

## Validation,uncertainty anddecision

Eight focused tests pass,including receipt/payload corruption,duplicate/overlapping identities,participant conflicts,quote/feature/start clock faults,native ID/price faults,Date/Age corruption,timezone equivalence andinvalid stored probability rejection. Deterministic replay isbyte-identical. No existing performance experiment was repeated. No modelcode ran,no model changed,no operational authority orcashdata changed. An oversized base64 transfer initially prevented one filewrite. Chunked transfer recovered thecomplete original file andits receipt hash passed beforeanalysis.

External originals remain outside Git. Reproduce with thelayout recorded inmanifest andtheprior pinned P7 forward:
```sh
python -m unittest test_active_packet_audit -v
python active_packet_audit.py --output replay_fresh.json
cmp result.json replay_fresh.json
```
No application-wide regression/frozen-suite claim. GitHub file readbacks andworkflow/status inspection are reported intherun response. Empty check lists are not aCIpass.

Decision supported: retain this as a separate research artifact with31 supported archived scalar forecasts and4 explicit scope exclusions. Source/clock integrity hasadvanced. No new held-out/prospective performance orpredictive benefit isestablished. New Brier/log-loss,calibration/uncertainty intervals,ROI andactualcashP&L are unavailable. Missing original timing doesnot prohibit explicitly retrospective diagnostics,butnone was repeated here.

## Full plan status andexact next action

|Item|Status|
|---|---|
|N21-1 writer/runtime recovery|Open,manual normalizer andoriginal P7-linked P6 runtime/full tuples unresolved|
|N21-2a scoreboard,N21-2b context,N21-2c saved revisions|Complete within documented scope|
|N21-2d active packet source/quote/chronology audit|Complete for7 payloads andselected native attempt|
|N21-2 later target observations|Open,no new target finals admitted|
|N21-3 supported incremental evaluation|Conditional oneligible inputs,0new outcomes thisrun|
|N21-4 checkpoints/tests/sync/6AM reconciliation|Ongoing|

B1 segmentation,B2 spread,B3 moneyline,B4 totals,B5 validation andB8 probability/eligibility remain Partial. B6 portfolio/sizing andB7 promotion remain Pending. Independent historical feature/training/forecast timing,manual referencepopulation andTexas–Wake Forest crosswalk remain open. No user decision needed forthenext source audit.

NEXT N21-2e recover exact active producer/bowl_candidates source andsource/history/R1 dependency packages using new receipt pins. Inspect construction andordered training membership read-only before any mathreplay. Preserve current/previous releases,allmissing states andmanual-lines-only policy. Seek later sealed scoreboard evidence independently.
