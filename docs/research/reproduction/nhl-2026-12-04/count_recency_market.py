"""Predeclared seasonal recalibration comparison at selected historical Bovada totals."""
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from threadpoolctl import threadpool_limits

import count_recency as seasonal
import count_recency_clock as clocks
import count_tie_market as parent
from count_forward import HERE, band, calibration, clustered, holm, local, records, table

PROTOCOL = "2adb3d488ae3ee31953bbbbdaac61e812ed5f706c9c99917ae17616282dd5b48"
FORECAST = "e9151d7339b5d44abe636ab2375f9304d390b2f0c57a1e1690f75bd4cb9fad04"
CLOCK = "628148ad7d3220c0f1c23247d43c856ce80052e19477212eccdc355f8292899e"
PARENT = "3fa98901c2170d6abf0780aab03d1aa43176da7ac05fd0a2ed0f7c04178b85ba"
MARKETS = "531df201fb37b68933a05bc342ba65a29109bb82073ebd78350a4f28aab20058"
MODELS = ("EXP",*seasonal.VARIANTS)


def eligible(clock):
    selected = {}
    for r in clock:
        if r["edition"]!="selected":
            continue
        assert r["game_id"] not in selected
        flags = {str(r[key]) for key in ("parent_pass","prior_pass","pool_decay_pass")}
        assert flags in ({"0"},{"1"})
        assert r["issuance"]=="UNVERIFIED" and r["replay"]=="BLOCKED"
        selected[r["game_id"]]=r
    return {gid:r for gid,r in selected.items() if str(r["pool_decay_pass"])=="1"}


def project(root):
    local(HERE/"../../decisions/2026-12-29-nhl-count-recency-market-protocol.md",PROTOCOL)
    clock = clocks.audit(root)
    assert table(clock).encode()==local(HERE/"count_recency_clock.csv",CLOCK)
    retained = eligible(clock)
    assert len(retained)==163
    boards = {q["game_id"]:q for q in records(local(HERE/"selected_market_provenance.csv",MARKETS))
              if q["market"]=="OU"}
    _,archive,totals = parent.reproduce(root)
    assert table(archive).encode()==local(HERE/"count_tie_market_predictions.csv",PARENT)
    full,y,_ = seasonal.inputs(root)
    audit,idx,forecasts,vectors = seasonal.project(full,y)
    assert len(audit)==1368 and table(audit).encode()==local(
        HERE/"count_recency_history.csv",clocks.PINS["count_recency_history"])
    assert table(forecasts).encode()==local(HERE/"count_recency_predictions.csv",FORECAST)
    lookup = {r["game_id"]:i for i,r in enumerate(forecasts)}
    output = []
    for old in archive:
        if old["year"]==2023:
            continue
        gid = str(old["game_id"])
        timing,board = retained.pop(gid),boards[gid]
        assert all(timing[key]==board[key] for key in
                   ("date","capture_utc","response_sha256","event_id","market_id"))
        assert board["capture_utc"]==old["capture"] and board["population"]==old["population"]
        assert board["side"]=="O" and board["other"]=="U"
        assert float(board["handicap"])==float(board["other_handicap"])==old["line"]
        i = lookup[gid]
        f = forecasts[i]
        assert (f["date"],f["week"],f["role"])==(old["date"],old["week"],board["role"])
        assert totals[int(gid)]==y[idx[i]] and abs(f["EXP_mean"]-old["EXP_mu"])<1e-13
        row = {k:board[k] for k in ("game_id","date","role","population","capture_utc","response_sha256",
            "event_id","market_id","outcome_id","price_id","american","other_outcome_id","other_price_id","other_american")}
        row.update(year=old["year"],week=f["week"],line=old["line"],market=old["market"])
        for k in MODELS:
            vals = parent.sides(vectors[k][2][i],row["line"])
            for suffix,val in zip(("_over","_under","_push",""),vals,strict=True):
                if k=="EXP":
                    assert abs(val-old["TIE_EXP"+suffix])<1e-13
                row[k+suffix] = val
        output.append(row)
    assert not retained and len(output)==163 and len({r["date"] for r in output})==30
    return output,totals


