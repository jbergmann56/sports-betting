"""Reconcile three recovered V15 folders with the full feeds, SQLite and workbooks."""
from collections import Counter
from contextlib import closing
from copy import deepcopy
from datetime import datetime as dt, timedelta
from io import BytesIO
import json
import math
from pathlib import Path
import sqlite3
from statistics import mean
import sys
from zipfile import ZipFile

from openpyxl import load_workbook

from count_forward import records, table
from november_linkage import pin, num, write_once
import nov_benchmark as bench
import nov22_parity as src

VERSION = "NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22"
PARENT = "NHL-MODEL-AUTHORITY-V15-2026-10-22"
SOURCES = {
    "2026-11-21": ("NOV20_ALL_SPORTS_REFRESH_20261120_192417Z.json",
        "d710d7262727378d4cae9d7baa5cbf0dce12c0e32fc60d2d9a1d603de8ced5da",
        "nhl_nov21_scores_release_192417Z","2f38aba05d152ed049d41e4245c4754b592d2f3183e7ea2f168a57789d98ddba",
        "nov20-bovada-afternoon/BOVADA_BETSHEETS_2026-11-20.xlsx",
        "c7288948881ebf79e0b985a95b736c698e94830fa3d6fe26a3377491b0c1129d"),
    "2026-11-22": ("NOV22_ALL_SPORTS_REFRESH_20261122_132014Z.json",
        "3538c8761a009d90dee4a3f41abbabe54a7b0fed10a4a5572dd24cb3018a93e5",
        "nhl_nov22_scores","1188f01b40e17b9b3ab7a5e2fa35feaef55dd427918175afff97fed1ab87548d",
        "nov22-bovada/BOVADA_BETSHEETS_2026-11-22.xlsx",
        "18374f3ab61903c359cf32e7ecc2570037571ba1bd3bafcbc05c9f0c38e96c18"),
    "2026-11-24": ("NOV24_REFRESH_20261124_200732Z.json",
        "ce77de044049499322e1e24e9dc20c22ef2bb09c4a34eeb3295ca98b36a10344",
        "nhl_nov24_scores_200732Z","0219c66b866708b121b4674d227011e4ce1f6d72779a1224b3c1f7b27d542b02",
        "nov24-bovada/BOVADA_BETSHEETS_2026-11-24.xlsx",
        "378a034af92cb57d25ffedc25e705b32671f9a359f5e07c7ca22169caf2ee342")
}


def prior_results(week):
    out = {}
    for day in week["payload"]["gameWeek"]:
        for g in day["games"]:
            if g["gameType"] != 2 or g["gameState"] not in {"OFF","FINAL"}:
                continue
            a,h = g["awayTeam"],g["homeTeam"]
            key = day["date"],a["abbrev"],h["abbrev"]
            assert key not in out
            out[key] = a["score"],h["score"],g["gameOutcome"]["lastPeriodType"]
    return out


def main_only(feed):
    result = deepcopy(feed)
    block, = result["payload"]
    for e in block["events"]:
        group, = [g for g in e["displayGroups"] if g["description"]=="Game Lines"
                  and g["defaultType"] and not g["alternateType"]]
        group["markets"] = [m for m in group["markets"] if m["period"]["main"]
                            and not m["period"]["live"] and m["period"]["description"]=="Game"]
        assert len(group["markets"])==3
        e["displayGroups"] = [group]
    return result


def coupon_rows(feed, ledger):
    if not feed:
        return []
    assert feed["url"].startswith("https://www.bovada.lv/services/sports/event/coupon/events/A/description/hockey/nhl?")
    rows = []
    for e in feed["payload"][0]["events"]:
        assert not e["live"] and e["status"]=="U"
        group, = e["displayGroups"]
        assert group["description"]=="Game Lines"
        for m in group["markets"]:
            assert m["status"]=="O" and m["period"]["main"] and not m["period"]["live"]
            for o in m["outcomes"]:
                assert o["status"]=="O"
                q, = [r for r in ledger if (r["event_id"],r["market_id"],r["outcome_id"])==(e["id"],m["id"],o["id"])]
                assert dt.fromisoformat(feed["observed_at"])<dt.fromisoformat(q["official_start"])
                assert feed["observed_at"]!=q["observed"]
                p = o["price"]
                assert num(p.get("handicap"))==num(q["line"])
                rows.append(dict(nhl_id=q["nhl_id"],game=q["away"]+"-"+q["home"],event_id=e["id"],market=q["market"],
                    market_id=m["id"],outcome_id=o["id"],side=q["side"],line=q["line"],
                    direct_at=q["observed"],direct_id=q["price_id"],direct_price=q["american"],
                    coupon_at=feed["observed_at"],coupon_id=p["id"],coupon_price=int(num(p["american"])),
                    coupon_url=feed["url"],used_for_scoring="DIRECT_ONLY"))
    assert len(rows)==len(ledger)==len({r["outcome_id"] for r in rows})
    return rows


