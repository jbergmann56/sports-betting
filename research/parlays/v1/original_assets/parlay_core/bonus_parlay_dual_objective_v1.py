#!/usr/bin/env python3
"""Research-only bonus / joint-log-growth frontier for singles and parlays.

No real bet sheet is generated from inferred odds. Real-money recommendations
require independently verified prices, posterior predictive draws, and exact
bonus funding/forfeiture terms. This module intentionally stops short of those.
"""

from __future__ import annotations

import argparse
import itertools
import json
from dataclasses import dataclass
from datetime import date
from typing import Iterable

import numpy as np
from scipy.optimize import minimize


@dataclass(frozen=True)
class Leg:
    name: str
    game_id: str
    game_date_chicago: str
    sport: str
    win_probability: float             # Unconditional probability
    push_probability: float
    decimal_odds: float
    production_approved: bool
    quote_time_verified: bool

    def validate(self):
        assert self.game_id and self.name and self.game_date_chicago
        assert 0 <= self.win_probability <= 1
        assert 0 <= self.push_probability <= 1 - self.win_probability
        assert self.decimal_odds > 1


@dataclass(frozen=True)
class Bonus:
    bonus_id: str
    remaining_credited_rollover: float
    exact_expiry_known: bool
    releasable_incremental_value: float | None = None
    deadline_date_chicago: str | None = None  # Date supplied, not exact expiration time


def bonus_deadline_hurdles(bonuses: dict[str, Bonus], *, bankroll: float,
                           as_of_date_chicago: str, priority: tuple[str, ...]):
    """Dates-only pace diagnostic; not a multi-day completion probability.

    Divides by the number of calendar days *until* the deadline date, treating
    the latter as an unknown-time cutoff. No prospective turnover is invented.
    """
    if bankroll <= 0:
        raise ValueError("Bankroll must be positive")
    as_of = date.fromisoformat(as_of_date_chicago)
    out = []
    previous_deadline = as_of
    for bonus_id in priority:
        b = bonuses[bonus_id]
        if not b.deadline_date_chicago:
            raise ValueError(f"Missing confirmed deadline date for {bonus_id}")
        expiry = date.fromisoformat(b.deadline_date_chicago)
        remaining_days = (expiry - as_of).days
        if remaining_days <= 0:
            raise ValueError(f"{bonus_id} deadline is in the past")
        sequential_days = (expiry - previous_deadline).days
        out.append({
            "bonus_id": bonus_id,
            "priority": len(out) + 1,
            "remaining_rollover": b.remaining_credited_rollover,
            "deadline_date_chicago": b.deadline_date_chicago,
            "exact_expiry_time_known": b.exact_expiry_known,
            "days_until_deadline_date": remaining_days,
            "daily_qualifying_credit_from_now": round(b.remaining_credited_rollover / remaining_days, 2),
            "minimum_stake_risk_from_now_per_day": round(b.remaining_credited_rollover / remaining_days, 2),
            "daily_credit_target_as_multiple_of_bankroll": round(
                b.remaining_credited_rollover / remaining_days / bankroll, 4),
            "daily_stake_if_even_odds_50pct_true_prob_neg110": round(
                b.remaining_credited_rollover / remaining_days / ((1 + 100/110) / 2), 2),
            "days_if_only_started_at_previous_bonus_deadline": sequential_days,
            "daily_credit_if_only_started_then": round(
                b.remaining_credited_rollover / sequential_days, 2) if sequential_days > 0 else None,
        })
        previous_deadline = expiry
    return out


@dataclass(frozen=True)
class Ticket:
    name: str
    leg_names: tuple[str, ...]
    bonus_id: str
    book_decimal_price: float | None  # None means hypothetical product only
    bookmaker_quote_verified: bool
    partial_push_repricing_verified: bool = False


def validate_tickets(legs: dict[str, Leg], tickets: list[Ticket], bonuses: dict[str, Bonus]):
    for leg in legs.values():
        leg.validate()
    if len({leg.game_id for leg in legs.values()}) != len(legs):
        raise ValueError("One canonical eligible selection per physical game is required")
    for t in tickets:
        if t.bonus_id not in bonuses:
            raise ValueError(f"Unknown assigned bonus for {t.name}")
        selected = [legs[x] for x in t.leg_names]
        if not selected:
            raise ValueError("Ticket has no legs")
        if len(set(x.game_id for x in selected)) != len(selected):
            raise ValueError("Same-game parlay leg detected")
        if len({x.game_date_chicago for x in selected}) != 1:
            raise ValueError("Parlay spans event dates")
        if t.book_decimal_price is not None and t.book_decimal_price <= 1:
            raise ValueError("Invalid sportsbook payout")


