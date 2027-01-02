"""Plan A A3. Read-only December 12 revision and conditional probability diagnostic."""
import csv
from datetime import datetime
from hashlib import sha256
from io import BytesIO, StringIO
import json
from pathlib import Path
from statistics import fmean
from zipfile import ZipFile

import nhl_plan_a_reliability_20261220 as prior

DATE = "2026-12-12"
MODELS = (prior.DAY, "Week 8 Structural", "V15 Conditional Count")
LOCK = "71351a48280ad3ec322b6a37188e2a869fb152918fb21a958637c208e70290c0"
READER = "4e626ea08c6f771d28b3a085336ef2fae477d173147d2b6bb5bf854143f2bcc5"
require = prior.require


def vintage(folder, name, lock):
    blob = prior.checked((folder/name).read_bytes(),lock["inputs"][name])
    pins = {}
    with ZipFile(BytesIO(blob)) as z:
        def read(key):
            data = z.read(DATE+"/"+key)
            pins[key] = sha256(data).hexdigest()
            return data
        def rows(key):
            return list(csv.DictReader(StringIO(read(key).decode("utf-8-sig"))))
        receipt = json.loads(read("daily_receipt.json"))
        audit = json.loads(read("run/scored/audit.json"))
        features = rows("run/scored/pregame_features.csv")
        scored = rows("run/scored/all_scored.csv")
    require(pins["run/scored/audit.json"] == receipt["outputs"]["audit.json"], "audit")
    require(receipt["date"]==DATE and receipt["frozen_assets_verified"] and
            not receipt["live_certified"], "receipt")
    history = [r[t+"_history_through"] for r in features for t in ("away","home")]
    require(all("1900"<h<DATE for h in history) and all(
        r["date"]==r["feature_cutoff_exclusive"]==DATE and r["game_type"]=="R"
        for r in features), "cutoff")
    games = {r["away"]+" @ "+r["home"]:float(r["total_line"]) for r in features}
    require(len(games)==len(features), "duplicates")
    starts, output = [], {}
    for game,line in games.items():
        for model in MODELS:
            pair = [r for r in scored if r["market"]=="OU" and r["game"]==game and r["model"]==model]
            require(len(pair)==2 and {r["selection"] for r in pair}=={"Over","Under"}, "pair")
            a,b = sorted(pair,key=lambda r:r["selection"])
            for r in pair:
                require(float(r["line"])==line and r["forecast_version"]==lock["versions"]["OU "+model], "release")
                starts.append(datetime.fromisoformat(r["start_utc"]))
            p = float(a["p_win"]),float(a["p_push"]),float(b["p_win"])
            require(abs(sum(p)-1)<1e-10 and min(p)>=0 and float(b["p_push"])==p[1]
                    and (line.is_integer() or p[1]==0), "probability")
            output[game,model] = p
    require(datetime.fromisoformat(receipt["started_utc"]) < min(starts), "late")
    return games,output,dict(archive=name, members=pins, start=receipt["started_utc"],
                             first=min(starts).isoformat(), history_through=max(history),
                             frozen_day0=audit["frozen_day0_sha256"], v15=audit["v15_artifact_sha256"])


def contrast(a,b):
    """Return raw delta, change in normalization adjustment, conditional delta."""
    require(all(0<=q[1]<1 and min(q)>=0 and abs(sum(q)-1)<1e-10 for q in (a,b)), "invalid mass")
    raw = b[0]-a[0]
    adjustment = b[0]*b[1]/(1-b[1])-a[0]*a[1]/(1-a[1])
    conditional = b[0]/(1-b[1])-a[0]/(1-a[1])
    require(abs(conditional-raw-adjustment)<1e-12,"identity")
    return raw,adjustment,conditional


def summary(rows):
    raw,adj,cond = zip(*rows)
    return dict(raw=fmean(raw), normalization=fmean(adj), conditional=fmean(cond),
                conditional_range=[min(cond),max(cond)], reversed_sign=sum(
                    (a>1e-12 and b< -1e-12) or (a< -1e-12 and b>1e-12) for a,b in zip(raw,cond)))


def analyze(private, results):
    root,folder = Path(results),Path(private)
    prior.checked(Path(prior.__file__).read_bytes(),READER)
    lock = json.loads(prior.checked((root/"2026-12-20-nhl-plan-a-direction.json").read_bytes(),LOCK))
    panel,_,meta = prior.forecasts(folder,root)
    require(all(meta[k]==lock[k] for k in meta),"panel")
    e,early,a = vintage(folder,"NHL_RUN_EVIDENCE_2026-12-11_12.zip",lock)
    l,late,b = vintage(folder,"NHL_RUN_EVIDENCE_2026-12-12_UPDATED.zip",lock)
    require(a["start"]<b["start"] and a["v15"]==b["v15"] and a["frozen_day0"]==b["frozen_day0"],"order")
    require(len(e)==11 and len(l)==13 and e.keys()<=l.keys(),"games")
    for (g,m),p in late.items():
        require((l[g],p)==panel[DATE,g,"OU "+m][:2],"late parity")
    result = dict(**meta,lock_sha256=LOCK,reader_sha256=READER,early=a,late=b,
                  classification="retrospective matched forecast shifts only, no new observations",
                  added=sorted(l.keys()-e.keys()),changed=sorted(g for g in e if e[g]!=l[g]),
                  other=sorted(g for g in e if e[g]==l[g] and e[g] not in (6,6.5)), lines={})
    for line in (6.,6.5):
        games = sorted(g for g in e if e[g]==l[g]==line and panel[DATE,g,"OU "+prior.DAY][2]!=1)
        keys = sorted((d,g) for (d,g,t),(v,p,y) in panel.items()
                      if t=="OU "+prior.DAY and v==line and y!=1)
        require(len(keys)==lock["lines"][str(line)]["n"],"population")
        all_keys = sorted((d,g) for (d,g,t),(v,p,y) in panel.items()
                          if t=="OU "+prior.DAY and v==line)
        out = dict(matched=games,locked_n=len(keys),dates=len(set(d for d,g in keys)),
                   forecast_only_n=len(all_keys),
                   overs=sum(panel[DATE,g,"OU "+prior.DAY][2]==0 for g in games))
        for m in MODELS[1:]:
            x,y = [[contrast(v[g,prior.DAY],v[g,m]) for g in games] for v in (early,late)]
            full = [contrast(panel[d,g,"OU "+prior.DAY][1],panel[d,g,"OU "+m][1]) for d,g in keys]
            inclusive = [contrast(panel[d,g,"OU "+prior.DAY][1],panel[d,g,"OU "+m][1]) for d,g in all_keys]
            out[m] = dict(early=summary(x),late=summary(y),locked=summary(full),
                          forecast_only_including_pushes=summary(inclusive),
                          max_abs_conditional_revision_of_gap=max(abs(i[2]-j[2]) for i,j in zip(x,y)))
        result["lines"][str(line)] = out
    return result