def workbook(blob, ledger):
    # Central standard time for all three November dates. Excel stores milliseconds.
    def local(iso):
        return dt.fromisoformat(iso).replace(tzinfo=None)-timedelta(hours=6)
    with closing(load_workbook(BytesIO(blob),read_only=True,data_only=True)) as book:
        def nhl(tab):
            return [r for r in book[tab].values if r and r[0]=="NHL"]
        markets, detail, sources = map(nhl,("Market Prices","Model Detail","Sources"))
        direct, = [r for r in sources if r[1]=="Direct Bovada capture"]
        assert len(markets)==len(ledger)==3*len(detail)
        for q in ledger:
            row, = [r for r in markets if r[13:16]==(q["event_id"],q["market_id"],q["outcome_id"])]
            assert row[3]=={"OU":"Total","PL":"Puck line","ML":"Moneyline"}[q["market"]]
            assert num(row[5])==num(q["line"]) and row[6]==q["american"]
            assert direct[3]==q["url"] and direct[2]==row[11]
            assert abs((row[11]-local(q["observed"])).total_seconds())<0.001
            assert row[1]==local(q["book_start"])
        if len(ledger)==6:
            ext, = [r for r in sources if r[1]=="PuckCast"]
            assert "Vegas win probability 52.9%" in ext[4] and ext[2]==dt(2026,11,24,2,17)
            assert any(r[1]=="MomentumNHL" and "pending" in r[4] for r in sources)
        return detail


def verify_history(files, manifest, schedule, earlier, history, day, join):
    records_in = records(pin(files["history.csv"],manifest["history_sha256"]))
    past = {k:v for k,v in history.items() if k[0]<day}
    assert len(past)==len(records_in)==167+join["finals_appended"]
    assert max(d for d,_,_ in past)==manifest["history_last_date"]
    assert past=={(r["date"],r["away"],r["home"]):(int(r["away_goals"]),int(r["home_goals"]),r["outcome"])
                  for r in records_in}
    for start,source in {**earlier,"2026-11-20":schedule}.items():
        assert source["url"]=="https://api-web.nhle.com/v1/schedule/"+start
        assert dt.fromisoformat(source["observed_at"])<min(dt.fromisoformat(g["startTimeUTC"])
            for d in schedule["payload"]["gameWeek"] if d["date"]==day for g in d["games"])
        for key,values in prior_results(source).items():
            if "2026-10-23"<key[0]<day:
                assert past[key]==values
    assert all(r["date"]<="2026-10-23" for r in records_in[:167])
    source_map = {s["url"]:prior_results(s) for s in [*earlier.values(),schedule]}
    for r in records_in[167:]:
        k = r["date"],r["away"],r["home"]
        assert source_map[r["source"]][k]==past[k]
    return past


