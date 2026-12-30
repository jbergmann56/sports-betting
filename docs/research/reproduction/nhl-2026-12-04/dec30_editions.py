"""December 30 first external editions vs frozen native ML. No outcome access or grading."""
from datetime import datetime as dt
from decimal import Decimal as D
from itertools import combinations
import json
from pathlib import Path
import re
import sys

import dec30_export as native
from count_forward import HERE,local,records,table
from november_linkage import pin,write_once
import puckcast_editions as pc

PLAN = "123d13c90d00173b3371e06b17ee7791dbbc219834e172a50996251eb6421b57"
DAY0 = "NHL-ML-DAY0-V1-2026-10-25"
W8HASH = "88002c603be3a74feb3b0f3e3d5b1fa891a0a45b7c369ee72a8ddb347c19f3e0"
PAIRS = "cb3e0fd8a4d3bc78d61cf995da3cbba9eac205ba6ecc25066e0b1bc63046f239"
PRE = "30e9771a868898a2b7597e7d60d6d6f1213a359d538f439e49eec4375f39a614"
PC = [
    ("pre","NHL_DEC30_PUCKCAST_20261230T071458Z","fe5907f1d57b5b0f58f01183344470e087033c8b13e6315e794a4f4ec094328a"),
    ("day","NHL_DEC30_GAMEDAY_20261230T074232Z","7eef3e6f0b5bdc258eafadcb9919edbcf34107797b63fd48b0d3a29a3f18810d"),
]
STALE = [
    ("NHL_DEC30_MOMENTUM_20261230T074232Z","8a4db11e448d27283306fe894a098684cd14dbf8be1e48f56988c1970405c195"),
    ("NHL_DEC30_MOMENTUM_20261230T074247Z","fbdbf61bfef13c92a26601b78f98fc4e32f6bd0416c6d0e76ba5bfbce75784db"),
]
NAMES = ("day0","week8","pre","day")


def horizon(start,received):
    seconds = (dt.fromisoformat(start)-dt.fromisoformat(received)).total_seconds()
    assert seconds>0
    return round(seconds/3600,6)


def binary(away,home):
    assert all(D(0)<x<D(1) for x in (away,home)) and abs(away+home-1)<D("1e-10")
    return home


def matched(pair,version,source,delivery):
    a,h = pair["away"],pair["home"]
    game = a+" @ "+h
    assert version in (DAY0,native.W8)
    results = []
    for team in (a,h):
        x, = [r for r in delivery if r["game"]==game and r["market"]=="ML" and
              r["selection"]==team and r["forecast_version"]==version]
        assert x["start_utc"]==pair["start_utc"] and not x["line"]
        assert D(x["p_push"])==D(x["authorized_stake_usd"])==0
        if version==DAY0:
            r, = [t for t in source if t["market"]=="ML" and t["game_id"]==pair["local_event"]
                  and t["model_version"]==DAY0 and t["selection"]==team]
            assert r["game"]==game and r["start_utc"]==x["start_utc"] and not r["line"]
            assert r["model"]==DAY0 and D(r["authorized_stake_usd"])==0 and x["role"]=="CHAMPION"
            w,l,p = (D(r["model_p_"+k]) for k in ("win","loss","push"))
        else:
            r, = [t for t in source if t["family"]=="ML" and t["event_id"]==pair["local_event"]
                  and t["model"]==native.W8 and t["selection"]==team]
            assert r["matchup"]==game and not r["handicap"] and x["role"]=="RESEARCH_CHALLENGER"
            assert r["feature_asof"]<native.DAY==r["feature_cutoff_exclusive"]
            assert r["model_package_sha256"]==W8HASH
            w,l,p = (D(r["probability_"+k]) for k in ("win","lose","push"))
        assert r["date"]==native.DAY and D(r["american_odds"])==D(x["american_odds"])
        assert binary(l,w)==D(x["p_win"]) and p==0
        results.append(w)
    return binary(*results)


def compare(rows,first,second):
    assert rows and len(rows)==len({r["game_id"] for r in rows})
    diffs = [(r[first]-r[second])*100 for r in rows]
    assert all(r[k]!=D(".5") for r in rows for k in (first,second))
    flips = [r["game_id"] for r in rows if (r[first]-D(".5"))*(r[second]-D(".5"))<0]
    return dict(first=first,second=second,games=len(rows),signed_pp=sum(diffs)/len(rows),
                absolute_pp=sum(map(abs,diffs))/len(rows),largest_pp=max(map(abs,diffs)),
                different_favorites=len(flips),ids="|".join(flips))


