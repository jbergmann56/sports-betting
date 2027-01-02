"""Reconcile Nov 6-11 NHL model and quote identities without updating any database."""
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import sys
from zipfile import ZipFile

from count_forward import HERE, table

DATABASE = "55e8774b2c286df6d9f80c12b6afd81b2960ae8d37a63366df666a4868773577"
PACKAGE = "a6ab7b0a36a0bedf6c55a769396034208b1fc98fe83edf4e6ced00b81effa9e1"
START = "FIVE_SPORT_20261106_AFTERNOON_V1"
FIRST = "FIVE_SPORT_20261107_SATURDAY_PREVIEW_0310Z"
RETRY = "FIVE_SPORT_20261107_LATE_PREVIEW_0600Z"
LAST = "FIVE_SPORT_20261111_0039CST_V1"
MARKETS = {"Moneyline":"ML","Spread":"PL","Total":"OU"}
KEYS = {"Moneyline":("Away","Home"), "Spread":("Away","Home"), "Total":("Over","Under")}
dt = datetime.fromisoformat


def pin(data,digest):
    if sha256(data).hexdigest()!=digest:
        raise ValueError("Input identity changed")
    return data


def read(data):
    if not __debug__:
        raise RuntimeError("Assertions required")
    history = data/"history.sqlite"
    saved = pin(history.read_bytes(),DATABASE)
    with ZipFile(data/"GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip") as z:
        assert saved==z.read("GAMBLING_ROLLING_SCORING_HISTORY.sqlite")
    pin((data/"GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip").read_bytes(),PACKAGE)
    db = sqlite3.connect(history.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)
    db.row_factory = sqlite3.Row
    try:
        def get(name):
            return [dict(r) for r in db.execute("SELECT * FROM "+name+" WHERE sport='NHL'")]
        events,quotes,scores = map(get,("events","market_quotes","model_scores"))
        sources = {(r["batch_id"],r["source_name"]):r["file_sha256"] for r in db.execute(
            "SELECT batch_id,source_name,file_sha256 FROM source_files WHERE upper(source_name) LIKE '%NHL%'")}
    finally:
        db.close()
    assert (len(events),len(quotes),len(scores))==(60,360,558)
    assert len({r["quote_id"] for r in quotes})==360 and len({r["score_id"] for r in scores})==558
    return events,quotes,scores,sources


def num(x):
    if x is None or x=="":
        return None
    return Decimal("100") if x=="EVEN" else Decimal(str(x))


def group(r):
    return r["batch_id"],r["event_id"]


def shared(r,e):
    return all(r[k]==e[k] for k in ("batch_id","sport","event_id","game_key","quote_cohort_id","quote_captured_utc"))


def label(e,q):
    m = q["market"]
    if m=="Total":
        return q["side"]
    team = e[q["side"].lower()]
    return team if m=="Moneyline" else f"{team} {num(q['line']):+.1f}"


def validate_board(e,quotes):
    assert Counter((q["market"],q["side"]) for q in quotes)==Counter(
        (market,side) for market,sides in KEYS.items() for side in sides)
    r = json.loads(e["raw_board_json"])
    assert str(r["event_id"])==e["event_id"] and dt(r["captured_utc"])==dt(e["quote_captured_utc"])
    assert dt(r["start_utc"])==dt(e["start_utc"])>dt(e["quote_captured_utc"])
    assert all(r[k]==e[k] for k in ("away","home","game","bovada_url"))
    assert e["physical_game"]==e["pregame_quote"]
    for q in quotes:
        assert shared(q,e) and q["period"]=="Full game"
        assert q["quote_status"]==("OFFERED_PREGAME" if e["physical_game"] else "SPECIAL_NON_GAME")
        stem = q["side"].lower()
        m = q["market"]
        suffix = {"Moneyline":"_ml_odds","Spread":"_spread_odds","Total":"_odds"}[m]
        line = {"Moneyline":None,"Spread":stem+"_spread_line","Total":"total_line"}[m]
        assert num(q["line"])==num(r.get(line)) and num(q["odds_american"])==num(r[stem+suffix])


