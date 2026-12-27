# Input serialization and declared target order — December 26 night, 01:00

N26-2b resumes research/ncaafb-plan-b-20261129 at 8a8fc0e1400512dd2699af6ec77df61913d7a806. The night remains December 26, 2026, across midnight in America/Chicago. PR #26 is closed/unmerged and historical only. The required evaluator, final pending PLAN_B item, probability contract and reporting instructions were read first. This is an authorized source audit, not a model change or performance rerun.

## Objective, hypothesis and comparison baseline

Test whether the current P6 input/caller references can bind saved original input bytes and clarify ordered targets. Hypothesis: serialization may explain selected runtime-pin differences, while recovered hash-pinned schedules may establish membership/order without recovering original feature tuples or certifying execution. The previous checkpoint found zero raw fetched-UTF8 code matches among eight path-history candidates; this audit explicitly tests LF-to-CRLF serialization after finding that exact difference in the archived manifest. Preserve that raw result and correct its interpretation.

## Exact sources and inclusion rules

- Current main pinned at b08f6ca9811f500228a399fe3df498320abe4e81: scripts/research/ncaafb_p6_inputs.json, ncaafb_p6.py and ncaafb_p6_report.py, inspected read-only. No imports or execution of archived/current model code, fits, ratings reconstruction, probability calculations or fetchers.
- Saved NCAAFB_Plan_B_Research_2026-12-21.zip, 688377 bytes, SHA256 723d7bebefb36a530bff28aacda27a7eb09656ed65da8b26fcac863cd95173c5. Members data/ncaafb_p6_inputs.json; data/p6verified_receipt.json (SHA256 03804f0ae0dc08335a9c24dd9e028ee104aa3f4acd2aebee0ab81f480890f257); data/p6_validation.csv (667863 bytes, SHA256 adbeecf23f6985f73297839985332a118da82d6531459e5c239ff4631be3b581). Saved originals were recovered from project artifacts, not assumed unavailable from Git.
- Twelve previously recovered original input files: schedule_2015/2016/2017/2018/2019/2021/2022/2023/2024/2025.csv, training.csv and holdout.csv. Each exact byte hash matches its archived manifest pin. No private input payloads are committed here.
- Daily receipt from saved run 20261226T063139Z_8e552d69, SHA256 f92c28846326bdb0518fad53f6bbaf77eac5250583d38104f748e5f5393c2072; its previously verified archive links are not rerun. Eight previously fetched path-history versions across four selected paths are tested below. The other eight daily implementation paths are outside this candidate screen; no global absence claim.
- Include target rows for declared years and weeks 8–16, in year order, then week order, then physical CSV row order. Exclude other target weeks and season 2020, absent from the caller's declared years. Earlier-week schedule rows may be feature-history inputs; they are not added to target counts. Week 16 results join training.csv/holdout.csv by exact year/ID. No probabilities are filled; eligibility/status/quotes are untouched.

## Serialization findings and correction

| Manifest representation | Bytes | SHA256 |
|---|---:|---|
| Current fetched LF |1084|6f1a3827d9cf78d66a0b0942c75411f055773733fae5ecd56e40d3293bc04662|
| Archived original, 14 CRLF endings |1098|1fe624ac1f185258d33ece38ddd7dc628d5f5e2f58ea3089c9d31824fb2c0217|

The mappings and all 12 input pins are identical. An explicitly labeled LF→CRLF candidate equals the archived manifest byte-for-byte. Original source bytes remain unchanged. Applying the same deterministic serialization to the eight fetched code candidates matches four distinct selected daily implementation pins:

| Path | Exact Git version | CRLF SHA256 matching daily receipt |
|---|---|---|
|gambling/betsheets/ncaafb/morning_report.py|c3f1e8ab8486995e9a8093bf3c643035ce410527|85badba84dce1228f021d8cace627bf16810874ebe54b2ae19baec74b14c699d|
|gambling/scoring/pricing.py|09994bc6b8cf241d5bf253a456db388e3e722eeb|fa0fcf326a478c732c3822d48628576225d0ab799be78568d303d932a957c4ff|
|scripts/research/ncaafb_p6.py|f04459d7a9fbae989ac3e19ff287a7c7e6d7793c|ee5b2cd89d155f00e9e1f8b7cbbc7f2d653515fce44d3b13e43b5e86d144506b|
|scripts/research/ncaafb_p6_report.py|f04459d7a9fbae989ac3e19ff287a7c7e6d7793c|d7ec8fcb984277d4ca4bea6577ff7957cf7ad40b2234bedaef6a31bfdbb4cdd9|

This corrects the prior implication that selected daily implementation content remained unidentified after raw-text mismatches. Zero raw LF matches remains true; four daily CRLF candidate matches is new evidence. It is content/serialization identity, not an independent receipt of actual runtime execution or possession.

The historical P6 verification receipt has distinct source pins: ncaafb_p6.py 37fe1feb9b15569f01e3159ea5cfd0d3576f2b4ca903e5612d3eb741b590a34c; ncaafb_p6_check.py 79eca9784ae3f51728d796f5f9de7eead09514b249fb64abe34062d64d86ff37; ncaafb_p6_report.py 07c4412a51b04d796907192d6a6271199145493df2c769d4511214f0d3ba2020. None is recovered by this selected screen; the checker is not one of its four inspected paths. The historical manifest pin is now explained exactly; the three historical runtime pins remain open.

## Population, ordering and training chronology

| Declared partition | Seasons | Regular target rows, weeks 8–15 | Week 16 target rows | Total distinct target keys |
|---|---|---:|---:|---:|
|Training|2015–2019, 2021–2022|2577|274|2851|
|Holdout|2023–2025|1187|119|1306|

