"""Choose comparable earlier Bovada observations without loading any forecast or result columns."""
from collections import Counter,defaultdict
from datetime import datetime
from hashlib import sha256
from pathlib import Path
import sys

import anchor_quote_clock
import edition_blocks
from edition_24h import read,utc
from edition_market_provenance import compare
from count_forward import HERE,local,records,table

PROTOCOL = "6f245df79e517ddd8f356388fa625d3ddc22f1562546ddc3c0c25e1b3c54b686"
CLOCK = "1bf487a5f28667941b57c42d213ccc1642e2ae3c983f1fb219c4a60d7646eedf"
RECEIPTS = "950094f7bea951f62347f3d0ac6e14dfb4d32624f488cb65bd3a1aa6285ad550"
ORIGINAL = "79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419"
SEASONS = ("2022-23","2023-24","2024-25")
MARKETS = ("ML","PL","OU")
FIELDS = ("capture_utc","response_sha256","event_id","market_id","outcome_id","other_outcome_id",
          "side","other","handicap","other_handicap","price_id","other_price_id","american","other_american",
          "cutoff_utc","book_start_ms","request_utc","retrieved_utc","original_url","replay_url")
STATES = ("REPLACED_EVENT","DIFFERENT_IDS","LINE_CHANGE","OUTSIDE_SAMPLE","TEAM_TIME",
          "LEAGUE_TIME","CALIBRATION_TIME","EARLIEST","LATER_ELIGIBLE")


def classify(q,s,c):
    assert all(q[f]==s[f] for f in ("game_id","market","date","season","away","home","start_utc"))
    assert q["capture_utc"]<s["capture_utc"]==q["selected_utc"]
    assert q["response_sha256"]!=s["response_sha256"] and s["edition"]=="selected"
    ids,terms = compare(q,s)
    assert (ids,terms)==(q["id_comparison"],q["term_comparison"])
    assert all(r["replay"]=="BLOCKED" and r["forecast_issuance"]=="UNVERIFIED" for r in (q,s))
    for r in (q,s):
        receipt = utc(r["capture_utc"])
        assert receipt<datetime.fromisoformat(r["cutoff_utc"])<=datetime.fromisoformat(r["start_utc"])
        assert 1000*receipt.timestamp()<int(r["book_start_ms"])
    gap = None
    if c:
        assert c["capture_utc"]==s["capture_utc"] and c["response_sha256"]==s["response_sha256"]
        assert s["structural_candidate"]=="1" and int(c["gap_seconds"])>86400
        gap = int((utc(q["capture_utc"])-datetime.fromisoformat(c["latest_input_start_utc"])).total_seconds())
    if ids=="EVENT_CHANGED":
        status = "REPLACED_EVENT"
    elif ids=="CONTRACT_ID_CHANGED" or any(q[f]!=s[f] for f in ("side","other")):
        status = "DIFFERENT_IDS"
    elif terms=="LINE_CHANGED":
        status = "LINE_CHANGE"
    elif not c:
        status = "OUTSIDE_SAMPLE"
    elif q["team_clock"]!="1":
        status = "TEAM_TIME"
    elif q["market"]!="OU" and q["pending_league"]:
        status = "LEAGUE_TIME"
    elif gap<=86400:
        status = "CALIBRATION_TIME"
    else:
        assert q["contract_match"]==q["structural_candidate"]=="1"
        status = "ELIGIBLE"
    return status,gap


