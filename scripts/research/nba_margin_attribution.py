"""Paired historical attribution for the two original frozen NBA archives."""
import itertools
import io
import json
import zipfile
from collections import defaultdict
from itertools import groupby
import numpy as np
import nba_same_day_paired_audit as base


def read(path, sha, root):
    with zipfile.ZipFile(io.BytesIO(base.pinned(path.read_bytes(), sha))) as z:
        code = z.read(root + "scoring_core.py").decode()
        config = json.loads(base.pinned(z.read(root + "data/v27_coefficients.json"), base.CONFIG))
        games = base.rows(z.read(root + "data/history.csv"))
    games = sorted((g for g in games if g["date"] <= "2026-06-13"),
                   key=lambda g: (g["date"], g["game_key"]))
    base.check(len(games) == len({g["game_key"] for g in games}))
    return code, config, games


def replay(engine, games):
    init, _, update = base.blocks(engine[0])
    env = base.state(init, engine[1])
    result = {}
    last = None
    for dt, group in groupby(games, key=lambda g:g["date"]):
        day = list(group)
        date = base.DATE(dt)
        if day[0]["season"] in base.SEASONS and 0 < (date-last).days <= 7:
            base.check(env["season"] == day[0]["season"])
            for g in day:
                f = env["makefeature"](g["home"], g["away"], date)
                result[g["game_key"]] = (env["predict"]("spread_structural", f), f)
        env["bydate"] = {dt:day}
        exec(update, env)
        last = date
    return result


def allocate(error, change):
    values = np.zeros(3)
    for perm in itertools.permutations(range(3)):
        e = error
        for j in perm:
            values[j] += abs(e+change[j])-abs(e)
            e += change[j]
    return values/6


def run(r3, r4):
    left = read(r3, base.R3, "nba_authoritative_r3/")
    right = read(r4, base.R4, "nba_previous_production_r4/production/")
    def identity(g):
        return tuple(g[k] for k in ("game_key", "date", "season", "away", "home"))
    base.check(list(map(identity,left[2])) == list(map(identity,right[2])))
    def margin(g):
        return float(g["home_score"]) - float(g["away_score"])
    def scores(g):
        return float(g["home_score"]),float(g["away_score"])
    conflicts = [g for g,h in zip(left[2],right[2]) if scores(g)!=scores(h)]
    base.check(not any(g["season"] in base.SEASONS for g in conflicts))
    aa, ab, ba, bb = [replay(engine, h[2]) for engine in (left,right)
                      for h in (left,right)]
    base.check(aa.keys()==ab.keys()==ba.keys()==bb.keys())
    weights = right[1]["models"]["spread_structural"]["features"]
    schedule = {"b2b_diff_home","three4_diff_home","four6_diff_home"}
    expected = [(1319,11.066108,11.315867),(1313,11.409894,11.562710)]
    out = dict(history_rows=len(left[2]),history_score_conflicts=len(conflicts))
    for ss,(n,ma,mb) in zip(base.SEASONS,expected):
        weeks = defaultdict(list)
        control = changed_a = changed_b = skipped = 0
        for g in right[2]:
            if g["season"] != ss:
                continue
            k = g["game_key"]
            if k not in aa:
                skipped += 1
                continue
            a, b = aa[k][0], bb[k][0]
            changed_a += int(a!=ab[k][0])
            changed_b += int(b!=ba[k][0])
            fa, fb = ab[k][1], bb[k][1]
            diff = np.zeros(3)
            for w in weights:
                name = w["Feature"]
                j = 0 if name in schedule else 1 if name=="ewma_margin_diff_home" else 2
                diff[j] += (fa[name]-fb[name])*w["Coefficient_Standardized"]/w["Scaler_Scale"]
            base.check(abs(b+diff.sum()-ab[k][0]) < 1e-10)
            target = margin(g)
            components = allocate(b-target,diff)
            if all(fb[key]==0 for key in schedule):
                control += 1
                base.check(components[0]==0)
            history = abs(a-target)-abs(ab[k][0]-target)
            delta = abs(a-target)-abs(b-target)
            base.check(abs(delta-components.sum()-history)<1e-10)
            date = base.DATE(g["date"])
            weeks[date-base.datetime.timedelta(days=date.weekday())].append(
                [abs(a-target),abs(b-target),delta,*components,history])
        size = np.array([len(v) for v in weeks.values()])
        sums = np.array([np.sum(v,axis=0) for v in weeks.values()])
        mean = sums.sum(axis=0)/size.sum()
        base.check(size.sum()==n and skipped==2)
        base.check(abs(mean[0]-ma)<1e-6 and abs(mean[1]-mb)<1e-6)
        draws=np.random.default_rng(2911).integers(0,len(size),(3000,len(size)))
        boot=sums[draws].sum(axis=1)/size[draws].sum(axis=1)[:,None]
        ci=np.quantile(boot,[.025,.975],axis=0)
        out[ss]=dict(n=n,weeks=len(size),excluded=skipped,negative_control=control,
                     swapped_history_changed=[changed_a,changed_b],estimates={
            label:[float(mean[i]),*ci[:,i].tolist()] for i,label in enumerate(
            ["R3","R4","delta","schedule","ewma","remaining","history"])})
    return out
