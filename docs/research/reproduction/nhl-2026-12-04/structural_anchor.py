"""Post-selection historical model diagnostics. No market tracks, tier discovery or live forecasts."""
import ast
from collections import defaultdict
from datetime import date, timedelta
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
import pandas as pd
from scipy.special import logit
from scipy.stats import norm
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from count_forward import HERE, PINS, calibration, clustered, holm, local, official, records, table
from count_distribution import chronology as history
import gs_count_clock
from league_srs_clock import fit
from structural_calibration import model_check
from track_chronology import audit, ROLES
from workbook_formula_trace import BASE, MASTER, PRED, SEGMENTS, checked

PROTOCOL = "f13aa7541f9a559f0e0f045663a6d4c028cb4f42ae3321b07388bf4d788fe93b"
MODEL = "e051d1665616c51e038a73cdc8a38f7c37c976bb4b73f3c8ab5d5aea71f90bfa"
RAW = "79ddbe13affd746bb33044494258bcd51a80018c38f933072cca6338daa260e8"
FIELDS = {"ML":("base_home_probability","prior_home_rate"),
          "PL":("base_home_minus1_5","prior_home_minus1_5_rate"),
          "OU":("base_over6_5","prior_over6_5_rate")}
MODELS = ("structural","anchor","rate")
SIZES = {2024:1400,2025:1398}


def refit(z, master):
    """Only reviewed functions from the exact original validated source. No model deserialization."""
    model = z.read("nhl_validation/model_nhl.py")
    raw = z.read("nhl_validation/data/raw/modern_nhl_schedule.json")
    assert sha256(model).hexdigest()==MODEL and sha256(raw).hexdigest()==RAW
    raw = json.loads(raw)
    sources = [(model,{"prior_stats","features","prob_dist"}),
               (checked(z,"nhl_validation/segment_nhl.py"),{"warmup_2020","base_history"})]
    scope = dict(np=np,pd=pd,norm=norm,logit=logit,make_pipeline=make_pipeline,
                 StandardScaler=StandardScaler,LogisticRegression=LogisticRegression,Ridge=Ridge)
    for body,names in sources:
        defs = [n for n in ast.parse(body).body if isinstance(n,ast.FunctionDef) and n.name in names]
        assert len(defs)==len(names) and {n.name for n in defs}==names
        exec(compile(ast.Module(body=defs,type_ignores=[]),"<pinned NHL functions>","exec"),scope)
    d = pd.concat([scope["warmup_2020"](raw),master],ignore_index=True)
    d = d.sort_values(["date","game_id"]).reset_index(drop=True)
    assert d.game_id.is_unique and (d.home_goals!=d.away_goals).all()
    for s in ("away","home"):
        last = d[s+"_history_through"]
        assert (last.isna()|(last<d.date)).all()
    x = scope["features"](d,scope["prior_stats"](raw))
    result,_ = scope["base_history"](d,x)
    expected = pd.read_csv(BytesIO(checked(z,BASE))).set_index("game_id")
    assert len(result)==len(expected)==6551 and set(result.game_id)==set(expected.index)
    expected = expected.loc[result.game_id].reset_index()
    fields = ["base_home_probability_raw","margin_sd","total_sd","raw_home_goal_margin_forecast",
              "raw_total_goals_forecast","margin_forecast","total_forecast",
              *[field for pair in FIELDS.values() for field in pair],*x.columns]
    errors = (result[fields]-expected[fields]).abs()
    assert np.isfinite(errors.to_numpy()).all() and errors.to_numpy().max()<1e-8
    summary = []
    for year,fold in result.groupby("season_end"):
        diff = errors.loc[fold.index]
        summary.append(dict(year=year,fit_games=sum(d.season_end<year),prior_games=sum(d.season_end==year-1),
            calibration_games=sum(result.season_end<year),games=len(fold),fields=len(fields),
            max_error=diff.to_numpy().max(),worst_field=diff.max().idxmax()))
    return result.set_index("game_id"),summary


