"""Physical-score scenarios and explicit synthetic exposure for NFL research.

Identities preserve alignment; they do not authenticate model inputs or accounts.
Multiple games require an explicit independence assumption. No source retrieval,
model fit, account query, allocation or authority change occurs here.
"""
import hashlib
import itertools
import json
import math
from numbers import Real

SCENARIO_SCHEMA = "NFL_PHYSICAL_SCORE_SCENARIOS_V1_RESEARCH_20261204"


def _id(value):
    if not isinstance(value, str) or not value:
        raise ValueError("NONEMPTY_ID_REQUIRED")
    return value


def _number(value):
    if isinstance(value, bool) or not isinstance(value, Real) or not math.isfinite(value):
        raise ValueError("FINITE_NUMBER_REQUIRED")
    return float(value)


def _hash(value):
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(raw.encode()).hexdigest()


def _contract(row, games):
    cid, game = _id(row["contract_id"]), _id(row["game_id"])
    if game not in games:
        raise ValueError("UNKNOWN_CONTRACT_GAME")
    market, side = row["market"], row["side"]
    allowed = {"Spread": ("Home", "Away"), "Moneyline": ("Home", "Away"),
               "Total": ("Over", "Under")}
    if market not in allowed or side not in allowed[market]:
        raise ValueError("UNSUPPORTED_MARKET_SIDE")
    odds = _number(row["odds"])
    if abs(odds) < 100:
        raise ValueError("INVALID_AMERICAN_ODDS")
    line = row.get("line")
    if market == "Moneyline":
        if line is not None:
            raise ValueError("MONEYLINE_LINE_MUST_BE_NONE")
    else:
        line = _number(line)
        if line * 2 != round(line * 2) or (market == "Total" and line < 0):
            raise ValueError("UNSUPPORTED_LINE")
    return dict(contract_id=cid, game_id=game, market=market, side=side,
                line=line, odds=odds)


def _return(score, contract):
    home, away = score
    m, t = home-away, home+away
    market, side = contract["market"], contract["side"]
    if market == "Moneyline":
        value = m if side == "Home" else -m
    elif market == "Spread":
        value = (m if side == "Home" else -m) + contract["line"]
    else:
        value = (t-contract["line"]) * (1 if side == "Over" else -1)
    if value == 0:
        return 0.
    if value < 0:
        return -1.
    odds = contract["odds"]
    return odds/100 if odds > 0 else -100/odds


def build_physical_scenarios(*, run_id, games, contracts, candidate_ids,
                             existing_positions, independent_games=False,
                             max_states=100000):
    """Enumerate keyed joint outcomes from game -> (home, away, probability).

    Repeated physical scores are aggregated, not independent observations.
    Existing positions must explicitly be [] for a zero-exposure experiment;
    None is unknown and rejected. Fractions are synthetic net-bankroll exposure.
    """
    _id(run_id)
    if not isinstance(games, dict) or not games:
        raise ValueError("GAME_DISTRIBUTIONS_REQUIRED")
    if len(games) > 1 and independent_games is not True:
        raise ValueError("CROSS_GAME_DEPENDENCE_UNSPECIFIED")
    if type(max_states) is not int or max_states < 1:
        raise ValueError("INVALID_STATE_LIMIT")
    game_ids = sorted(_id(g) for g in games)
    support = []
    for game in game_ids:
        pooled = {}
        for home, away, probability in games[game]:
            home, away, probability = map(_number, (home, away, probability))
            if min(home, away, probability) < 0 or home != int(home) or away != int(away):
                raise ValueError("INVALID_PHYSICAL_SCORE_OR_MASS")
            pooled.setdefault((int(home), int(away)), []).append(probability)
        states = [(h, a, math.fsum(v)) for (h,a),v in sorted(pooled.items())]
        if not states or not math.isclose(math.fsum(s[2] for s in states), 1., abs_tol=1e-10, rel_tol=0):
            raise ValueError("INVALID_GAME_PROBABILITY_SUM")
        support.append([s for s in states if s[2] > 0])
    state_count = math.prod(len(s) for s in support)
    if state_count > max_states:
        raise ValueError("JOINT_STATE_LIMIT_EXCEEDED")
    definitions = {}
    for row in contracts:
        item = _contract(row, games)
        if item["contract_id"] in definitions:
            raise ValueError("DUPLICATE_CONTRACT_ID")
        definitions[item["contract_id"]] = item
    candidates = list(candidate_ids)
    if not candidates or len(set(candidates)) != len(candidates):
        raise ValueError("NONUNIQUE_CANDIDATE_IDS")
    if any(_id(c) not in definitions for c in candidates):
        raise ValueError("UNKNOWN_CANDIDATE_CONTRACT")
    if not isinstance(existing_positions, list):
        raise ValueError("EXISTING_EXPOSURE_UNKNOWN")
    positions = []
    seen = set()
    for row in existing_positions:
        pid, cid = _id(row["position_id"]), _id(row["contract_id"])
        if pid in seen:
            raise ValueError("DUPLICATE_POSITION_ID")
        seen.add(pid)
        if cid not in definitions:
            raise ValueError("UNKNOWN_EXPOSURE_CONTRACT")
        fraction = _number(row["fraction"])
        if fraction < 0:
            raise ValueError("NEGATIVE_POSITION_FRACTION")
        positions.append(dict(position_id=pid, contract_id=cid, fraction=fraction))
    positions.sort(key=lambda p: p["position_id"])
    probabilities, returns, exposure = {}, {}, {}
    for combination in itertools.product(*support):
        score = {g: s[:2] for g,s in zip(game_ids, combination)}
        sid = _hash({"run_id": run_id, "scores": score})
        if sid in probabilities:
            raise ValueError("DUPLICATE_SCENARIO_ID")
        probabilities[sid] = math.prod(s[2] for s in combination)
        all_returns = {cid: _return(score[c["game_id"]], c) for cid,c in definitions.items()}
        returns[sid] = {cid: all_returns[cid] for cid in candidates}
        exposure[sid] = math.fsum(p["fraction"]*all_returns[p["contract_id"]] for p in positions)
        if 1+exposure[sid] <= 0:
            raise ValueError("NONPOSITIVE_EXISTING_WEALTH")
    inputs = dict(scenario_ids=list(probabilities), contract_ids=candidates,
                  probabilities_by_scenario=probabilities,
                  returns_by_scenario=returns,
                  existing_returns_by_scenario=exposure)
    signature = _hash({
        "run_id": run_id, "game_ids": game_ids, "support": support,
        "contracts": sorted(definitions.values(), key=lambda c: c["contract_id"]),
        "candidate_ids": sorted(candidates), "positions": positions,
        "independent_games": len(games) > 1})
    return {
        "scenario_schema": SCENARIO_SCHEMA,
        "optimizer_inputs": inputs, "scenario_set_sha256": signature,
        "run_id": run_id, "physical_games": len(games),
        "joint_states": state_count, "input_contracts": len(definitions),
        "existing_position_count": len(positions),
        "cross_game_assumption": "INDEPENDENT_GAMES_RESEARCH_ONLY" if len(games)>1 else "SINGLE_GAME",
        "input_identity_authenticated": False, "production_authority": False,
        "wagering_authorized": False, "optimizer_run": False}