def sources(root,folder,digest,name):
    path = root/folder
    receipt = pin((path/"receipts.json").read_bytes(),digest)
    meta = json.loads(receipt)
    pub,league = meta[name],meta["score.json"]
    for filename,x in meta.items():
        assert x["status"]==200 and x["url"]==x["final"] and dt.fromisoformat(x["requested"])<dt.fromisoformat(x["received"])
        pin((path/filename).read_bytes(),x["sha256"])
    assert league["url"].split("?")[0]=="https://api-web.nhle.com/v1/score/"+native.DAY
    return dict(directory=folder,receipt_sha=digest,url=pub["final"],received=pub["received"],
                sha256=pub["sha256"],official=league["url"],official_received=league["received"],
                official_sha=league["sha256"])


def run(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-30-nhl-external-editions-protocol.md",PLAN)
    result = native.run(root)
    pairs = result["dec30_export_pairs"]
    assert table(pairs).encode()==local(HERE/"dec30_export_pairs.csv",PAIRS)
    source = {r["path"]:r for r in result["dec30_export_sources"]}
    def read(k):
        return records(pin((root/native.ROOT/k).read_bytes(),source[k]["sha256"]))
    delivered = [r for r in read("delivery.csv") if r["market"]=="ML"]
    missing = [r for r in delivered if r["model"]=="V15 Conditional Count"]
    assert len(delivered)==30 and len(missing)==10 and all(not x["p_win"] and not x["forecast_version"] for x in missing)
    rows = {}
    for p in pairs:
        row = dict(game_id=p["id"],away=p["away"],home=p["home"],start_utc=p["start_utc"])
        for k,v in (("day0",DAY0),("week8",native.W8)):
            file = native.S+k+"_all.csv"
            row[k] = matched(p,v,read(file),delivered)
            row[k+"_hours"] = horizon(p["start_utc"],source[file]["received"])
        rows[p["id"]] = row
    pc.method(root)
    log = []
    for label,folder,digest in PC:
        name = "dated.html" if label=="pre" else "puckcast.html"
        meta = sources(root,folder,digest,name)
        info,items,games,extras,cards,_ = pc.load_page(root,"30",folder,digest)
        assert items.keys()==rows.keys()
        log.append(dict(**meta,edition=info["edition"],updated=info["updated_et"],
                        modified=info["page_modified"],accepted=len(items)))
        forecasts = []
        for key,row in rows.items():
            f = pc.forecast(items[key],games[key],row,info,cards[row["away"],row["home"]])
            forecasts.append(f)
            row[label] = binary(f["p_away"],f["p_home"])
            row[label+"_hours"] = horizon(row["start_utc"],meta["received"])
            for flag in ("market","goalies","rest"):
                row[label+"_"+flag] = int(extras[key].get(flag) not in (None,"$undefined"))
            row[label+"_lens"] = items[key]["lens_prob_home"]
        if label=="pre":
            assert table(forecasts).encode()==local(HERE/"puckcast_dec30_preliminary_ml.csv",PRE)
    for folder,digest in STALE:
        meta = sources(root,folder,digest,"momentum.html")
        assert meta["url"].split("?")[0]=="https://www.renenunez.dev/nhl/games"
        html = (root/folder/"momentum.html").read_text(encoding="utf8").replace(chr(92)+chr(34),chr(34))
        dates = set(re.findall(r'"game_date":"(.{10})"',html))
        ids = set(re.findall(r'"game_id":"?([0-9]+)',html))
        assert dates=={"2026-12-29"} and len(ids)==11 and not ids.intersection(rows)
        log.append(dict(**meta,edition="STALE_2026-12-29",updated="",modified="",accepted=0))
    data = list(rows.values())
    return dict(dec30_editions_games=data,
                dec30_editions_comparisons=[compare(data,x,y) for x,y in combinations(NAMES,2)],
                dec30_editions_sources=log,puckcast_dec30_gameday_ml=forecasts)


if __name__=="__main__":
    for name,rows in run(Path(sys.argv[1])).items():
        if "--save" in sys.argv:
            write_once(name,table(rows))
        else:
            print(name,len(rows))
