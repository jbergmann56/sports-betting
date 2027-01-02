"""Attribute existing Day-0 V1 totals coefficients to frozen inputs. No refit."""
from collections import Counter, defaultdict
from datetime import date, timedelta
from math import fsum
from pathlib import Path
import sys
from zipfile import ZipFile

import direct_day0 as common
import november_day0_sources as s
import workbook_market_origins as wb
from count_forward import records, table
from november_linkage import pin, num, write_once

WORKBOOK = "4a3373161a80740f350b020ad3bf970b63025d9fa4e7e05452a94da161696159"
MAP = "544ae12fca6485420b9a05064eb3a1ea0ffd9a7c48e99f611845fe4a99aecbd6"
BOARDS = "11a4f17b90cf8e6d68317e279fc4b329c710a0ff1d4946c5b827c6357cfe65c5"
EDITIONS = "24fc7508f1199e2aa68f2e6671d8fa030d6dc4f283f3303aa0b1e44e71276666"
TARGETS = "3549a8d5f83ab5a240ed11b5f13de5393e64df2260c532a9230e87c32575c9db"


def source(g,mapped,cells,formulas):
    if g["total_source"]!="Workbook":
        assert g["total_source"]=="SportsbookReview dated multi-book totals page"
        assert g["date"]=="2024-03-02" and g["total_line_eligible"]=="0"
        assert g["total_snapshot"]=="historical_current_page"
        return "dated_page","", "no_workbook_row"
    n = int(float(g["total_source_row"]))
    c,r = cells[n],mapped[n]
    assert (g["game_id"],g["date"],g["away_abbr"],g["home_abbr"])==(r["game_id"],r["date"],r["away"],r["home"])
    assert (c["K"],c["L"])==(r["source_away"],r["source_home"])
    entered = (date(1899,12,30)+timedelta(days=int(c["C"]))).isoformat() if c.get("C") else ""
    assert entered==r["source_date"] and not c.get("AL") and not c.get("AM")
    assert wb.origin(n,"total",c,formulas)=="literal" and g["total_snapshot"]=="capture_time_unknown"
    raw = wb.market_values("total",c,False)
    assert all(num(raw[k])==num(g[k]) for k in ("total_line","over_price"))
    if n==707:
        assert g["game_id"]=="2021020191" and c["U"]=="EVEN/-1"
        assert num(g["under_price"])==-110 and "SBR-12467" in g["under_price_audit_provenance"]
        label = "mixed_under"
    else:
        assert num(raw["under_price"])==num(g["under_price"])
        label = "workbook"
        if num(g["day0_total_line"])!=num(g["total_line"]):
            assert n==2630 and num(g["total_line"])==9.5 and num(g["day0_total_line"])==6
            label = "workbook_outlier"
    return label,n,r["identity_status"]


def training(dl):
    _,controls,*_ = common.frozen.inputs()
    raw = s.games(pin((dl/"NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv").read_bytes(),s.V13))
    check = s.push_history(dl,common.frozen.build("accurate")[1])
    assert table(check).encode()==pin((common.frozen.HERE/"november_day0_pushes.csv").read_bytes().replace(
        b"\r\n",b"\n"),"acbda0cf815552dfbe1c1da2f07b971c7717611a92ed1137e2d3b99265822f2a")
    with ZipFile(dl/"NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip") as z:
        mapped = {int(r["source_row"]):r for r in records(pin(z.read(wb.SOURCE),MAP))}
        cells,formulas = wb.source_cells(pin(z.read(wb.WORKBOOK),WORKBOOK))
    pairs = defaultdict(dict)
    for r in records(controls.read_bytes()):
        if r["market"]=="OU":
            assert r["side"] not in pairs[r["game_id"]]
            pairs[r["game_id"]][r["side"]] = r
    assert len(pairs)==1635
    rows = []
    for gid,pair in sorted(pairs.items()):
        g = raw[gid]
        label,n,identity = source(g,mapped,cells,formulas)
        a,b = pair["over"],pair["under"]
        assert a["push"]==b["push"] and a["segment"][5:]==b["segment"][6:]
        push = int(a["push"])
        contrib = [0. if push else float(x["outcome"])-float(x["p_market"]) for x in (a,b)]
        assert abs(sum(contrib))<1e-12
        rows.append(dict(game_id=gid,date=g["date"],away=g["away_abbr"],home=g["home_abbr"],year=a["year"],
            role=g["validation_role"],band=a["segment"][5:],line=float(g["total_line"]),source=label,
            workbook_row=n,identity=identity,clock=g["total_snapshot"],push=push,
            over_residual=contrib[0],under_residual=contrib[1],source_receipt="UNVERIFIED",replay="BLOCKED"))
    return rows,raw