def all_event_states(legs: dict[str, Leg]):
    """Exact marginal win/push/loss enumeration under research independence."""
    keys = list(legs)
    choices = []
    for leg in legs.values():
        choices.append([("W", leg.win_probability),
                        ("P", leg.push_probability),
                        ("L", 1 - leg.win_probability - leg.push_probability)])
    for selected in itertools.product(*choices):
        prob = float(np.prod([x[1] for x in selected]))
        if prob > 0:
            yield dict(zip(keys, [x[0] for x in selected])), prob


def priced_gross(t: Ticket, legs: dict[str, Leg], outcomes: dict[str, str]):
    selected = [legs[x] for x in t.leg_names]
    if any(outcomes[x.name] == "L" for x in selected):
        return 0.0
    active = [x for x in selected if outcomes[x.name] == "W"]
    if not active:
        return 1.0  # complete ticket push; zero qualifying rollover
    if len(active) == len(selected) and t.book_decimal_price is not None:
        return t.book_decimal_price
    # Product repricing is hypothetical unless a genuine push repricing is
    # independently verified. Its status remains blocked for live use.
    return float(np.prod([x.decimal_odds for x in active]))


def real_quote_qualified(t: Ticket, legs: dict[str, Leg]):
    selected = [legs[x] for x in t.leg_names]
    if not all(x.production_approved and x.quote_time_verified for x in selected):
        return False
    if not t.bookmaker_quote_verified or t.book_decimal_price is None:
        return False
    if len(selected) > 1 and any(x.push_probability > 0 for x in selected):
        return t.partial_push_repricing_verified
    return True


def compile_states(legs: dict[str, Leg], tickets: list[Ticket], bonuses: dict[str, Bonus]):
    names = [x.bonus_id for x in bonuses.values()]
    state_probs, returns, credits = [], [], []
    for outcome, p in all_event_states(legs):
        state_probs.append(p)
        returns.append([])
        credits.append([])
        for t in tickets:
            gross = priced_gross(t, legs, outcome)
            net = gross - 1
            returns[-1].append(net)
            credit = 0 if gross == 1 else 1 if gross == 0 else min(1, net)
            credits[-1].append(credit)
    return np.asarray(state_probs), np.asarray(returns), np.asarray(credits), names


def summarize_tickets(legs: dict[str, Leg], tickets: list[Ticket], bonuses: dict[str, Bonus]):
    validate_tickets(legs, tickets, bonuses)
    probs, returns, credits, _ = compile_states(legs, tickets, bonuses)
    out = []
    for k, t in enumerate(tickets):
        ev = float(probs @ returns[:, k])
        credit = float(probs @ credits[:, k])
        # Univariate log optimum even with pushes, numerically bounded.
        profit = returns[:, k]
        if ev <= 0:
            fraction = 0.0
        else:
            sol = minimize(lambda x: -float(probs @ np.log1p(x[0] * profit)),
                           [0.01], bounds=[(0, 0.999999)], method="SLSQP",
                           options={"ftol": 1e-14, "maxiter": 200})
            if not sol.success:
                raise RuntimeError(f"Standalone optimization failed for {t.name}: {sol.message}")
            fraction = float(sol.x[0])
        max_log = float(probs @ np.log1p(fraction * profit))
        out.append({
            "ticket": t.name, "type": "parlay" if len(t.leg_names) > 1 else "single",
            "legs": list(t.leg_names), "bonus_assigned": t.bonus_id,
            "real_quote_qualified": real_quote_qualified(t, legs),
            "model_unit_ev": round(ev, 6),
            "credit_per_dollar_risked": round(credit, 6),
            "standalone_full_kelly_fraction": round(fraction, 6),
            "standalone_growth_log": round(max_log, 8),
            "expected_rollover_per_dollar_bankroll_at_full_kelly": round(fraction * credit, 6),
            "adjusted_joint_kelly": None,
            "reason_sizing_blocked": "No verified joint posterior and not all offered prices verified",
        })
    return out


