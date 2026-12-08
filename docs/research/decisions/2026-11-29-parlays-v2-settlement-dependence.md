# Research decision — Parlay settlement and dependence audit, 2026-11-29

## Identity and governing authority

- **Scope:** parlay model research only, all sports potentially eligible, actual observed cohort currently six Nov 10 NCAA basketball games.
- **Proposal role:** `RESEARCH` / `CHALLENGER`, no approved production release or sizing.
- **Governing production models:** existing sport champions unchanged. No model registry, tier gate, probability calibration or production scorer edits in this PR.
- **Git baseline:** 2026-11-25 `main` commit `734d44c7dd7b53d16e43cccc682628e4361a6f34` (check again at merge).
- **Source authority:** Gambling Library `libfile_5d1408a5ee8081919992fa996312cf98`, version 87; separate V2 research addendum `libfile_aa214ade8b4081919893e7451d16a3ed`. See fixture SHA-256 source fingerprints.

## Pre-event population and settlement

- Immutable quote/model cohort UTC 2026-11-10T18:11:49Z, six distinct games, six frozen single selections and 35 overlapping *theoretical* parlays (15 pairs, 20 triples).
- Historical settlements: singles 1 win / 5 losses; 35 derived parlays lose. Four final scores were archived in the original SQLite history; two were supported by official team reports. V2 preserved these only in an append-only shadow settlement overlay.
- Actual Bovada parlay prices for these **precise original timestamp-matched tickets** were **not verified**. Later same-date public offers are not contemporaneous with the frozen score cutoff.
- Neither an actual wager nor verified bonus turnover is part of the dataset; no use of real account bankroll, and no bonus deadlines from 2026 are treated as active.

## Mathematics and comparison

- All theoretical payouts use product of single-leg decimal prices, partial-push repricing and all-push refunds. V1 point probabilities assume independence; V2 exact 3^6 states give P(all 35 lose) = 0.1117466694. Overlap means 35 derived losses are not 35 Bernoulli samples.
- V2 original-stake hypothetical realized P&L: singles -$214.05 vs mixed -$202.04; mixed had ~$32 less gross exposure, so this is not an outperforming model. At **post-hoc equal gross stake**, mixed lost ~$11.79 more on that slate; not a precommitted policy test.
- New V3 exact common-rank scenario preserves every marginal W/P/L probability but changes joint alignment. With mixture weight q between 0 and 1, the all-parlay-loss probability spans **11.17% to 44.96%**; the original mixed-minus-singles expected log-growth and tail risk also move materially. q is a stress-scenario weight, **not a fitted covariance or empirical correlation**.
- Identical frozen opportunities and fractions are used; no model retuning or price cherry-picking. Exact V1 independent-case expected logs are reproduced to 1e-7.

## Validation & exclusions

- No model fitting, out-of-sample calibration claim, or new validation population beyond original six games. This is a sensitivity study conditional on frozen estimated marginal probabilities.
- Include SHA-256 locked frozen V1 ledger, original unmodified V2 methodology/module/results, new V3 deterministic fixture/code, isolated unit tests and a root CI test shim. Standard-library Python 3.10+.
- Run `python -m unittest discover -s tests -v`; `python -m unittest discover -s research/parlays/v3/tests -v`; full V2 replay requires `AUTHORITY_ZIP` externally.
- **Missing for promotion:** prospective independent slates, actual point-in-time offered parlay prices, robust dependence posterior, uncertainty-adjusted Kelly, drawdown comparisons under a precommitted exposure policy, and unambiguous actual book terms.

## Decision and development scope

- **Approved only:** synchronization of research documentation, original *research* scripts, small non-account fixtures, deterministic sensitivity tests and nonproduction status.
- **Explicitly forbidden:** promotion of any parlay algorithm, changes to existing sport champions, importing personal wagers/transactions, new bankroll instructions, auto-execution or altering the canonical SQLite source.
- **Wager authorization:** **NO**.
- **Rollback:** revert this research-only PR if source fingerprints or CI are invalid. Source historical snapshots remain unchanged.
- **Implementation:** research documentation PR only; application engineering can separately decide whether to consume the experiments after review.
