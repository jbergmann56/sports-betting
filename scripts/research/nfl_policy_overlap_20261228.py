"""Read the October 28 archive without executing its code or opening any account data."""
import hashlib
import io
import json
import zipfile

import numpy as np
import pandas as pd

PIN = "6db100c8a33a88803edae171a3883ca082625770e418f1f10ef52d9cddd1cf88"
VERSIONS = ["Champion replay", "Nested slope policy"]
KEY = ["game_id", "market", "selection", "line", "odds"]


def check(ok):
    if not ok:
        raise ValueError("policy evidence mismatch")


def build(path):
    raw = path.read_bytes()
    check(hashlib.sha256(raw).hexdigest() == PIN)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        def table(name, fields):
            return pd.read_csv(io.BytesIO(z.read(name + ".csv")), usecols=fields)
        check(hashlib.sha256(z.read("data/policies.csv")).hexdigest() ==
              json.loads(z.read("INPUT_AUTHORITY.json"))["source_policy_sha256"])
        pred = table("results/predictions", KEY + [
            "season","week","version","train_max","residual_train_max","actual_push",
            "source_decisive_p","coherent_decisive_p","source_brier","coherent_brier"])
        sides = table("data/sides", KEY + ["feature_cutoff_week","lineage","sign","season","week"])
        games = table("data/games", ["game_id","season","week","gameday","home_team",
                                    "away_team","home_score","away_score"])
        policy = table("data/policies", ["game_id","market","sign","version","odds","p","bet","scope"])
    p = pred[pred.season.between(2023, 2025)].copy()
    check(len(p)==254 and not p.duplicated(["version"]+KEY[:-1]).any())
    check((p.train_max < p.season).all() and (p.residual_train_max < p.season).all())
    check(p.line.isna().eq(p.market.eq("Moneyline")).all() and p.odds.notna().all())
    # Missing lines on moneylines are structural. Pandas matches null to null.
    r = p.merge(sides, on=KEY+["season","week"], validate="many_to_one")
    r = r.merge(games, on=["game_id","season","week"], validate="many_to_one")
    policy = policy[policy.bet]
    r = r.merge(policy, on=["game_id","version","market","sign","odds"], validate="one_to_one")
    check(len(r)==len(p) and r.scope.eq("primary2018").all() and r.lineage.eq("reconstructed").all())
    check(np.allclose(r.p,r.source_decisive_p,atol=1e-12,rtol=0))
    check((r.feature_cutoff_week==r.week-1).all())
    check(r.market.isin(["Moneyline","Total","Spread"]).all() and r.sign.isin([-1,1]).all())
    check(r.selection.eq(np.where(r.market=="Total",np.where(r.sign==1,"Over","Under"),
                                 np.where(r.sign==1,r.home_team,r.away_team))).all())
    diff = r.sign*(r.home_score-r.away_score)
    signed = np.where(r.market=="Total",r.sign*(r.home_score+r.away_score-r.line),
                      np.where(r.market=="Spread",diff+r.line,diff))
    check(np.isfinite(signed).all() and r.actual_push.eq(signed==0).all())
    r["win"] = (signed>0).astype(int)
    for name in ["source","coherent"]:
        prob = r[name+"_decisive_p"]
        loss = r[name+"_brier"]
        check(prob.between(0,1).all() and loss.isna().eq(signed==0).all())
        check(np.allclose(loss[signed!=0], ((prob-r.win)**2)[signed!=0],atol=1e-12,rtol=0))
    return r


def summarize(g):
    d = g[g.actual_push==0].copy()
    d["delta"] = d.coherent_brier - d.source_brier
    w = d.groupby(["season","week"]).delta.agg(["sum","size"]).to_numpy()
    draws = np.random.default_rng(2911).integers(len(w),size=(10000,len(w)))
    samples = w[draws].sum(axis=1)
    return dict(games=g.game_id.nunique(), n=len(g), decisive=len(d), weeks=len(w),
                wins=int(d.win.sum()), rate=float(d.win.mean()),
                bias=[float((d[k+"_decisive_p"]-d.win).mean()) for k in ("source","coherent")],
                source=float(d.source_brier.mean()), coherent=float(d.coherent_brier.mean()),
                delta=float(d.delta.mean()), ci=np.quantile(samples[:,0]/samples[:,1],[.025,.975]).tolist())


def compare(r):
    out = dict(first=r.gameday.min(),last=r.gameday.max(),unique_games=r.game_id.nunique())
    for yr in [2023,2024,2025,None]:
        groups = [r[r.version.eq(v) & (r.season.eq(yr) if yr else True)] for v in VERSIONS]
        counts = []
        for k in range(1,len(KEY)+1):
            left,right = [g[KEY[:k]].drop_duplicates() for g in groups]
            counts.append(len(left.merge(right,validate="one_to_one")))
        matched = groups[0].merge(groups[1],on=KEY,validate="one_to_one")
        check(matched.win_x.eq(matched.win_y).all() and matched.actual_push_x.eq(matched.actual_push_y).all())
        counts.append(int(matched.feature_cutoff_week_x.eq(matched.feature_cutoff_week_y).sum()))
        out[str(yr or "all")] = dict(overlap=counts, **{v:summarize(g) for v,g in zip(VERSIONS,groups,strict=True)})
    return out
