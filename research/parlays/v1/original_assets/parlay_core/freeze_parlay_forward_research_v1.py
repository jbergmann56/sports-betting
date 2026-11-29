#!/usr/bin/env python3
"""Freeze a reproducible, research-only prospective parlay quote cohort.

This is NOT a wagering recommender. It never substitutes multiplied decimal
prices for verified multi-leg sportsbook quotes or invents settled outcomes.
"""

from __future__ import annotations

import hashlib
import itertools
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from bonus_parlay_dual_objective_v1 import Bonus, Leg, Ticket, summarize_tickets

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "NOV10_BONUS_PARLAY_QUOTE_AUDIT.json"
INPUT_REPORT = ROOT / "archive_inspect/NCAABB_CURRENT_SETTINGS_BET_SHEET_20261110_1211CST.md"
MODEL = ROOT / "bonus_parlay_dual_objective_v1.py"
LEDGER = ROOT / "PARLAY_FORWARD_OBSERVATIONS_V1_20261110.jsonl"
REPORT = ROOT / "PARLAY_RESEARCH_AUTHORITY_V1_20261110.md"

SOURCE_CAPTURE_UTC = "2026-11-10T18:11:49Z"
MODEL_VERSION = "NCAABB V4 through2025 Champion"
RESEARCH_PROTOCOL_VERSION = "PARLAY_RESEARCH_V1_FROZEN_2026-11-10"
BANKROLL = 1000.0


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def write_text(p: Path, s: str) -> None:
    p.write_text(s, encoding="utf-8")


def decimal_price(american: int) -> float:
    return 1 + (american / 100 if american > 0 else 100 / abs(american))


