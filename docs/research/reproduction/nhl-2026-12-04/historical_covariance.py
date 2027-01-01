"""Reconcile the within-date Brier component on December 19-21 historical ML."""
import csv
from math import fsum
from statistics import mean

import historical_brier as prior
from historical_brier import DAY, SCORES, pinned, render

PLAN = "e48c27b75e6c56667bd93db53718550b264a4768597698e2615fd53faf215ab0"
ARCHIVE = {"": "b18d2aaa2cf890d55bc73899f2eb7acd2e97d7fb7fd346c6c01d395b78ad276d",
           "_days": "c739805bf91fe6c1e0c26ed7575b38d3cf0d5e323afdca196fdde24d2bb588dd",
           "_cuts": "35699a4f2e32dfa665702d8e4130569c43facbf5d9a2fb57920bd10b57d95d52"}
TERMS = ("forecast_var", "outcome_var", "covariance", "minus_twice_cov", "within")


def components(pairs):
    if not pairs or any(y not in (0, 1) or not 0 < p < 1 for p, y in pairs):
        raise ValueError("Need binary observations and interior probabilities")
    p_bar, y_bar = map(mean, zip(*pairs))
    pv = mean((p-p_bar)**2 for p, _ in pairs)
    yv = mean((y-y_bar)**2 for _, y in pairs)
    cov = mean((p-p_bar)*(y-y_bar) for p, y in pairs)
    return dict(forecast_var=pv, outcome_var=yv, covariance=cov,
                minus_twice_cov=-2*cov, within=pv+yv-2*cov)


def combine(days, mode):
    if not days or mode not in ("game", "date"):
        raise ValueError("Unrecognized weights or no dates")
    weights = [n if mode == "game" else 1 for n, _ in days]
    return {k: fsum(w*r[k] for w, (_, r) in zip(weights, days))/sum(weights) for k in TERMS}


def contrast(model, base):
    if abs(model["outcome_var"]-base["outcome_var"]) > 1e-12:
        raise ValueError("Outcome variance changed")
    delta = {k+"_vs_day0": model[k]-base[k] for k in TERMS}
    assert abs(delta["within_vs_day0"]-delta["forecast_var_vs_day0"]-delta["minus_twice_cov_vs_day0"]) < 1e-12
    return delta


def reports(root):
    pinned("../../decisions/2027-01-01-nhl-historical-brier.md", PLAN)
    replay = prior.reports(root)
    games = prior.prepare(root)
    dates = sorted({g["day"] for g in games})
    assert dates == ["2026-12-19", "2026-12-20", "2026-12-21"]
    assert len({g["game_id"] for g in games}) == len(games) == 22
    daily = {}
    for d in dates:
        group = [g for g in games if g["day"] == d]
        for m in SCORES:
            daily[d, m] = len(group), components([(g[m], g["observed"]) for g in group])
    out = {}
    for suffix, sha in ARCHIVE.items():
        name = "historical_brier"+suffix
        assert replay[name].encode() == pinned(name+".csv", sha)
        rows = []
        for ref in csv.DictReader(replay[name].splitlines()):
            keep = [d for d in dates if d == ref.get("day", d) and d != ref.get("omitted")]
            mode = ref.get("weight", "game")
            row = {k: ref[k] for k in ("day", "weight", "omitted", "model", "games") if k in ref}
            assert sum(daily[d, DAY][0] for d in keep) == int(row["games"])
            model, base = [combine([daily[d, m] for d in keep], mode) for m in (row["model"], DAY)]
            row.update(model)
            row.update(contrast(model, base))
            for key in ("within", "within_vs_day0"):
                assert abs(row[key]-float(ref[key])) < 1e-12
            for key in ("daily_mean_squared_vs_day0", "brier_vs_day0"):
                row[key] = float(ref[key])
            assert abs(row["brier_vs_day0"]-row["daily_mean_squared_vs_day0"]-row["within_vs_day0"]) < 1e-12
            rows.append(row)
        out["historical_covariance"+suffix] = render(rows)
    return out