def verify_game(g,day,q,past,files,join,detail,binary,prior):
    a,h = g["awayTeam"]["abbrev"],g["homeTeam"]["abbrev"]
    game = a+"@"+h
    link = join["keys"][game]
    assert len(q)==6 and g["gameState"]=="FUT" and link["nhl_id"]==g["id"]
    assert all((r["away"],r["home"],r["event_id"],r["official_start"])==
               (a,h,link["event_id"],g["startTimeUTC"]) for r in q)
    assert dt.fromisoformat(link["start_utc"])==dt.fromisoformat(q[0]["book_start"])
    assert link.get("official_start_utc",g["startTimeUTC"]).replace("+00:00","Z")==g["startTimeUTC"]
    fixture, = [r for r in records(files["fixtures.csv"]) if (r["away"],r["home"])==(a,h)]
    assert fixture["date"]==day
    for r in q:
        team = "away" if r["side"]==a else "home"
        if r["market"]=="OU":
            key = r["side"].lower()+"_price"
            assert num(fixture["total"])==num(r["line"])
        elif r["market"]=="PL":
            key = team+"_pl_price"
            assert num(fixture[team+"_pl_line"])==num(r["line"])
        else:
            key = team+"_ml"
        assert int(fixture[key])==r["american"]
    line = float(fixture["total"])
    prices = [int(fixture[k+"_price"]) for k in ("over","under")]
    v = src.vector(past,day,a,h,prior,line,prices)
    inp, = [r for r in records(files["matchup_feature_audit.csv"]) if r["game"]==game]
    for k,x in zip(src.FEATURES,v,strict=True):
        bench.close(inp[k],x)
    mu = src.reconstruct(binary,v)
    bench.close(inp["mean_goals"],mu)
    over,under,push = src.probabilities(mu,line)
    dev = []
    for label,pwin,ploss,odds in (("Over",over,under,prices[0]),("Under",under,over,prices[1])):
        s, = [r for r in records(files["totals_both_sides.csv"]) if r["game"]==game and r["selection"]==label]
        assert s["date"]==day and s["authority"]==PARENT and s["recommended_stake"] in ("","0","0.0")
        assert float(s["total"])==line and float(s["odds"])==odds
        w, = [r for r in detail if r[26]==link["event_id"] and r[4]==label]
        assert w[7]==VERSION and w[3]=="Total" and w[5]==line and w[6]==odds
        conditional = pwin/(1-push)
        for name,expected in (("p_win",pwin),("p_loss",ploss),("p_push",push),("mean_goals",mu),
                              ("market_over_no_vig",v[-1]),("p_win_cond_nonpush",conditional)):
            dev.append(abs(float(s[name])-expected))
        for i,expected in ((11,conditional),(12,push),(22,mu)):
            dev.append(abs(w[i]-expected))
    assert max(dev)<1e-12, (game,max(dev))
    return dict(date=day,game=game,nhl_id=g["id"],event_id=link["event_id"],observed=q[0]["observed"],
                official_start=g["startTimeUTC"],history_games=len(past),line=line,market_over=v[-1],
                p_over=over,p_push=push,p_under=under,conditional_over=over/(1-push),max_error=max(dev),
                sqlite_scores="UNSCORED",workbook="V15_ONLY",issue_time="UNKNOWN",native_pair="BLOCKED")


def chat_check(root,pkg,q):
    msg = json.loads(pin((root/"NHL_NOV24_LINEAGE_20261229T122523Z/messages.json").read_bytes(),
                         "fb633c36a84d123a440f310920bd10e18e5e52f766db3dfd8717fe24fdf8cbec"))
    before,after = msg
    assert before["ended"]<q[0]["observed"]<after["ended"]<q[0]["official_start"]
    assert "prices were transcribed" in after["text"]
    text = before["text"].replace("\\","")
    base = bench.BASE
    f = base+"fixtures/2026-11-24/"
    games = [json.loads(pkg.read(f+n+".json"))[0] for n in ("board","chat_snapshot_1","chat_snapshot_2")]
    for side,name,team in (("away","Over","Vegas"),("home","Under","Edmonton")):
        x,y = [g["quote_"+side] for g in games[1:]]
        assert f'| Moneyline | {team} | {x["ml_price"]:+d} | {y["ml_price"]:+d} |' in text
        assert f'| Puck line | {team} {x["pl_line"]:+.1f} | {x["pl_price"]:+d} | {y["pl_price"]:+d} |' in text
        assert f'| Total | {name} | {x["total_line"]:.1f} ({x["total_price"]:+d}) | {y["total_line"]:.1f} ({y["total_price"]:+d}) |' in text
    counts = []
    for g in games:
        assert str(g["event_id"])!=q[0]["event_id"] and not g["quote_last_modified_utc"]
        counts.append(sum(bench.nov.terms(g,"away" if r["side"] in ("VGK","Over") else "home",r["market"])
                          ==(num(r["line"]),r["american"]) for r in q))
    assert counts==[1,0,6]
    receipt = json.loads(pkg.read(base+"tests/v11_2026-11-24_receipt.json"))
    assert receipt["mode"]=="ARCHIVED_REPLAY" and not receipt["live_certified"]
    assert receipt["captures"]["schedule"]["kind"]=="SYNTHETIC_TEST"
    m = receipt["captures"]["market"]
    assert "synthetic" in m["note"] and m["data_sha256"]==src.digest(pkg.read(f+"board.json"))
    assert all(r["quote_status"]=="REFERENCE_BOARD_BOOK_UNVERIFIED" for r in records(pkg.read(f+"expected.csv")))
    pc = json.loads(pkg.read(base+"fixtures/external/puckcast_nov24.json"))
    assert pc["source_kind"]=="RENDERED_TEXT_UNAUTHENTICATED" and pc["published_utc"]=="2026-11-24T08:17:00Z"
    assert b"VGK 52.9%" in pkg.read(base+"fixtures/external/puckcast_nov24.txt")
    bench.close(pc["forecasts"][0]["home_p"],1-0.529)