def optimize_frontier(legs: dict[str, Leg], tickets: list[Ticket], bonuses: dict[str, Bonus],
                      *, bankroll: float, credit_target_by_bonus: dict[str, float] | None = None):
    """Optimize log wealth subject to optional per-bonus EXPECTED credit targets.

    This is a one-slate diagnostic, NOT a substitute for the multi-day bonus
    completion probability or a portfolio posterior.
    """
    validate_tickets(legs, tickets, bonuses)
    probs, returns, credits, _ = compile_states(legs, tickets, bonuses)
    n = len(tickets)
    targets = credit_target_by_bonus or {}
    a = np.asarray(probs @ credits) * bankroll
    constraints = [{"type": "ineq", "fun": lambda f: 0.999 - f.sum()}]
    for bonus_id, target in targets.items():
        if bonus_id not in bonuses:
            raise ValueError("Unknown target bonus")
        cols = [i for i, x in enumerate(tickets) if x.bonus_id == bonus_id]
        if not cols:
            raise ValueError("Bonus has no candidate tickets")
        credit_vec = np.zeros(n)
        credit_vec[cols] = a[cols]
        constraints.append({"type": "ineq", "fun": lambda f, v=credit_vec, req=target: float(f @ v - req)})

    def negative_log_growth(f):
        wealth_rel = 1 + returns @ f
        if np.any(wealth_rel <= 0):
            return 1e10
        return -float(probs @ np.log(wealth_rel))

    sol = minimize(negative_log_growth, np.full(n, min(0.003, 0.5 / n)),
                   method="SLSQP", bounds=[(0.0, 0.999) for _ in range(n)],
                   constraints=constraints, options={"maxiter": 2000, "ftol": 1e-12})
    if not sol.success:
        return {"status": "INFEASIBLE_OR_NUMERICAL_ERROR", "message": sol.message}
    f = sol.x
    dollar_credit = credits @ (f * bankroll)
    expected_credit = {}
    completion_p = {}
    completion_by_state = {}
    release_ev = {}
    for bonus_id, b in bonuses.items():
        idx = [i for i, t in enumerate(tickets) if t.bonus_id == bonus_id]
        amount_by_state = dollar_credit if len(idx) == n else credits[:, idx] @ (f[idx] * bankroll)
        expected_credit[bonus_id] = round(float(probs @ amount_by_state), 2)
        completed = amount_by_state >= b.remaining_credited_rollover
        completion_by_state[bonus_id] = completed
        completion_p[bonus_id] = round(float(probs @ completed), 6)
        release_ev[bonus_id] = None if b.releasable_incremental_value is None else round(
            b.releasable_incremental_value * float(probs @ completed), 2)
    if all(b.releasable_incremental_value is not None for b in bonuses.values()):
        terminal_wealth = 1 + returns @ f
        for bonus_id, b in bonuses.items():
            terminal_wealth = terminal_wealth + completion_by_state[bonus_id] * (
                b.releasable_incremental_value / bankroll)
        bonus_inclusive_log = round(float(probs @ np.log(terminal_wealth)), 9)
    else:
        bonus_inclusive_log = None
    return {
        "status": "HYPOTHETICAL_POINT_PROBABILITY_RESEARCH_ONLY",
        "expected_log_growth": round(-float(sol.fun), 9),
        "bankroll": bankroll,
        "fractions": {t.name: round(float(v), 6) for t, v in zip(tickets, f) if v > 1e-7},
        "expected_rollover_by_bonus": expected_credit,
        "one_slate_completion_probability_by_bonus": completion_p,
        "expected_incremental_bonus_release_by_bonus": release_ev,
        "expected_log_growth_including_bonus_if_values_verified": bonus_inclusive_log,
        "joint_adjusted_kelly_status": "SIZING BLOCKED: posterior and bonus wealth-at-risk mapping unverified",
    }


