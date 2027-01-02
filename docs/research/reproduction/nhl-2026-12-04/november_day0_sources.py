"""Cross-check November source files, Day-0 clocks, training denominators and market anchors."""
import ast
from collections import Counter,defaultdict
from io import BytesIO
import json
from pathlib import Path
from statistics import mean
import sys
from zipfile import ZipFile

import pandas as pd

import november_day0 as day0
import november_linkage as nl
import november_receipts as nr
from count_forward import records,table
from day0_price_lineage import games,verify_pair,router
from structural_totals_replay import SCHEDULE

NOV6 = "09a2c9837121da564771beea093705cbe406bf790ebf6cea07708f44699813ef"
NOV11 = "6e649ab2c3cf1affd3d771cfccfc9be1ce3133a644c4154b9a3b6a14f4d21940"
V13 = "ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12"
SCHED = "79ddbe13affd746bb33044494258bcd51a80018c38f933072cca6338daa260e8"
EXTRACT = "4f1ae4604499c75224597ac4d2199b90a7e3727e14454de10f5b601a6465b2b8"
BUILD = "705de616aec07a20ee553aa55a963a00794689685ac835cf1d168e87bc00da82"
ADAPTER = "8e0c796f23e6a73a9232d1b56727072bf57ec420aa7bbcb9f26de92fdf36f1c2"


def late(root,downloads,history,regenerated):
    batches = ("events","market_quotes","model_scores")
    path = root.parent/"CROSS_SPORT_PIPELINE_V2/PHASE_V2/fixtures/FIVE_SPORT_20261111_0039CST_V1_CANONICAL_IMPORT.json"
    fixture = json.loads(nl.pin(path.read_bytes(),NOV11))
    for key,rows in zip(batches,history[:3],strict=True):
        a = [r for r in fixture[key] if r["sport"]=="NHL"]
        b = [r for r in rows if r["batch_id"]==nl.LAST]
        assert len(a)==len(b) and all(r in b for r in a)
        assert len(set(json.dumps(r,sort_keys=True) for r in a))==len(a)
    scores,board = regenerated[nl.LAST]
    assert day0.digest(board)==history[3][nl.LAST,day0.BOARD]
    assert (nl.LAST,day0.SCORE) not in history[3]
    raw = pd.read_csv(BytesIO(scores),float_precision=None)
    parsed = raw.astype(object).where(raw.notna(),None).to_dict(orient="records")
    assert parsed==[json.loads(r["source_row_json"]) for r in fixture["model_scores"] if r["sport"]=="NHL"]
    for batch,(raw,board) in regenerated.items():
        if batch!=nl.LAST:
            assert nr.multiset(records(raw))==nr.multiset(json.loads(s["source_row_json"])
                for s in history[2] if s["batch_id"]==batch)
    path = downloads/"BOVADA_FIVE_SPORT_NOV7_RETRY_QUOTE_AND_SCORING_SNAPSHOT.zip"
    with ZipFile(BytesIO(nl.pin(path.read_bytes(),nr.ARCHIVES[nl.RETRY]))) as z:
        nl.pin(z.read("scripts/score_nhl_day0_nov7.py"),ADAPTER)
        nl.pin(z.read("models/nhl_day0_production.py"),day0.DAY0)
        assert regenerated[nl.RETRY]==(z.read(day0.SCORE),None)
        board = nl.pin(z.read(day0.BOARD),history[3][nl.RETRY,day0.BOARD])
        assert nr.multiset(r for r in records(board) if r["pregame"]=="True")==nr.multiset(
            json.loads(r["raw_board_json"]) for r in history[0] if r["batch_id"]==nl.RETRY)