def evaluate(rows):
    decisive = [r for r in rows if r["final_total"]!=r["line"]]
    dates = sorted({r["date"] for r in decisive})
    result = []
    for mode in ["games","dates",*dates]:
        active = [r for r in decisive if r["date"]!=mode]
        if not active:
            continue
        def avg(fn):
            if mode=="dates":
                return mean(mean(fn(r) for r in active if r["date"]==d) for d in dates)
            return mean(fn(r) for r in active)
        for method in ("market_over","conditional_over"):
            def y(r):
                return int(r["final_total"]>r["line"])
            b,l = [avg(lambda r:bench.scores(y(r),r[method])[i]) for i in (0,1)]
            result.append(dict(weight_or_date_omitted=mode,method=method,games=len(active),
                               dates=len({r["date"] for r in active}),brier=b,log_loss=l,
                               mean_over=avg(lambda r:r[method]),over_rate=avg(y),bias=avg(lambda r:r[method]-y(r))))
    return result


FINAL_RECEIPTS = {
    "21":"eec13e427140b7556c5edfe10635a474025ea69d62e8257fc5ea30b858e99e9c",
    "22":"16895ca347ea6c17fdfbc56b0dc18c2a519819ff8e67272084e5994eb465af0a",
    "24":"621dc4f2e403704da0c9e6514588cef7253500176afb19e38f221d459f723b74",
}


def check_finals(root,day,games,finals):
    base = root/"NHL_NOV24_LINEAGE_20261229T122523Z"
    n = day[-2:]
    receipt = json.loads(pin((base/(n+".receipt.json")).read_bytes(),FINAL_RECEIPTS[n]))
    assert receipt["url"]=="https://api-web.nhle.com/v1/score/"+day and receipt["status"]==200
    scores = json.loads(pin((base/(n+".json")).read_bytes(),receipt["sha256"]))["games"]
    assert len(scores)==len(games) and {g["id"] for g in scores}=={g["id"] for g in games}
    for g in scores:
        a,h = g["awayTeam"],g["homeTeam"]
        original, = [s for s in games if s["id"]==g["id"]]
        assert g["gameState"]=="OFF" and g["gameType"]==2 and g["startTimeUTC"]==original["startTimeUTC"]
        assert (a["abbrev"],h["abbrev"])==(original["awayTeam"]["abbrev"],original["homeTeam"]["abbrev"])
        assert (a["score"],h["score"],g["gameOutcome"]["lastPeriodType"])==finals[day,a["abbrev"],h["abbrev"]]
    return receipt


def marker_check(files):
    for token in (b"pl_early_composite",b"ou_late_over_consensus",b"segment_router",b"v0.1",b"v0_1"):
        assert all(token not in item.lower() for item in files)


