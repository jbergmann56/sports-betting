"""Trace the full Q2597 shared formula block without using settlements or generating prices."""
from collections import defaultdict
from datetime import date,datetime,timedelta
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import edition_workbook_cells as original
from count_forward import HERE, local, records, table
from ml_pl_editions_replay import BASE, BOOKS, MASTER, OBS, V3, V3_HASH, select_book, verify_selection
from workbook_market_origins import SOURCE, WORKBOOK, source_cells

PRED = "outputs/nhl_segments_2025/NHL_WALK_FORWARD_SEGMENT_PREDICTIONS_2023_2025.csv"
BOARD = "outputs/nhl_segments_2025/NHL_2025_SCORING_BOARD.csv"
PINS = {
    WORKBOOK:original.BOOK, "data/workbook_payload.json":original.PAYLOAD,
    SOURCE:"544ae12fca6485420b9a05064eb3a1ea0ffd9a7c48e99f611845fe4a99aecbd6",
    "scripts/rebuild_nhl.py":"761bd9e1a345672f79edd2f150dc1aeca5b06b8c7ffcf633e29f0005ee337b3b",
    "nhl_validation/segment_nhl.py":"daff0ce38266d27d0567b1f452c1cda53743c6739acc18e4bf21470206e28657",
    MASTER:"9eeb84d9a7a201380aa6118c14bfa03b59330172ee6ddbc351041274c2cb341f",
    PRED:"d79c2470637b94667948698c4dabd824ee230636d16ea4121b34d651aadcf902",
    BASE:"efbe22cf54d97d5c88ae32f216ab5df22988371716290c650eb4f64d9b22289b",
    BOARD:"6754311dc1bc0c46ebb2ac2de4d02693032be3735ea6711f31f820d38b2def87",
    V3:V3_HASH, OBS:"a09cb6ab0922afb225cb2112595bba50672807638cf215f1699482fed8243278",
}
SEGMENTS = "cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96"
REPAIR = "508bde322897706e25da16e6ccc4f13c4c863caa06382a3cee9e6be10ac65bd2"
EMPTY = ("ml_away","ml_home","ml_source","ml_snapshot","ml_source_row","pl_away",
         "pl_price_away","pl_price_home","pl_source","pl_snapshot","pl_source_row")


def checked(z,k):
    b = z.read(k)
    assert sha256(b).hexdigest()==PINS[k]
    return b


def inspect_source(bundle):
    with ZipFile(bundle) as z:
        cells,formulas = source_cells(checked(z,WORKBOOK))
        p = json.loads(checked(z,"data/workbook_payload.json"))
        sources = records(checked(z,SOURCE))
        code = checked(z,"scripts/rebuild_nhl.py").decode().splitlines()
    assert "typ=='SPREAD' and ml_a is None and ml_h is None" in code[187]
    assert "not z.price_mapping_ambiguous" in code[325]
    block = set(range(2597,2619))
    assert {int(r["source_row"]) for r in sources if r["price_mapping_ambiguous"]=="1"}==block
    assert {r["source_row"] for r in p["source"] if r["price_mapping_ambiguous"]}==block
    assert {int(k[1:]) for k,v in formulas.items() if k.startswith("Q") and v[1]=="1057"}==block
    assert formulas["Q2597"]==("IF(R2597>=-110,1.5,-1.5)","1057","Q2597:Q2618")
    matches = {}
    for r in sources:
        n = int(r["source_row"])
        if n not in block:
            continue
        g = str(int(float(r["game_id"])))
        a = p["source"][n-2]
        c = cells[n]
        assert g not in matches and n==a["source_row"] and int(g)==a["game_id"]
        assert r["source_type"]=="SPREAD" and r["identity_status"]=="exact" and r["reversed_orientation"]=="0"
        assert r["source_feature_timing"]=="unverified_original"
        assert all(c.get(k) is None for k in ("R","S","AL","AM"))
        assert all(f"{k}{n}" not in formulas for k in ("C","K","L","O","P","R","S","T","U","AL","AM"))
        assert not r["source_ml_away"] and not r["source_ml_home"]
        assert c["Q"]=="1.5" and (c["K"],c["L"])==(r["source_away"],r["source_home"])
        assert str(date(1899,12,30)+timedelta(days=int(c["C"])))==r["date"]==a["date"]
        odds = list(map(original.price,c["U"].strip().split("/")))
        assert len(odds)==2
        for k,value in zip(("pl_price_away","pl_price_home","pl_away","total","over_price","under_price"),
                           [c["O"],c["P"],c["Q"],c["T"],*odds],strict=True):
            assert float(r["source_"+k])==float(value)==a["source_"+k]
        matches[g] = r
    assert len(matches)==22
    return matches


def extract(z,k,ids,sub=None):
    found = defaultdict(dict)
    for r in records(checked(z,k)):
        gid = r["game_id"]
        if gid not in ids:
            continue
        key = r[sub] if sub else "row"
        assert key not in found[gid]
        found[gid][key]=r
    assert set(found)==set(ids)
    return found


