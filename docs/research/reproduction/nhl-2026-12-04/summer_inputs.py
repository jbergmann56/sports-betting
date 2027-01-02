"""Trace the 2024 opening fixtures to prior-season inputs and literal workbook cells."""
from collections import defaultdict
import csv
from datetime import date,datetime,timedelta
from hashlib import sha256
from io import BytesIO,StringIO
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import edition_workbook_cells as wc
import early_season_srs_replay as srs
from league_srs_clock import end_report
from v11_selection import HERE, local, records, csv_report, write_once

GAMES = {"2024020001","2024020003","2024020004","2024020005"}
PREV = "NHL_PREVIOUS_YEAR_CLOSURE_20261229"
STRENGTH = "261b376d3def46102fed6cc4be71869748fad4102720aceeabcb3dc1b54be40f"


def workbook(bundle):
    """Check only approved date, team, market and timing fields."""
    with ZipFile(bundle) as z:
        raw = z.read("upload/NHL_DB_Gamble91.xlsx")
        payload = z.read("data/workbook_payload.json")
    assert sha256(raw).hexdigest()==wc.BOOK and sha256(payload).hexdigest()==wc.PAYLOAD
    data = json.loads(payload)
    with ZipFile(BytesIO(raw)) as z:
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        strings = ["".join(t.itertext()) for t in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    cells = {c.get("r"):c for c in sheet.findall(".//{*}c")}
    def get(col,n):
        c = cells.get(col+str(n))
        if c is None:
            return None
        f = c.find("{*}f")
        if col=="Q" and n!=1:
            assert f is not None and f.get("t")=="shared" and f.get("si")=="1057"
            if n==2597:
                assert f.get("ref")=="Q2597:Q2618" and f.text=="IF(R2597>=-110,1.5,-1.5)"
            else:
                assert not f.text
        else:
            assert f is None
        value = c.findtext("{*}v")
        return strings[int(value)] if c.get("t")=="s" else value
    assert all(get(c,1)==v.split("_",1)[1] for c,v in wc.COLS.items())
    result = {}
    for s in data["source"]:
        if not s["game_id"] or str(int(s["game_id"])) not in GAMES:
            continue
        gid,n = str(int(s["game_id"])),s["source_row"]
        assert s["game_id"]==int(gid) and gid not in result and s["identity_status"]=="exact"
        assert s["price_mapping_ambiguous"]==1 and s["source_feature_timing"]=="unverified_original"
        original = data["raw"][n-2]
        assert n==original["source_row"]
        values = {col:get(col,n) for col in wc.COLS}
        for col,k in wc.COLS.items():
            x = values[col]
            if col=="C":
                assert (date(1899,12,30)+timedelta(days=int(x))).isoformat()==s["date"]==original[k][:10]
            elif col in ("R","S","AL","AM"):
                assert x is None and original[k] is None
            elif col in ("O","P","Q","T"):
                assert float(x)==original[k]
            else:
                assert x==original[k]
        assert float(values["Q"])==1.5
        over,under = map(wc.price,values["U"].strip().split("/"))
        result[gid] = dict(row=n,date=s["date"],away=s["away"],home=s["home"],total=float(values["T"]),
            over=over,under=under,O=int(values["O"]),P=int(values["P"]),Q="SHARED_FORMULA_BLANK_R",
            quote_time="UNKNOWN",mapping="AMBIGUOUS")
    assert {k:v["row"] for k,v in result.items()}=={"2024020003":2597,"2024020004":2598,"2024020005":2599}
    return result


def prior_reports(root,schedule):
    prior = sorted((r for gid,r in schedule.items() if gid.startswith("202302")),key=lambda r:r["start_time_utc"])
    latest = {r[k]:r["game_id"] for r in prior for k in ("away_abbr","home_abbr")}
    assert len(prior)==1312 and len(latest)==32
    out = {}
    for gid in sorted(set(latest.values())):
        r = end_report(root/PREV,schedule[gid])
        assert r["url"]==r["effective_url"]
        assert datetime.fromisoformat(r["request_utc"])<datetime.fromisoformat(r["received"])
        out[gid] = dict(clubs=" ".join(sorted(t for t in latest if latest[t]==gid)),**r)
    assert len(out)==19
    return latest,out


def prior_inputs(home,book,schedule):
    archive = home/"Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip"
    solved = list(srs.audit(archive))
    expected = records(local(HERE/"early_season_srs_replay.csv",STRENGTH))
    assert [list(r.values()) for r in expected]==[list(map(str,r)) for r in solved]
    ratings = {r["team"]:r for r in expected}
    with ZipFile(archive) as z:
        name, = [n for n in z.namelist() if "WALK_FORWARD_SEGMENT_PREDICTIONS" in n]
        rows = [r for r in csv.DictReader(StringIO(z.read(name).decode("utf-8-sig"))) if r["game_id"] in GAMES]
        source = json.loads(z.read("nhl_validation/data/raw/modern_nhl_schedule.json"))
    counts = defaultdict(lambda:[0,0,0])
    seen = set()
    for g in source:
        if g["season"]!=2024 or g["game_type"]!="R" or g["game_state"] not in ("OFF","FINAL"):
            continue
        gid = str(g["game_id"])
        assert gid in schedule and gid.startswith("202302") and gid not in seen
        seen.add(gid)
        for side,other in (("away","home"),("home","away")):
            team = g[side+"_team_abbr"]
            assert schedule[gid][side+"_abbr"]==team
            totals = counts[team]
            totals[0]+=1
            totals[1]+=g[side+"_score"]
            totals[2]+=g[other+"_score"]
    assert len(seen)==1312
    inputs,tracks = {},{}
    for r in rows:
        gid,track = r["game_id"],r["track"]
        assert (gid,track) not in tracks and r["prior_missing"]=="0"
        assert r["srs_input_regime"]=="previous_season" and r["season_end"]=="2025"
        assert all(r[k]=="2024" for k in ("base_fit_through_season","base_calibration_through_season",
                                          "prediction_fit_through_season"))
        assert r["date"]==schedule[gid]["date"] and not r["ml_source_row"] and not r["pl_source_row"]
        if track=="OU_price":
            v = book[gid]
            assert (v["date"],v["away"],v["home"])==(r["date"],r["away_abbr"],r["home_abbr"])
            assert (v["row"],v["total"],v["over"],v["under"])==(
                int(r["total_source_row"]),float(r["line"]),int(r["over_price"]),int(r["under_price"]))
        tracks[gid,track] = r["line"]
        for side in ("away","home"):
            team = r[side+"_abbr"]
            assert schedule[gid][side+"_abbr"]==team
            src = "ARI" if team=="UTA" else team
            assert ratings[team]["prior_team"]==src and r[side+"_srs_source_season"]=="2024"
            assert r[side+"_games_before"]=="0"
            assert not any(r[side+"_"+k] for k in ("days_since_game","win_pct_before","gf_last5","ga_last5",
                                                     "gf_last10","ga_last10"))
            n,gf,ga = counts[src]
            assert n==82 and abs(float(r[side+"_gf"])-gf/n)<1e-8 and abs(float(r[side+"_ga"])-ga/n)<1e-8
            estimate = float(r[side+"_model_srs"])
            assert estimate==float(r[side+"_prior_season_srs"])
            assert abs(estimate-float(ratings[team]["recomputed_srs"]))<1e-8
            entry = dict(game_id=gid,side=side,team=team,source_team=src,previous_games=n,gf=gf,ga=ga,
                         prior_srs=r[side+"_model_srs"],current_games=0,rolling_rates="ABSENT",
                         fit_through_season=2024,role="holdout_2025",issuance="UNVERIFIED")
            assert inputs.setdefault((gid,side),entry)==entry
    assert set(tracks)=={(g,m+"_outcome") for g in GAMES for m in ("ML","PL","OU")}|{(g,"OU_price") for g in book}
    return inputs,tracks
