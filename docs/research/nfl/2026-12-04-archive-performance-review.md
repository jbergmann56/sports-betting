# NFL archived performance review — December 4, 2026

## Result and research question

The saved November 22 outputs are available locally. An independent aggregate
recalculation reproduced 42 scorecard groups, 39 paired log-loss means and 224
hypothetical policy groups from 70,718 rows covering 974 games in 2020–2025.
The archived calibration module's 24 tests passed in this run. The earlier
continuations' broad claim that all historical research inputs were unavailable
was inaccurate. Prospective receipts and exact later recovery packages remain
separate unresolved dependencies.

Question: do these archived candidates improve upon the market control, and
can the saved performance summaries be reproduced from their underlying rows?

## Population, method and provenance

The saved experiment uses completed regular-season week-8+ games, prior-season
training folds, and archived prices. The source report describes nested season
selection over a 1,273-game training pool. This run checks the prediction rows'
training-season labels, normalization, duplicate keys, outcomes, matched quote
fields, scorecard arithmetic, payouts and threshold-policy selection. It does
not regenerate features, train models or replay hyperparameter selection.

The original module was inspected for its selection conventions. An independent
audit script recomputes metrics without importing that module. Two tier policy
models use selected sides; other scorecards use Home/Over canonical sides.
Paired comparisons join identical game/market/side records one-to-one and check
line, price and outcome agreement. Hypothetical returns use strictly greater
than the saved EV threshold and select the best side per game/market.

Input hashes are in 2026-12-04-archive-scorecard-audit.json. The games snapshot
hash matches the archived RUN_SUMMARY source identity:
3ac3669271b555a5d3806c45e01db5bcc97968c7c4bdea31b63b2f6608df00df.
The locally available November 22 ZIP hashes to
c54ac0fd586b7b3a3adada28cf14db1165a2199563c885230c9ff5f14e2a2092.
These hashes identify bytes now; they do not establish historical publication
time or identity with the separate November 28 segment/recovery archives.

## Recomputed model results

Decisive Brier excludes refunds and conditions probabilities on a decisive
outcome. Lower is better. Each market covers 974 unique games before excluding
pushes/ties. These candidate names are archived research identities, not a new
Champion/Challenger prospective evaluation.

| Research model | Moneyline Brier | Spread Brier | Total Brier | Margin MAE | Total MAE |
|---|---:|---:|---:|---:|---:|
| Independent calibration V2 | 0.223352 | 0.250494 | 0.250320 | 10.168 | 10.802 |
| Market-adjusted V1 | 0.204689 | 0.249734 | 0.249886 | 9.654 | 10.325 |
| Market-only V1 | 0.204671 | 0.249503 | 0.249695 | 9.637 | 10.328 |

Independent calibration has worse decisive Brier across all three markets.
Market adjustment is close to the control and offers no established improvement.
Its total MAE is slightly lower, but that isolated point estimate does not
establish better probabilities or profitability.

Saved paired three-way log-loss intervals are exploratory 95% intervals, with
negative differences favoring the candidate. This run independently verified
the means; it did not rerun bootstrap draws or validate interval coverage.

| Candidate minus market-only | Market | Mean difference | Saved 95% interval |
|---|---|---:|---|
| Independent calibration | Spread | +0.074849 | [+0.014742, +0.151359] |
| Independent calibration | Total | +0.001516 | [-0.000367, +0.003288] |
| Independent calibration | Moneyline | +0.057100 | [+0.031597, +0.093083] |
| Market-adjusted | Spread | +0.000719 | [-0.000569, +0.001939] |
| Market-adjusted | Total | +0.000412 | [-0.000713, +0.001431] |
| Market-adjusted | Moneyline | -0.000051 | [-0.001644, +0.001505] |

The independent spread and moneyline intervals lie above zero. All three
market-adjusted intervals contain zero. Multiple comparisons remain exploratory.

## Hypothetical positive-EV policy

| Market-adjusted policy | Contracts | Unique games | ROI | Saved 95% interval |
|---|---:|---:|---:|---|
| Spread | 28 | 28 | +13.506% | [-22.380%, +48.760%] |
| Total | 63 | 63 | -3.805% | [-28.574%, +20.628%] |
| Moneyline | 170 | 170 | -0.681% | [-21.723%, +21.355%] |
| Combined | 261 | 210 | +0.087% | [-14.687%, +17.502%] |

Returns were recomputed from payouts and refund outcomes with equal risk per
contract. This is hypothetical historical research, not actual cash P&L. Every
saved interval spans zero. The attractive spread point estimate rests on only
28 games and does not justify a tier or sizing change.

## Verification, limits and decision

Maximum scorecard difference: 1.78e-15. Maximum paired-mean difference: 1.46e-16.
Source bytes were unchanged across this audit. Reproduction command:

    python research/nfl/archive_scorecard_audit.py PATH_TO_RESULTS NEW_OUTPUT.json

The 24 original module tests were rerun with unittest in the local nfl_v2
directory. The aggregate audit ran separately with real saved rows. The private
archive is not committed, so repository CI cannot independently rerun this
data-dependent audit without providing the hashed source bundle.

Confidence is high in reproducing the saved arithmetic. Confidence about a
tradable edge remains unsupported: prices may be closing prices, historical
features may use revised archives, 2025 was previously inspected, bootstrap
intervals condition on the archived method, and zero new prospective games were
added. No forecast, model fit, release, tier, Kelly allocation or cash P&L changed.

Next: reconcile these November 22 sources with the indexed November 28 segment
and optimizer packages. In particular, recover the exact 196 incompatible
target vectors before attempting constrained reconciliation. B02/B06/B08/B11/
B12/B13 can use this recovered retrospective evidence; their prospective and
promotion gates remain open.