def verify_contract(source,old,pseudo,tracks,board,direct):
    assert set(tracks)=={"ML_outcome","PL_outcome","OU_outcome","OU_price"}
    assert set(board)=={"ML","PL","OU"}
    total = tuple(float(source["source_"+k]) for k in ("total","over_price","under_price"))
    for r in (old,pseudo,*tracks.values(),direct):
        assert (r["date"],r["away_abbr"],r["home_abbr"])==(source["date"],source["away"],source["home"])
        assert r["validation_role"]=="holdout_2025"
        assert r["pl_eligible"]=="0" and all(r[k]=="" for k in EMPTY if k.startswith("pl_"))
        if r is not direct:
            assert r["ml_eligible"]=="0" and all(r[k]=="" for k in EMPTY)
        assert r["total_source"]=="Workbook" and r["total_snapshot"]=="capture_time_unknown"
        assert float(r["total_source_row"])==float(source["source_row"])
        assert tuple(float(r[k]) for k in ("total_line","over_price","under_price"))==total
    for k,r in tracks.items():
        assert r["prediction_fit_through_season"]=="2024"
        if k=="OU_price":
            assert tuple(float(r[f]) for f in ("line","home_price","away_price"))==total
        else:
            assert not r["home_price"] and not r["away_price"]
    assert tracks["PL_outcome"]["line"]=="-1.5" and tracks["OU_outcome"]["line"]=="6.5"
    for k,r in board.items():
        assert (r["date"],r["away_abbr"],r["home_abbr"])==(source["date"],source["away"],source["home"])
        if k=="OU":
            assert r["price_available"]=="True" and "timing unverified" in r["probability_basis"]
            assert tuple(float(r[f]) for f in ("quoted_line","home_or_over_odds","away_or_under_odds"))==total
        else:
            assert r["price_available"]=="False" and not r["quoted_line"]
            assert not r["home_or_over_odds"] and not r["away_or_under_odds"]
    assert board["PL"]["diagnostic_reference_line"]=="-1.5"
    return total


def repair(d,books):
    assert d["ml_eligible"]=="1" and d["ml_source"]=="SportsbookReview dated multi-book page"
    assert d["ml_snapshot"]=="historical_latest_pregame_consistent"
    assert set(books)==set(BOOKS)
    for r in books.values():
        assert r["identity_match_status"]=="exact_date_away_home"
        assert r["observation_eligible"]=="1" and r["outcome_used_for_selection"]=="0"
        assert datetime.fromisoformat(r["start_time_utc"])==datetime.fromisoformat(d["start_time_utc"])
        for k,v in (("date","game_date_eastern"),("away_abbr","away_abbr"),("home_abbr","home_abbr"),
                    ("ml_direct_source_url","source_url"),("ml_direct_source_page_sha256","source_page_sha256"),
                    ("ml_direct_sbr_game_id","sbr_game_id")):
            assert d[k]==r[v] and r[v]
    winner,fallback = select_book(list(books.values()))
    assert not fallback and winner==d["ml_direct_selected_book"]
    chosen = books[winner]
    assert chosen["model_observation_id"]==d["ml_direct_observation_id"] and verify_selection(d,chosen)
    return dict(book=winner,observation_id=chosen["model_observation_id"],
                retained=sum(v["latest_pregame_consistent"]=="1" for v in books.values()),
                sbr_game_id=chosen["sbr_game_id"],source_url=chosen["source_url"],
                page_hash_in_archive=chosen["source_page_sha256"])


def trace(downloads,root):
    bundle = downloads/"NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip"
    package = downloads/"NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip"
    direct = root/"NHL_RESEARCH_20261205_RECOVERED/NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip"
    assert sha256(package.read_bytes()).hexdigest()==SEGMENTS and sha256(direct.read_bytes()).hexdigest()==REPAIR
    source = inspect_source(bundle)
    with ZipFile(package) as z:
        code = checked(z,"nhl_validation/segment_nhl.py").decode().splitlines()
        assert "if market else -1.5" in code[145] and "if market else 6.5" in code[152]
        old,pseudo = (extract(z,k,source) for k in (MASTER,BASE))
        tracks,board = extract(z,PRED,source,"track"),extract(z,BOARD,source,"market")
    with ZipFile(direct) as z:
        later,obs = extract(z,V3,source),extract(z,OBS,source,"book")
    matched = defaultdict(list)
    for r in records(local(HERE/"edition_workbook_cells.csv",
            "98bfcfb667df9f7804937518c3f70588ba9efcb1616a888d44df1d8367d88c9d")):
        assert r["game_id"] in source and r["price_source_row"]==source[r["game_id"]]["source_row"]
        matched[r["game_id"]].append(r["capture_utc"])
    assert len(matched)==12
    rows = []
    for gid,s in source.items():
        d = later[gid]["row"]
        total,over,under = verify_contract(s,old[gid]["row"],pseudo[gid]["row"],tracks[gid],board[gid],d)
        rows.append(dict(game_id=gid,date=s["date"],away=s["away"],home=s["home"],source_row=s["source_row"],
            source_status="AMBIGUOUS_OP_FORMULA_Q",original_ml="UNPRICED",original_pl="UNPRICED",
            pl_diagnostic=board[gid]["PL"]["diagnostic_reference_line"],ou_diagnostic=tracks[gid]["OU_outcome"]["line"],
            workbook_total=total,over=int(over),under=int(under),ou_capture="UNKNOWN",
            separate_bovada_ou_matches=len(matched.get(gid,[])),v3_ml_away=d["ml_away"],v3_ml_home=d["ml_home"],
            **repair(d,obs[gid]),v3_pl="UNPRICED",forecast_issuance="UNVERIFIED",replay="BLOCKED"))
    return rows


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    body = table(trace(*map(Path,sys.argv[1:])))
    path = HERE/"workbook_formula_trace.csv"
    if path.exists():
        assert path.read_text(encoding="utf8")==body
    else:
        with path.open("x",encoding="utf8",newline="") as f:
            f.write(body)
    print(path.name,sha256(body.encode()).hexdigest())
