"""Join the original 654 market pairs to archived receipts and research eligibility checks.

No forecast issuance is inferred from either a capture or a successful reconstruction.
"""
from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import sys

from count_forward import HERE, PINS, local, records, table, verify_boards

INPUTS = {
    "complete_slate_structural_contracts": "e8612282d05ac1c54a5dd860997ca34c48b65061065c6eb324a1668cf418b41c",
    "excluded_complete_date_contracts": "8b3a40ab688340ffefc2600318f0864876ea9ac9478174834c918bbfc945495f",
    "partial_date_forecast_contracts": "a0be50731a197a90f123b08f6dac02567a7649386ab31308947358b5997e9bd5",
    "historical_complete_slate_archive_receipts": "c3a1ed14ded606059776a692af4f30d543ff67ebb5db301dc0c7c97a3e241877",
    "historical_remaining_archive_receipts": "576dc0f6c7b0736de162843686662a53723b61b64abb5fa2ff9cd8a9d4319762",
    "all_available_price_tracks": "e045051d54964df5bf9250e8ca3f5cc877829ff78602274f1911b1d89b840612",
    "structural_totals_timing": "7b119e42e2cedfc742bcf4f1fdb3512749af8e7edcafc9385d55d3a9d73b7b17",
    "league_srs_clock": PINS["league_srs_clock.csv"],
    "selected_game_boards": PINS["selected_game_boards.csv"],
}
MARKETS = {"Moneyline":("ML","H","A"),"Puck Line":("PL","H","A"),"Total":("OU","O","U")}


def read(name):
    return records(local(HERE/(name+".csv"),INPUTS[name]))


def odds(value):
    n = 100 if value=="EVEN" else int(value)
    assert abs(n)>=100
    return n


def line(value):
    return Decimal(value) if value else None


def contract_id(r):
    return (r["game_id"],r["capture_utc"],r["response_sha256"],r["market_id"])


def receipt_index(attempts):
    verified = {}
    for a in attempts:
        if a["status"]!="VERIFIED":
            continue
        assert a["received_sha256"]==a["expected_sha256"]
        assert a["http_status"].strip()=="200" and a["curl_exit"]=="0"
        assert a["replay_url"]==a["effective_url"]==(
            "https://web.archive.org/web/"+a["capture_utc"]+"id_/"+a["original_url"])
        key = a["capture_utc"],a["original_url"],a["received_sha256"]
        assert key not in verified
        assert datetime.fromisoformat(a["request_utc"]) <= datetime.fromisoformat(a["completion_utc"])
        verified[key]=a
    return verified


def price_status(price,k,a,b):
    if price is None:
        return "NO_ARCHIVED_TRACK"
    assert price["track"]==k+"_price" and price["side"]==a["side"]
    assert line(price["book_line"])==line(a["handicap"])
    expected = odds(a["american"]),odds(b["american"])
    assert expected==(odds(price["book_price"]),odds(price["opposite_book_price"]))
    match = line(price["forecast_line"])==line(a["handicap"])
    exact = expected==(odds(price["forecast_price"]),odds(price["opposite_forecast_price"]))
    status = "DIFFERENT_LINE" if not match else "LINE_AND_BOTH_PRICES_MATCH" if exact else "LINE_ONLY"
    assert status==price["status"]
    return status


def assemble(sides):
    receipts = receipt_index(read("historical_complete_slate_archive_receipts")+
                             read("historical_remaining_archive_receipts"))
    contracts = {}
    for source in ("complete_slate_structural_contracts","excluded_complete_date_contracts",
                   "partial_date_forecast_contracts"):
        for r in read(source):
            key = contract_id(r)
            assert key not in contracts
            contracts[key] = r
    prices = {contract_id(r):r for r in read("all_available_price_tracks")}
    league = {r["game_id"]:r for r in read("league_srs_clock")}
    totals = {r["game_id"]:r for r in read("structural_totals_timing")}
    pairs = defaultdict(dict)
    for r in sides:
        pair = pairs[contract_id(r)]
        assert r["side"] not in pair
        pair[r["side"]]=r
    assert len(pairs)==654 and set(pairs)==set(contracts) and set(prices)<=set(pairs)
    assert len(prices)==28 and len(league)==218 and len(totals)==83
    ledger=[]
    for key,pair in pairs.items():
        gid,capture,digest,market_id = key
        c = contracts[key]
        a = pair[c["side"]]
        k,side,other = MARKETS[a["market"]]
        assert c["track"]==k+"_outcome" and c["side"]==side and set(pair)=={side,other}
        b = pair[other]
        assert all(a[f]==b[f] for f in ("original_url","book_event_id","book_start_ms","market","population"))
        assert line(c["book_line"])==line(a["handicap"])
        match = line(c["forecast_line"])==line(a["handicap"])
        assert match==(c.get("contract_status")=="MATCH" or c.get("contract_match")=="1")
        receipt = receipts[capture,a["original_url"],digest]
        instant = datetime.strptime(capture,"%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
        assert instant<datetime.fromisoformat(a["cutoff_utc"]) and instant.timestamp()*1000<int(a["book_start_ms"])
        clock = league[gid]
        assert clock["capture_utc"]==capture and clock["population"]==a["population"]
        assert match==(k in clock["matches"].split())
        team = bool(int(clock["team_clock_pass"]))
        common = team and not clock["late_games"]
        structural = match and common
        if k=="OU" and match:
            ou = totals.pop(gid)
            assert ou["capture_utc"]==capture and int(ou["common_clock_pass"])==int(common)
            structural = bool(int(ou["structural_clock_pass"]))
        p = prices.get(key)
        status = price_status(p,k,a,b)
        ledger.append(dict(game_id=gid,season=a["season"],date=a["league_date"],role=clock["role"],
            population=a["population"],market=k,capture_utc=capture,cutoff_utc=a["cutoff_utc"],
            start_utc=a["game_start_utc"],book_start_ms=a["book_start_ms"],original_url=a["original_url"],
            response_sha256=digest,request_utc=receipt["request_utc"],retrieved_utc=receipt["completion_utc"],
            event_id=a["book_event_id"],market_id=market_id,side=side,handicap=a["handicap"],
            outcome_id=a["outcome_id"],price_id=a["price_id"],american=a["american"],
            other=other,other_handicap=b["handicap"],other_outcome_id=b["outcome_id"],
            other_price_id=b["price_id"],other_american=b["american"],forecast_line=c["forecast_line"],
            contract_match=int(match),team_clock=int(team),pending_league=clock["late_games"].strip(),
            common_candidate=int(match and common),structural_candidate=int(structural),
            price_contract=status,price_source_row=p["source_row"] if p else "",
            price_candidate=int(status=="LINE_AND_BOTH_PRICES_MATCH" and common),
            forecast_issuance="UNVERIFIED",registry_v01="MISSING",replay="BLOCKED"))
    assert not totals and len({(r["game_id"],r["market"]) for r in ledger})==654
    return ledger


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    rows = read("selected_game_boards")
    assert rows==verify_boards(Path(sys.argv[1]))
    body = table(assemble(rows))
    path = HERE/"selected_market_provenance.csv"
    if path.exists():
        assert path.read_text(encoding="utf8")==body
    else:
        with path.open("x",encoding="utf8",newline="") as f:
            f.write(body)
    print(path.name,sha256(body.encode()).hexdigest())