def early(downloads,history,official):
    path = downloads/"FIVE_SPORT_SCORING_SNAPSHOT_20261106.zip"
    events,quotes,scores,_ = history
    obs = {e["event_id"]:e for e in events if e["batch_id"]==nl.START}
    with ZipFile(BytesIO(nl.pin(path.read_bytes(),NOV6))) as z:
        script = nl.pin(z.read("scripts/build_five_sport_snapshot.py"),BUILD)
        extract = nl.pin(z.read("scripts/extract_bovada_board.py"),EXTRACT)
        assert b"fromtimestamp(path.stat().st_mtime" in extract
        prior, = [ast.literal_eval(n.value) for n in ast.parse(script).body
                  if isinstance(n,ast.Assign) and ast.unparse(n.targets[0])=="prior"]
        board = z.read("quotes/nhl_game_lines.csv")
        assert day0.digest(board)==next(r["source_sha256"] for r in quotes if r["batch_id"]==nl.START)
        assert nr.multiset(records(board))==nr.multiset(json.loads(r["raw_board_json"]) for r in obs.values())
        scores6 = [r for r in scores if r["batch_id"]==nl.START]
        score = z.read("scoring/nhl_research.csv")
        assert all(s["source_sha256"]==day0.digest(score) for s in scores6)
        assert nr.multiset(records(score)*2)==nr.multiset(json.loads(s["source_row_json"]) for s in scores6)
        assert len(prior)==len(records(score))==3
        for row in records(score):
            p,price,_,tier = prior[row["Game"]]
            e, = [e for e in obs.values() if e["game"]==row["Game"]]
            key = official[nl.group(e)]["matchup"]
            assert (price,nl.num(p))==(nr.MORNING[key][0],nl.num(nr.MORNING[key][1]))
            assert float(row["V15_P"])==p and row["V15_Tier"]==tier and int(float(row["Current_Under_Odds"]))!=price
        raw = z.read("raw/NHL_bovada_20261106.json")
        block, = json.loads(raw)
    assert len(block["events"])==len(obs)==14
    ledger = []
    for event in block["events"]:
        e = obs.pop(event["id"])
        assert not event["live"] and event["description"]==e["game"] and event["status"]=="U"
        assert "https://www.bovada.lv/sports"+event["link"]==e["bovada_url"]
        assert event["startTime"]==int(nl.dt(e["start_utc"]).timestamp()*1000)
        if not e["physical_game"]:
            assert e["game"]=="Away Goals @ Home Goals"
            continue
        assert event["sport"]=="HCKY" and event["type"]=="GAMEEVENT"
        assert {t["home"]:t["name"] for t in event["competitors"]}=={True:e["home"],False:e["away"]}
        lines, = [g for g in event["displayGroups"] if g["description"]=="Game Lines" and g["defaultType"] and not g["alternateType"]]
        index = {(q["market"],q["side"]):q for q in quotes if nl.group(q)==nl.group(e)}
        assert len(index)==6
        for m in lines["markets"]:
            period = m["period"]
            if not period["main"] or period["live"] or period["description"]!="Game":
                continue
            market = {"2W-12":"Moneyline","2W-HCAP":"Spread","2W-OU":"Total"}[m["key"]]
            assert m["status"]=="O" and len(m["outcomes"])==2
            for o in m["outcomes"]:
                side = {"A":"Away","H":"Home","O":"Over","U":"Under"}[o["type"]]
                q = index.pop((market,side))
                p = o["price"]
                assert o["status"]=="O" and o["description"]==(side if market=="Total" else e[side.lower()])
                assert nl.num(p["american"])==nl.num(q["odds_american"]) and nl.num(p.get("handicap"))==nl.num(q["line"])
                ledger.append(dict(event_id=e["event_id"],nhl_id=official[nl.group(e)]["nhl_id"],quote_id=q["quote_id"],
                    cohort=e["quote_cohort_id"],quote_time=e["quote_captured_utc"],clock="FILE_MTIME",
                    event_page=e["bovada_url"],feed_url="UNVERIFIED",market=market,side=side,
                    line=q["line"],american=q["odds_american"],market_id=m["id"],outcome_id=o["id"],
                    price_id=p["id"],raw_sha256=day0.digest(raw),enrollment="BLOCKED"))
        assert not index
    assert not obs and len(ledger)==78
    for key,n in (("market_id",39),("price_id",78),("quote_id",78),("outcome_id",78)):
        assert len({r[key] for r in ledger if r[key]})==n
    return ledger


