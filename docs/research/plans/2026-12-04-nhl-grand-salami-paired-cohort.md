# NHL Grand Salami paired-cohort protocol — pre-registration

**Registered:** 2026-12-04 (America/Chicago)  
**Status:** protocol registered; prospective capture and evaluation not yet completed.  
**Authority:** [Grand Salami research plan](2026-12-03-nhl-grand-salami.md). This protocol does not authorize a model, stake or wager.

## 1. Objective and hypothesis

Test whether a legally settled integer-goal Grand Salami challenger improves pregame probability quality over a simple market-sum Poisson control on the **same future complete slates and direct, timestamped Grand Salami quotes**. The primary contrast is integer split minus market-sum Poisson in three-category Brier score; lower is better. V14 original is an audit comparator with its half-line push defect flagged. Parity matched is secondary. Exact frozen V15 is included only if its original forecast ledger is recovered and verified before looking at cohort outcomes. A retrospective V15 clone is not an exact V15 comparison.

## 2. Population, source and cutoff

Start with the first NHL regular-season Central Time slate **on or after 2026-12-05** for which capture occurs after this document's GitHub commit and before the first puck drop. Continue through the last 2026–27 NHL regular-season slate, without selecting dates by outcome or apparent edge. A slate is all NHL regular-season games whose scheduled start falls on the same America/Chicago calendar date. Use the official NHL schedule and stable official game IDs to define membership. Preserve every date in a coverage ledger, even when no direct quote exists or the slate is unscorable. Playoffs, exhibitions, postponed/cancelled games and ambiguous membership are labeled and excluded from scored comparisons with reason and original source record retained.

The primary paired cohort requires: (a) complete official pregame slate membership; (b) one direct Grand Salami total quote with both sides, prices, book identity, market rule and original capture time; (c) constituent totals for all games from the same book, each with its own capture time; (d) all required as-of model inputs before a fixed scoring cutoff; and (e) legal final aggregate goals. For a primary row, all quotes and features must be captured before the earliest scheduled puck drop, and no constituent or direct quote may be more than **5 minutes older than the latest capture time**. This five-minute window is a protocol choice, not evidence that historical prices satisfy it. The direct quote and constituent quote set must be from the same sportsbook. Keep unmatched, late, stale, missing, suspended and rule-ambiguous slates as explicit blocked/coverage rows. No proxy book lines or retroactive price substitution enter the primary cohort.

Bovada is the intended first source because the existing capture adapter validates its aggregate event. User-pasted lines may be archived as an additional source with the time they were received; they qualify for the primary cohort only when their original capture time, book identity, full-slate coverage and settlement rule can be independently verified. The existing adapter requires an exact dated official-time event, full-slate attestation, open nonlive pairs and source freshness. Do not treat an adapter success as proof of model calibration or a historical quote archive.

## 3. Model versions and as-of boundary

Pin each comparator's Git commit, frozen release/artifact digest, source dataset versions and quote snapshot in a per-slate manifest **before outcomes**. Run original V14 only by its verified replay; never relabel its half-goal equality mass as a legal push. Integer split and parity matched use the pinned research code, with new research IDs if code changes. The market-sum Poisson control uses the constituent pregame totals and no final scores. Exact frozen V15 remains blocked until original per-game predictions, release identity, feature cutoffs, event joins and golden parity are verified. Neither V11 operation nor its frozen outputs may change.

The score timestamp is the latest eligible quote/feature capture time, before the first puck drop. Store each original retrieval timestamp rather than assigning the score timestamp to every input. Any feature or price first known after that boundary is inadmissible for that slate.

## 4. Comparison and uncertainty

For each eligible slate and quoted line, score the observed aggregate as Over, Under or Push; a half-integer line has zero push probability. Use the actual book rule for ties/refunds and official-time eligibility. Record predictions and quote-side expected value for **both** Over and Under, including negative EV, pass and blocked rows. Keep price-based EV separate from actual cash P&L. Do not publish a stake recommendation.

