"""Reconcile historical source fields and actual timing. No model scoring."""
import base64
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
import gzip
from hashlib import sha1, sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

import v13_selections as v
from count_forward import HERE, local, records, table
from november_linkage import pin, write_once
from original_v2_totals import GAMES

CACHE = "NHL_2022_RECEIPTS_20261229T150252Z"
SIDES = "e9f3cb2f4f914d1dd9e6f454c42b6085878aa9a0797dab42d4935e7914d24542"
MANIFEST = "a773cabcfaa37dbe23c78c1beaf6b758ec10edad44c3ddc28c3cee814cd0e66b"
PAYLOAD = "d636be8a99598493515b1a760ceef6d1628061828ed575dd4bcafc3f3a8e721b"
WB = "4a3373161a80740f350b020ad3bf970b63025d9fa4e7e05452a94da161696159"
NEW_REPORTS = "a28a78b9945668d09793bb1448dc336694283930dde7bd81388546063192d324"
RECEIPTS = "75366412ef518ee8e046bee06082584643b57909ee734967bd952912335b221d"
MARKETS = {"Moneyline":("ML","AH"),"Puck Line":("PL","AH"),"Total":("OU","OU")}


def check_folder(folder,digest):
    paths = sorted(folder.glob("*.json"))
    pin(b"".join(p.read_bytes() for p in paths),digest)
    return {p.stem for p in paths}


def source(dl):
    with ZipFile(dl/"NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip") as z:
        payload = pin(z.read("data/workbook_payload.json"),PAYLOAD)
        schedule = pin(z.read("data/raw/modern_nhl_schedule.json"),GAMES)
        pin(z.read("upload/NHL_DB_Gamble91.xlsx"),WB)
    pattern = rb"v0[._]1|pl_early_composite|ou_late_over|net[_ -]?10|segment_router|segment_registry"
    for blob in (payload,schedule):
        assert not re.search(pattern,blob,re.I)
    w = json.loads(payload)
    assert w["counts"]["source_sha256"]==WB and w["asof"]=="2026-10-05"
    assert len(w["games"])==6551 and len(w["raw"])==len(w["source"])==2654
    assert all(r["c39_Time"] is None and r["c38_Date2"] is None for r in w["raw"])
    assert all(r["source_feature_timing"]=="unverified_original" for r in w["source"])
    for k,n in zip(("ml","pl","total"),(2100,1992,1714)):
        rows = [g for g in w["games"] if g[k+"_source"]=="Workbook"]
        assert len(rows)==n and all(g[k+"_snapshot"]=="capture_time_unknown" for g in rows)
    return w