def push_history(downloads,measurements):
    g = games(nl.pin((downloads/"NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv").read_bytes(),V13))
    with ZipFile(downloads/"NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip") as z:
        schedule = json.loads(nl.pin(z.read(SCHEDULE),SCHED))
    reference = {str(r["game_id"]):r for r in schedule if r["game_type"]=="R" and 2021<=r["season"]<=2025}
    assert len(reference)==6116
    path,controls,*_ = day0.inputs()
    _,params = day0.frozen(path,controls,"accurate")
    pairs = defaultdict(dict)
    for r in records(controls.read_bytes()):
        if r["market"]=="OU":
            assert r["side"] not in pairs[r["game_id"]]
            pairs[r["game_id"]][r["side"]] = r
    assert len(pairs)==1635
    by_line = defaultdict(list)
    rt = router()
    for ident,pair in pairs.items():
        stored = g[ident]
        verify_pair(rt,stored,"OU",pair)
        ref = reference[ident]
        assert ref["game_state"]=="OFF"
        assert (ref["game_date"],ref["away_team_abbr"],ref["home_team_abbr"])==(stored["date"],stored["away_abbr"],stored["home_abbr"])
        line = float(stored["total_line"])
        goals = ref["away_score"]+ref["home_score"]
        for side,row in pair.items():
            assert int(row["push"])==int(goals==line)
            if goals!=line:
                assert float(row["outcome"])==float(goals>line if side=="over" else goals<line)
        by_line[line].append((ref["season"],ref["game_date"],int(goals==line),stored["total_source"]))
    result = []
    for line,rows in sorted(by_line.items()):
        param = params["OU|over|"+rt["total_segment"]("over",line)]
        opposite = params["OU|under|"+rt["total_segment"]("under",line)]
        assert param["push_rate"]==opposite["push_rate"]
        applied = param["push_rate"] if line.is_integer() else 0.
        obs = [(event,push) for event,market,x,side,push,_ in measurements if market=="OU" and x==line and side=="Over"]
        assert all(push==applied for _,push in obs)
        pushes = sum(r[2] for r in rows)
        result.append(dict(line=line,band=param["segment"],games=len(rows),dates=len({r[1] for r in rows}),
            first=min(r[1] for r in rows),last=max(r[1] for r in rows),workbook=sum(r[3]=="Workbook" for r in rows),
            exact_pushes=pushes,observed_training_rate=pushes/len(rows),band_games=param["training_quotes"],
            band_pushes=param["training_quotes"]-param["training_resolved"],frozen_rate=applied,
            november_boards=len(obs),november_games=len({e for e,_ in obs})))
    assert sum(r["november_boards"] for r in result)==46
    return result


def contrasts(measurements):
    result = []
    for market in ("ML","PL","OU"):
        unique = defaultdict(list)
        for event,m,_,_,_,diff in measurements:
            if m==market:
                unique[event].append(diff)
        assert Counter(map(len,unique.values()))=={2:22,4:12}
        result.append(dict(market=market,games=len(unique),sides=sum(map(len,unique.values())),
            mean_abs_conditional_delta=mean(mean(v) for v in unique.values()),
            max_abs_conditional_delta=max(max(v) for v in unique.values())))
    return result


def write_reconstruction(folder,recovered):
    # Private, labeled working evidence. Never alter the original catalog.
    folder.mkdir(exist_ok=True)
    scores,board = recovered[nl.LAST]
    for key,raw in ((day0.SCORE,scores),(day0.BOARD,board)):
        p = folder/("RECONSTRUCTED_"+key)
        if not p.exists():
            with p.open("xb") as f:
                f.write(raw)
        assert p.read_bytes()==raw


def run(data,root,downloads):
    history = nl.read(data)
    nl.audit(*history)
    official = {(r["batch"],r["event_id"]):r for r in records(nl.pin(
        (day0.HERE/"november_receipts_games.csv").read_bytes().replace(b"\r\n",b"\n"),
        "374b6fa35b74abf6c32347ff4ac7fa83f73383f5b18590f8798ea9a67bc5e1b6"))}
    summary,measurements,recovered = day0.build("accurate")
    late(root,downloads,history,recovered)
    sides = early(downloads,history,official)
    training = push_history(downloads,measurements)
    diagnostics = contrasts(measurements)
    for name,rows in [("exports",summary),("differences",diagnostics),("pushes",training),("nov6",sides)]:
        nl.write_once("november_day0_"+name,table(rows))
    write_reconstruction(root/"NHL_NOV11_RECONSTRUCTED_20261229",recovered)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
