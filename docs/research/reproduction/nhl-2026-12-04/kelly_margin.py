"""Check nested home margin probabilities in the fixed historical archive."""
from fractions import Fraction
from math import fsum, isfinite
from pathlib import Path
import sys

from kelly_contract_check import CONTRACTS, HERE, ROLES, local, records, table, verified, write_once

PLAN = "4bb980569c04ce48d97e5700694d2f36f523ae5bfb45f99d5f04ec4c1ed66316"
SOURCES = ("market_fair", "anchor", "prior", "update")
CELLS = ("loss", "one", "multi")


def fair(first, other):
    def implied(raw):
        q = 100 if raw == "EVEN" else int(raw)
        assert abs(q) >= 100
        return Fraction(-q, 100-q) if q < 0 else Fraction(100, 100+q)
    x, y = implied(first), implied(other)
    return float(x/(x+y))


def vector(win, cover):
    if win in (None, "") or cover in (None, ""):
        return "missing", None
    try:
        w, c = float(win), float(cover)
    except (ValueError, TypeError, OverflowError):
        return "invalid", None
    if not all(isfinite(x) and 0 <= x <= 1 for x in (w,c)):
        return "invalid", None
    if c > w:
        return "inverted", None
    return "valid", (1-w, w-c, c, (1-w)*c)


def matched(root):
    local(HERE/"../../decisions/2026-12-30-nhl-kelly-dependence-results.md", PLAN)
    games = verified(root)
    rows = records(local(HERE/"anchor_market_pairs.csv", CONTRACTS))
    lookup = {(r["game_id"], r["market"]):r for r in rows}
    assert len(lookup) == len(rows) == 326
    result = []
    for r, scores in games:
        if not {"ML","PL"} <= scores.keys():
            continue
        ml, pl = (lookup[r["game_id"], k] for k in ("ML","PL"))
        for x in (ml,pl):
            assert float(x["market_fair"]) == fair(x["american"], x["other_american"])
        cell = scores["ML"] + scores["PL"]
        result.append(dict(game=r["game_id"], season=r["season"], week=r["week"], cell=cell,
                           **{k:vector(ml.get(k),pl.get(k)) for k in SOURCES}))
    assert [sum(g["season"] == s for g in result) for s in ROLES] == [41,54]
    return result


def summarize(games, season, source, omitted=""):
    group = [g for g in games if g["season"] == season and g["week"] != omitted]
    assert all(g["week"] and g["cell"] in (0,1,2) for g in group)
    assert len(group) == len({g["game"] for g in group})
    use = [(g["cell"],g[source][1]) for g in group if g[source][0] == "valid"]
    n = len(use)
    row = dict(season=season, role=ROLES[season][0], source=source, omitted=omitted,
               games=len(group), valid=n, weeks=len({g["week"] for g in group}))
    for state in ("invalid","missing","inverted"):
        row[state] = sum(g[source][0] == state for g in group)
    assert n + sum(row[k] for k in ("invalid","missing","inverted")) == len(group)
    for i,name in enumerate(CELLS):
        count = sum(c == i for c,_ in use)
        total = fsum(v[i] for _,v in use)
        row[name+"_count"] = count
        row[name+"_actual"] = count/n if n else None
        row[name+"_expected"] = total/n if n else None
        row[name+"_gap_pp"] = 100*(total-count)/n if n else None
    row["impossible_independent"] = fsum(v[3] for _,v in use)/n if n else None
    if n:
        assert abs(sum(row[k+"_gap_pp"] for k in CELLS)) < 1e-10
    return row


def reports(games):
    assert all(g["season"] in ROLES and g["week"] for g in games)
    summary, cuts = [], []
    for season in ROLES:
        weeks = sorted({g["week"] for g in games if g["season"] == season})
        for source in SOURCES:
            base = summarize(games,season,source)
            subset = [summarize(games,season,source,w) for w in weeks]
            assert sum(base["games"]-r["games"] for r in subset) == base["games"]
            for field in ("loss_gap_pp","one_gap_pp","multi_gap_pp","impossible_independent"):
                values = [r[field] for r in subset if r[field] is not None]
                base[field+"_min"] = min(values,default=None)
                base[field+"_max"] = max(values,default=None)
            summary.append(base)
            cuts.extend(subset)
    return {"kelly_margin":table(summary),"kelly_margin_weeks":table(cuts)}


if __name__ == "__main__":
    assert len(sys.argv) == 2 or (len(sys.argv) == 3 and sys.argv[2] == "--save")
    for name,body in reports(matched(Path(sys.argv[1]))).items():
        print(name,len(body.splitlines())-1)
        if len(sys.argv) == 3:
            write_once(name,body)