def stamp(key):
    return datetime.strptime(key,"%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)


def receipts(root,sides):
    old = root/"NHL_WAYBACK_COUPON_RECOVERY"
    v.timed.audit(old)
    folder = root/CACHE
    keys = check_folder(folder,RECEIPTS)
    assert keys=={r["capture_utc"] for r in sides}
    out = {}
    for src in json.loads(local(HERE/"wayback_pre2023_gap_multisport_manifest.json",MANIFEST)):
        key = src["capture_utc"]
        if key not in keys:
            continue
        meta = json.loads((folder/(key+".json")).read_bytes())
        assert key==meta["capture"] and meta["status"]==200
        assert meta["url"]==src["effective_url"]=="https://web.archive.org/web/"+key+"id_/"+src["url"]
        assert meta["original_url"]==src["url"] and key not in out
        headers = {k.lower():v for k,v in meta["headers"].items()}
        assert parsedate_to_datetime(headers["memento-datetime"])==stamp(key)
        assert stamp(key)<datetime.fromisoformat(meta["requested"])<datetime.fromisoformat(meta["received"])
        wire = pin((folder/(key+".body")).read_bytes(),meta["sha256"])
        raw = pin((old/(key+"-"+src["cdx_digest"]+".json")).read_bytes(),src["sha256"])
        assert base64.b32encode(sha1(raw).digest()).decode()==src["cdx_digest"]
        assert headers["content-encoding"]=="gzip"
        decoded = gzip.decompress(wire)
        assert decoded==(gzip.decompress(raw) if raw.startswith(b"\x1f\x8b") else raw)
        out[key] = dict(capture_utc=key,original_url=src["url"],replay_url=meta["url"],
                        original_requested=src["requested_utc"],archive_sha=src["sha256"],
                        cdx=src["cdx_digest"],requested=meta["requested"],received=meta["received"],
                        wire_sha=meta["sha256"],decoded_sha=sha256(decoded).hexdigest(),
                        byte_equal=int(wire==raw))
    assert len(out)==4
    return out


def paired(rows,market):
    label,order = MARKETS[market]
    p = {r["side"]:r for r in rows}
    if len(rows)!=2 or set(p)!=set(order):
        raise ValueError("Both distinct sides required")
    a,b = [p[k] for k in order]
    for k in ("game_id","market_id","capture_utc","book_event_id","response_sha256","market","book_start_ms"):
        if a[k]!=b[k]:
            raise ValueError("Mixed editions")
    assert a["market"]==market and a["price_id"]!=b["price_id"] and a["outcome_id"]!=b["outcome_id"]
    if label=="ML":
        assert not a["handicap"] and not b["handicap"]
        line = None
    else:
        line = float(a["handicap"])
        assert line==float(b["handicap"])*(1 if label=="OU" else -1)
    return label,a,b,line


def number(x):
    return None if x is None else 100 if x=="EVEN" else int(x)


def compare(label,r,line,a,b):
    cols = {"ML":(None,"ml_away","ml_home"),"PL":("pl_away","pl_price_away","pl_price_home"),
            "OU":("total","over_price","under_price")}
    f,x,y = cols[label]
    orig = r["source_"+f] if f else None
    one,two = number(r["source_"+x]),number(r["source_"+y])
    if orig!=line:
        state = "DIFFERENT_LINE"
    elif one is None or two is None:
        state = "INCOMPLETE"
    elif (one,two)==(number(a),number(b)):
        state = "EXACT"
    else:
        state = "DIFFERENT_PRICE"
    return dict(original_line=orig,original_first=one,original_second=two,comparison=state)

def run(root,dl):
    if not __debug__:
        raise RuntimeError("Assertions required")
    w = source(dl)
    history,_ = v.history(root)
    v.verify_schedule(history)
    season = {r["game_id"]:r for r in history if r["season_end"]=="2022"}
    sides = records(local(HERE/"wayback_pre2023_multisport_side_observations.csv",SIDES))
    files = receipts(root,sides)
    older,added = root/"NHL_V13_SELECTION_CLOCK_20261229T140525Z",root/CACHE/"ends"
    old,new = check_folder(older,v.REPORTS),check_folder(added,NEW_REPORTS)
    assert old.isdisjoint(new)
    reports = {}
    def get(i):
        assert i in old|new
        if i not in reports:
            rep = v.clock.end_report(older if i in old else added,season[i])
            reports[i] = {k:rep.get(k,"") for k in ("game_id","url","requested","received","sha256",
                                                    "start_utc","end_minute_utc")}
        return reports[i]
    board = defaultdict(list)
    for r in sides:
        board[r["game_id"]].append(r)
    timeline,pairs = [],[]
    assert len(board)==20 and len(sides)==120
    for i,obs in sorted(board.items()):
        game = season[i]
        src, = [r for r in w["source"] if r["game_id"]==int(i)]
        raw, = [r for r in w["raw"] if r["source_row"]==src["source_row"]]
        assert src["identity_status"]=="exact" and not src["reversed_orientation"]
        assert not src["price_mapping_ambiguous"] and src["date"]==game["date"]
        assert (src["away"],src["home"])==(game["away_abbr"],game["home_abbr"])
        assert all(r["matchup"]==game["away_team"]+" @ "+game["home_team"] for r in obs)
        assert len({(r["book_event_id"],r["capture_utc"],r["book_start_ms"]) for r in obs})==1
        key = obs[0]["capture_utc"]
        receipt = files[key]
        assert all(r["original_url"]==receipt["original_url"] and r["response_sha256"]==receipt["archive_sha"]
                   for r in obs)
        cap = stamp(key)
        start = datetime.fromisoformat(get(i)["start_utc"])
        scheduled = datetime.fromisoformat(game["start_time_utc"])
        book = datetime.fromtimestamp(int(obs[0]["book_start_ms"])/1000,timezone.utc)
        assert cap<min(book,scheduled,start) and abs((book-scheduled).total_seconds())<=3600
        prior = {}
        for side in ("away","home"):
            team = game[side+"_abbr"]
            g = max((g for g in season.values() if g["date"]<game["date"] and
                     team in (g["away_abbr"],g["home_abbr"])),key=lambda g:g["date"])
            assert g["date"]==game[side+"_history_through"]
            prev = get(g["game_id"])
            end = datetime.fromisoformat(prev["end_minute_utc"])+timedelta(minutes=1)
            prior.update({side+"_previous":g["game_id"],side+"_end_upper":end.isoformat(),
                          side+"_clearance":int((cap-end).total_seconds())})
        ready = min(prior["home_clearance"],prior["away_clearance"])>=0
        slate = [g for g in season.values() if g["date"]==game["date"]]
        first = min(datetime.fromisoformat(g["start_time_utc"]) for g in slate)
        timeline.append(dict(game_id=i,date=game["date"],capture=key,scheduled=scheduled.isoformat(),
            book=book.isoformat(),start_minute=start.isoformat(),lead=int((start-cap).total_seconds()),
            slate_size=len(slate),covered=sum(g["game_id"] in board for g in slate),
            before_slate=int(cap<first),**prior,both_ready=int(ready)))
        for market in MARKETS:
            label,a,b,line = paired([r for r in obs if r["market"]==market],market)
            origin = next(g for g in w["games"] if g["game_id"]==int(i))
            m = "total" if label=="OU" else label.lower()
            fields = compare(label,src,line,a["american"],b["american"])
            if label=="PL" and fields["original_first"] is None:
                assert raw["c15_Away Puck Line"] is raw["c16_Home Puck Line Odds"] is None
            if label=="OU" and fields["original_second"] is None:
                assert raw["c21_OU Odds"]=="EVEN/-1" and i=="2021020191"
            pairs.append(dict(game_id=i,date=game["date"],away=src["away"],home=src["home"],
                source_row=src["source_row"],market=label,capture=key,response=receipt["archive_sha"],
                event=a["book_event_id"],market_id=a["market_id"],line=line,side=a["side"],
                outcome=a["outcome_id"],quote=a["price_id"],price=a["american"],other=b["side"],
                other_outcome=b["outcome_id"],other_quote=b["price_id"],other_price=b["american"],
                **fields,master_source=origin[m+"_source"],snapshot=origin[m+"_snapshot"],
                workbook_clock="UNKNOWN",both_ready=int(ready),issuance="UNVERIFIED",replay="BLOCKED"))
    assert len(pairs)==60 and new<=set(reports)
    for name,rows in (("receipts",list(files.values())),("reports",list(reports.values())),
                      ("timeline",timeline),("pairs",pairs)):
        write_once("early_boards_"+name,table(rows))


if __name__=="__main__":
    run(Path.home()/"Documents/ChatGPT/Gambling/outputs",Path.home()/"Downloads")
