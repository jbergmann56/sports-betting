"""Paired ranking diagnostics on fixed neutral-site held-out forecasts."""
import csv,hashlib,json,math,sys
from pathlib import Path
import numpy as np
PINS={"holdout.csv":"e8575ace5a7895e7ce473e756d065d04dcfdabb6e343180c9730ebd453d06c3a",
"parameters.json":"c24438cbf5e3bc4e5eee7f15e53016cc8a5abf42dd551a53fb2dd0f54766981e"}
SITE="b0726a956fe9ff5fcbca86c7496393449e1666e75396cc103c1e2957d42daf05"
def comparison(scores,y):
    s=np.asarray(scores,dtype=float);y=np.asarray(y)
    if len(s)!=len(y) or np.any(~np.isfinite(s)) or np.any((y!=0)&(y!=1)):
        raise ValueError("invalid score/outcome")
    a=s[y==1];b=s[y==0]
    if not len(a) or not len(b):return None
    return (a[:,None]>b[None,:]).astype(float)+.5*(a[:,None]==b[None,:])
def summarize(rows):
    y=np.array([r["win"] for r in rows]);yr=np.array([r["year"] for r in rows])
    c=comparison([r["p"] for r in rows],y);s=comparison([r["srs"] for r in rows],y)
    if c is None:return dict(n=len(rows),auc=None,reason="single outcome class")
    iy=yr[y==1];jy=yr[y==0];rng=np.random.default_rng(20261222)
    def resample(years,batch):
        return np.hstack([rng.choice(np.where(years==v)[0],(batch,int((years==v).sum()))) for v in sorted(set(years))])
    draws=[]
    for start in range(0,20000,500):
        batch=min(500,20000-start)
        a=resample(iy,batch);b=resample(jy,batch)
        ca=c[a[:,:,None],b[:,None,:]].mean((1,2));sa=s[a[:,:,None],b[:,None,:]].mean((1,2))
        draws.append(np.column_stack((ca,sa,ca-sa)))
    samples=np.vstack(draws)
    delta=c-s
    return dict(n=len(rows),wins=int(y.sum()),losses=int((y==0).sum()),pairs=c.size,
                candidate_auc=float(c.mean()),srs_auc=float(s.mean()),gain=float(delta.mean()),
                candidate_interval=np.quantile(samples[:,0],[.025,.975]).tolist(),
                srs_interval=np.quantile(samples[:,1],[.025,.975]).tolist(),
                paired_gain_interval=np.quantile(samples[:,2],[.025,.975]).tolist(),
                candidate_better_pairs=int((delta>0).sum()),candidate_worse_pairs=int((delta<0).sum()),
                equivalent_pairs=int((delta==0).sum()))
def audit(root,sitepath):
    for name,pin in PINS.items():
        if hashlib.sha256((root/name).read_bytes()).hexdigest()!=pin:raise ValueError("changed "+name)
    b=sitepath.read_bytes()
    if hashlib.sha256(b).hexdigest()!=SITE:raise ValueError("changed site artifact")
    site={r["id"]:r for r in json.loads(b)["rows"]}
    original=list(csv.DictReader((root/"holdout.csv").read_text().splitlines()))
    params=json.loads((root/"parameters.json").read_bytes())
    if params["version"]!="NCAAFB_BOWLS_SRS_PFPA_20261218_R1":raise ValueError("release")
    if len(original)!=119 or len({r["id"] for r in original})!=119 or set(site)!={r["id"] for r in original}:raise ValueError("cohort")
    rows=[]
    for r in original:
        if site[r["id"]]["site"]!="NEUTRAL":continue
        p=float(r["pred_win"]);s=float(r["srs"]);y=int(r["win"]);year=int(r["year"])
        if not 0<p<1 or not math.isfinite(s) or year not in (2023,2024,2025):raise ValueError("row")
        rows.append(dict(id=r["id"],p=p,srs=s,win=y,year=year))
    if len(rows)!=108:raise ValueError("neutral coverage")
    groups={"pooled":summarize(rows)}
    for year in (2023,2024,2025):
        groups["season_"+str(year)]=summarize([r for r in rows if r["year"]==year])
        groups["omit_"+str(year)]=summarize([r for r in rows if r["year"]!=year])
    return dict(source_hashes=PINS,site_sha256=SITE,records=rows,groups=groups,
                method="20000 paired rank bootstrap draws stratified by season and outcome; batch500, seed20261222",
                model_fits=0,new_forecasts=0,prospective_admissions=0)
if __name__=="__main__":
    print(json.dumps(audit(Path(sys.argv[1]),Path(sys.argv[2])),indent=2,allow_nan=False))