def evaluate(rows,totals):
    line = np.array([r["line"] for r in rows])
    y = np.array([totals[int(r["game_id"])] for r in rows])
    dec = y!=line
    assert dec.sum()==156
    weeks = np.array([r["week"] for r in rows])
    market = np.array([r["market"] for r in rows])
    bands = np.array([band(q) for q in market])
    groups = {"primary":np.ones(len(y),dtype=bool),"whole":line%1==0,"half":line%1!=0}
    for field,labels in (("population",("complete_date","partial_date")),("year",(2024,2025))):
        for label in labels:
            groups[str(label)] = np.array([r[field]==label for r in rows])
    metrics,bins,pushes,tests = [],[],[],[]
    binary,three = {},{}
    over = (y>line).astype(int)
    for k in ("market",*MODELS):
        p = np.array([r[k] for r in rows])
        assert np.all((p>0)&(p<1))
        binary[k] = -np.log(np.where(over,p,1-p)[dec])
        if k!="market":
            a,b,q = (np.array([r[k+"_"+side] for r in rows]) for side in ("over","under","push"))
            assert np.all((a>0)&(b>0)&(q>=0)) and np.all(q[groups["half"]]==0)
            assert max(abs(a+b+q-1))<1e-13 and max(abs(a/(1-q)-p))<1e-13
            three[k] = -np.log(np.where(dec,np.where(over,a,b),q))
            assert np.isfinite(three[k]).all()
        for group,mask in groups.items():
            valid = mask&dec
            intercept,slope = calibration(over[valid],p[valid])
            n = len(set(weeks[valid]))
            metrics.append(dict(group=group,model=k,games=mask.sum(),decisive=valid.sum(),
                weeks=len(set(weeks[mask])),decisive_weeks=n,fragile=n<12,observed=over[valid].mean(),
                forecast=p[valid].mean(),bias=np.mean(p[valid]-over[valid]),brier=np.mean((p[valid]-over[valid])**2),
                binary_loss=binary[k][mask[dec]].mean(),intercept=intercept,slope=slope,
                three_loss=None if k=="market" else three[k][mask].mean()))
            if k=="market":
                continue
            for name in ("below48","48to52","52plus"):
                sub = valid&(bands==name)
                bins.append(dict(group=group,model=k,band=name,n=sub.sum(),
                    model_minus_market=np.mean(p[sub]-market[sub]) if sub.any() else None,
                    actual_minus_market=np.mean(over[sub]-market[sub]) if sub.any() else None))
            for value in (6,7):
                sub = mask&(line==value)
                if sub.any():
                    pushes.append(dict(group=group,model=k,line=value,n=sub.sum(),
                        observed=sum(~dec[sub]),expected=q[sub].sum(),expected_rate=q[sub].mean()))
    for k in seasonal.VARIANTS:
        for label,ref,data,w in (("binary","EXP",binary,weeks[dec]),("binary","market",binary,weeks[dec]),
                                 ("three","EXP",three,weeks)):
            delta = data[k]-data[ref]
            stats = clustered(delta,w)
            tests.append(dict(pair=label+"_"+k+"-"+ref,n=len(w),weeks=len(set(w)),fragile=len(set(w))<12,
                mean=delta.mean(),**{field:stats.get(field) for field in ("low","high","omit_min","omit_max","p_raw")}))
    assert len(tests)==9
    adj = holm({r["pair"]:r["p_raw"] if r["p_raw"] is not None else 1. for r in tests})
    for r in tests:
        r["holm"] = adj[r["pair"]] if r["p_raw"] is not None else None
    return dict(metrics=metrics,bins=bins,pushes=pushes,tests=tests)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    with threadpool_limits(limits=1):
        rows,totals = project(Path(sys.argv[1]))
        outputs = dict(predictions=rows,**evaluate(rows,totals))
    for suffix,data in outputs.items():
        body = table(data)
        path = HERE/f"count_recency_market_{suffix}.csv"
        if path.exists():
            assert path.read_text(encoding="utf8")==body,path
        else:
            with path.open("x",encoding="utf8",newline="") as f:
                f.write(body)
        print(path.name,sha256(body.encode()).hexdigest())
