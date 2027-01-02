"""Compare date coverage using only original historical home win probabilities."""
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import sys

from margin_coverage import (HERE, SEASON, CONTRACTS, ROLES, local, records, sample,
                             table, write_once)

PLAN = "19018d52a1b7e331a801e5e58e7bd1881677f56e54007c09307a85cb1ce2f706"
REFERENCE = "845f7f5f8f38ed323eec2af36c5f715c2f8d80146990ea3ac6d58b4029061f6e"
ORIGINAL = "62cb4891bef695b15355da6ba5cd6d1eb697d682a79d5e5b1a041ae5f066e237"
GROUPS = ("full", "covered_dates", "other_dates", "verified")


def moneylines(name, digest):
    rows = [r for r in records(local(HERE/name, digest)) if r["market"] == "ML"]
    games = {r["game_id"]: r for r in rows}
    assert len(games) == len(rows)
    return games


def load_games(root):
    games = sample(root)
    original = moneylines("structural_anchor_games.csv", ORIGINAL)
    scores = moneylines("anchor_season_games.csv", SEASON)
    quotes = moneylines("anchor_market_pairs.csv", CONTRACTS)
    assert len(quotes) == 163 and quotes.keys() <= scores.keys()
    rows = []
    for g in games:
        gid = g["game"]
        a, b = original.pop(gid), scores.pop(gid)
        assert all(a[k] == b[k] for k in ("date", "week", "year", "anchor", "observed"))
        assert a["fit_through"] == ROLES[g["season"]][1] and a["week"] == g["week"]
        assert (g["cell"] > 0) == bool(int(a["observed"]))
        rows.append(dict(game=gid, season=g["season"], date=a["date"], week=a["week"],
                         p=float(a["anchor"]), won=int(a["observed"]), verified=gid in quotes))
    assert not original and not scores
    return rows


def daily(games):
    assert len({g["game"] for g in games}) == len(games)
    groups = defaultdict(list)
    for g in games:
        assert 0 < g["p"] < 1 and g["won"] in (0, 1) and g["date"] and g["week"]
        groups[g["date"]].append(g)
    result = []
    for day, group in sorted(groups.items()):
        week, = {g["week"] for g in group}
        wins = [g["p"] for g in group if g["won"]]
        losses = [g["p"] for g in group if not g["won"]]
        result.append(dict(date=day, week=week, n=len(group), home_wins=len(wins),
                           pairs=len(wins)*len(losses), correct=sum(w > l for w in wins for l in losses),
                           ties=sum(w == l for w in wins for l in losses)))
    return result


def summarize(days):
    used = [d for d in days if d["pairs"]]
    r = {k: sum(d[k] for d in days) for k in ("n", "home_wins", "pairs", "correct", "ties")}
    r.update(dates=len(days), eligible_dates=len(used), excluded_dates=len(days)-len(used),
             games_used=sum(d["n"] for d in used), weeks=len({d["week"] for d in days}),
             weeks_used=len({d["week"] for d in used}))
    r["games_excluded"] = r["n"]-r["games_used"]
    r.update(status="OK" if used else "NO_OPPOSITE_OUTCOMES", pair_score="", date_score="")
    if used:
        def rate(row):
            return Fraction(2*row["correct"]+row["ties"], 2*row["pairs"])
        r.update(pair_score=float(rate(r)), date_score=float(sum(map(rate, used))/len(used)))
    return r


def compute(games):
    dates = {g["date"] for g in games if g["verified"]}
    assert len({g["season"] for g in games}) == 1
    season = games[0]["season"]
    weeks = sorted({g["week"] for g in games})
    groups = [games, [g for g in games if g["date"] in dates],
              [g for g in games if g["date"] not in dates], [g for g in games if g["verified"]]]
    summary, cuts, detail = [], [], []
    for label, subset in zip(GROUPS, groups, strict=True):
        days = daily(subset)
        keys = dict(season=season, sample=label)
        detail.extend({**keys, **d} for d in days)
        row = dict(**keys, **summarize(days))
        others = [dict(**keys, omitted=w, **summarize([d for d in days if d["week"] != w])) for w in weeks]
        for k in ("n", "pairs", "correct", "eligible_dates"):
            assert sum(row[k]-x[k] for x in others) == row[k]
        effective = [x for x in others if x["pairs"] < row["pairs"]]
        assert len(effective) == row["weeks_used"]
        row["empty_effective"] = sum(not x["pairs"] for x in effective)
        for k in ("pair_score", "date_score"):
            vals = [x[k] for x in effective if x["pairs"]]
            row[k+"_min"] = min(vals, default="")
            row[k+"_max"] = max(vals, default="")
        summary.append(row)
        cuts.extend(others)
    for k in ("n", "games_used", "pairs", "correct", "ties", "dates", "eligible_dates"):
        assert summary[0][k] == summary[1][k]+summary[2][k]
    assert summary[1]["dates"] == summary[3]["dates"]
    return summary, cuts, detail


def reports(root):
    local(HERE/"../../decisions/2026-12-31-nhl-ml-date-ranking-results.md", PLAN)
    ref = {r["season"]: r for r in records(local(HERE/"ml_date_ranking.csv", REFERENCE))
           if r["model"] == "anchor" and r["sample"] == "all"}
    games = load_games(root)
    out = [[], [], []]
    for season in ROLES:
        results = compute([g for g in games if g["season"] == season])
        row, old = results[0][-1], ref.pop(season)
        for k in ("n", "dates", "home_wins", "eligible_dates", "games_used", "pairs", "excluded_dates"):
            assert row[k] == int(old[k])
        for k in ("correct", "ties"):
            assert row[k] == int(old["model_"+k])
        for k in ("pair", "date"):
            assert row[k+"_score"] == float(old[k+"_model"])
        for target, data in zip(out, results, strict=True):
            target.extend(data)
    assert not ref
    return {"ml_rank_coverage"+suffix: table(rows) for suffix, rows in
            zip(("", "_weeks", "_days"), out, strict=True)}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    assert len(sys.argv) == 2 or (len(sys.argv) == 3 and sys.argv[2] == "--save")
    for name, body in reports(Path(sys.argv[1])).items():
        print(name, len(body.splitlines())-1)
        if len(sys.argv) == 3:
            write_once(name, body)
