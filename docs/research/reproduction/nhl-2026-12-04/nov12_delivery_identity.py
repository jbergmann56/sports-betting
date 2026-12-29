"""Trace November 12 NHL market sides from the original receipt to saved replay labels."""
from collections import Counter
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import sys

from count_forward import HERE,local,records,table

RUN = "20261112T134056Z_68f7ec"
ATTEMPT = RUN+":0023"
STEM = "0023_NHL_coupon_prematch_nolimit"
META = "0ba987ece7c8a5f5ac5ab50ce85f4a2c75e340af9ee1f53f227ba31e7ce981c4"
BODY = "1deea1d700746610686af84c8dbc1dc390526198855a3af177ba8e130e31d202"
BOARD = "6033d5c87a3bb6887d4ea1379ac2055ed597e2d53a1a1ec3050f1d5aea94b841"
QUOTES = "e26bb3286884d680b8b66880313e7c48fe02b5dd05cca77744ebc687a578381d"
SOURCE = "d2f449435eddee8fd240e96422497ce4890815eccdb2dcd2aa5ffef59ca7a5d2"
EXPECTED = "01fc5f84fb33429dc290e6b9eeff22253b01661fb865085668c49dd9c0a743eb"
FIXTURE = HERE.parents[3]/"tests/golden/fixtures/NHL_DAY0_20261112"
VERSION = {"Moneyline":("ML","NHL ML V3"),"Spread":("PL","NHL PL V1"),"Total":("OU","NHL V15 Conditional Count")}
MARKETS = {"2W-12":"Moneyline","2W-HCAP":"Spread","2W-OU":"Total"}
SIDES = {"A":"Away","H":"Home","O":"Over","U":"Under"}
dt = datetime.fromisoformat


def checked(path,pin):
    data = path.read_bytes()
    if sha256(data).hexdigest()!=pin:
        raise ValueError(path.name)
    return data


def line(value):
    return Decimal(str(value)) if value not in ("",None) else None


def key(r):
    return str(r["event_id"]),r["market"],r["side"]


def unique(rows,fun=key):
    result = {fun(r):r for r in rows}
    assert len(rows)==len(result)
    return result


def fixture_rows():
    def nhl(data):
        return [r for r in records(data) if r["sport"]=="NHL"]
    quotes = unique(nhl(checked(FIXTURE/"inputs/20261112_quotes.csv",QUOTES)))
    def identity(r):
        return key(r)+(r["model_role"],)
    src = unique(nhl(local(FIXTURE/"expected/20261112_all_model_scores_SOURCE.csv",SOURCE)),identity)
    archived = unique(nhl(local(FIXTURE/"expected/nhl_scores_20261112.csv",EXPECTED)),identity)
    assert len(quotes)==66 and len(archived)==132 and src==archived
    for k,q in quotes.items():
        market,challenger = VERSION[q["market"]]
        for role,name in (("CHAMPION",f"NHL-{market}-DAY0-V1-2026-10-25"),("CHALLENGER",challenger)):
            s = src[k+(role,)]
            assert s["model_version"]==name and s["quote_timestamp"]==q["snapshot_as_of_utc"]
            suffix = f" {line(q['line']):+.1f}" if market=="PL" else ""
            assert s["game"]==q["description"] and s["selection"]==q["selection"]+suffix
            assert dt(s["start_utc"])==dt(q["start_utc"])>dt(s["quote_timestamp"])
            assert line(s["line"])==line(q["line"]) and line(s["odds"])==line(q["odds_american"])
            assert s["quote_status"]==q["quote_status"]=="OFFERED_PREGAME"
            if role=="CHALLENGER" and market!="ML":
                assert not s["model_p"] and s["status"]=="UNSCORED"
            else:
                assert 0<float(s["model_p"])<1
    return quotes,archived


def raw_keys(data):
    group, = data
    assert len(group["events"])==11
    out = {}
    for e in group["events"]:
        assert e["sport"]=="HCKY" and not e["live"] and e["type"]=="GAMEEVENT"
        main, = [g for g in e["displayGroups"] if g["defaultType"] and not g["alternateType"]]
        assert len(main["markets"])==3 and {m["key"] for m in main["markets"]}==set(MARKETS)
        for m in main["markets"]:
            market = MARKETS[m["key"]]
            period = m["period"]
            assert period["main"] and not period["live"] and period["description"]=="Game" and m["status"]=="O"
            assert {s["type"] for s in m["outcomes"]}==set("OU" if market=="Total" else "AH")
            for s in m["outcomes"]:
                assert s["status"]=="O"
                k = e["id"],market,SIDES[s["type"]]
                assert k not in out
                out[k] = e,m,s
    return out