def strength_check(master):
    """Reconstruct all margin inputs involving league strength, including the seven-day slope."""
    for y in ROLES:
        previous = master[(master.season_end==y-1)&(master.game_type=="R")]
        current = master[master.season_end==y]
        teams = sorted(current.home_abbr.unique())
        prev = fit(previous.to_dict("records"),sorted(previous.home_abbr.unique()))
        prior = np.array([prev["ARI" if t=="UTA" else t] for t in teams])
        games,by_day = [],{}
        for day,frame in current.groupby("date",sort=True):
            ratings = fit(games,teams,prior)
            when = date.fromisoformat(day)
            older = [v for k,v in by_day.items() if k<=when-timedelta(days=7)]
            for g in frame.to_dict("records"):
                for side in ("away","home"):
                    t = g[side+"_abbr"]
                    assert abs(g[side+"_prior_season_srs"]-prior[teams.index(t)])<1e-8
                    if g["analysis_week"]>7:
                        assert abs(g[side+"_pregame_srs"]-ratings[t])<1e-8
                        assert older and abs(g[side+"_srs_slope_7d"]-ratings[t]+older[-1][t])<1e-8
                if g["game_type"]=="R":
                    games.append(g)
            by_day[when]=ratings


def clocks(master):
    source = records(local(HERE/"gs_count_reports.csv",
        "54910d017c34b3b0835cd3f8e9cc1600105dd75f388646d8b7a8232bba6f5f6a"))
    receipts = {r["game_id"]:{k:v for k,v in r.items() if k not in
        ("target_date","first_utc","full_minutes_clear")} for r in source}
    checks,_ = gs_count_clock.audit(lambda game:receipts[str(game["game_id"])])
    assert table(checks).encode()==local(HERE/"gs_count_clock.csv",
        "71c6e05af3053ee550d9319ef1a4d2cf3935551dcfb6871d52c49f9189a788f1")
    official(master,local(HERE/"gs_v13_receipts.json",PINS["gs_v13_receipts.json"]))
    history(master)
    strength_check(master)


def outcomes(home,away):
    assert home!=away and min(home,away)>=0
    return dict(ML=int(home>away),PL=int(home-away>=2),OU=int(home+away>=7))


def project(master,predictions,base):
    prior = defaultdict(list)
    for m in master.values():
        prior[int(m["season_end"])].append(outcomes(int(m["home_goals"]),int(m["away_goals"])))
    rates = {(y,k):sum(g[k] for g in prior[y-1])/len(prior[y-1]) for y in ROLES for k in FIELDS}
    lookup = base.to_dict("index")
    rows = []
    for r in predictions:
        if not r["track"].endswith("_outcome"):
            continue
        gid,y,k = r["game_id"],int(r["season_end"]),r["track"][:2]
        g,b = master[gid],lookup[int(gid)]
        anchor,rate = FIELDS[k]
        observed = outcomes(int(g["home_goals"]),int(g["away_goals"]))[k]
        assert float(r["target"])==observed and int(b["season_end"])==y
        for field in ("anchor","Anchor_probability",anchor):
            assert abs(float(r[field])-b[anchor])<1e-8
        for field in ("rate_benchmark","RateBenchmark_probability",rate):
            assert abs(float(r[field])-rates[y,k])<1e-8 and abs(b[rate]-rates[y,k])<1e-8
        schema = r["champion_schema"]
        assert r["SegmentChampion_probability"]==r["SegmentSchema"+schema+"_probability"]
        if y not in SIZES:
            continue
        day = date.fromisoformat(g["date"])
        rows.append(dict(game_id=gid,date=day.isoformat(),week=(day-timedelta(days=day.weekday())).isoformat(),
            year=y,role=ROLES[y],market=k,schema=schema,fit_through=y-1,observed=observed,
            structural=float(r["SegmentChampion_probability"]),anchor=float(r["Anchor_probability"]),
            rate=float(r["RateBenchmark_probability"])))
    for y,n in SIZES.items():
        expected = {gid for gid,g in master.items() if int(g["season_end"])==y}
        for k in FIELDS:
            group = [r["game_id"] for r in rows if r["year"]==y and r["market"]==k]
            assert len(group)==len(expected)==n and set(group)==expected
    assert len(rows)==8394
    return sorted(rows,key=lambda r:(r["date"],r["game_id"],r["market"]))