def compare(g,q):
    if num(g["total_line"])!=num(q["line1"]):
        return "different_line"
    if num(g["over_price"])!=num(q["american1"]) or num(g["under_price"])!=num(q["american2"]):
        return "different_price"
    return "same_values_only"


def overlap(rows,raw):
    observed = {r["game_id"]:r for r in rows}
    boards = common.saved("selected_game_boards.csv",BOARDS)
    selected = {(q["game_id"],q["side"]):q for q in boards if q["market"]=="Total"}
    dates = common.saved("historical_market_reference_all_editions.csv",EDITIONS)
    quotes = [q for q in dates if q["market"]=="Total"]
    assert len(quotes)==232 and len(selected)==436
    matches = []
    for q in quotes:
        gid = q["game_id"]
        if gid not in observed:
            continue
        g = raw[gid]
        assert q["side1"]=="O" and q["side2"]=="U" and q["line1"]==q["line2"]
        a,b = selected[gid,"O"],selected[gid,"U"]
        chosen = q["capture_utc"]==a["capture_utc"]
        if chosen:
            for j,x in enumerate((a,b),1):
                assert (x["league_date"],x["away"],x["home"])==(g["date"],g["away_abbr"],g["home_abbr"])
                assert all(q[k]==x[k] for k in ("book_event_id","original_url","response_sha256","market_id","capture_utc"))
                assert q["price_id"+str(j)]==x["price_id"] and q["american"+str(j)]==x["american"]
                assert num(q["line1"])==num(x["handicap"])
        matches.append(dict(game_id=gid,date=g["date"],role=g["validation_role"],training_line=g["total_line"],
            archive_line=q["line1"],capture=q["capture_utc"],event=q["book_event_id"],market=q["market_id"],
            response=q["response_sha256"],selected=int(chosen),comparison=compare(g,q),
            training_clock="UNVERIFIED",forecast_issuance="UNVERIFIED",replay="BLOCKED"))
    assert len({r["game_id"] for r in matches})==sum(r["selected"] for r in matches)==24
    return matches


def attribute(rows,params):
    ledger = []
    for band in sorted({r["band"] for r in rows}):
        data = [r for r in rows if r["band"]==band]
        for side in ("over","under"):
            par = params["OU|"+side+"|"+side+"_"+band]
            n = par["training_resolved"]
            assert len(data)==par["training_quotes"] and n==len(data)-sum(r["push"] for r in data)
            assert par["push_rate"]==(len(data)-n)/len(data)
            for field in ("all","line","year","role","source"):
                groups = defaultdict(list)
                for r in data:
                    groups[r.get(field,"all")].append(r)
                pieces = []
                for value,subset in sorted(groups.items()):
                    pushed = sum(r["push"] for r in subset)
                    residual = fsum(r[side+"_residual"] for r in subset)
                    pieces.append(dict(band=band,side=side,partition=field,value=value,games=len(subset),
                        first=min(r["date"] for r in subset),last=max(r["date"] for r in subset),
                        dates=len({r["date"] for r in subset}),decisions=len(subset)-pushed,pushes=pushed,
                        residual=residual,conditional_denominator=n+200,delta_contribution=residual/(n+200),
                        push_denominator=len(data),integer_push_contribution=pushed/len(data)))
                for col,target in (("delta_contribution","shrunken_delta"),("residual","residual_sum"),
                                   ("integer_push_contribution","push_rate")):
                    assert abs(fsum(x[col] for x in pieces)-par[target])<1e-12
                ledger.extend(pieces)
    return ledger


