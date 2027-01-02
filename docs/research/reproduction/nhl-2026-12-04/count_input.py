"""V13 market inputs and Count V6 parameter sensitivity. No market completion or betting."""
from collections import Counter
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
from scipy.optimize import minimize
from threadpoolctl import threadpool_limits

import count_v6_training as v6
from direct_day0 import saved
from november_linkage import pin, write_once
from count_forward import HERE, records, table

PROTOCOL = "7ff20858143d2f288c1511867e01ba5d29e203da29508e2c35635fbdd48bdf82"
V4 = "37a806edaaebcf2056cb7f742e56e2e53d084f5f1dd31bd0ec4a5694b03db436"
V5 = "20748ba922247eb9328e1fc78f78db6f90dc59dfde467a5ada6e0c8580a09bef"
REG = "c549605d8c6f3c3bfccd103ae72572eeeef8c87c7da42472f00381845ca24b24"
GAPS = "a45fa4a9122634d4e2f923b816ee40b80a79f7b5871f0d1eab5c1f319a12c3ac"
MIXED = 2021020191


def q(x):
    return 100/(100+x) if x>0 else abs(x)/(100+abs(x))


def bounds(r):
    a,b,p,w = (float(r["day0_"+k]) for k in ("over_price","under_price","fair_over_p","overround"))
    assert abs(b)>=100 and abs(a)>=100 and 0<p<1 and w>0
    qb = q(b)
    lo,hi = sorted((q(a-.005),q(a+.005)))
    if abs(a)==100:
        lo,hi = (q(100.005),.5) if a>0 else (.5,q(-100.005))
    eps = .0000005
    low = max(lo, w-eps-qb, qb*(p-eps)/(1-p+eps))
    high = min(hi, w+eps-qb, qb*(p+eps)/(1-p-eps))
    return low,high,q(a)/(q(a)+qb)-p,q(a)+qb-w


def registry(z,v5,reg):
    import openpyxl
    raw = pin(z.read("NHL_DAY0_CHAMPION_AUTHORITY_V13.xlsx"),
        "2981810ce91423ebd0b5787a7a6e2437cbdce40c8fff287712f0d61f2105b932")
    summary = records(pin(z.read("NHL_OU_V13_VALIDATION.csv"),
        "d92834fb4b7f4a606682085f05b9642734809b83c7c89a02dc2cfac412ec48e8"))
    book = openpyxl.load_workbook(BytesIO(raw),read_only=True)
    try:
        header,*rows = book["Segments"].values
        assert len(rows)==len(reg)==len(v5["segments"])==3
        for x,y,w in zip(reg,v5["segments"],rows,strict=True):
            assert list(x)==list(header) and set(x)==set(y)
            for k,val in zip(header,w,strict=True):
                if k=="logodds_adjustment":
                    assert float(x[k])==y[k] and abs(val-y[k])<1e-14
                else:
                    assert x[k]==y[k]==val
        header,*rows = book["Validation"].values
        assert len(rows)==len(summary)==16
        for r,values in zip(summary,rows,strict=True):
            for k in ("season","tier","role","observed_bets","nonpush_games"):
                assert r[k]==str(values[header.index(k)])
        counts = {}
        for y in ("2022","2023","2024","2025"):
            parts = [r for r in summary if r["season"]==y and r["tier"]!="ALL"]
            total, = [r for r in summary if r["season"]==y and r["tier"]=="ALL"]
            for k in ("nonpush_games","observed_bets"):
                assert sum(int(r[k]) for r in parts)==int(total[k])
            counts[y] = int(total["observed_bets"])
        assert list(counts.values())==[245,47,1,3]
        assert counts["2022"]+counts["2023"]==v5["observed_2022_23_portfolio_bootstrap"]["observed_bets_2022_23"]
        assert list(book["Observed_Evidence"].values)[1][1]==292
    finally:
        book.close()


