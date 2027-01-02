"""Separate removing December 19 from recomputing team appearances."""
from math import fsum
from statistics import mean
import ml_team_weights as mw

KEEP = {"2026-12-20", "2026-12-21"}


def restrict(weights, keys):
    if not keys or not keys <= weights.keys():
        raise ValueError("Missing or unknown retained games")
    total = fsum(weights[k] for k in keys)
    return {k: weights[k]/total for k in sorted(keys)}


def compute(rows):
    _, prior = mw.compute(rows)  # Verifies the exact 88-record historical edition.
    baseline = mw.sa.hb.DAY
    panel = {(r["game_id"], r["model"]): r for r in rows}
    games = {k: (r["away"], r["home"]) for (k, m), r in panel.items() if m == baseline}
    kept = {k: pair for k, pair in games.items() if panel[k, baseline]["day"] in KEEP}
    original = mw.weights(games)
    fixed = restrict(original, kept.keys())
    fresh = mw.weights(kept)
    ledger = [dict(game_id=k, day=panel[k, baseline]["day"], away=a, home=h,
                   equal_games=1/len(kept), full_team=original[k],
                   restricted_team=fixed[k], recalculated_team=fresh[k])
              for k, (a, h) in kept.items()]
    result = []
    for p in prior:
        m, metric = p["model"], p["metric"]
        delta = {k: panel[k, m][metric]-panel[k, baseline][metric] for k in kept}
        restricted, recalculated = (fsum(w[k]*delta[k] for k in kept) for w in (fixed, fresh))
        result.append(dict(model=m, metric=metric, games=len(kept),
                           full_team=p["equal_teams"], equal_games=mean(delta.values()),
                           restricted_team=restricted, recalculated_team=recalculated,
                           coverage_shift=restricted-p["equal_teams"],
                           recount_shift=recalculated-restricted))
    return ledger, result


def reproduce(root):
    ledger, result = compute(mw.sa.audit(root)[0])
    mw.sa.write_once("ml_timing_weights", mw.sa.render(ledger))
    mw.sa.write_once("ml_timing_weights_summary", mw.sa.render(result))
