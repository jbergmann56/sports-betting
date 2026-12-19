"""Observed train/holdout site-composition decomposition, without scoring."""
import csv,gzip,hashlib,json,math,sys
from pathlib import Path
import numpy as np
from site_composition import classify
PINS={"training.csv":"d31aaf3a0cfa0be64e1d07a96807348543c4ba0c5e6227407fbaf38ae4bfd1cd",
"holdout.csv":"e8575ace5a7895e7ce473e756d065d04dcfdabb6e343180c9730ebd453d06c3a",
"parameters.json":"c24438cbf5e3bc4e5eee7f15e53016cc8a5abf42dd551a53fb2dd0f54766981e"}
def sha(b):return hashlib.sha256(b).hexdigest()
def decompose(train_counts,test_counts):
    if set(train_counts)!=set(test_counts):raise ValueError("unequal support")
    nt=sum(n for n,w in train_counts.values());nh=sum(n for n,w in test_counts.values())
    if nt<=0 or nh<=0 or any(n<=0 or not 0<=w<=n for n,w in [*train_counts.values(),*test_counts.values()]):raise ValueError("counts")
    train=sum(w for n,w in train_counts.values())/nt
    test=sum(w for n,w in test_counts.values())/nh
    standardized=sum(test_counts[k][0]/nh*train_counts[k][1]/train_counts[k][0] for k in train_counts)
    return dict(train_rate=train,test_rate=test,standardized_reference=standardized,
                mix_change=standardized-train,within_change=test-standardized,total_change=test-train)
def counts(rows):
    return {site:(sum(r["site"]==site for r in rows),sum(r["win"] for r in rows if r["site"]==site)) for site in ("NEUTRAL","NON_NEUTRAL")}
def auc(probabilities,outcomes):
    if len(probabilities)!=len(outcomes):raise ValueError("length")
    if any(not math.isfinite(p) or not 0<=p<=1 for p in probabilities) or any(y not in (0,1) for y in outcomes):raise ValueError("probabilities/outcomes")
    wins=[p for p,y in zip(probabilities,outcomes) if y==1]
    losses=[p for p,y in zip(probabilities,outcomes) if y==0]
    if not wins or not losses:return None
    return sum((a>b)+.5*(a==b) for a in wins for b in losses)/(len(wins)*len(losses))
def audit(root):
    for name,pin in PINS.items():
        if sha((root/name).read_bytes())!=pin:raise ValueError("changed "+name)
    receipt=json.loads((root/"research_receipt.json").read_bytes())
    params=json.loads((root/"parameters.json").read_bytes())
    train=list(csv.DictReader((root/"training.csv").read_text().splitlines()))
    test=list(csv.DictReader((root/"holdout.csv").read_text().splitlines()))
    if len(train)!=274 or len(test)!=119:raise ValueError("size")
    if len({r["id"] for r in train+test})!=393:raise ValueError("overlap")
    rows=[];sources=[]
    for year in (2015,2016,2017,2018,2019,2021,2022,2023,2024,2025):
        name=f"{year}_post.json"
        rawreceipt=(root/(name+".receipt")).read_bytes()
        if sha(rawreceipt)!=receipt["sources"][name+".receipt"]:raise ValueError("source receipt")
        info=json.loads(rawreceipt);raw=gzip.decompress((root/(name+".gz")).read_bytes())
        if sha(raw)!=info["sha256"]:raise ValueError("response")
        events={e["id"]:e for e in json.loads(raw)["events"]}
        schedule=(root/f"schedule_{year}.csv").read_bytes()
        if sha(schedule)!=receipt["files"][f"schedule_{year}.csv"]:raise ValueError("schedule")
        sched={r["game_id"]:r for r in csv.DictReader(schedule.decode().splitlines())}
        split="TRAIN" if year<2023 else "HOLDOUT";population=train if year<2023 else test
        for r in population:
            if int(r["year"])!=year:continue
            c=classify(events[r["id"]]);s=sched[r["id"]]
            if (s["a"],s["h"])!=("t"+c["away_id"],"t"+c["home_id"]):raise ValueError("orientation")
            if c["site"] not in ("NEUTRAL","NON_NEUTRAL"):raise ValueError("unclassified site")
            if (s["neutral_site"]=="True")!=(c["site"]=="NEUTRAL"):raise ValueError("flag conflict")
            margin=float(r["margin"]);srs=float(r["srs"]);slope=float(r["slope"])
            if not all(math.isfinite(v) for v in (margin,srs,slope)) or margin==0:raise ValueError("input")
            rows.append(dict(id=r["id"],year=year,split=split,site=c["site"],venue_match=c["venue_match"],
                             win=int(margin>0),srs=srs,slope=slope))
        sources.append(dict(year=year,raw_sha256=sha(raw),**info))
    a=[r for r in rows if r["split"]=="TRAIN"];b=[r for r in rows if r["split"]=="HOLDOUT"]
    out=decompose(counts(a),counts(b))
    if abs(out["train_rate"]-params["constant_win"])>1e-12:raise ValueError("baseline")
    rng=np.random.default_rng(20261221)
    def sampled_rate(group,site):
        result=np.zeros(20000);den=0
        for year in sorted({r["year"] for r in group}):
            values=np.array([r["win"] for r in group if r["year"]==year and r["site"]==site])
            if not len(values):continue
            result+=values[rng.integers(0,len(values),(20000,len(values)))].sum(1);den+=len(values)
        return result/den
    nt=len(a);nh=len(b);train_draw=np.zeros(20000);test_draw=np.zeros(20000);standard_draw=np.zeros(20000)
    for site in ("NEUTRAL","NON_NEUTRAL"):
        na=sum(r["site"]==site for r in a);nb=sum(r["site"]==site for r in b)
        ra=sampled_rate(a,site);rb=sampled_rate(b,site)
        train_draw+=na/nt*ra;test_draw+=nb/nh*rb;standard_draw+=nb/nh*ra
    out["conditional_intervals"]={k:np.quantile(v,[.025,.975]).tolist() for k,v in
        dict(mix=standard_draw-train_draw,within=test_draw-standard_draw,total=test_draw-train_draw).items()}
    composition={}
    for label,group in [("TRAIN",a),("HOLDOUT",b)]:
        composition[label]={site:dict(n=n,wins=w,rate=w/n,share=n/len(group),
             positive_srs=sum(r["srs"]>0 for r in group if r["site"]==site),
             mean_srs=float(np.mean([r["srs"] for r in group if r["site"]==site])))
             for site,(n,w) in counts(group).items()}
    lookup={r["id"]:r for r in b}
    discrimination={}
    for label in ("ALL","NEUTRAL","NON_NEUTRAL"):
        g=[r for r in test if label=="ALL" or lookup[r["id"]]["site"]==label]
        discrimination[label]=dict(n=len(g),wins=sum(int(r["win"]) for r in g),auc=auc([float(r["pred_win"]) for r in g],[int(r["win"]) for r in g]))
    return dict(discrimination=discrimination,composition=composition,decomposition=out,by_year={str(y):counts([r for r in rows if r["year"]==y]) for y in sorted({r["year"] for r in rows})},
                source_hashes=PINS,sources=sources,rows=rows,classification_matches=len(rows),
                candidate_probabilities_created=0,model_fits=0,prospective_admissions=0,
                method="20000 outcome bootstrap samples within split/year/site cells, seed20261221. Conditional descriptive standardization only.")
if __name__=="__main__":
    print(json.dumps(audit(Path(sys.argv[1])),indent=2,allow_nan=False))