def sources(root):
    path = root/"GAMBLING_PROJECT_SETTINGS_EXPORT_20261128/source_texts"
    spec = json.loads(pin((path/"43_NHL_OU_DAY0_MODEL_SPEC_V4.json").read_bytes(),V4))
    assert spec["effective_date"]=="2026-10-08"
    assert spec["authority_id"]=="NHL-MODEL-AUTHORITY-V12-2026-10-08"
    rule = spec["market_completion"]
    with ZipFile(root.parent/v6.AUTH) as outer:
        raw = pin(outer.read(v6.PREFIX+"NHL_original_Day0_V13_history.zip"),v6.V13)
    with ZipFile(BytesIO(raw)) as z:
        games = records(pin(z.read("NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv"),v6.MASTER))
        v5 = json.loads(pin(z.read("NHL_OU_DAY0_MODEL_SPEC_V5.json"),V5))
        reg = records(pin(z.read("NHL_OU_V13_SEGMENT_REGISTRY.csv"),REG))
        registry(z,v5,reg)
    assert json.loads((path/"42_NHL_OU_DAY0_MODEL_SPEC_V5.json").read_bytes())==v5
    assert v5["authority_id"]=="NHL-MODEL-AUTHORITY-V13-2026-10-08"
    assert [(r["tier"],r["side_bias"]) for r in reg]==[("B+","Over"),("B","Over"),("Lean","Under")]
    assert len({r["game_id"] for r in games})==len(games)==rule["games"]==6551
    assert {r["day0_inference_version"] for r in games}=={rule["version"]}
    assert {r["day0_authority_version"] for r in games}=={spec["ou_authority_id"]}
    for info in rule["coverage"]:
        cohort = [r for r in games if int(r["season_end"])==info["season_end"]]
        assert len(cohort)==info["games"]
        assert Counter(r["day0_market_class"] for r in cohort)==Counter({
            k:info[k] for k in ("observed","hybrid","model_inferred")})
        assert abs(np.mean([float(r["day0_market_weight"]) for r in cohort])-info["mean_market_weight"])<1e-12
    exceptions = [r["game_id"] for r in games if r["day0_market_weight"]=="0.450"]
    assert exceptions==["2024020057"]
    weight = rule["weights"]["one_side_observed_other_inferred"]
    gap = {(r["game_id"],r["field"]):r for r in saved("gap_edition_fields.csv",GAPS)}
    trace = []
    for r in games:
        i = r["game_id"]
        hybrid = r["day0_market_class"]=="hybrid"
        if not hybrid and int(i)!=MIXED:
            continue
        assert float(r["day0_under_price"])==float(r["under_price"])
        assert float(r["day0_total_line"])==float(r["total_line"])
        source = gap.get((i,"under_price"))
        if hybrid:
            assert not r["over_price"] and r["day0_price_class"]=="one_side_observed_other_inferred"
            assert float(r["day0_market_weight"])==weight==.8
            assert gap[i,"over_price"]["day0_control_market"]=="0"
        else:
            assert source["review"]=="mixed_sources" and source["day0_control_market"]=="1"
            assert (float(r["over_price"]),float(r["under_price"]))==(100.,-110.)
            assert float(r["day0_over_price"])==100. and float(r["day0_market_weight"])==1.
        if int(r["season_end"])<2022:
            continue
        low,high,err,dev = bounds(r)
        assert low<=high
        if not hybrid:
            assert abs(err)<=5e-7 and abs(dev)<=5e-7
        trace.append(dict(game_id=i,date=r["date"],away=r["away_abbr"],home=r["home_abbr"],
            input_type="hybrid" if hybrid else "mixed",line=r["day0_total_line"],
            under_origin=source["review"] if source else "original_archive",
            under_record_id=source["v3_source_id"] if source else "",
            weight=r["day0_market_weight"],confidence=r["day0_market_confidence"],
            fair_over_input=r["day0_fair_over_p"],overround=r["day0_overround"],
            p_rounding_delta=f"{err:.12f}",overround_rounding_delta=f"{dev:.12f}",jointly_compatible=1))
    assert len(trace)==54
    return trace


def design(x,stats):
    filled = np.where(np.isnan(x),stats[:,0],x)
    z = (filled-stats[:,1])/stats[:,3]
    assert np.isfinite(z).all()
    return np.column_stack((z,np.ones(len(x))))


def weighted(z,y,w):
    assert len(z)==len(y)==len(w) and (w>0).all()
    w = w/w.sum()

    def objective(b):
        eta = z@b
        mu = np.exp(eta)
        return (w@(mu-y*eta)+5*(b[:-1]@b[:-1]),
                z.T@(w*(mu-y))+np.r_[10*b[:-1],0.])

    start = np.r_[np.zeros(z.shape[1]-1),np.log(w@y)]
    result = minimize(objective,start,jac=True,method="L-BFGS-B",
                      options=dict(maxiter=1000,gtol=1e-8,ftol=64*np.finfo(float).eps,maxls=50))
    assert result.success and np.isfinite(result.x).all()
    return result.x


