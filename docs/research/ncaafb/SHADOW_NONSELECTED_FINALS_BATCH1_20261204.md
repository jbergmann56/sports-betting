# Shadow nonselected finals verification, batch 1 — 2026-12-04

Primary-source coverage advances from **10/61 to 30/61**. Twenty additional nonselected-game finals were read on official school game centers, box scores or school-hosted game recaps. All twenty agree with the archived settlement table: **zero score conflicts**. The remaining **31** games retain SECONDARY_ONLY status.

## Objective and fixed population

Continue source validation of the fixed 61-game Shadow V3 cohort after the ten positive selections were verified. This batch takes the first twenty remaining nonselected games in archived chronological order, without filtering on which side won or on model performance. No rows are added to or removed from the evaluation cohort.

Release remains NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119. Frozen quote, feature and scoring chronology is recorded in the existing [recovery report](SHADOW_V3_ARTIFACT_RECOVERY_20261204.md). No probability, price, tier or eligibility was changed.

## Sources and identity checks

The archived comparison source is NCAAFB_WEEK12_FORWARD_SETTLED_61_20261124.csv, persistent ID libfile_2775bf7a81e081918775e0d196715b4f; its byte hash remains recorded in the prior outcome report. Its currently extracted content was used for row comparison, not to claim a new byte-hash verification.

Official source URLs, source references, dates, scores and mapped game IDs are in [the twenty-row ledger](evidence/20261204_shadow_outcomes/nonselected_primary_batch1.json). It also records all 31 remaining games explicitly, preventing later runs from repeating this batch.

| Game | Final, away–home |
|---|---|
| [Rice @ Temple](https://owlsports.com/game-center/14981) | 31–27 |
| [Bowling Green @ Toledo](https://utrockets.com/sports/football/stats/2026/bowling-green/boxscore/24560) | 0–19 |
| [Oregon (#16) @ Michigan State](https://goducks.com/game-center/24387) | 45–7 |
| [UTEP @ Air Force](https://goairforcefalcons.com/game-center/24318) | 3–52 |
| [New Mexico @ Wyoming](https://gowyo.com/sports/football/stats/2026/new-mexico/boxscore/6931) | 24–17 |
| [BYU (#10) @ Kansas](https://kuathletics.com/game-center/20538) | 31–29 |
| [Colorado @ Cincinnati](https://gobearcats.com/news/2026/11/21/tabbs-four-touchdown-performance-powers-cincinnati-past-colorado-35-28) | 28–35 |
| [East Carolina @ Army](https://goarmywestpoint.com/game-center/20142) | 10–6 |
| [Memphis @ Navy](https://navysports.com/sports/football/stats/2026/memphis/boxscore/27701) | 34–38 |
| [North Texas @ Tulane](https://tulanegreenwave.com/game-center/23458) | 24–28 |
| [Northwestern @ Minnesota](https://gophersports.com/game-center/22843) | 17–20 |
| [Ohio State (#20) @ Nebraska](https://huskers.com/news/2026/11/21/huskers-upset-no-16-buckeyes) | 28–31 |
| [Syracuse @ Boston College](https://bceagles.com/game-center/26788) | 15–27 |
| [Wake Forest (#13) @ Georgia Tech](https://ramblinwreck.com/news/2026/11/21/fb-recap-wf-26) | 50–29 |
| [Wisconsin @ Purdue](https://purduesports.com/news/2026/11/21/boilers-fall-in-home-finale-to-wisconsin) | 42–10 |
| [North Carolina @ Virginia](https://virginiasports.com/news/2026/11/21/bowl-bound-cavaliers-ride-past-tar-heels-in-home-finale) | 24–41 |
| [Houston (#14) @ West Virginia](https://wvusports.com/news/2026/11/21/football-houston-kicks-late-field-goal-to-down-west-virginia) | 34–31 |
| [Western Kentucky @ Liberty](https://libertyflames.com/game-center/15419) | 14–45 |
| [Charlotte @ Tulsa](https://tulsahurricane.com/news/2026/11/21/football-tulsa-earns-seventh-victory-of-the-season-with-win-over-charlotte) | 14–42 |
| [Middle Tennessee State @ Sam Houston State](https://gobearkats.com/game-center/15549) | 31–28 |

The school sources establish matchup, date, home/away orientation and final score. Their internal event IDs differ from the ESPN-format IDs; the latter remain the preserved historical matchup mapping, not fields asserted to appear on school pages.

## Validation and quantitative effect

Twenty unique IDs passed exact-score comparison and nonselected-population membership. The batch is disjoint from the previous eight-row primary ledger and the original two verified Challenger games. The union has 30 distinct games, and the explicit remaining roster contains 31: 30 + 31 = 61.

Wake Forest–Georgia Tech finished 50–29. At the frozen Wake Forest −21 spread, the 21-point margin remains a push, preserving Bovada tie-refund treatment. This is one of the four pushes already present in the full-cohort analysis.

All checked scores agree, so the saved full-cohort point estimates remain unchanged: market three-category log loss 0.876835, Shadow 0.869344; paired gain 0.007491, original 95% game-bootstrap interval [-0.000786, 0.015329]. These numbers are carried forward from the prior fixed-cohort evaluation, not newly recalculated in this source audit. The 7–3 positive-selection record also remains unchanged.

## Limits and next step

This is an evidence-coverage audit, not new prospective validation or a new model comparison. The 31 unchecked finals remain secondary-sourced. Historical feature/quote chronology, single-week uncertainty and broader supported common-model coverage remain unresolved. No raw HTTP-byte captures, shared modeldata import receipt, actual wager settlement or cash P&L calculation was created.

Earlier summary.json and evaluator outputs remain historical checkpoints with two primary games; current primary coverage is obtained by combining that initial pair, the eight-row positive-selection ledger, and this twenty-row ledger.

Next chronological game: **Missouri State at Jacksonville State**, game ID **401871079**, Nov. 21. Continue through the explicit 31-game remaining roster; do not rescore frozen predictions or repeat verified games.