def example():
    # Entirely hypothetical same-date outcomes and product-priced parlays.
    # Names deliberately synthetic so they cannot be mistaken for live lines.
    date = "2026-11-10"
    source = [
        Leg("Demo A", "demo-game-a", date, "NFL", .55, 0, 1 + 100 / 110, True, False),
        Leg("Demo B", "demo-game-b", date, "NBA", .56, 0, 1 + 100 / 110, True, False),
        Leg("Demo C", "demo-game-c", date, "NHL", .54, 0, 1 + 100 / 110, True, False),
    ]
    legs = {x.name: x for x in source}
    # User-confirmed Nov 10 state. The expiry *dates* are confirmed, but the
    # precise cut-off hour and economic bonus release amount remain unknown.
    bonuses = {"B1": Bonus("B1", 16000.0, False, None, "2026-11-18"),
               "B2": Bonus("B2", 2750.0, False, None, "2026-11-24")}
    tickets = []
    for combo_len in (1, 2, 3):
        for combo in itertools.combinations(legs, combo_len):
            tickets.append(Ticket(" + ".join(combo), combo, "B1", None, False))
    individual = summarize_tickets(legs, tickets, bonuses)
    growth_optimal = optimize_frontier(legs, tickets, bonuses, bankroll=1000)
    target = optimize_frontier(legs, tickets, bonuses, bankroll=1000,
                               credit_target_by_bonus={"B1": 400.0})
    return {
        "label": "SYNTHETIC DEMONSTRATION, NOT NOVEMBER 10 BOVADA PRICES",
        "source_terms": "Nov 10 confirmed remaining rollover, dates, and bankroll; exact expiration hours and releasable amounts unknown",
        "as_of_date_chicago": "2026-11-10",
        "current_bankroll": 1000,
        "bonus_priority": ["B1", "B2"],
        "deadline_hurdles": bonus_deadline_hurdles(
            bonuses, bankroll=1000, as_of_date_chicago="2026-11-10", priority=("B1", "B2")),
        "research_independence_baseline": True,
        "tickets_ranked_by_standalone_log_growth": sorted(individual, key=lambda v: -v["standalone_growth_log"]),
        "tickets_ranked_by_credit_at_standalone_full_kelly": sorted(individual, key=lambda v: -v["expected_rollover_per_dollar_bankroll_at_full_kelly"]),
        "no_credit_target": growth_optimal,
        "illustrative_min_400_expected_B1_credit": target,
        "real_production_wager_recommendations": [],
    }


def _self_test():
    x = example()
    assert len(x["tickets_ranked_by_standalone_log_growth"]) == 7
    assert all(not t["real_quote_qualified"] for t in x["tickets_ranked_by_standalone_log_growth"])
    assert x["no_credit_target"]["status"] == "HYPOTHETICAL_POINT_PROBABILITY_RESEARCH_ONLY"
    assert x["illustrative_min_400_expected_B1_credit"]["status"] == "HYPOTHETICAL_POINT_PROBABILITY_RESEARCH_ONLY"
    assert x["illustrative_min_400_expected_B1_credit"]["expected_rollover_by_bonus"]["B1"] >= 400 - 0.01
    assert x["deadline_hurdles"][0]["daily_qualifying_credit_from_now"] == 2000
    assert x["deadline_hurdles"][1]["daily_qualifying_credit_from_now"] == 196.43
    assert x["deadline_hurdles"][1]["daily_credit_if_only_started_then"] == 458.33

    singles = {r["ticket"]: r for r in x["tickets_ranked_by_standalone_log_growth"]}
    assert abs(singles["Demo A"]["credit_per_dollar_risked"] - 0.95) < 1e-6
    assert abs(singles["Demo A + Demo B"]["credit_per_dollar_risked"] - 1) < 1e-6
    # Bonus reward-point multipliers are not applied to deposit-bonus rollover.
    assert x["no_credit_target"]["expected_incremental_bonus_release_by_bonus"]["B1"] is None
    assert x["no_credit_target"]["expected_log_growth_including_bonus_if_values_verified"] is None

    date = "2026-11-10"
    a = Leg("A", "id1", date, "NFL", .55, 0, 2, True, True)
    b = Leg("B", "id1", date, "NFL", .55, 0, 2, True, True)
    bonus = {"B": Bonus("B", 1, True)}
    try:
        validate_tickets({"A": a, "B": b}, [Ticket("bad", ("A", "B"), "B", None, False)], bonus)
    except ValueError:
        pass
    else:
        raise AssertionError("Repeated physical game was not rejected")
    c = Leg("C", "id2", "2026-11-11", "NFL", .55, 0, 2, True, True)
    try:
        validate_tickets({"A": a, "C": c}, [Ticket("bad date", ("A", "C"), "B", None, False)], bonus)
    except ValueError:
        pass
    else:
        raise AssertionError("Cross-date parlay was not rejected")

    with_bonus = {"B": Bonus("B", 5, True, 25)}
    valid_single = Ticket("single", ("A",), "B", a.decimal_odds, True)
    v = optimize_frontier({"A": a}, [valid_single], with_bonus, bankroll=100)
    assert v["status"] == "HYPOTHETICAL_POINT_PROBABILITY_RESEARCH_ONLY"
    assert v["expected_incremental_bonus_release_by_bonus"]["B"] is not None
    assert v["expected_log_growth_including_bonus_if_values_verified"] is not None
    print("self-test passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        _self_test()
    else:
        print(json.dumps(example(), indent=2))
