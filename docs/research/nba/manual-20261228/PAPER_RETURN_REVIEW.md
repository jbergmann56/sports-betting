# MOD-02–05 • Fixed-rule paper-return review

December 28, 2026 Central, manual continuation. [Protocol](PAPER_RETURN_PROTOCOL.md), [results](PAPER_RETURN_RESULTS.json), [script](../../../../scripts/research/nba_paper_return_diagnostic.py) at 4587bab0c2f851b2a18c805f954b2772b8f24093. [Original source verification](ALL_CAPTURE_REVIEW.md) and [release timing](SELECTION_REVIEW.md) precede this exploratory return calculation.

## Scope

Use the same 89 uniquely final games December 15–27, first captures chosen before grading in CAPTURE_PROTOCOL.md, without the four December 28 games missing finals. Baseline frozen R4 and challenger R3 with V3 broad sidecar, all source fingerprints in the linked records. Existing 154 graded-capture total does not change. This produces retrospective paper returns on archived open quotes, not actual cash P&L or execution fills.

All 1,096 rows matched archived nonlive physical contracts and pre-tip clocks. Recomputed P(win)×net_odds−P(loss) matches the recorded EV within 1e-8 and each win/push/loss probability vector sums to one. Select the existing EV>0 threshold without optimization. 1,054 rows were nonpositive and 42 qualified, with no opposing positive sides within a model/basis/game/market. R3 and R4 selections overlap and counts differ. Each paper portfolio remains separate.

Assume exactly $100 hypothetical risk per selected contract. Win pays 100×American/100 for positive odds or 100×100/abs(American) for negative odds. Loss is −$100, push refunds risk and nets zero. Risk denominator includes pushes. This assumption is a research normalization, not a stake instruction or claim about user wagers. Actual cash P&L is unavailable and account data were not accessed.

## New paper results

|Model / probability basis / market / segment|Contracts|W–L–P|Hypothetical net|Hypothetical ROI|Day-bootstrap 95% interval|
|---|---:|---|---:|---:|---|
|R4 / ORIGINAL_TIER / Spread / B|14|7–7–0|$-66.84|-4.77%|-36.7% to 27.0%|
|R3 / ORIGINAL_TIER / Spread / B|5|3–2–0|$64.82|12.96%|-62.6% to 88.5%|
|R4 / BROAD_V3 / Spread / Shadow|10|5–5–0|$-40.75|-4.07%|-57.5% to 59.9%|
|R4 / ORIGINAL_TIER / Moneyline / B+|5|2–3–0|$185.00|37.00%|-100.0% to 242.5%|
|R3 / ORIGINAL_TIER / Moneyline / B+|4|2–2–0|$285.00|71.25%|-100.0% to 242.5%|
|R3 / BROAD_V3 / Spread / Shadow|4|1–3–0|$-204.76|-51.19%|-100.0% to 46.4%|

Broad V3 moneyline and totals had no positive-EV qualifiers in this sample. There were no original totals signals. Therefore MOD-05 has no return estimate for the fixed rule here. Do not fabricate a zero-return sample or optimize a new threshold to create signals.

Original-tier expected paper net was R4 Spread B +$56.80 and ML B+ +$119.74, versus R3 +$16.37 and +$95.75. Corresponding realized paper results are above. V3 broad spread expectations were +$17.28 R4 and +$2.88 R3. All confidence intervals cover zero. The four- or five-contract ML results depend heavily on a few plus-money prices and are insufficient to demonstrate profitability.

## Methods, tests and limitations

Three thousand paired-date cluster draws per separate portfolio, seed 2911, using whole game dates with replacement and keeping contract-risk weighting. These are retrospective descriptive intervals with only 4–8 selected dates, unstable small samples, no multiple-test adjustment and no independent holdout. No Kelly, threshold tuning, calibration refit or allocation change. Comparing portfolios of different selected games does not isolate the effect of model forecasting alone.

Eight independently specified settlement controls passed, including Home and Away spread pushes, Over and Under total pushes, underdog win, favorite win and loss, and EVEN payout. No selected positive-EV rows pushed; controls establish handling for later samples. Python 3.12.16, NumPy 2.3.5. Function evaluate(snapshot, config) uses the private pinned database and original V27 config, importing nba_december_pairs and nba_same_day_paired_audit from scripts/research. Exact sources, freeze and first-registration clock evidence are unchanged. No source update or target collection.

Decision: retain R4 champion, R3 challenger and V3 shadow roles. The small positive R3 original-tier paper results merit continued evaluation, and V3 spread results require caution. No reliable profitability advantage or promotion is supported. Broader all-market calibration and fixed-rule segment counts are now reproducible. Formal MOD-02–05 remain partial because independent profitability validation is open; MOD-06 has no threshold optimization, MOD-07–08 remain partial, MOD-09 is pending. MOD-01 still distinguishes temporal post-release comparison from original fit reconstruction and prospective evidence. No full task is declared complete based on a small descriptive sample.

## Next

Record a future comparison window and fixed admission/decision criteria before its outcomes. Existing source selection and price checks can be reused without refetching the completed 93 pairs. Use already authorized operational capture outputs as research inputs, without adding ingestion or changing scoring. Continue analysis of unexamined existing evidence only under an explicit protocol, count each game once, and preserve the full Page tracker and previous night summary.