Training by season: 401,399,409,408,433,401,400 respectively. Holdout by season: 415,443,448. Target listed-start ranges are 2015-10-21T00:00:00Z through 2023-01-02T22:00:00Z for training, and 2023-10-17T23:00:00Z through 2026-01-03T01:00:00Z for holdout. These are scheduled timestamps, not source observation clocks. There are zero duplicate target keys and zero train/holdout key overlaps.

Each of the archived validation CSV's Moneyline, Spread and Total subsets has exactly 1306 rows matching holdout keys in the same order: 3918 market rows describe 1306 games, not 3918 independent games. All 274/119 Week 16 input result keys also match the schedule membership and order; all 393 corresponding schedule score pairs remain blank. These checks identify rows only. They do not reproduce the caller's seven-field support tuples or evaluate existing validation probabilities.

The current caller declares NCAAFB_JOINT_ANALOG_P6_20261219_V1 and parameter hash 916c190201ca7d639aaf1ab519c94ead071d2b24283e419aae3a8ec4beb2a461. Within each year/week, it sets the feature cutoff to the minimum target listed start; feature-history selection requires lower week and listed start+24 hours <= cutoff. The declared rating calculation uses least squares and feature values rounded to six decimals. Those functions were inspected, not run. The 24-hour rule is an algorithmic assumption and cannot prove actual completion or availability. The original ordered feature values, training execution receipt and independent feature/quote/forecast possession are still unavailable.

Recorded original P6 verification clocks: December20 04:25:54.785760–04:25:56.845874UTC, explicitly RETROSPECTIVE. The separate frozen P6/P7 postseason feature cutoff is December15 22:18:26UTC, manual quote December20 03:41:49UTC, P7 score04:48:28.347240/seal04:48:29.002828UTC. Active retains its separate13:45:26UTC quote and17:56:59.454892UTC freeze. These declarations and later daily receipt clocks do not independently establish pregame possession.

## Uncertainty, interpretation and unchanged metrics

These are deterministic, explicitly retrospective source checks. No confidence interval is appropriate for exact byte equality or full enumerated membership. New calibration, error, returns, held-out/prospective performance and actual cash P&L are unavailable from this audit. Although the caller names a holdout partition, this run does not certify it as independently held-out evidence. No repeated 111/119 studies, finals verification, ledger integration or existing paired performance analyses.

The previous 10-game recorded-lock Brier results remain unchanged and were not rescored:

| Market, n=10 decisive games each |P6|P7|Same-price market|
|---|---:|---:|---:|
|Moneyline|0.240552|0.241449|0.180895|
|Spread|0.338015|0.342881|0.246815|
|Total|0.225356|0.231722|0.248936|

P7 minus market spread Brier remains +0.096066, nominal95% [+0.006843,+0.195727]; all P7–P6 Brier intervals span zero. This is small-sample recorded-lock evidence with independent timing limitations, not prospective certification. Active/R1 remain a separate comparison on the same10 games, not additional sample size. No model/eligibility/tier/sizing/promotion decision is supported by this source audit.

## Tests, source screen and plan

Six new focused unit methods pass, zero skips. They cover exact CRLF/non-ASCII preservation; mixed newline rejection; changed-byte hash failure; membership-versus-order differences; missing/duplicate keys; and declared year/week/physical order. The real-input audit succeeds with12 exact input pins,4 selected daily CRLF matches,2851/1306 target keys,274/119 matching masked postseason IDs and3 exact1306-row validation sequences. The final code includes a daily-receipt byte hash guard. Six methods were rerun after that guard was added and count only once: night total24 unique focused methods, earlier18 not rerun. No full model regression or CI-pass claim.

Fresh connected-source screens: daily root29entries, no newer dated child beyond December26; its dated folder contains only the known20261226T063139Z_8e552d69 run. No new outcome payload was fetched or performance recalculated. Postseason coverage remains10admitted/23pending/1quarantined. ArizonaState–Washington401874411 retains unresolved pregame start-change chronology01:30→01:40UTC and is excluded.

N26-1 complete; N26-2a and N26-2b bounded source tasks complete, further runtime/independent chronology recovery open; N26-3a two-game increment complete, further new-only validation pending evidence; N26-4 checkpoint/sync ongoing, December27 06:00close pending. Broad B1segmentation/B2spread/B3ML/B4totals/B5validation/B8probability-eligibility Partial; B6portfolio/sizing and B7promotion Pending. Frozen Champion/Challenger/Shadow and operational authority unchanged. Reporting instructions already persist the required every-run detailed standard.

Remaining blockers: original manual writer; three historical P6 runtime pins; original full ordered feature/training tuples; Active fit identity; independent observation/training/quote/forecast timing; four November2 manifest variants; Week11 producer/status/finalized-bundle binding; Texas–Wake crosswalk; quarantine timing and later eligible finals. Source code matching the daily receipt does not clear those historical gaps.

NEXT N26-2c: inspect the recorded historical checker path history and remaining selected research implementation paths under explicit LF/CRLF candidates, read-only, against exact historical receipt pins. Follow only new hash-pinned original runtime/input leads. Do not access account modules or infer execution from a content match. Independently screen new saved outcome sources; do not rerun completed cohorts. No user decision is currently required.

Evidence: [safe JSON](evidence/input_serialization_audit_20261227.json), [auditor](../../../scripts/research/n26_serialization_audit.py), [tests](../../../scripts/research/test_n26_serialization_audit.py). Publication uses an expected-head branch update; exact file readback and GitHub push/PR/status availability are checked after publication and reported separately.
