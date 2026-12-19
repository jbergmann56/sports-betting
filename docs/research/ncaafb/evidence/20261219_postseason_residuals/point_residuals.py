"""Site/season residual diagnostics on archived postseason point forecasts."""
import csv,hashlib,json,math,sys
from pathlib import Path
import numpy as np
PINS={"holdout.csv":"e8575ace5a7895e7ce473e756d065d04dcfdabb6e343180c9730ebd453d06c3a",
"parameters.json":"c24438cbf5e3bc4e5eee7f15e53016cc8a5abf42dd551a53fb2dd0f54766981e"}
SITE="b0726a956fe9ff5fcbca86c7496393449e1666e75396cc103c1e2957d42daf05"
def point_metrics(actual,baseline,candidate):
    a,b,c=[np.asarray(x,dtype=float) for x in (actual,baseline,candidate)]
    if len(a)!=len(b) or len(a)!=len(c) or not len(a) or any(np.any(~np.isfinite(x)) for x in (a,b,c)):
        raise ValueError("invalid vector")
    be=b-a;ce=c-a;gain=abs(be)-abs(ce)
    return dict(n=len(a),baseline_mae=float(abs(be).mean()),candidate_mae=float(abs(ce).mean()),
                mae_gain=float(gain.mean()),baseline_rmse=float(np.sqrt((be**2).mean())),
                candidate_rmse=float(np.sqrt((ce**2).mean())),
                baseline_bias=float(be.mean()),candidate_bias=float(ce.mean()),
                baseline_median_absolute=float(np.median(abs(be))),candidate_median_absolute=float(np.median(abs(ce))),
                games_improved=int((gain>0).sum()),games_worsened=int((gain<0).sum()),games_tied=int((gain==0).sum()))
def summarize(rows):
    years=np.array([r["year"] for r in rows]);n=len(rows)
    if not n:return dict(n=0)
    rng=np.random.default_rng(20261223)
    ix=np.hstack([rng.choice(np.where(years==v)[0],(20000,int((years==v).sum()))) for v in sorted(set(years))])
    result={}
    for market in ("margin","total"):
        a=np.array([r[market] for r in rows]);b=np.array([r["base_"+market] for r in rows]);c=np.array([r["pred_"+market] for r in rows])
        m=point_metrics(a,b,c);result[market]=m
        gain=abs(b-a)-abs(c-a);ce=c-a
        if n>1:
            m.update(mae_gain_interval=np.quantile(gain[ix].mean(1),[.025,.975]).tolist(),
                     candidate_bias_interval=np.quantile(ce[ix].mean(1),[.025,.975]).tolist(),
                     delete_one_gain_range=[float(((gain.sum()-gain)/(n-1)).min()),float(((gain.sum()-gain)/(n-1)).max())])
        else:m["uncertainty"]="single game; unavailable"
    return result
def audit(root,sitepath):
    for name,pin in PINS.items():
        if hashlib.sha256((root/name).read_bytes()).hexdigest()!=pin:raise ValueError("changed "+name)
    raw=sitepath.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=SITE:raise ValueError("changed site source")
    site={r["id"]:r for r in json.loads(raw)["rows"]}
    original=list(csv.DictReader((root/"holdout.csv").read_text().splitlines()))
    p=json.loads((root/"parameters.json").read_bytes())
    if len(original)!=119 or set(site)!={r["id"] for r in original}:raise ValueError("cohort")
    rows=[]
    for r in original:
        market_values={k:float(r[k]) for k in ("srs","slope","pfpa","margin","total","pred_margin","pred_total")}
        if not all(math.isfinite(x) for x in market_values.values()):raise ValueError("nonfinite")
        if abs(market_values["pred_margin"]-(p["margin"][0]*market_values["srs"]+p["margin"][1]*market_values["slope"]))>1e-10:raise ValueError("margin prediction")
        if abs(market_values["pred_total"]-(p["total"][0]+p["total"][1]*market_values["pfpa"]))>1e-10:raise ValueError("total prediction")
        row=dict(id=r["id"],year=int(r["year"]),site=site[r["id"]]["site"],margin=market_values["margin"],total=market_values["total"],
                 base_margin=market_values["srs"],base_total=market_values["pfpa"],pred_margin=market_values["pred_margin"],pred_total=market_values["pred_total"])
        for market in ("margin","total"):
            for key,pred in (("baseline",row["base_"+market]),("candidate",row["pred_"+market])):
                if abs(abs(pred-row[market])-float(r[market+"_"+key]))>1e-10:raise ValueError("stored loss")
        rows.append(row)
    groups={}
    for flag in ("NEUTRAL","NON_NEUTRAL"):
        g=[r for r in rows if r["site"]==flag]
        groups[flag]=summarize(g)
        for year in (2023,2024,2025):
            groups[flag+"_"+str(year)]=summarize([r for r in g if r["year"]==year])
            groups[flag+"_omit_"+str(year)]=summarize([r for r in g if r["year"]!=year])
    return dict(source_hashes=PINS,site_sha256=SITE,rows=rows,groups=groups,model_fits=0,new_forecasts=0,
                prospective_admissions=0,method="20000 paired game bootstrap samples within site/season, seed20261223; bias is prediction minus outcome")
if __name__=="__main__":
    print(json.dumps(audit(Path(sys.argv[1]),Path(sys.argv[2])),indent=2,allow_nan=False))
