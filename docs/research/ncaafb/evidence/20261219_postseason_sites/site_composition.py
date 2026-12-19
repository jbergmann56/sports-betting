"""Archived postseason site and orientation composition audit; no fitting."""
import csv,gzip,hashlib,json,math,sys
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np

PINS={"holdout.csv":"e8575ace5a7895e7ce473e756d065d04dcfdabb6e343180c9730ebd453d06c3a",
      "parameters.json":"c24438cbf5e3bc4e5eee7f15e53016cc8a5abf42dd551a53fb2dd0f54766981e"}
def sha(b):return hashlib.sha256(b).hexdigest()
def classify(event):
    comp,=event["competitions"]
    teams=comp["competitors"]
    sides={c["homeAway"]:c for c in teams}
    if len(teams)!=2 or set(sides)!={"away","home"}:raise ValueError("ambiguous sides")
    a,h=sides["away"]["team"],sides["home"]["team"]
    if a["id"]==h["id"]:raise ValueError("same team")
    neutral=comp.get("neutralSite")
    site="UNKNOWN" if type(neutral) is not bool else ("NEUTRAL" if neutral else "NON_NEUTRAL")
    venue=str(comp.get("venue",{}).get("id") or "")
    av=str(a.get("venue",{}).get("id") or "");hv=str(h.get("venue",{}).get("id") or "")
    match="UNKNOWN" if not all((venue,av,hv)) else ("HOME_TEAM_VENUE" if venue==hv else "AWAY_TEAM_VENUE" if venue==av else "NEITHER_TEAM_VENUE")
    notes=[c.get("headline","") for c in comp.get("notes",[]) if c.get("type")=="event"]
    text=" | ".join(notes);upper=text.upper()
    category="EXPLICIT_CFP" if "COLLEGE FOOTBALL PLAYOFF" in upper else ("BOWL_LABEL_ONLY" if "BOWL" in upper else "UNCLASSIFIED")
    return dict(site=site,venue_match=match,note_class=category,notes=text,venue_id=venue,
                away_id=a["id"],home_id=h["id"],away=a.get("displayName"),home=h.get("displayName"))
def uncertainty(rows):
    if len(rows)<2:return {}
    years=np.array([r["year"] for r in rows])
    p=np.array([r["p"] for r in rows]);y=np.array([r["win"] for r in rows])
    gain=np.array([r["base"] for r in rows])-(p-y)**2
    rng=np.random.default_rng(20261220)
    ix=np.hstack([rng.choice(np.where(years==v)[0],(20000,int((years==v).sum()))) for v in sorted(set(years))])
    return dict(overprediction_interval=np.quantile((p-y)[ix].mean(1),[.025,.975]).tolist(),
                brier_gain_interval=np.quantile(gain[ix].mean(1),[.025,.975]).tolist())
def metrics(rows):
    if not rows:return dict(n=0)
    n=len(rows);win=sum(r["win"] for r in rows);p=sum(r["p"] for r in rows)
    return dict(n=n,wins=win,expected=p,observed_rate=win/n,mean_probability=p/n,
                overprediction=(p-win)/n,baseline_brier=sum(r["base"] for r in rows)/n,
                candidate_brier=sum((r["p"]-r["win"])**2 for r in rows)/n,
                **uncertainty(rows),
                high_band_n=sum(r["p"]>=.6 for r in rows),
                high_band_wins=sum(r["win"] for r in rows if r["p"]>=.6))
def audit(root):
    for name,pin in PINS.items():
        if sha((root/name).read_bytes())!=pin:raise ValueError("changed "+name)
    params=json.loads((root/"parameters.json").read_bytes())
    receipt=json.loads((root/"research_receipt.json").read_bytes())
    held=list(csv.DictReader((root/"holdout.csv").read_text().splitlines()))
    if len(held)!=119 or len({r["id"] for r in held})!=119:raise ValueError("cohort")
    events={};schedules={};sources={}
    for year in (2023,2024,2025):
        name=str(year)+"_post.json"
        raw_receipt=(root/(name+".receipt")).read_bytes()
        if sha(raw_receipt)!=receipt["sources"][name+".receipt"]:raise ValueError("changed receipt")
        info=json.loads(raw_receipt);raw=gzip.decompress((root/(name+".gz")).read_bytes())
        if sha(raw)!=info["sha256"]:raise ValueError("changed raw response")
        for e in json.loads(raw)["events"]:
            if e["season"]["year"]!=year or e["season"]["type"]!=3:raise ValueError("source season")
            if e["id"] in events:raise ValueError("duplicate event")
            events[e["id"]]=e
        schedule=(root/f"schedule_{year}.csv").read_bytes()
        if sha(schedule)!=receipt["files"][f"schedule_{year}.csv"]:raise ValueError("changed schedule")
        schedules[year]={r["game_id"]:r for r in csv.DictReader(schedule.decode().splitlines())}
        sources[str(year)]=dict(raw_sha256=sha(raw),observed=info["observed"],url=info["url"])
    joined=[]
    for r in held:
        e=events[r["id"]];c=classify(e);year=int(r["year"]);s=schedules[year][r["id"]]
        if (s["a"],s["h"])!=("t"+c["away_id"],"t"+c["home_id"]):raise ValueError("orientation mismatch")
        expected={"True":"NEUTRAL","False":"NON_NEUTRAL"}.get(s["neutral_site"],"UNKNOWN")
        if expected!=c["site"]:raise ValueError("neutral source/schedule conflict")
        p=float(r["pred_win"]);win=int(r["win"])
        if not math.isfinite(p) or not 0<p<1 or win not in (0,1):raise ValueError("probability/outcome")
        if abs(float(r["win_baseline"])-(params["constant_win"]-win)**2)>1e-12:raise ValueError("baseline")
        joined.append(dict(id=r["id"],year=year,p=p,win=win,base=float(r["win_baseline"]),**c))
    groups={}
    for key in ("site","venue_match","note_class"):
        groups[key]={v:metrics([r for r in joined if r[key]==v]) for v in sorted({r[key] for r in joined})}
    groups["site_venue_cells"]={key:metrics([r for r in joined if r["site"]+"/"+r["venue_match"]==key]) for key in sorted({r["site"]+"/"+r["venue_match"] for r in joined})}
    cross={}
    for year in (2023,2024,2025):
        cross[str(year)]={v:metrics([r for r in joined if r["year"]==year and r["site"]==v]) for v in ("NEUTRAL","NON_NEUTRAL","UNKNOWN")}
    return dict(rows=joined,groups=groups,by_year=cross,sources=sources,coverage=metrics(joined),
                site_venue_counts=dict(Counter(r["site"]+"/"+r["venue_match"] for r in joined)),
                unknown_site=sum(r["site"]=="UNKNOWN" for r in joined),
                orientation_matches=len(joined),model_fits=0,prospective_admissions=0,
                limitation="Provider homeAway is nominal on neutral fields. Venue matches use team venue IDs in the same retrospective response; no independent campus or travel verification.")
if __name__=="__main__":
    print(json.dumps(audit(Path(sys.argv[1])),indent=2,allow_nan=False))
