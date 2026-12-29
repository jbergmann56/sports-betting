# MOD-02 / MOD-07 • Why frozen V3 produces different signal coverage

Manual goal continuation December 28, 2026, night 20261228, after the 11 PM scheduled slot. [Protocol](V3_MECHANISM_PROTOCOL.md), [synthetic results](V3_MECHANISM_RESULTS.json), [research JavaScript](../../../../scripts/research/nba_v3_formula_audit.js) at 91ba36c4aa555e104241e6226210c1c88d0f0af9, [PR60](https://github.com/jbergmann56/sports-betting/pull/60). Existing policies and original scoring files are unchanged.

## Findings and scope

The frozen broad moneyline probability equals the two-sided no-vig market probability. Structural R3/R4 home-win forecasts affect other fields and segment eligibility, not this broad probability. Therefore under ordinary positive bookmaker overround both broad sides have negative model EV. The lack of positive-EV broad ML selections in the 89-game retrospective cohort is expected from this design.

Spread and total broad probabilities use continuous edge calibration. Original B/B+ probability rules are a separate frozen layer. At a five-point spread edge and −110, broad conditional cover probability is 51.921%, below the 52.381% break-even requirement, while the fixed Spread B conditional probability is 54.589%. This explains how the original tier and broad rows can have different EV signs. It is not a reason to replace one with the other without new validation.

These are direct source inspection and synthetic formula diagnostics. No operational scorer was executed or changed. No new target quotes, games, outcomes or accounts were read.

## Exact source references

Both files were read at immutable repository revision [b20b5cbc](https://github.com/jbergmann56/sports-betting/tree/b20b5cbc80ec68cb9698a1297a8f8628790260ed/legacy_models/nba_v3_full_market), recorded November 28, 2026 17:40:17 UTC:
* nba_v3_full_market_scoring.py, Git blob eedcf70bb398b9ae171e34565b7c726011ebcf62.
* NBA_MODEL_AUTHORITY_V3_FULL_MARKET_CONFIG.json, Git blob ad70f91eb94f0eed0c31f1dbafbbf7b636fff9d0.

Both current texts match that revision exactly. The pinned wrapper in gambling/models/nba/fullmarket.py expects SHA256 5816e61209845c11229833eefba5491a2c5336164eb1b21b8f7832507bf517ff for source and 02d89a32ae590558549e876af0d2366fd0eea7fdb8c01386217fa62568356887 for config. Git object identity and text equality were verified in this run. Those SHA256 constants are the wrapper's declared pins, not freshly recomputed SHA256 values here. NBA_V3_FULL_MARKET_20261122 remains the broad shadow layer, with original frozen tier rules separate.

The config specifies NO_VIG_MARKET_ANCHOR for broad ML and a structural blend weight 0.07578712480166425 marked NOT_PROMOTED_CONTINUOUS_BLEND. The scorer assigns broad=market[side]. Do not describe broad ML as applying that blend.

## Moneyline mechanism

Let q be each side's implied probability from the quoted American odds, and S=q_away+q_home. Broad p=q/S and decimal price=1/q. With no push, EV=p×decimal_price−1=1/S−1 on both sides. For S>1 both sides are negative, S=1 gives zero, and S<1 gives positive mathematical EV. These algebraic cases do not establish an executable opportunity.

Synthetic symmetric −110/−110 gives S=1.047619 and EV −4.545% on each side, independent of structural home-win p. Structural p values 0.05, 0.35, 0.65 and 0.95 produced identical broad probabilities and EV for each tested pair. Positive-EV threshold tuning at or above zero cannot create broad ML signals when S>1. Original B+ signals can still differ by their separate probability and selection rules.

## Broad edge thresholds

Spread side probability follows logistic(0.1537337290376558 × edge/10).
Total favored-side probability follows logistic(0.017405806427906557 × z + 0.09996411693585858 × z³), z=edge/10. For under, edge=market total−predicted total. Spread edge is directed toward the selected side using the frozen market-margin convention.

|Example American price|Decisive break-even p|Spread edge threshold, points|Total edge threshold, points|
|---|---:|---:|---:|
|-105|51.220%|3.174|7.139|
|-110|52.381%|6.200|9.253|
|-115|53.488%|9.091|10.663|
|-120|54.545%|11.860|11.743|

At the threshold EV is zero; positive EV requires a larger edge. Push-aware EV is (1−push) times decisive EV, so the sign and conditional threshold remain the same for push probability below one. Full push probability yields a refund.

A five-point model gap produces broad spread p=51.921% but broad total p=50.530%. Ten points produces 53.836% spread and 52.931% total. The totals curve is much flatter near zero and becomes steeper at larger gaps. Its thresholds do not establish that actual cohort edges crossed them. The earlier zero totals selections remain an observed fact, not a claim that totals can never qualify.

## Distinct original tier rates

These examples assume all original qualifier conditions are met, a half-point contract (no push) and a −110 price. They do not authorize a wager or supersede R3 totals-shadow policy.

|Market|Directed edge, points|Broad p|Original tier p|Broad EV|Original tier EV|
|---|---:|---:|---:|---:|---:|
|Spread|5|51.921%|54.589%|-0.879%|4.215%|
|Total|10|52.931%|58.523%|1.050%|11.725%|

The tier rates are frozen config values. They do not imply independent new calibration accuracy and retain the original development/validation evidence limitations.

## Relation to earlier observed metrics

In the previously graded 89 December 15–27 games, broad ML/no-vig market Brier was 0.229028 for both releases, versus structural R3 0.233087 and R4 0.233746. Arithmetic differences versus the market are +0.004059 and +0.004718. Lower is better. Thus R3's small advantage over R4 did not establish superiority to the market baseline in that sample. Those metrics were already calculated in CHAMPION_REVIEW.md; none was re-estimated here and no new paired interval is claimed.

The frozen config's prior reported blend improvements are small: development Brier 0.214569 to 0.214516 on 2,433 observations and reserved-validation 0.207778 to 0.207623 on 347. These are inherited config aggregates, not newly reproduced experiments, and do not warrant promoting the unpromoted blend.

## Tests, availability and status

Pure JavaScript functions ran in the available tool runtime, independent of the offline Python executor. All 177 deterministic checks passed, including complementary probabilities, ML structural-p invariance, the overround algebra in nine price pairs, roots and signs on either side of every threshold under three push probabilities, full refunds, directional symmetry and tier/broad comparisons. Fetching the saved research source and repeating the same diagnostics produced an identical result object. This is formula consistency, not original scorer-execution parity or new model validation.

The connected backup search returned only the December 28 13:52 and 16:06 UTC backups and no December 29 backup. The one future-dated folder examined was NCAABB by its raw manifest, so it was excluded. The last verified NBA snapshot inventory remains 57 LIVE manifests and zero target-window records. Search results do not prove the absence of every later file elsewhere. The executor remains offline; a read-only probe did not return and was stopped. No new local command success is claimed.

Source verification remains 93/93 forecast pairs, 558 contracts. Existing 154 graded retrospective captures remain separate from 2,632 historical pairs and four pending December 28 finals. Actual cash P&L unavailable; no new profit, ROI, drawdown or Kelly estimate. Prospective admissions and outcomes remain pending.

MOD-02/07 mechanism diagnostics advance; MOD-06 cannot tune broad ML positive-EV thresholds into signals under positive overround. No threshold or release change. Full Plan B remains 0 complete, MOD-01 in progress, MOD-02–05/MOD-07–08/FEAT-01 partial, MOD-06/MOD-09/EXT-01–10/FEAT-02–11/SIZE-01–09 pending. Keep R4 champion, R3 challenger, V3 shadow and Plan A unchanged.

Next eligible work: audit the frozen V3 historical calibration ledger against its declared development, holdout and nested-validation aggregates before any refit. Use read-only connector retrieval while the executor is unavailable and label any JavaScript recalculation as independent analysis. In parallel check latest source metadata for new prospective captures when available; do not repeat the completed 93-pair source audit or previously graded outcomes. Preserve the existing Page, all 39 tasks and previous-night summary.