def main() -> None:
    audit = json.loads(INPUT.read_text(encoding="utf-8"))
    frozen = audit["historical_1211_synced_snapshot_comparison"]
    if frozen["as_of"] != SOURCE_CAPTURE_UTC or len(frozen["six_unique_matchups"]) != 6:
        raise ValueError("Unexpected historical source cohort: refuse to re-freeze")

    source_hashes = {"quote_audit_json": sha256_file(INPUT),
                     "champion_bet_sheet_md": sha256_file(INPUT_REPORT),
                     "research_optimizer_py": sha256_file(MODEL)}
    legs: dict[str, Leg] = {}
    by_selection = {}
    for r in frozen["six_unique_matchups"]:
        name = r["selection"]
        if r["champion_tier"] not in ("B", "B+"):
            raise ValueError("Noneligible champion selection in frozen cohort")
        by_selection[name] = r
        legs[name] = Leg(name=name, game_id=r["game"],
                         game_date_chicago="2026-11-10", sport="NCAABB",
                         win_probability=r["p_win_conditional_non_push"] * (1 - r["p_push"]),
                         push_probability=r["p_push"], decimal_odds=decimal_price(int(r["odds"])),
                         production_approved=False, quote_time_verified=False)

    bonus = {"B1": Bonus("B1", 16000, False, None, "2026-11-18"),
             "B2": Bonus("B2", 2750, False, None, "2026-11-24")}
    tickets = [Ticket(" + ".join(names), names, "B1", None, False)
               for count in (1, 2, 3) for names in itertools.combinations(legs, count)]
    analysis = summarize_tickets(legs, tickets, bonus)
    by_ticket = {r["ticket"]: r for r in analysis}
    output = []

    for ticket in tickets:
        original = by_ticket[ticket.name]
        selected = [legs[n] for n in ticket.leg_names]
        rows = [by_selection[n] for n in ticket.leg_names]
        hypothetical_price = 1.0
        for l in selected:
            hypothetical_price *= l.decimal_odds
        group = "SINGLE_OBSERVED_ARCHIVED_LINE" if len(selected) == 1 else "PARLAY_THEORETICAL_PRODUCT_ONLY"
        # Pre-register the model's selection rather than its future outcome.
        # Exact individual score and line are frozen; no settlement or user
        # wager is implied by the prospective observation.
        key = "|".join([RESEARCH_PROTOCOL_VERSION, SOURCE_CAPTURE_UTC, ticket.name])
        observation_id = "PFV1-" + hashlib.sha256(key.encode()).hexdigest()[:16].upper()
        output.append({
            "schema_version": 1,
            "observation_id": observation_id,
            "protocol_version": RESEARCH_PROTOCOL_VERSION,
            "source_snapshot_utc": SOURCE_CAPTURE_UTC,
            "source_hashes_sha256": source_hashes,
            "date_chicago": "2026-11-10",
            "cohort": "NCAABB_FROZEN_SIX_DISTINCT_GAMES_1211_CST",
            "instrument_type": "single" if len(selected) == 1 else "parlay",
            "price_class": group,
            "leg_count": len(selected),
            "selection_names": list(ticket.leg_names),
            "game_names": [r["game"] for r in rows],
            "tip_times_chicago": [r["tip_cst"] for r in rows],
            "market_leg_american_prices": [r["odds"] for r in rows],
            "market_leg_decimal_prices": [round(l.decimal_odds, 10) for l in selected],
            "sport": "NCAABB",
            "model_name": MODEL_VERSION,
            "model_tiers": [r["champion_tier"] for r in rows],
            "model_win_probabilities_unconditional": [round(l.win_probability, 10) for l in selected],
            "model_push_probabilities": [round(l.push_probability, 10) for l in selected],
            "source_model_quoted_single_ev": [r["previous_ev"] for r in rows],
            "assumed_joint_model": "MARGINAL_INDEPENDENCE_RESEARCH_BASELINE",
            "theoretical_product_decimal_odds": round(hypothetical_price, 10),
            "actual_book_quoted_ticket_decimal_odds": (round(hypothetical_price, 10)
                                                       if len(selected) == 1 else None),
            "actual_parlay_offer_verified": False,
            "partial_push_reprice_terms_verified": False,
            "source_model_price_time_synchronized_research": True,
            "bonus_assigned_research": "B1",
            "rollover_qualified_under_actual_terms": None,
            "rollover_credit_per_dollar_theoretical": original["credit_per_dollar_risked"],
            "bonus_completion_probability_multi_day": None,
            "bonus_release_value": None,
            "model_ev_per_dollar_theoretical": original["model_unit_ev"],
            "standalone_full_kelly_theoretical": original["standalone_full_kelly_fraction"],
            "adjusted_joint_kelly_real": None,
            "research_status": "FORWARD_SHADOW_NOT_LIVE_APPROVED",
            "real_bet_sizing_status": "BLOCKED",
            "blockers": ["no_verified_multi_leg_book_offer" if len(selected)>1 else "model_calibration_uncertainty",
                         "no_joint_posterior_risk_calibration", "unverified_promotion_and_bonus_terms"],
            "user_wager_id": None,
            "real_stake": None,
            "leg_settlement_states": [None] * len(selected),
            "ticket_settlement_status": "PENDING",
            "actual_book_gross_return": None,
            "realized_wager_profit": None,
            "settlement_evidence_uri": None,
            "settlement_recorded_at_utc": None,
        })

    if len(output) != 41 or Counter(o["leg_count"] for o in output) != {1:6, 2:15, 3:20}:
        raise ValueError("Unexpected cohort size; refusing to publish")
    if len({o["observation_id"] for o in output}) != len(output):
        raise ValueError("Duplicate observation IDs")
    if any(x["actual_parlay_offer_verified"] or x["user_wager_id"] for x in output):
        raise ValueError("False real-book or wager claim")
    write_text(LEDGER, "".join(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n" for row in output))
    digest = sha256_file(LEDGER)

    single = frozen["singles_growth_optimal"]
    combined = frozen["singles_plus_parlays_growth_optimal"]
    e_log_delta = combined["expected_log_growth"] - single["expected_log_growth"]
    credit_delta = (combined["expected_rollover_by_bonus"]["B1"]
                    - single["expected_rollover_by_bonus"]["B1"])
    report = f"""# Parlay Research Authority V1 — Frozen forward-validation cohort

**Status (November 10, 2026):** authoritative *research protocol and observation ledger*;
**parlay betting model remains challenger / unverified / sizing blocked**. The research
authority label says how observations must be collected and compared. It does **not**
promote the model to a verified wager generator or modify any sport champion.

## Scope and frozen sources

- Frozen cohort: November 10 NCAABB V4-through-2025 champion scores paired with
  the **12:11:49 p.m. CST** archived market snapshot (`{SOURCE_CAPTURE_UTC}`).
- Six distinct games; six observed archived single prices, 15 hypothetical pairs,
  20 hypothetical triples: **41 prospectively defined research observations**.
- All 35 multi-leg payout prices are **products of single-leg decimals**, **not
  verified Bovada parlay quotes**. We have **zero verified offered parlays**.
- All 41 records are **shadow observations**, with pending settlements, no
  recorded user tickets, and no approved adjusted joint Kelly sizes.
- Model/source fingerprints (SHA-256):
  - Quote audit JSON: `{source_hashes['quote_audit_json']}`
  - Champion source sheet: `{source_hashes['champion_bet_sheet_md']}`
  - Research optimizer: `{source_hashes['research_optimizer_py']}`
  - Frozen ledger: `{digest}`
- Ledger: `PARLAY_FORWARD_OBSERVATIONS_V1_20261110.jsonl`.

## Bonus objective, not a wagering authorization

| Input | Frozen setting | Unverified detail |
|---|---|---|
| Bankroll | $1,000 | Whether this is freely riskable money |
| Primary bonus B1 | $16,000 *remaining qualifying rollover* by Nov 18, 2026 | Exact cutoff hour, remaining vs original requirement, release value, qualifying markets and payout-credit rules |
| Secondary bonus B2 | $2,750 *remaining qualifying rollover* by Nov 24, 2026 | Same restrictions; whether B1 and B2 can stack |
| Assignment | B1 assumed for the full November 10 shadow cohort | Per-wager actual bonus allocation unverified |

The initial assumption of a full $16,000 *remaining* requirement requires
confirmation. Starting November 10, B1 would imply **$2,000/day** over eight
calendar-day intervals. That is **twice the $1,000 bankroll per day** in
qualifying stakes, not a return objective. Chasing the rollover could deplete
the bankroll before either deadline; a bonus cannot be counted as portfolio
growth before its actual release value and loss/forfeiture conditions are known.

## First frozen comparison (point-estimate, theoretical only)

| Portfolio hypothesis | Single-slate expected log growth | B1 expected credit | Status |
|---|---:|---:|---|
| Champion singles only | {single['expected_log_growth']:.9f} | ${single['expected_rollover_by_bonus']['B1']:,.2f} | Research |
| Singles + 2/3-leg theoretical parlays | {combined['expected_log_growth']:.9f} | ${combined['expected_rollover_by_bonus']['B1']:,.2f} | Research |
| Difference | {e_log_delta:+.9f} | ${credit_delta:+,.2f} | Neither material nor verified |

The inclusion of modelled parlays increased single-slate expected log growth
by only {e_log_delta:.9f} but **reduced expected qualifying B1 credit by ${abs(credit_delta):.2f}**
in this unconstrained illustrative optimization. No evidence here says
parlays accelerate this specific bonus. This comparison uses marginal-product
independence, point probabilities, and no valid bonus completion model.

## Prospective validation standard

1. **Frozen pregame opportunity set.** Capture all candidate singles and
   all eligible distinct-game 2/3-leg combinations at the same timestamp;
   preserve passes, stale lines, rejected pairs, and changed lines in the
   separate authoritative market/score ledger. Never alter the frozen
   snapshot after a result.
2. **Actual sportsbook offers.** Record market IDs, live eligible single
   quotes, actual combined parlay decimal price and time, selection and
   special-market restrictions, including complete/partial push repricing.
   Without book confirmation, keep the multi-leg case in hypothetical shadow.
3. **Outcome evidence.** Append separate postgame settlement events with
   event IDs and evidence (score/results, pushes, voids, repriced payouts),
   and distinguish observed virtual returns from *actual user-account wagers*.
4. **OOS comparison on the same opportunities.** Evaluate champion singles,
   matched-parlay additions, and mixtures using archived quotes available
   at the same decision time. Record per-slate realized P&L, log growth,
   turnover qualification, bonus release, drawdown/ruin, and missed-deadline
   rate. Account for reuse of correlated legs and for bookmaker combined odds.
5. **Posterior-aware joint portfolio risk.** Test probability calibration
   and dependence out of sample, cluster shared legs, carry probability
   uncertainty through simultaneous portfolio Kelly, and only label
   Adjusted Kelly when those inputs have been verified. Do not separately
   apply a blanket effective-sample-size haircut to an already-calibrated
   posterior (double-count risk).
6. **Promotion gate.** Require enough independent held-out settlement
   cohorts to establish credible *net* incremental growth and bonus
   completion advantage at real offered prices **without worse ruin risk**.
   No automatic promotion based on a handful of same-day parlays or merely
   hitting rollover. Retain the right to declare no parlay edge.

## Operational status

- **Champion sport models:** unchanged; all existing tier classifications preserved.
- **Research authority:** PARLAY_RESEARCH_V1_FROZEN_2026-11-10, active for
  collecting prospective shadow observations.
- **Betting authorization:** NOT APPROVED. Portfolio percentages above are
  illustrative optimizer outputs only, **not stake recommendations**.
- **Live source status:** frozen November 10 market snapshot; not a refreshed
  quote feed. Next sample must be acquired and independently timestamped.
- **Known excluded conflict:** opposing-side V4 champion signals for UT Martin
  at Arkansas State; still held for audit, not in this frozen eligible cohort.

Every additional cohort must have a new distinct source timestamp, signed
source fingerprint, complete eligible/rejected opportunity set, and later
append-only settlement records. Actual bonus statement and book payout fields
must be verified before interpreting any financial benefit.
"""
    write_text(REPORT, report)
    print(json.dumps({"protocol": RESEARCH_PROTOCOL_VERSION,
                      "ledger": str(LEDGER), "ledger_sha256": digest,
                      "report": str(REPORT),
                      "counts": dict(Counter(o["leg_count"] for o in output)),
                      "verified_parlay_quotes": 0,
                      "settled": 0,
                      "production_status": "BLOCKED"}, indent=2))


if __name__ == "__main__":
    main()
