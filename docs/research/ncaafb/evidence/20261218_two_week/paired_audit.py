"""Paired descriptive audit. Run with Python 3, NumPy and SciPy from any directory."""
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
PIN = "a20009fcc24db689afa4018001fa4bf7db4138d2d2f9963ebfccd8f64ed90572"


def implied(price):
    if not np.isfinite(price) or abs(price) < 100:
        raise ValueError("invalid American price")
    return 100 / (100 + price) if price > 0 else price / (price - 100)


def grade(row):
    a, push, h = (float(row[k]) for k in ("p_away", "p_push", "p_home"))
    if not (0 < a < 1 and 0 < h < 1 and 0 <= push < 1 and abs(a + h + push - 1) < 1e-10):
        raise ValueError("invalid probability vector")
    line = float(row["line"])
    margin = float(row["away_margin"])
    if not margin.is_integer() or not (line * 2).is_integer():
        raise ValueError("invalid score or line")
    if (not line.is_integer() and push != 0) or (line.is_integer() and push == 0):
        raise ValueError("push mass inconsistent with line")
    x, y = implied(float(row["away_odds"])), implied(float(row["home_odds"]))
    edge = margin + line
    if edge == 0:
        return None
    return float(edge > 0), x / (x + y), a / (a + h)


def summarize(rows):
    decisions = [d for r in rows if (d := grade(r)) is not None]
    z = np.array(decisions)
    n = len(z)
    y, p = z[:, :1], z[:, 1:]
    stats = dict(games=len(rows), pushes=len(rows)-n, decisive=n,
                 away_covers=int(y.sum()), mean_probability=p.mean(0).tolist(),
                 shadow_higher=int((p[:, 1] > p[:, 0]).sum()),
                 mean_abs_probability_shift=float(np.mean(abs(p[:, 1]-p[:, 0]))))
    weeks = np.array([int(r["week"]) for r in rows if grade(r) is not None])
    stats.update(loss_stats(weeks, (p-y)**2, -np.log(np.where(y, p, 1-p))))
    return stats


def anchor(line, fair, shift=0.0):
    """Frozen V0 normal cell weights. Solve for the paired decisive away price."""
    from math import ceil, erfc, sqrt
    from scipy.optimize import brentq

    def probabilities(center):
        def cdf(bound):
            return erfc((center - bound) / (15.803 * sqrt(2))) / 2
        threshold = -line
        below = cdf(ceil(threshold) - .5)
        through = cdf(threshold + .5) if threshold.is_integer() else below
        mass = np.array([1-through, through-below, below])
        for m, multiple in ((-3, 3.091), (3, 3.091), (-7, 2.853), (7, 2.853)):
            slot = 0 if m > threshold else 1 if m == threshold else 2
            mass[slot] += (multiple-1) * (cdf(m+.5)-cdf(m-.5))
        return mass / mass.sum()

    def residual(center):
        away, _, home = probabilities(center)
        return away / (away+home) - fair

    return probabilities(brentq(residual, -line-100, -line+100, xtol=1e-11) + shift)


def three_way(rows):
    forecasts, outcomes, weeks = [], [], []
    for row in rows:
        grade(row)
        line = float(row['line'])
        edge = float(row['away_margin']) + line
        x, y = implied(float(row['away_odds'])), implied(float(row['home_odds']))
        forecasts.append([anchor(line, x/(x+y)), [float(row[k]) for k in ('p_away','p_push','p_home')]])
        outcomes.append([edge > 0, edge == 0, edge < 0])
        weeks.append(int(row['week']))
    p = np.array(forecasts)
    actual = np.array(outcomes)[:, None, :]
    return np.array(weeks), p, actual


def multistats(weeks, p, actual):
    brier = ((p-actual)**2).sum(axis=2)
    logloss = -np.log((p*actual).sum(axis=2))
    return dict(games=len(weeks), observed_pushes=int(actual[:,0,1].sum()),
                expected_pushes=p[:,:,1].sum(axis=0).tolist(),
                **loss_stats(weeks, brier, logloss))


def loss_stats(weeks, brier, logloss):
    n = len(weeks)
    stats = {}
    rng = np.random.default_rng(20261218)
    indices = np.hstack([rng.choice(np.where(weeks == w)[0], (20000, int((weeks == w).sum())))
                         for w in np.unique(weeks)])
    for name, loss in (("brier", brier), ("log_loss", logloss)):
        gain = loss[:, 0] - loss[:, 1]
        full = gain.mean()
        loo = (gain.sum()-gain)/(n-1)
        stats[name] = dict(market=float(loss[:, 0].mean()), shadow=float(loss[:, 1].mean()),
                           market_minus_shadow=float(full),
                           paired_percentiles=np.quantile(gain[indices].mean(1), [.025, .975]).tolist(),
                           delete_one_range=[float(loo.min()), float(loo.max())])
    return stats


def report(raw):
    if hashlib.sha256(raw).hexdigest() != PIN:
        raise ValueError("unrecognized paired cohort")
    rows = list(csv.DictReader(raw.decode().splitlines()))
    if len(rows) != 111 or len({r["game_id"] for r in rows}) != 111:
        raise ValueError("physical game duplication")
    groups = {"week12": rows[:61], "week13": rows[61:], "both": rows}
    for status in ("TBD", "scheduled"):
        groups["week13_"+status] = [r for r in rows if r["schedule_flag"] == status]
    for label, integer in [("whole", True), ("half", False)]:
        groups[label] = [r for r in rows if float(r["line"]).is_integer() == integer]
    result = {label: summarize(group) for label, group in groups.items()}
    weeks, p, actual = three_way(rows)
    for label, mask in [('week12', weeks == 12), ('week13', weeks == 13), ('both', weeks > 0)]:
        result[label + '_three_way'] = multistats(weeks[mask], p[mask], actual[mask])
    return result


if __name__ == "__main__":
    print(json.dumps(report((ROOT / "paired.csv").read_bytes()), indent=2, allow_nan=False))