def freeze(rows,clocks,receipts):
    times = {(r["game_id"],r["market"]):r for r in clocks}
    selected = {(r["game_id"],r["market"]):r for r in rows if r["edition"]=="selected"}
    assert len(rows)==792 and len(selected)==sum(r["edition"]=="selected" for r in rows)==654
    assert len({k[0] for k in selected})==218
    assert len(times)==len(clocks)==326 and set(times)=={k for k,r in selected.items()
        if r["season"]!="2022-23" and r["structural_candidate"]=="1"}
    blocks = {r["response_sha256"]:r["block"] for r in receipts}
    assert len(blocks)==39
    ledger,locked = [],[]
    seen = set()
    for q in sorted(rows,key=lambda r:(r["game_id"],r["market"],r["capture_utc"])):
        if q["edition"]=="selected":
            continue
        key = q["game_id"],q["market"]
        s,c = selected[key],times.get(key)
        status,gap = classify(q,s,c)
        if status=="ELIGIBLE":
            status = "LATER_ELIGIBLE" if key in seen else "EARLIEST"
            seen.add(key)
        b = blocks[q["response_sha256"]]
        assert b==blocks[s["response_sha256"]] and (not c or c["block"]==b)
        record = dict(game_id=key[0],market=key[1],date=q["date"],season=q["season"],block=b,
            away=q["away"],home=q["home"],edition=q["edition"],in_sample=int(c is not None),
            identity=q["id_comparison"],terms=q["term_comparison"],status=status,
            elapsed_seconds=int((utc(s["capture_utc"])-utc(q["capture_utc"])).total_seconds()),
            earlier_gap=gap,selected_gap=c["gap_seconds"] if c else None,
            earlier_eligible=q["structural_candidate"],selected_eligible=s["structural_candidate"],
            issuance=q["forecast_issuance"],replay=q["replay"])
        for prefix,item in (("early_",q),("selected_",s)):
            record.update({prefix+f:item[f] for f in FIELDS})
        ledger.append(record)
        if status=="EARLIEST":
            locked.append(record)
    assert len(ledger)==138 and len(locked)==len(seen)
    summary = []
    for season in SEASONS:
        for market in MARKETS:
            def includes(r):
                return r["season"]==season and r["market"]==market
            group = [r for r in ledger if includes(r)]
            counts = Counter(r["status"] for r in group)
            assert set(counts)<=set(STATES)
            terms = Counter(r["terms"] for r in group)
            assert sum(terms[k] for k in ("LINE_CHANGED","PRICE_CHANGED","SAME_TERMS"))==len(group)
            originals = sum(includes(r) for r in selected.values())
            cohort = sum(includes(selected[k]) for k in times)
            repeats = {r["game_id"] for r in group if r["in_sample"]}
            summary.append(dict(season=season,market=market,selected=originals,
                repeated_games=len({r["game_id"] for r in group}),earlier=len(group),
                changed_line=terms["LINE_CHANGED"],changed_price_same_line=terms["PRICE_CHANGED"],
                unchanged_terms=terms["SAME_TERMS"],sample=cohort,no_earlier=cohort-len(repeats),
                no_eligible=len(repeats)-counts["EARLIEST"],**{k:counts[k] for k in STATES}))
    return dict(inventory=table(summary),decisions=table(ledger),lock=table(locked))


def reports(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-29-nhl-capture-sensitivity-protocol.md",PROTOCOL)
    # Identity only. Do not parse the original scored ledger during selection.
    local(HERE/"anchor_market_pairs.csv",ORIGINAL)
    bodies = edition_blocks.reports(root)
    calendar = local(HERE/"edition_blocks_receipts.csv",RECEIPTS)
    assert bodies["receipts"].encode()==calendar
    times = local(HERE/"anchor_quote_clock.csv",CLOCK)
    assert table(anchor_quote_clock.audit()).encode()==times
    return freeze(read("edition_market_pairs"),records(times),records(calendar))


def write_once(suffix,body):
    path = HERE/f"capture_sensitivity_{suffix}.csv"
    if path.exists():
        assert path.read_text(encoding="utf8")==body,path
    else:
        with path.open("x",encoding="utf8",newline="") as f:
            f.write(body)
    print(path.name,sha256(body.encode()).hexdigest())


if __name__=="__main__":
    for suffix,body in reports(Path(sys.argv[1])).items():
        write_once(suffix,body)