def check_gradient(z,y,w,b):
    residual = np.exp(np.sum(z*b,axis=1))-y
    score = np.average(z*residual[:,None],axis=0,weights=w)
    score[:-1] += 10*b[:-1]
    error = max(abs(score))
    assert error<1e-6,error
    return error


def run(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    pin((HERE/"../../decisions/2026-12-29-nhl-count-input-protocol.md").read_bytes().replace(b"\r\n",b"\n"),PROTOCOL)
    trace = sources(root)
    master,_,_,binary,*_ = v6.inputs(root)
    stats,coef = v6.frozen(binary)
    d = master[master.season_end.between(2022,2025)].copy()
    assert len(d)==5599 and (d.validation_role=="holdout_2025").sum()==1398
    x = v6.build(d)
    y = d.total_goals.to_numpy(dtype=float)
    hybrid = d.day0_market_class.eq("hybrid").to_numpy()
    mixed = d.game_id.eq(MIXED).to_numpy()
    all_rows = np.ones(len(d),dtype=bool)
    common = ~(hybrid|mixed)
    assert hybrid.sum()==53 and mixed.sum()==1 and common.sum()==5545
    assert set(d.game_id[~common])=={int(r["game_id"]) for r in trace}
    for r in trace:
        g = d[d.game_id==int(r["game_id"])].iloc[0]
        assert (g.date,g.away_abbr,g.home_abbr)==(r["date"],r["away"],r["home"])
        assert tuple(x.loc[g.name].iloc[-2:])==(float(r["line"]),float(r["fair_over_input"]))
    recovered,beta,steps = v6.fit(x,y)
    assert steps==9
    np.testing.assert_allclose(recovered,stats,atol=1e-10,rtol=0)
    np.testing.assert_allclose(beta,coef,atol=1e-9,rtol=0)
    print("Original",np.max(abs(recovered-stats)),np.max(abs(beta-coef)))
    base = np.exp(design(x.to_numpy(),stats)@coef)
    params,summary = [],[]
    for key,keep in (("ORIGINAL",all_rows),("WEIGHT",all_rows),("HYBRID",~hybrid),
                     ("MIXED",~mixed),("BOTH",common)):
        w = np.ones(sum(keep))
        if key=="WEIGHT":
            w = d.day0_market_weight.to_numpy()
            prep = stats
            b = weighted(design(x.to_numpy(),stats),y,w)
        elif key=="ORIGINAL":
            prep,b = stats,coef
        else:
            prep,b,_ = v6.fit(x.loc[keep],y[keep])
        z = design(x.to_numpy(),prep)
        grad = check_gradient(z[keep],y[keep],w,b)
        pred = np.exp(z@b)
        np.testing.assert_allclose(np.exp(np.sum(z*b,axis=1)),pred,rtol=1e-13)
        for j,k in enumerate(list(x.columns)+["intercept"]):
            params.append(dict(version=key,term=k,coefficient=f"{b[j]:.15f}",
                raw_scale_coefficient=f"{b[j]/prep[j,3]:.15f}" if j<12 else "",
                median=f"{prep[j,0]:.15f}" if j<12 else "",center=f"{prep[j,1]:.15f}" if j<12 else "",
                scale=f"{prep[j,3]:.15f}" if j<12 else ""))
        for name,scope in (("full",all_rows),("common",common)):
            delta = pred[scope]-base[scope]
            summary.append(dict(version=key,training=int(keep.sum()),scope=name,games=int(scope.sum()),
                weight_sum=f"{w.sum():.3f}",max_gradient=f"{grad:.3g}",
                max_abs_parameter_change=f"{max(abs(b-coef)):.12f}",
                signed=f"{delta.mean():.12f}",mean_absolute=f"{np.mean(abs(delta)):.12f}",
                maximum_absolute=f"{max(abs(delta)):.12f}"))
    for name,rows in (("inputs",trace),("parameters",params),("sensitivity",summary)):
        write_once("count_input_"+name,table(rows))


if __name__=="__main__":
    with threadpool_limits(limits=1):
        run(Path(sys.argv[1]))