def resolve(row,event,quotes):
    assert shared(row,event) and event["physical_game"] and row["production_authorized"]==0
    src = json.loads(row["source_row_json"])
    if row["batch_id"]==START:
        assert row["market"]=="Total" and row["selection_side"]=="Under" and src["Game"]==event["game"]
        assert num(src["Line"])==num(row["quoted_line"]) and num(src["Current_Under_Odds"])==num(row["quoted_odds"])
        assert dt(src["Quote_Captured_UTC"])==dt(row["quote_captured_utc"])
        assert row["model_version"] in ("NHL_V15_FROZEN_MORNING","NHL_DAY0_APPROX_FROM_ROUNDED_EV")
        key = "V15_P" if row["model_version"]=="NHL_V15_FROZEN_MORNING" else "Day0_Approx_P"
        assert num(row["model_probability"])==num(src[key])
        selection = "Under"
    else:
        assert str(src["game_id"])==event["event_id"] and src["game"]==event["game"]
        assert dt(src["start_utc"])==dt(event["start_utc"]) and src["bookmaker"]=="Bovada"
        assert dt(src["quote_captured_utc"])==dt(row["quote_captured_utc"])
        assert src["model"]==row["model_version"] and src["model_role"]==row["model_role"]
        assert src["market"]==MARKETS[row["market"]]
        assert num(src["american_odds"])==num(row["quoted_odds"]) and num(src["line"])==num(row["quoted_line"])
        assert num(src["model_p_win"])==num(row["model_probability"])
        missing = row["model_version"] in ("NHL PL V1","NHL V15 Conditional Count")
        assert (row["model_probability"] is None)==missing
        assert src["scoring_status"]==("UNSCORED_MISSING_VALIDATED_FEATURES" if missing else "RESEARCH_ONLY")
        selection = src["selection"]
        assert row["selection_display"] in (None,selection)
    candidates = [q for q in quotes if shared(q,event) and q["quote_status"]=="OFFERED_PREGAME"
                  and q["period"]=="Full game" and q["market"]==row["market"] and label(event,q)==selection
                  and num(q["line"])==num(row["quoted_line"]) and num(q["odds_american"])==num(row["quoted_odds"])]
    if len(candidates)!=1:
        raise ValueError("No unique full-term selection")
    q, = candidates
    if row["quote_id"] is None:
        assert row["selection_side"] is None and row["market"]=="Spread"
        status = "UNIQUE_CANDIDATE"
    else:
        assert (row["quote_id"],row["selection_side"])==(q["quote_id"],q["side"])
        status = "ORIGINAL_LINK"
    return q,status


def audit(events,quotes,scores,sources):
    boards = {group(e):e for e in events}
    assert len(boards)==len(events)
    by_event = defaultdict(list)
    for q in quotes:
        assert sources[q["batch_id"],q["source_file"]]==q["source_sha256"]
        by_event[group(q)].append(q)
    assert set(by_event)==set(boards)
    for k,e in boards.items():
        validate_board(e,by_event[k])
    links = []
    for s in sorted(scores,key=lambda r:(r["batch_id"],r["event_id"],r["score_id"])):
        e = boards[group(s)]
        q,status = resolve(s,e,by_event[group(s)])
        digest = sources.get((s["batch_id"],s["source_file"]))
        if digest:
            assert digest==s["source_sha256"]
        else:
            assert s["batch_id"]==LAST
        if s["scored_at_utc"]:
            assert dt(s["quote_captured_utc"])<=dt(s["scored_at_utc"])<dt(e["start_utc"])
        links.append(dict(batch=s["batch_id"],event_id=s["event_id"],market=s["market"],side=q["side"],
            score_id=s["score_id"],original_quote_id=s["quote_id"],matched_quote_id=q["quote_id"],link=status,
            cohort=s["quote_cohort_id"],captured=s["quote_captured_utc"],start=e["start_utc"],
            score_clock=s["scored_time_provenance"],score_time=s["scored_at_utc"],model_asof=s["model_probability_asof_utc"],
            model=s["model_version"],role=s["model_role"],populated=int(s["model_probability"] is not None),
            quote_source_sha256=q["source_sha256"],score_source_sha256=s["source_sha256"],
            score_source_registered=int(bool(digest)),issuance="UNVERIFIED",enrollment="BLOCKED"))
    summary = []
    for b in sorted({e["batch_id"] for e in events}):
        games = [e for e in events if e["batch_id"]==b and e["physical_game"]]
        rows = [r for r in links if r["batch"]==b]
        assert len({(r["matched_quote_id"],r["role"]) for r in rows})==len(rows)
        assert len(rows)==(6 if b==START else 12*len(games))
        clock, = {r["score_clock"] for r in rows}
        def count(market,role):
            return sum(r["populated"] for r in rows if r["market"]==market and r["role"]==role)
        summary.append(dict(batch=b,games=len(games),distinct_times=len({e["quote_captured_utc"] for e in games}),
            pregame_sides=6*len(games),rows=len(rows),matched_sides=len({r["matched_quote_id"] for r in rows}),
            original=sum(r["link"]=="ORIGINAL_LINK" for r in rows),candidates=sum(r["link"]=="UNIQUE_CANDIDATE" for r in rows),
            score_clock=clock,source_registered=sum(r["score_source_registered"] for r in rows),
            **{code+"_"+role:count(m,role) for m,code in MARKETS.items() for role in ("CHAMPION","CHALLENGER")},
            approximate_day0=count("Total","RESEARCH_BASELINE"),verified_pairs=0))
    return dict(links=table(links),summary=table(summary))


def write_once(name,body):
    p = HERE/(name+".csv")
    if p.exists():
        assert p.read_text(encoding="utf8")==body
    else:
        with p.open("x",encoding="utf8",newline="") as f:
            f.write(body)
    print(p.name,sha256(body.encode()).hexdigest())


if __name__=="__main__":
    for k,v in audit(*read(Path(sys.argv[1]))).items():
        write_once("november_linkage_"+k,v)
