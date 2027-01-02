"""Compare numeric terms for the 22 ambiguous workbook rows against all archived captures."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

from count_forward import HERE, local, records, table
import edition_workbook_cells as cells
import workbook_formula_trace as trace

TRACE = "9d404a529fdc8886c13aef08e8b6414bfdc7ce32d7758d31b46ef25ed17933cf"


def link(contracts,source,markets):
    first = markets["ML"]
    gid = first["game_id"]
    game = contracts[gid]
    s = source[gid]
    assert game["source_row"]==s["source_row"]
    assert (first["date"],first["away"],first["home"])==(game["date"],game["away"],game["home"])
    for name,r in markets.items():
        assert all(first[k]==r[k] for k in ("game_id","date","away","home","event_id","capture_utc",
                                          "response_sha256","edition","team_clock","pending_league"))
        assert (r["side"],r["other"])==(("O","U") if name=="OU" else ("H","A"))
        assert r["market"]==name and r["replay"]=="BLOCKED" and r["forecast_issuance"]=="UNVERIFIED"
    o,p = (int(float(s["source_pl_price_"+k])) for k in ("away","home"))
    matches = cells.compare(o,p,markets)
    ml = (cells.price(first["other_american"]),cells.price(first["american"]))
    v3 = tuple(int(float(game["v3_ml_"+k])) for k in ("away","home"))
    total = markets["OU"]
    assert total["price_source_row"]==game["source_row"]
    line = float(total["handicap"])==float(game["workbook_total"])
    pair = (cells.price(total["american"]),cells.price(total["other_american"]))==(int(game["over"]),int(game["under"]))
    exact = line and pair
    assert exact==(total["price_contract"]=="LINE_AND_BOTH_PRICES_MATCH")
    timing = first["team_clock"]=="1" and not first["pending_league"]
    assert (exact and timing)==(total["price_candidate"]=="1")
    return dict(game_id=gid,source_row=s["source_row"],capture_utc=first["capture_utc"],
                response_sha256=first["response_sha256"],event_id=first["event_id"],edition=first["edition"],
                O=o,P=p,op_equal=matches,op_equals_v3_ml=int((o,p)==v3),v3_equals_archived_ml=int(v3==ml),
                ou_same_line=int(line),ou_same_prices=int(pair),ou_exact=int(exact),
                missing_team=first["missing_team"],pending_league=first["pending_league"],
                ou_exact_timed=int(exact and timing),issuance="UNVERIFIED",replay="BLOCKED")


def compare(source):
    contracts = {r["game_id"]:r for r in records(local(HERE/"workbook_formula_trace.csv",TRACE))}
    assert set(source)==set(contracts)
    groups = {}
    for r in cells.read("edition_market_pairs"):
        if r["game_id"] in contracts:
            key = r["game_id"],r["capture_utc"],r["response_sha256"],r["event_id"]
            board = groups.setdefault(key,{})
            assert r["market"] not in board
            board[r["market"]]=r
    assert len(groups)==57 and all(set(b)=={"ML","PL","OU"} for b in groups.values())
    rows = [link(contracts,source,b) for b in groups.values()]
    assert {r["game_id"] for r in rows}==set(contracts)
    hits = Counter(r["game_id"] for r in rows if r["ou_exact_timed"])
    for gid,g in contracts.items():
        assert hits[gid]==int(g["separate_bovada_ou_matches"])
    return rows


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    body = table(compare(trace.inspect_source(Path(sys.argv[1]))))
    path = HERE/"workbook_formula_editions.csv"
    if path.exists():
        assert path.read_text(encoding="utf8")==body
    else:
        with path.open("x",encoding="utf8",newline="") as f:
            f.write(body)
    print(path.name,sha256(body.encode()).hexdigest())