def evaluate(rows):
    summary,tests = [],[]
    for y in SIZES:
        for k in FIELDS:
            data = [r for r in rows if (r["year"],r["market"])==(y,k)]
            def col(f):
                return np.array([r[f] for r in data])
            obs,w = col("observed"),col("week")
            weeks = len(set(w))
            info = dict(year=y,market=k,games=len(data),dates=len(set(col("date"))),weeks=weeks,fragile=weeks<12)
            losses = {}
            for name in MODELS:
                p = col(name)
                assert ((p>0)&(p<1)).all()
                losses[name] = -np.log(np.where(obs==1,p,1-p))
                intercept,slope = calibration(obs,p)
                summary.append(dict(**info,model=name,observed=obs.mean(),predicted=p.mean(),
                    bias=(p-obs).mean(),brier=((p-obs)**2).mean(),log_loss=losses[name].mean(),
                    intercept=intercept,slope=slope))
            if y==2025:
                for name in MODELS[1:]:
                    diff = losses["structural"]-losses[name]
                    stats = clustered(diff,w)
                    tests.append(dict(**info,baseline=name,mean=diff.mean(),
                        **{f:stats.get(f) for f in ("low","high","omit_min","omit_max","p_raw")}))
    assert len(tests)==6
    adj = holm({i:r["p_raw"] if r["p_raw"] is not None else 1. for i,r in enumerate(tests)})
    for i,r in enumerate(tests):
        r["holm"] = adj[i] if r["p_raw"] is not None else None
    return summary,tests


def reconcile(z,summary):
    body = z.read("outputs/nhl_segments_2025/NHL_CHAMPION_CHALLENGER_COMPARISONS.csv")
    assert sha256(body).hexdigest()=="d4d5c47f78b5c9928e53ad8fdd001b8952ba668d4966496c6c5c893ba4aa7b95"
    archived = records(body)
    names = dict(rate="RateBenchmark",structural="SegmentChampion",anchor="Anchor")
    assert len(summary)==18
    fields = {"observed":"observed","predicted":"mean_probability","brier":"brier","log_loss":"log_loss"}
    errors = []
    for r in summary:
        ref, = [i for i in archived if i["model"]==names[r["model"]] and int(i["season_end"])==r["year"]
                and i["track"]==r["market"]+"_outcome"]
        assert int(ref["games"])==r["games"] and ref["evaluation_status"]==ROLES[r["year"]]
        error = max(abs(r[k]-float(ref[v])) for k,v in fields.items())
        assert error<1e-8
        errors.append(error)
    print("Original comparisons:",len(errors),"maximum difference:",max(errors))


def reports(package):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-29-nhl-structural-anchor-protocol.md",PROTOCOL)
    assert sha256(package.read_bytes()).hexdigest()==SEGMENTS
    with threadpool_limits(limits=1), ZipFile(package) as z:
        audit(package)
        raw = checked(z,MASTER)
        d = pd.read_csv(BytesIO(raw))
        clocks(d)
        master = {r["game_id"]:r for r in records(raw)}
        predictions = records(checked(z,PRED))
        checks = model_check(package,master,predictions)
        assert table(checks).encode()==local(HERE/"structural_calibration_reproduction.csv",
            "854fbca3cc2e8ae393ed08c312234bc671d3ffc944787cae574fa5ed9249273f")
        base,folds = refit(z,d)
        rows = project(master,predictions,base)
        summary,tests = evaluate(rows)
        reconcile(z,summary)
    return dict(folds=table(folds),games=table(rows),summary=table(summary),tests=table(tests))


if __name__=="__main__":
    for suffix,body in reports(Path(sys.argv[1])).items():
        path = HERE/f"structural_anchor_{suffix}.csv"
        if path.exists():
            assert path.read_text(encoding="utf8")==body,path
        else:
            with path.open("x",encoding="utf8",newline="") as f:
                f.write(body)
        print(path.name,sha256(body.encode()).hexdigest())