def trace(params):
    rt = s.router()
    quotes = [q for q in common.saved("earlier_november_sides.csv",TARGETS)
              if q["nhl_id"]=="2026020276" and q["market"]=="Total"]
    assert len(quotes)==2 and all(q["event_id"]=="33304217" and num(q["line"])==7 for q in quotes)
    quotes.sort(key=lambda q:q["side"])
    prices = [float(q["american"]) for q in quotes]
    assert prices==[107.,-128.]
    evaluated = []
    for q,price,p in zip(quotes,prices,rt["no_vig"](*prices),strict=True):
        side = q["side"].lower()
        evaluated.append(rt["evaluate_prob"](price,"OU",side,rt["total_segment"](side,7.),p,params))
    rt["enforce_pair"](*evaluated)
    push = sum(x["p_push"] for x in evaluated)/2
    assert push==10/477
    out = []
    for q,x in zip(quotes,evaluated,strict=True):
        win = (1-push)*x["coherent_conditional_p"]
        assert abs(win-float(q["day0_saved_win"]))<1e-12
        out.append(dict(nhl_id=q["nhl_id"],event=q["event_id"],quote_id=q["quote_id"],line=q["line"],
                        **x,p_win=win,p_loss=1-push-win,issuance="UNVERIFIED",replay="BLOCKED"))
    return out


def original(root,rows,raw,observed):
    folder = root/"NHL_RESEARCH_20261204"
    files = []
    for name in ("NHL_TOTAL_MODEL_AUTHORITY_V2_PACKAGE","NHL_UNIFIED_MODEL_AUTHORITY_V9_PACKAGE"):
        with ZipFile(folder/(name+".zip")) as z:
            files.append(pin(z.read("NHL_TOTAL_2025_FROZEN_SCORES_V2.csv"),
                "d6415cf64170b743df418ffffe9d313b58ca129043481eab8ca7889c196e8fe3"))
    assert files[0]==files[1]
    prior = records(files[0])
    assert len(prior)==len({r["game_id"] for r in prior})==1398
    assert all(x["authority_version"]=="NHL-OU-AUTH-V2-2026-10-07" for x in prior)
    assert all(x["price_available"] in ("True","False") for x in prior)
    train = {r["game_id"]:r for r in rows if r["role"]=="holdout_2025"}
    assert len(train)==59 and set(train)=={x["game_id"] for x in prior if x["price_available"]=="True"}
    archive = {r["game_id"]:r["comparison"] for r in observed if r["selected"]}
    out = []
    for x in prior:
        gid = x["game_id"]
        if gid not in train:
            assert not any(x[k] for k in ("quoted_line","over_odds","under_odds"))
            continue
        t = train[gid]
        assert all(x[k]==t[k] for k in ("date","away","home"))
        assert x["phase"]=="Weeks 1-7" and x["quote_provenance_health"]=="Historical quote timing unverified; research only"
        assert compare(raw[gid],dict(line1=x["quoted_line"],american1=x["over_odds"],
                                    american2=x["under_odds"]))=="same_values_only"
        assert int(t["push"])==int(num(x["total_goals"])==num(x["quoted_line"]))
        out.append(dict(game_id=gid,date=x["date"],original_release=x["authority_version"],role=t["role"],
                    line=t["line"],workbook_row=t["workbook_row"],day0_training="INCLUDED",
                    v2_day0_contract="same_values_only",v2_champion_target_matches=int(t["line"]==6.5),
                    archive=archive.get(gid,"NO_MATCHED_GAME"),issuance="UNVERIFIED",replay="BLOCKED"))
    return out


def run(dl,data,root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    _,params = common.release(data)
    rows,raw = training(dl)
    parts = attribute(rows,params)
    observed = overlap(rows,raw)
    target = trace(params)
    prior = original(root,rows,raw,observed)
    for key,output in (("training",rows),("attribution",parts),("overlap",observed),("trace",target),("v2",prior)):
        write_once("day0_totals_"+key,table(output))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