def confirm(q,r,raw,meta):
    e,m,s = raw
    p = s["price"]
    assert key(q)==key(r)==(e["id"],MARKETS[m["key"]],SIDES[s["type"]])
    assert q["description"]==e["description"] and q["physical_game"]=="1" and q["live"]=="0"
    assert q["selection"]==r["selection"]==s["description"]
    assert dt(q["start_utc"])==datetime.fromtimestamp(e["startTime"]/1000,tz=timezone.utc)>dt(meta["received_utc"])
    assert q["source_attempt_id"]==r["attempt_id"]==meta["attempt_id"]==ATTEMPT
    assert q["source_variant"]==meta["variant"] and r["batch_id"]==RUN and r["period"]=="Game"
    assert q["snapshot_as_of_utc"]==meta["snapshot_as_of_utc"]==r["quote_captured_utc"]
    assert int(q["cdn_age_seconds"])==meta["cdn_age_seconds"]
    assert r["received_utc"]==meta["received_utc"] and r["source_sha256"]==BOARD
    assert q["quote_status"]==r["quote_status"]=="OFFERED_PREGAME"
    for col,identity in (("market_id",m),("outcome_id",s),("price_id",p)):
        assert q[col]==str(r[col])==identity["id"]
    for col,f in (("odds_american","american"),("line","handicap")):
        original = 100 if f=="american" and p[f]=="EVEN" else p.get(f)
        assert line(q[col])==line(r[col])==line(original)


def report(data,attachment=None):
    if not __debug__:
        raise RuntimeError("Assertions required")
    path = data/"captures"/RUN
    meta = json.loads(checked(path/(STEM+".meta.json"),META))
    response = checked(path/(STEM+".body"),BODY)
    assert len(response)==meta["body_bytes"] and meta["body_sha256"]==BODY
    assert meta["event_count"]==11 and meta["http_status"]==200
    assert dt(meta["snapshot_as_of_utc"])+timedelta(seconds=meta["cdn_age_seconds"])==dt(meta["server_date_utc"])
    assert dt(meta["server_date_utc"])<=dt(meta["requested_utc"])<=dt(meta["received_utc"])
    checked(path/"board.json",BOARD)
    saved = checked(path/"quotes.csv",QUOTES)
    if attachment is not None:
        assert checked(attachment,QUOTES)==saved
    quotes,scores = fixture_rows()
    raw = raw_keys(json.loads(response))
    db = sqlite3.connect((data/"gambling.sqlite").resolve().as_uri()+"?mode=ro",uri=True)
    db.row_factory = sqlite3.Row
    try:
        db.execute("BEGIN")
        receipt, = db.execute("SELECT * FROM fetch_attempts WHERE attempt_id=?",(ATTEMPT,))
        for f in ("attempt_id","sport","url","body_bytes","body_sha256","requested_utc","received_utc",
                  "snapshot_as_of_utc","variant","http_status","server_date_utc","cdn_age_seconds"):
            assert receipt[f]==meta[f],f
        ledger = unique(list(db.execute("SELECT * FROM market_quotes WHERE sport='NHL' AND attempt_id=?",(ATTEMPT,))))
        events = unique(list(db.execute("SELECT * FROM events WHERE sport='NHL' AND attempt_id=?",(ATTEMPT,))),
                        lambda r:str(r["event_id"]))
        n, = db.execute("SELECT COUNT(*) FROM model_scores WHERE sport='NHL' AND batch_id=?",(RUN,)).fetchone()
    finally:
        db.close()
    assert raw.keys()==quotes.keys()==ledger.keys() and len(events)==11
    rows = []
    for k,q in sorted(quotes.items()):
        r = ledger[k]
        confirm(q,r,raw[k],meta)
        event = events[k[0]]
        assert dt(event["start_utc"])==dt(q["start_utc"]) and event["received_utc"]==meta["received_utc"]
        assert event["physical_game"]==event["pregame_quote"]==1
        challenger = scores[k+("CHALLENGER",)]
        rows.append(dict(event_id=k[0],market=k[1],side=k[2],start_utc=q["start_utc"],market_id=q["market_id"],
            outcome_id=q["outcome_id"],price_id=q["price_id"],quote_id=r["quote_id"],attempt_id=ATTEMPT,
            as_of=meta["snapshot_as_of_utc"],received_utc=meta["received_utc"],response_sha256=BODY,
            champion=scores[k+("CHAMPION",)]["model_version"],champion_populated=1,
            challenger=challenger["model_version"],challenger_populated=int(bool(challenger["model_p"])),
            forecast_issuance="UNVERIFIED",enrollment="BLOCKED"))
    assert len({r["quote_id"] for r in rows})==len({r["price_id"] for r in rows})==len(rows)
    print("Native score rows for batch",n)
    return table(rows)


if __name__=="__main__":
    result = report(*map(Path,sys.argv[1:]))
    out = HERE/"nov12_delivery_identity.csv"
    if out.exists():
        assert out.read_text(encoding="utf8")==result
    else:
        with out.open("x",encoding="utf8",newline="") as stream:
            stream.write(result)
    print(out.name,sha256(result.encode()).hexdigest())