Primary metric: mean three-category Brier score, equally weighted per slate. Primary paired difference: integer split minus market-sum Poisson on common slates. Secondary metrics: paired log loss, calibration by forecast bins, seasonal and slate-size breakdowns, and paired parity/V14 contrasts. Report scored/blocked dates, games, direct/constituent prices, missing inputs and effective sample size. Predefine a two-sided 95% paired bootstrap interval by resampling **Central Time slate dates**, 10,000 draws with seed 20261204; no row-level resampling. Show the raw difference and interval, with no significance claim if coverage or effective sample size is too small. For a single 2026–27 season, a date bootstrap does not measure between-season generalization. Earlier 728- and 536-slate retrospective studies stay separate descriptive evidence, never pooled into the prospective result.

Do not tune on this prospective cohort. Any recency/shrinkage/bucket hierarchy is selected from earlier training seasons before viewing the new outcomes and evaluated under a new research ID. The paired comparison uses common rows only, while the coverage ledger includes all dates.

## 5. Current quantitative state and decision

At registration: **0** prospectively captured qualifying slates, **0** paired direct-price comparisons, and **0** prospective calibration observations. No interval, EV edge, ROI, tier, Kelly, promotion or wager conclusion is supported. Historical diagnostics in the plan remain descriptive and have different populations and quote definitions.

## 6. Next action

Capture the next eligible full regular-season slate prospectively with original timestamps, direct and constituent same-book quotes, market rules, immutable raw-response digests and a pre-outcome score manifest. Audit the coverage ledger even if capture fails. After the first outcome, validate settlement and input cutoffs before computing the pre-specified paired metrics. Keep operational SQLite synchronization and exact V15/original spread recovery as separate blocked gates.


## Archived-capture audit — December 19, 2026 at 23:00 CST

The December 11–13 archives were audited without viewing them as qualifying prospective rows. Four run versions were retained; the latest per date covers 3 dates, 21 games, 6 direct-total sides and 42 constituent-total sides. All runs began before first puck and their model features use strictly prior team history. However, none has an original direct or constituent quote timestamp, certified official membership, stable official game IDs, independently authenticated same-book identity or an explicit settlement-rule field. The primary cohort therefore remains at 0 dates.

The executable boundary contract treats exactly five minutes as eligible only when every original capture exists and is strictly before first puck. Tests accept spans of 4:59 and 5:00 and reject 5:01, missing time and a capture at puck time. This is a retrospective readiness audit, not outcome validation. See `scripts/research/nhl_gs_paired_cohort_audit_20261219.py` and `docs/research/reproduction/nhl-gs-2026-12-19/paired_cohort_audit.json`.

## Synthetic complete-manifest gate — December 21, 2026 at 05:00 CST

The registered protocol was encoded as a fail-closed manifest validator for official ID uniqueness, exact slate membership, direct and constituent Over/Under pairs, common book identity, explicit settlement rule, original capture times, strict pre-puck timing, the five-minute span and strict pre-puck feature cutoff. One complete three-game control passed. All 12 single/compound mutations failed, and all expected blockers were retained. The compound case retained official-membership, book and cutoff failures together. This is synthetic control validation only: zero real prices, outcomes or prospective dates were added, and the primary cohort remains empty. See `scripts/research/nhl_gs_protocol_manifest_gate_20261221.py` and `docs/research/results/2026-12-21-nhl-gs-protocol-manifest-gate.json`.

## Real archived blocker coverage — December 21, 2026 at 06:00 CST

The latest archived run on each of December 11, 12, 13 and 19 covers four dates and 30 games. All four have a direct pair, strictly prior features and a run start before puck, but each lacks all eight primary gates: complete official membership, stable IDs, authenticated direct quote, explicit settlement rule, original direct and constituent timestamps, independently verified same-book identity and the verified five-minute window. Every gate passes 0/4 dates; eligible and prospective dates remain zero. This is retrospective evidence-coverage reconciliation only. See `docs/research/results/2026-12-21-nhl-gs-blocker-coverage.json`.

