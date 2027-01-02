"""Check identity, never infer source or contemporaneous issuance from equal ML numbers."""
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import sys
from zipfile import ZipFile

import edition_blocks
from count_forward import HERE,local,records,table
from edition_24h import read
from ml_pl_editions_replay import BOOKS,OBS,V3,V3_HASH,verify_selection

PACKAGE = "508bde322897706e25da16e6ccc4f13c4c863caa06382a3cee9e6be10ac65bd2"
LEDGER = "a09cb6ab0922afb225cb2112595bba50672807638cf215f1699482fed8243278"
DAY0 = "3822c4e60f4602dd1289abdc615ffc6e4460a67a8f2d6dbd5a5c312613f51a90"
CLOCK = "f4f6a85bca9d940ca091dae16dfff4655a231883e21b1f9fb9a3f36bd2505094"
STAGES = {"historical_latest_pregame_consistent":"latest","opening_fallback":"open"}
FIELDS = {"open":"opening_pair_plausible","latest":"latest_pregame_consistent"}


def sources(root):
    folder = root/"NHL_RESEARCH_20261205_RECOVERED"
    body = (folder/"NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip").read_bytes()
    assert sha256(body).hexdigest()==PACKAGE
    with ZipFile(BytesIO(body)) as z:
        history,ledger = z.read(V3),z.read(OBS)
    assert sha256(history).hexdigest()==V3_HASH and sha256(ledger).hexdigest()==LEDGER
    rows = records(history)
    master = {r["game_id"]:r for r in rows}
    data = records(ledger)
    assert len(master)==len(rows)==6551
    assert len(data)==len({r["model_observation_id"] for r in data})==28604
    return master,data


def validate(q,h,entries):
    assert (q["side"],q["other"],q["market"])==("H","A","ML")
    assert (q["forecast_issuance"],q["registry_v01"],q["replay"])==("UNVERIFIED","MISSING","BLOCKED")
    assert all(q[k]==h[v] for k,v in [("game_id","game_id"),("date","date"),("home","home_abbr"),
                ("away","away_abbr"),("season","season_label"),("role","validation_role")])
    assert datetime.fromisoformat(q["start_utc"])==datetime.fromisoformat(h["start_time_utc"])
    if not entries:
        assert h["ml_direct_match_status"]=="source_game_present_no_paired_price"
        assert h["ml_eligible"]=="0" and not any(h[k] for k in ("ml_home","ml_away","ml_direct_observation_id"))
        return ""
    assert len(entries)==len({e["book"] for e in entries})
    assert h["ml_direct_match_status"]=="direct_observation_selected"
    for e in entries:
        assert e["book"] in BOOKS and e["identity_match_status"]=="exact_date_away_home"
        assert e["source_snapshot"]=="historical_latest_on_final_page" and e["game_status"].startswith("Final")
        assert e["source"]==h["ml_source"]=="SportsbookReview dated multi-book page"
        assert e["outcome_used_for_selection"]=="0" and e["observation_eligible"]=="1"
        assert e["page_date"]==e["game_date_eastern"]==q["date"]
        assert (e["game_id"],e["home_abbr"],e["away_abbr"])==(q["game_id"],q["home"],q["away"])
        assert datetime.fromisoformat(e["start_time_utc"])==datetime.fromisoformat(q["start_utc"])
        assert e["sbr_game_id"]==h["ml_direct_sbr_game_id"]
        assert e["source_url"]==h["ml_direct_source_url"]
        assert e["source_page_sha256"]==h["ml_direct_source_page_sha256"]
        assert re.fullmatch("[0-9a-f]{64}",e["source_page_sha256"])
    selected, = [e for e in entries if e["model_observation_id"]==h["ml_direct_observation_id"]]
    assert verify_selection(h,selected)
    stage = STAGES[h["ml_snapshot"]]
    assert selected[FIELDS[stage]]=="1"
    return stage


def match(q,e,stage):
    def amount(x):
        return Decimal(100) if x=="EVEN" else Decimal(x)
    return (amount(q["american"])==amount(e["ml_home_"+stage]) and
            amount(q["other_american"])==amount(e["ml_away_"+stage]))


