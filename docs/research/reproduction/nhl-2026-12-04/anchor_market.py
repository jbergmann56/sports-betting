"""Fixed, retrospective NHL probability comparisons. No segmentation, betting or live forecasts."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from threadpoolctl import threadpool_limits

import anchor_quote_clock
import anchor_season
import edition_blocks
import structural_calibration as reference
from count_forward import HERE, calibration, clustered, holm, local, records, table

PROTOCOL = "0c8913ff24017f02caba84383dde7c71766fdcbd60c9bd74d1968b81b17a0968"
MANIFEST = "007652daebab0542f30ae068d62e3006127ae153d0d9de1e52488a2e25058a97"
GROUPS = {2024:dict(ML=10,PL=8,OU=7),2025:dict(ML=8,PL=8,OU=6)}
NAMES = {**anchor_season.NAMES,"market_fair":"Bovada proportional no-vig"}


def evidence(package,root):
    local(HERE/"../../decisions/2026-12-29-nhl-anchor-market-protocol.md",PROTOCOL)
    manifest = json.loads(local(HERE/"../../results/2026-12-29-nhl-package-v3-seasonal-pins.json",MANIFEST))
    pins = {}
    for filename,item in manifest["files"].items():
        data = local(HERE/filename,item["sha256"])
        assert len(records(data))==item["rows"]
        pins[filename] = data
    for key,body in anchor_season.reports(package).items():
        assert body.encode()==pins["anchor_season_"+key+".csv"]
    # Includes both clubs' scores, original full-response verification and the 24-hour audit.
    master,predictions,clocks = reference.verify(package,root)
    pairs = reference.project(master,predictions,clocks)
    assert table(pairs).encode()==pins["structural_calibration_pairs.csv"]
    for key,body in edition_blocks.audit(records(pins["edition_market_pairs.csv"])).items():
        assert body.encode()==pins["edition_blocks_"+key+".csv"]
    assert table(anchor_quote_clock.audit()).encode()==pins["anchor_quote_clock.csv"]
    return [records(pins[name+".csv"]) for name in
            ("structural_calibration_pairs","anchor_season_games","anchor_quote_clock","edition_blocks_blocks")]


def index(rows):
    keyed = {(r["game_id"],r["market"]):r for r in rows}
    assert len(keyed)==len(rows)
    return keyed


def join(pairs,forecasts,clocks,blocks):
    quotes,models,times = map(index,(pairs,forecasts,clocks))
    assert len(quotes)==326 and quotes.keys()==times.keys() and quotes.keys()<=models.keys()
    by_day = {d:b for b in blocks for d in b["days"].split("|")}
    assert len(by_day)==sum(len(b["days"].split("|")) for b in blocks)==47
    rows = []
    for key,q in quotes.items():
        f,t,b = models[key],times[key],by_day[q["date"]]
        assert all(q[k]==t[k]==f[k] for k in ("date","week","year"))
        assert q["response_sha256"]==t["response_sha256"] and q["capture_utc"]==t["capture_utc"]
        assert q["forecast_issuance"]==t["issuance"]=="UNVERIFIED" and q["replay"]==t["replay"]=="BLOCKED"
        assert q["observed"]==f["observed"] and int(q["year"]) in GROUPS
        assert q["season"]==b["season"] and b["block"]==t["block"]
        assert q["week"] in b["weeks"].split("|") and q["capture_utc"][:8] in b["capture_days"].split("|")
        assert t["schedule_screen"]=="CLEAR_24H" and int(t["gap_seconds"])>86400
        left,right = reference.implied(q["american"]),reference.implied(q["other_american"])
        fair = left/(left+right)
        assert float(q["market_fair"])==float(fair) and q["band"]==reference.band(fair)
        # The earlier schema forecast was used to reproduce contract identity only.
        row = {k:v for k,v in q.items() if k not in ("schema","forecast","openers")}
        row.update({k:t[k] for k in ("block","through","current_games","gap_seconds")})
        row.update({k:f[k] for k in anchor_season.NAMES})
        assert all(0<float(row[k])<1 for k in NAMES)
        rows.append(row)
    assert Counter((int(r["year"]),r["market"]) for r in rows)=={
        (y,k):n for y,d in reference.COUNTS.items() for k,n in d.items()}
    return rows


def analyze(rows):
    summary,bands,tests = [],[],[]
    for year,markets in GROUPS.items():
        for k,g in markets.items():
            data = [r for r in rows if int(r["year"])==year and r["market"]==k]
            def col(name,dtype=float):
                return np.array([r[name] for r in data],dtype=dtype)
            y,market = col("observed"),col("market_fair")
            block,week = col("block",str),col("week",str)
            assert len(set(block))==g and len(set(col("game_id",str)))==len(data)
            common = dict(year=year,market=k,games=len(data),dates=len(set(col("date",str))),
                          weeks=len(set(week)),groups=g,fragile=g<12)
            loss = {}
            for name,label in NAMES.items():
                p = col(name)
                loss[name] = -np.log(np.where(y==1,p,1-p))
                a,b = calibration(y,p)
                summary.append(dict(**common,model=label,observed=y.mean(),predicted=p.mean(),
                    bias=(p-y).mean(),brier=np.mean((p-y)**2),log_loss=loss[name].mean(),
                    intercept=a,slope=b,predicted_minus_market=np.mean(p-market),
                    observed_minus_market=np.mean(y-market)))
                if name=="market_fair":
                    continue
                for band in reference.BANDS:
                    mask = col("band",str)==band
                    def avg(x):
                        return x[mask].mean() if mask.any() else None
                    bands.append(dict(year=year,market=k,model=label,band=band,games=int(mask.sum()),
                        predicted=avg(p),market_fair=avg(market),observed=avg(y),
                        predicted_minus_market=avg(p-market),observed_minus_market=avg(y-market)))
            if year!=2025:
                continue
            for name,label in anchor_season.NAMES.items():
                delta = loss[name]-loss["market_fair"]
                linked = clustered(delta,block)
                sensitivity = clustered(delta,week)
                tests.append(dict(**common,model=label,mean=delta.mean(),
                    **{f:linked.get(f) for f in ("low","high","omit_min","omit_max","p_raw")},
                    week_only_low=sensitivity.get("low"),week_only_high=sensitivity.get("high")))
    assert len(tests)==9 and len(summary)==24 and len(bands)==54
    adj = holm({i:r["p_raw"] if r["p_raw"] is not None else 1. for i,r in enumerate(tests)})
    for i,r in enumerate(tests):
        r["holm"] = adj[i] if r["p_raw"] is not None else None
    return summary,bands,tests


def reports(package,root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    with threadpool_limits(limits=1):
        rows = join(*evidence(package,root))
        summary,bands,tests = analyze(rows)
    return dict(pairs=table(rows),summary=table(summary),bands=table(bands),tests=table(tests))


if __name__=="__main__":
    for suffix,body in reports(*map(Path,sys.argv[1:])).items():
        path = HERE/f"anchor_market_{suffix}.csv"
        if path.exists():
            assert path.read_text(encoding="utf8")==body,path
        else:
            with path.open("x",encoding="utf8",newline="") as f:
                f.write(body)
        print(path.name,sha256(body.encode()).hexdigest())
