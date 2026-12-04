# Parlay Research V2 — Frozen-cohort settlement, push-aware enumeration, exposure control

**Research date:** 2026-11-28 (Chicago). **Snapshot under study:** 2026-11-10T18:11:49Z.  
**Authority status:** Appendix to authoritative *research methodology*; **not a production parlay model**. All 2026-11-10 observation IDs, forecasts, prices and policy fractions remain frozen.

## 1. Sources and evidence quality

- Original 41-record Nov. 10 research ledger: `research/parlays/v1/original_assets/parlay_core/PARLAY_FORWARD_OBSERVATIONS_V1_20261110.jsonl` in the current Gambling authority ZIP.
- Historical portfolio allocations and predicted log-growth comparison: `research/parlays/v1/original_assets/validation_and_score_sheets/NOV10_BONUS_PARLAY_QUOTE_AUDIT.json`.
- Four settlements already recorded in the source's `GAMBLING_ROLLING_SCORING_HISTORY.sqlite` (Georgia State/Fresno State, Texas State/UTRGV, Iona/Fordham, Queens/BYU). No canonical SQLite rows were changed.
- Green Bay/Northern Iowa final 76–89: [University of Wisconsin Green Bay athletics, 2026-11-10](https://greenbayphoenix.com/news/2026/11/10/mens-basketball-phoenix-battles-can-t-overcome-northern-iowa-hot-shooting-.aspx).
- Southeastern Louisiana/Ole Miss final 51–91: [University of Mississippi athletics, 2026-11-10](https://olemisssports.com/news/2026/11/10/mens-basketball-dominates-southeastern-louisiana-in-91-51-victory-at-home).
- `NOV10_SETTLEMENT_EVIDENCE.json` is a citation/evidence registry; external webpages are cited but were **not archived as immutable HTTP response bytes**. Those two settlements therefore remain an append-only research overlay, not an edit to the source database.
- Source authority archive v87 and SHA-256 hashes are recorded in `NOV10_PORTFOLIO_REPLAY_V2.json`.

## 2. Settled predictions and overlapping ticket outcomes

| Frozen single-market bet | Frozen American price | Final | Result |
|---|---:|---|---|
| Georgia State ML | +220 | Georgia State 92–95 Fresno State (OT) | Loss |
| Green Bay ML | +150 | Green Bay 76–89 Northern Iowa | Loss |
| UT Rio Grande Valley +5 | -105 | Texas State 72–65 UTRGV | Loss |
| Fordham -11.5 | -105 | Iona 72–78 Fordham | Loss |
| Mississippi -26.5 | -105 | SE Louisiana 51–91 Mississippi | Win |
| BYU -29 | -105 | Queens 82–98 BYU | Loss |

One of six model-qualified frozen singles won. **Every one of the 15 two-leg and 20 three-leg theoretical parlays lost**, because they all require at least two distinct winning legs unless a leg pushes (none did here). These are 35 highly overlapping derived tickets, **not 35 independent observed opportunities** and not actual bookmaker wagers.

Equal **$1 stake per offered ticket** diagnostic only: six singles net **−4.047619 units** on $6 gross stake; 35 theoretical parlays net **−35 units** on $35 gross stake. These stake totals are *not matched*, so compare them only as distinct synthetic baskets, never as a causal policy test.

## 3. Exact three-state probability under independence

Each of the six frozen legs specifies unconditional `p_win` and `p_push`. Set `p_loss = 1-p_win-p_push`. Enumerate **3^6 = 729** joint W/P/L states exactly, multiplying marginal probabilities (independence is a **scenario assumption**, not an empirically established joint posterior).

For each hypothetical 2/3-leg parlay, a loss in any leg loses the ticket; all pushed legs refund; otherwise the surviving win leg decimal prices multiply. This implements partial-push repricing for the historical point-model sensitivity.

- Expected number of winning parlay tickets among the overlapping 35: **6.003468** (expectation of highly correlated counts, not six independent wins).
- Probability of one or fewer winning *singles* (pushes counted as nonwins): **12.55689096%**.
- Probability of **all 35 parlay tickets losing**: **11.17466694%**.
- Probability of *no parlay paying net positive profit* (loss or all-push refund permitted): **11.18666506%**.

A 0-for-35 parlay record therefore does **not** imply a 35-trial binomial test. The uncertainty unit is the six physical games plus any common latent model errors, not the combinatorial ticket count. The 11.17% figure is a **model-implied sensitivity diagnostic**, not a p-value against all possible calibrated joint distributions.

## 4. Realized shadow portfolio replay

Hypothetical $1,000 starting bankroll. Fractional policies are the **original November 10 frozen model-optimized fractions**, not hindsight optimization. They never represented placed or approved wagers. As observed, the one winning ticket is Mississippi -26.5 at -105, returning +$0.952381 net per $1 risked. All other singles and all parlays lose.

| Frozen research policy | Gross stake | Realized shadow net | Shadow closing bankroll | Realized log growth | Rollover credit, *illustrative/unverified* |
|---|---:|---:|---:|---:|---:|
| Singles-only growth-optimal | $304.55 | **−$214.05** | $785.95 | −0.240860 | $302.34 |
| Singles + theoretical parlays | $272.46 | **−$202.04** | $797.96 | −0.225701 | $270.74 |
| $400-expected-credit constrained policy | $413.79 | **−$281.40** | $718.60 | −0.330456 | $410.56 |

The mixed policy lost less in unadjusted dollars **because it risked less** ($272.46 vs $304.55); this is not proof of parlay benefit. An exploratory same-gross-stake normalization multiplies its original stake fractions by ~1.117775. It then yields **−$225.84**, **$11.79 worse** than the singles policy's −$214.05. This risk-matched comparison is **post-hoc sensitivity**, not a precommitted prospective policy evaluation, and it does not match variance, tail-loss, or overlap concentration.

The pre-event expected log-growth difference (mixed minus singles, +0.000073827) was tiny and driven by unverified theoretical prices and point probabilities. One slate's realized results do not provide a stable estimate of that expected effect. Rollover credit uses the previously assumed Bovada rule (losing stake; winning min(stake, net winnings); pushes zero). **Bonus terms, bonus release value, qualifying ticket status, and now-expired November 2026 deadlines are not verified for the user's account.**

## 5. New research-methodology requirements (V2 proposal, production unchanged)

1. **Evaluation unit:** track both tickets and the distinct underlying `physical_game_id` / precommitted slate; uncertainty intervals must resample independent slate/physical-game clusters, never pretend tickets with shared legs are independent.
2. **Paired common-opportunity design:** compare singles vs mixed policies on *identical timestamped pregame opportunities* using actual book-offered parlay prices. Report both original precommitted fractions and matched stake / variance / expected turnover, with the normalization chosen **before** seeing new outcomes.
3. **Three-state grading:** use win/push/loss joint state enumeration and actual sportsbook push/void rules. Do not treat integer spread pushes as losses or full parlay wins, and do not multiply bonus rollover by number of legs.
4. **Calibration and dependence:** prospective bins by model/sport/market plus latent slate/sport factors; propagate posterior probability uncertainty into the *joint* portfolio; avoid stacking unrelated Kelly multipliers.
5. **Promotion gate:** retain `PARLAY_RESEARCH_CHALLENGER_NOT_PRODUCTION` until there are multiple independent settled slates, verified book quotes, matching model cutoffs, credible positive *incremental* log-growth relative to singles and acceptable drawdown/ruin measures. Explicitly allow result **no demonstrable parlay edge**.
6. **Append-only provenance:** freeze V1 untouched, write V2 settlement evidence and replay alongside it; original SQLite/manifest remain authoritative for their pre-existing records. New official score evidence is separately labeled until ingested through the canonical game's normal data-reconciliation process.

## 6. Replay and tests

Python standard library only (3.10+ recommended). From the extracted V2 folder, with the current authority ZIP accessible:

```bash
python parlay_settlement_replay_v2.py \
  --authority /path/to/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip \
  --evidence NOV10_SETTLEMENT_EVIDENCE.json \
  --out .
AUTHORITY_ZIP=/path/to/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip \
  python -m unittest discover -s tests -v
```

Expected 41 observation overlay rows (6 single, 35 parlay), counts 1/5 and 0/35, probability 0.1117466694, three passing regression tests. No API calls, no bankroll actions, no alteration of original scores or data.

**Next research frontier:** repeat this prospective same-day evaluation across *independent* frozen slates with contemporaneous actual offered parlay prices and controlled exposure. Only then attempt dependence calibration and a portfolio promotion test.