def inspect(q,h,entries):
    choice = validate(q,h,entries)
    matches = []
    result = {k:q[k] for k in ("game_id","date","season","role","population","edition","capture_utc",
                               "response_sha256","event_id","market_id","price_id","other_price_id")}
    result.update(source_page_sha256=h["ml_direct_source_page_sha256"],source_url=h["ml_direct_source_url"],
                  sbr_game=h["ml_direct_sbr_game_id"],chosen_id=h["ml_direct_observation_id"],
                  chosen_book=h["ml_direct_selected_book"],chosen_stage=choice,available_books=len(entries))
    for e in sorted(entries,key=lambda x:x["book"]):
        for stage,field in FIELDS.items():
            if match(q,e,stage):
                matches.append(dict(game_id=q["game_id"],capture_utc=q["capture_utc"],response_sha256=q["response_sha256"],
                    book=e["book"],observation=e["model_observation_id"],stage=stage,
                    source_flag=e[field],chosen=int(e["model_observation_id"]==result["chosen_id"] and stage==choice)))
    result.update(open_pairs=sum(m["stage"]=="open" for m in matches),
                  latest_pairs=sum(m["stage"]=="latest" for m in matches),
                  distinct_books=len({m["book"] for m in matches}),
                  chosen_pair=sum(m["chosen"] for m in matches) if entries else None,
                  recorded_pair="AVAILABLE" if entries else "MISSING",same_receipt_verified=0,
                  issuance=q["forecast_issuance"],replay=q["replay"])
    return result,matches


def summarize(out):
    groups = defaultdict(list)
    for r in out:
        groups[r["season"],"selected" if r["edition"]=="selected" else "earlier"].append(r)
    rows = []
    for (season,edition),g in sorted(groups.items()):
        rows.append(dict(season=season,edition=edition,captures=len(g),games=len({r["game_id"] for r in g}),
            dates=len({r["date"] for r in g}),missing=sum(not r["available_books"] for r in g),
            chosen=sum(r["chosen_pair"]==1 for r in g),any_book=sum(r["distinct_books"]>0 for r in g),
            other_only=sum(r["distinct_books"]>0 and r["chosen_pair"]==0 for r in g),
            several_books=sum(r["distinct_books"]>1 for r in g),
            opening=sum(r["open_pairs"]>0 for r in g),latest=sum(r["latest_pairs"]>0 for r in g),
            both_stages=sum(r["open_pairs"]>0 and r["latest_pairs"]>0 for r in g),
            verified_common_receipts=sum(r["same_receipt_verified"] for r in g)))
    return rows


def reports(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    for k,body in edition_blocks.reports(root).items():
        assert (HERE/f"edition_blocks_{k}.csv").read_text(encoding="utf8")==body
    quotes = [r for r in read("edition_market_pairs") if r["market"]=="ML"]
    cohort = {q["game_id"] for q in quotes}
    assert len(quotes)==264 and len(cohort)==218
    master,ledger = sources(root)
    by_game = defaultdict(list)
    for e in ledger:
        if e["game_id"] in cohort:
            by_game[e["game_id"]].append(e)
    assert len(by_game)==217 and sum(map(len,by_game.values()))==1300
    checks = records(local(HERE/"day0_overlap_observations.csv",DAY0))
    def key(r):
        return r["game_id"],r["capture_utc"],r["response_sha256"]
    day0 = {key(r):r for r in checks if r["market"]=="ML"}
    clocks = {key(r):r for r in records(local(HERE/"v3_exact_pair_clocks.csv",CLOCK))}
    out,matched = [],[]
    for q in quotes:
        gid = q["game_id"]
        row,matches = inspect(q,master[gid],by_game.get(gid,[]))
        if day0[key(q)]["rollout_and_fold_market"]=="1":
            assert (day0[key(q)]["terms"]=="BOTH_PRICES_EQUAL")==bool(row["chosen_pair"])
        if key(q) in clocks:
            c = clocks[key(q)]
            assert c["v3_observation"]==row["chosen_id"] and c["v3_book"]==row["chosen_book"]
            assert c["forecast_receipt"]==row["issuance"] and c["enrollment"]==row["replay"]
        out.append(row)
        matched.extend(matches)
    assert len({key(r) for r in out})==len(out) and set(day0)=={key(r) for r in out}
    assert {key(r) for r in out if r["chosen_pair"] and r["edition"]=="selected"}==set(clocks)
    return dict(captures=table(out),equal=table(matched),summary=table(summarize(out)))


if __name__=="__main__":
    for suffix,body in reports(Path(sys.argv[1])).items():
        p = HERE/f"ml_book_identity_{suffix}.csv"
        if p.exists():
            assert p.read_text(encoding="utf8")==body
        else:
            with p.open("x",encoding="utf8",newline="") as f:
                f.write(body)
        print(p.name,sha256(body.encode()).hexdigest())
