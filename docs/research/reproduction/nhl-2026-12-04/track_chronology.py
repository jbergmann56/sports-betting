"""Audit original forecast metadata, market definitions and season labels, without scoring."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import sys
from zipfile import ZipFile

from count_forward import HERE, local, records, table
from edition_24h import read
from nhl_club_clock import index
from workbook_formula_trace import BASE, EMPTY, MASTER, PRED, SEGMENTS, checked

ROLES = {2023:"Schema selection",2024:"Forward validation",2025:"2025 final test"}
SOURCES = {"ML":("ml","ml_home","ml_away"),"PL":("pl","pl_price_home","pl_price_away"),
           "OU":("total","over_price","under_price")}
KEYS = ("date","start_time_utc","season_end","season_label","game_type","away_abbr","home_abbr",
        "validation_role","feature_cutoff_exclusive","analysis_week","week_origin","srs_input_regime",
        "home_history_through","away_history_through","away_srs_source_season","home_srs_source_season",
        "ml_eligible","pl_eligible","over_roi_eligible","under_roi_eligible","total_line","over_price",
        "under_price","total_source","total_source_row","total_snapshot",*EMPTY)


def conditions(r,year):
    assert r["validation_role"]==("holdout_2025" if year==2025 else "development")
    assert r["evaluation_status"]==ROLES[year] and r["champion_schema_selected_in"]=="2023"
    assert all(int(r[k])==year-1 for k in ("base_fit_through_season","base_calibration_through_season",
                                           "prediction_fit_through_season"))
    assert r["date"]==r["feature_cutoff_exclusive"]
    assert r["srs_input_regime"]==("previous_season" if int(r["analysis_week"])<=7 else "current_season_pregame")
    for side in ("away","home"):
        assert int(r[side+"_srs_source_season"])==year-int(int(r["analysis_week"])<=7)
        assert not r[side+"_history_through"] or r[side+"_history_through"]<r["date"]
    family,kind = r["track"].split("_")
    assert r["champion_schema"]==("1" if r["track"]=="ML_outcome" else "0")
    field,first,second = SOURCES[family]
    if kind=="price":
        assert r[field+"_source"]=="Workbook" and r[field+"_snapshot"]=="capture_time_unknown"
        assert r["home_price"]==r[first] and r["away_price"]==r[second] and r[first] and r[second]
        if family=="ML":
            assert not r["line"]
        elif family=="PL":
            assert float(r["line"])==-float(r["pl_away"])
        else:
            assert float(r["line"])==float(r["total_line"])
    else:
        assert kind=="outcome" and not r["home_price"] and not r["away_price"]
        assert r["line"]=={"ML":"","PL":"-1.5","OU":"6.5"}[family]


def expected(m):
    result = {k+"_outcome" for k in SOURCES}
    for k,fields in (("ML",("ml_eligible",)),("PL",("pl_eligible",)),("OU",("over_roi_eligible","under_roi_eligible"))):
        if all(m[f]=="1" for f in fields):
            result.add(k+"_price")
    return result


def audit(package):
    assert sha256(package.read_bytes()).hexdigest()==SEGMENTS
    with ZipFile(package) as z:
        master = {r["game_id"]:r for r in records(checked(z,MASTER))}
        base = records(checked(z,BASE))
        forecasts = records(checked(z,PRED))
    assert len(master)==6551 and len(forecasts)==13604
    schedule = index()
    official,previous,last = {},{},{}
    for day,games in sorted(schedule.items()):
        for gid,g in games.items():
            official[gid]=g
            for side in ("away","home"):
                team = g[side+"_abbr"]
                previous[gid,side]=last.get((gid[:4],team),"")
                last[gid[:4],team]=day
    assert len(official)==4198
    historical = {r["game_id"]:r for r in base if r["game_id"] in official}
    assert len(historical)==sum(r["game_id"] in official for r in base)==4198
    pair_rows = read("edition_market_pairs")
    archived = {r["game_id"] for r in pair_rows}
    price_keys = {(r["game_id"],r["market"]+"_price") for r in pair_rows if r["price_source_row"]}
    assert len(archived)==218 and len(price_keys)==28
    by_game = defaultdict(set)
    counts = Counter()
    detail = []
    for r in forecasts:
        gid,track = r["game_id"],r["track"]
        assert track not in by_game[gid]
        by_game[gid].add(track)
        year = int(gid[:4])+1
        g,m,b = official[gid],master[gid],historical[gid]
        assert all(r[k]==m[k]==b[k] for k in KEYS)
        assert int(r["season_end"])==year and r["game_type"]=={"02":"R","03":"P"}[gid[4:6]]
        assert all(r[k]==g[k] for k in ("date","season_label","start_time_utc","away_abbr","home_abbr"))
        assert all(r[s+"_history_through"]==previous[gid,s] for s in ("away","home"))
        conditions(r,year)
        counts[year,track,"all"]+=1
        if gid in archived:
            counts[year,track,"archive"]+=1
            assert (track.endswith("_price"))==((gid,track) in price_keys)
            detail.append({k:r[k] for k in ("game_id","date","track","season_end","validation_role",
                "evaluation_status","feature_cutoff_exclusive","away_history_through","home_history_through",
                "base_fit_through_season","base_calibration_through_season","prediction_fit_through_season",
                "champion_schema_selected_in","champion_schema","week_origin","srs_input_regime")})
            detail[-1].update(selection_season=int(year==2023),workbook_capture="UNKNOWN" if
                track.endswith("_price") else "NA",issuance="UNVERIFIED",replay="BLOCKED")
    assert set(by_game)==set(official) and len(detail)==682
    assert all(tracks==expected(master[gid]) for gid,tracks in by_game.items())
    result = []
    for year,label in ROLES.items():
        for k in SOURCES:
            for kind in ("outcome","price"):
                track = k+"_"+kind
                result.append(dict(year=year,stage=label,track=track,fit_through=year-1,schema_selected=2023,
                    all_rows=counts[year,track,"all"],archived_rows=counts[year,track,"archive"]))
    return result,sorted(detail,key=lambda d:(d["game_id"],d["track"]))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    for suffix,rows in zip(("summary","archive"),audit(Path(sys.argv[1])),strict=True):
        path = HERE/f"track_chronology_{suffix}.csv"
        body = table(rows)
        if path.exists():
            assert path.read_text(encoding="utf8")==body
        else:
            with path.open("x",encoding="utf8",newline="") as f:
                f.write(body)
        print(path.name,sha256(body.encode()).hexdigest())
