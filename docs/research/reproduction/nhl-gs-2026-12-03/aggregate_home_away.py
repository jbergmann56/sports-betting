"""Research-only GS aggregate home/away-goal probability model, not sportsbook odds.

Inputs: NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv and original V14 daily history.
All fitting uses strictly earlier seasons. No wager EV/ROI or Kelly is produced.
"""
import argparse
import csv
import math
import json
import hashlib
from pathlib import Path
from collections import defaultdict

YEARS = (2022, 2023, 2024, 2025)


def normal_cdf(x, mu, sd):
    return 0.5 * math.erfc(-(x-mu)/(sd*math.sqrt(2)))


def lattice_margin(mu, sd):
    """P(away goals > home goals), P(tie), P(home goals > away goals)."""
    away = normal_cdf(-0.5, mu, sd)
    through = normal_cdf(0.5, mu, sd)
    return away, through-away, 1-through


def load(games, daily):
    valid = set()
    with open(daily, encoding="utf-8-sig", newline="") as stream:
        for r in csv.DictReader(stream):
            if r["phase"] == "regular":
                valid.add((int(r["season_end"]), r["date"]))
    rows = []
    ledger = defaultdict(list)
    with open(games, encoding="utf-8-sig", newline="") as stream:
        for r in csv.DictReader(stream):
            key = (int(r["season_end"]), r["date"])
            if key not in valid:
                continue
            if int(r["is_postseason"]):
                raise ValueError("Unexpected postseason game")
            row = dict(year=key[0], date=key[1],
                       margin=int(r["home_goals"])-int(r["away_goals"]),
                       srs=float(r["model_srs_home_minus_away"]))
            rows.append(row)
            ledger[key].append(row)
    if set(ledger) != valid:
        raise ValueError("Missing slate dates")
    return rows, ledger


def fit(hist, structural):
    xs = [r["srs"] for r in hist]
    ys = [r["margin"] for r in hist]
    n = len(hist)
    avgx = sum(xs)/n
    avgy = sum(ys)/n
    b = (sum((x-avgx)*(y-avgy) for x, y in zip(xs, ys)) /
         (sum((x-avgx)**2 for x in xs)+200)) if structural else 0.
    a = avgy-b*avgx
    var = sum((y-a-b*x)**2 for x, y in zip(xs, ys))/n
    return a, b, max(0.25, var)


def probs(params, slate):
    a, b, var = params
    mu = sum(a+b*r["srs"] for r in slate)
    return lattice_margin(mu, math.sqrt(var*len(slate)))


def score(games, ledger):
    results = []
    for year in YEARS:
        train = [r for r in games if r["year"] < year]
        last = [r for r in train if r["year"] == year-1]
        targets = [r for (yr, _), r in ledger.items() if yr == year]
        if not train or not last or not targets:
            raise ValueError("Missing season")
        models = {"pooled":fit(train, False),
                  "prior_season":fit(last, False),
                  "structural_srs":fit(train, True)}
        data = defaultdict(list)
        for slate in targets:
            margin = sum(r["margin"] for r in slate)
            y = 0 if margin < 0 else 1 if margin == 0 else 2
            for model, parameters in models.items():
                p = probs(parameters, slate)
                if abs(sum(p)-1)>1e-9 or min(p)<0:
                    raise ValueError("Invalid distribution")
                brier = sum((v-(i==y))**2 for i,v in enumerate(p))
                ll = -math.log(max(p[y],1e-12))
                conditional = ((p[2]/(p[0]+p[2])-(y==2))**2 if y!=1 else None)
                data[model].append((brier,ll,conditional))
        metrics = {}
        for model, values in data.items():
            nonpush = [r[2] for r in values if r[2] is not None]
            metrics[model] = dict(
                brier_3way=round(sum(r[0] for r in values)/len(values),6),
                logloss_3way=round(sum(r[1] for r in values)/len(values),6),
                brier_nontie=round(sum(nonpush)/len(nonpush),6))
        results.append(dict(season_end=year,slates=len(targets),
                            ties=sum(sum(r["margin"] for r in s)==0 for s in targets),
                            models=metrics))
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--games",type=Path,required=True)
    parser.add_argument("--gs-days",type=Path,required=True)
    args = parser.parse_args()
    games,ledger = load(args.games,args.gs_days)
    print(json.dumps({
        "games_sha256":hashlib.sha256(args.games.read_bytes()).hexdigest(),
        "slates":len(ledger), "games":len(games),
        "note":"Outcome-only GS aggregate home vs away; no actual bookmaker moneyline or spreads",
        "seasons":score(games,ledger)},indent=2))


if __name__ == "__main__":
    main()
