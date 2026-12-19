"""Fixed-input postseason win-calibration diagnostics, without fitting."""
import csv, hashlib, json, math, sys
from pathlib import Path
import numpy as np
PINS={"holdout.csv":"e8575ace5a7895e7ce473e756d065d04dcfdabb6e343180c9730ebd453d06c3a",
      "parameters.json":"c24438cbf5e3bc4e5eee7f15e53016cc8a5abf42dd551a53fb2dd0f54766981e"}
def wilson(wins,n):
    if n<1 or not 0<=wins<=n: raise ValueError("count")
    z=1.959963984540054;p=wins/n;den=1+z*z/n
    c=(p+z*z/(2*n))/den;h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return [c-h,c+h]
def poisson_binomial(p,observed):
    if not 0<=observed<=len(p) or any(not math.isfinite(x) or not 0<=x<=1 for x in p):
        raise ValueError("probability or count")
    mass=[1.]
    for x in p:mass=[a*(1-x)+b*x for a,b in zip(mass+[0],[0]+mass)]
    cdf=np.cumsum(mass)
    return dict(expected=sum(p),sd=math.sqrt(sum(x*(1-x) for x in p)),
                central95_count=[int(np.searchsorted(cdf,q)) for q in (.025,.975)],
                lower_tail=sum(mass[:observed+1]),upper_tail=sum(mass[observed:]),
                mass_sum=sum(mass))
def summary(rows):
    p=np.array([float(r["pred_win"]) for r in rows]);y=np.array([int(r["win"]) for r in rows])
    if not len(p) or np.any(~np.isfinite(p)) or np.any((p<0)|(p>1)) or np.any((y!=0)&(y!=1)):
        raise ValueError("invalid rows")
    years=np.array([int(r["year"]) for r in rows]);n=len(rows);wins=int(y.sum())
    base=np.array([float(r["win_baseline"]) for r in rows])
    candidate=(p-y)**2
    rng=np.random.default_rng(20261219)
    ix=np.hstack([rng.choice(np.where(years==year)[0],(20000,int((years==year).sum())))
                  for year in sorted(set(years))])
    residual=p-y
    return dict(n=n,wins=wins,expected=float(p.sum()),mean_probability=float(p.mean()),
                observed_rate=float(y.mean()),overprediction=float(residual.mean()),
                observed_wilson95=wilson(wins,n),
                within_season_residual_bootstrap95=np.quantile(residual[ix].mean(1),[.025,.975]).tolist(),
                baseline_brier=float(base.mean()),candidate_brier=float(candidate.mean()),
                brier_gain=float((base-candidate).mean()),
                independent_forecast_count=poisson_binomial(p,wins))
def audit(root):
    raw={}
    for name,digest in PINS.items():
        b=(root/name).read_bytes()
        if hashlib.sha256(b).hexdigest()!=digest:raise ValueError("changed "+name)
        raw[name]=b
    r=list(csv.DictReader(raw["holdout.csv"].decode().splitlines()))
    params=json.loads(raw["parameters.json"])
    if len(r)!=119 or len({t["id"] for t in r})!=119:raise ValueError("cohort")
    if params["version"]!="NCAAFB_BOWLS_SRS_PFPA_20261218_R1":raise ValueError("identity")
    for t in r:
        if int(t["year"]) not in (2023,2024,2025):raise ValueError("year")
        p=float(t["pred_win"]);w=int(t["win"])
        if not math.isfinite(p) or not 0<p<1 or w not in (0,1):raise ValueError("vector")
        if abs(float(t["win_baseline"])-(params["constant_win"]-w)**2)>1e-12:
            raise ValueError("baseline")
    seasons={str(y):summary([t for t in r if int(t["year"])==y]) for y in (2023,2024,2025)}
    leave={str(y):summary([t for t in r if int(t["year"])!=y]) for y in (2023,2024,2025)}
    bins={}
    for lo,hi in [(0.,.4),(.4,.6),(.6,1.)]:
        g=[t for t in r if lo<=float(t["pred_win"])<hi]
        bins[f"{lo}-{hi}"]=summary(g) if g else dict(n=0)
        bins[f"{lo}-{hi}"]["by_season"]={}
        for year in (2023,2024,2025):
            cells=[t for t in g if int(t["year"])==year]
            bins[f"{lo}-{hi}"]["by_season"][str(year)]=dict(
                n=len(cells),wins=sum(int(t["win"]) for t in cells),
                expected=sum(float(t["pred_win"]) for t in cells))
    return dict(source_hashes=PINS,all=summary(r),seasons=seasons,leave_out=leave,bins=bins,
                probability_bins_preserved=True,model_fits=0,new_games=0,prospective_admissions=0,
                method="20000 paired game bootstrap draws within seasons, seed20261219. Wilson proportions and conditional independent Poisson-binomial count intervals. Exploratory.")
if __name__=="__main__":
    print(json.dumps(audit(Path(sys.argv[1])),indent=2,allow_nan=False))