def run(root,data):
    if not __debug__:
        raise RuntimeError("Assertions required")
    work = root.parent/"score_tests"
    initial = json.loads(pin((work/"NOV20_NHL_OFFICIAL_RESULTS.json").read_bytes(),
                        "93a0c8a1923b381926b7d4d3489634476baf34e577947b8671df13ed41720d0e"))
    archive = pin((data/"nhl_inline/v11/NHL_BETSHEET_AUTHORITY_V11.zip").read_bytes(),bench.nov.V11)
    with ZipFile(BytesIO(archive)) as pkg:
        name,sha = bench.MEMBERS["22"]
        with ZipFile(BytesIO(pin(pkg.read(bench.nov.PREFIX+name+".zip"),sha))) as z:
            history,games,binary,prior = src.evidence(root,z)
            ledger = src.clocks(root,games)
            prior_hash = src.digest(z.read("frozen/PRIOR_SRS_FROZEN.csv"))
        chat_check(root,pkg,[q for q in ledger if q["date"]=="2026-11-24"])
    schedule = json.loads((root/src.LATE/"2026-11-18.json").read_bytes())
    finals = prior_results(dict(payload=schedule))
    for k,v in finals.items():
        if k in history:
            assert history[k]==v
        history[k] = v
    dbpath = root.parent/"bovada_history.sqlite"
    pin(dbpath.read_bytes(),src.PRIVATE)
    with closing(sqlite3.connect(dbpath.as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        feeds = {h:json.loads(pin(s.encode(),h))["feeds"]["NHL"] for h,s in
                 db.execute("SELECT capture_hash,capture FROM snapshots")}
    result,alt,logs = [],[],[]
    for day,(fn,fh,directory,folder_hash,book,bh) in SOURCES.items():
        cap = json.loads(pin((work/fn).read_bytes(),fh))
        direct,sch = cap["NHL"],cap["NHL_schedule"]
        subset = [r for r in ledger if r["date"]==day]
        capture, = {r["capture_sha256"] for r in subset}
        assert main_only(direct)==feeds[capture]
        second = cap.get("NHL_coupon",cap.get("NHL_alt"))
        alt.extend(coupon_rows(second,subset))
        files = {p.name:p.read_bytes() for p in (work/directory).iterdir() if p.suffix in (".json",".csv")}
        hashes = {key:src.digest(blob) for key,blob in files.items()}
        pin(json.dumps(hashes,sort_keys=True).encode(),folder_hash)
        manifest = json.loads(files["frozen_run_manifest.json"])
        join = json.loads(files["join.json"])
        assert manifest["date"]==day and manifest["authority"]==PARENT and manifest["totals_authority"]==VERSION
        assert manifest["model_sha256"]==src.digest(binary) and manifest["team_prior_sha256"]==prior_hash
        assert not manifest["automatic_bets_enabled"] and manifest["market_source"]=="USER_PROVIDED_SNAPSHOT"
        assert manifest["quotes_sha256"]==hashes["fixtures.csv"]
        assert join["quote_utc"]==direct["observed_at"] and join["quote_source"]==direct["url"]
        assert json.loads(files["gs_status.json"])["status"]=="MISSING_POSTED_GS_LINE_AND_ODDS"
        assert all(not r["model_p"] for r in records(files["ml_pl_diagnostic.csv"]))
        past = verify_history(files,manifest,sch,initial,history,day,join)
        blob = pin((root/book).read_bytes(),bh)
        detail = workbook(blob,subset)
        with ZipFile(BytesIO(blob)) as wb:
            marker_check([*files.values(),*[wb.read(n) for n in wb.namelist() if n.endswith(".xml")]])
        games, = [d["games"] for d in sch["payload"]["gameWeek"] if d["date"]==day]
        scores = check_finals(root,day,games,finals)
        assert len(games)==manifest["game_count"]==len(join["keys"])==len(records(files["fixtures.csv"]))
        assert len(detail)==len(records(files["totals_both_sides.csv"]))==2*len(games)
        for g in games:
            q = [r for r in subset if r["nhl_id"]==g["id"]]
            row = verify_game(g,day,q,past,files,join,detail,binary,prior)
            key = day,q[0]["away"],q[0]["home"]
            row["final_total"] = sum(finals[key][:2])
            result.append(row)
        logs.append(dict(date=day,full_file=fn,full_sha256=fh,sqlite_capture_sha256=capture,
                         observed=direct["observed_at"],schedule_at=sch["observed_at"],coupon_at=second["observed_at"] if second else "",
                         final_url=scores["url"],final_at=scores["received"],final_sha256=scores["sha256"],
                         model_folder=directory,folder_sha256=folder_hash,workbook=book,workbook_sha256=bh,**hashes))
    assert len(result)==len({r["nhl_id"] for r in result})==20
    assert len(alt)==90
    for key,rows in (("games",result),("metrics",evaluate(result)),("sources_verified",logs),("coupons",alt)):
        write_once("direct_v15_"+key,table(rows))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
