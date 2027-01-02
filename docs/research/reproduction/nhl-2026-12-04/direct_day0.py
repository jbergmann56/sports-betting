"""Pinned November 2026 historical Day-0 replay. No live or alternate quote inputs."""
from collections import Counter
from datetime import datetime as dt, timedelta
from io import BytesIO
import json
import math
from pathlib import Path
from statistics import mean
import subprocess
import sys
from zipfile import ZipFile

from count_forward import records, table
import direct_v15 as recovered
import november_day0 as frozen
from november_linkage import pin, num, write_once

bench = recovered.bench
GAMES = "0cc8023fccc741e4d43b1fc6f5bb90d7935803b7d2bcc37cfff2095e9bd9cb3d"
CLOCKS = "85a40b6af01b265edd0a2a32c4c70d2c0abbffcbc80993d380f52e85b098a7db"
SOURCE = "f767609706db69a992b9152b89a09bede134f4f4942d409941a482b1bd748390"


def saved(name,sha):
    return records(pin((frozen.HERE/name).read_bytes().replace(b"\r\n",b"\n"),sha))


def release(data):
    check = subprocess.run([sys.executable,"tests/golden/replay.py","--fixture","NHL_DAY0_20261112",
                            "--require-execution"],cwd=frozen.REPO,check=True,text=True,capture_output=True)
    report, = json.loads(check.stdout)
    output, = report["outputs"]
    assert report["status"]=="PASSED" and output["produced_rows"]==132 and not output["differing_columns"]
    summary,_,_ = frozen.build("accurate")
    assert len(summary)==6 and all(r["score_reproduced"] for r in summary)
    path,controls,*_ = frozen.inputs()
    scorer,params = frozen.frozen(path,controls,"accurate")
    raw = pin((data/"nhl_inline/v11/NHL_BETSHEET_AUTHORITY_V11.zip").read_bytes(),bench.nov.V11)
    with ZipFile(BytesIO(raw)) as pkg:
        key = bench.BASE+"models/"
        metadata = json.loads(pin(pkg.read(key+"FROZEN_DAY0_SEGMENT_PARAMETERS.json"),bench.nov.PARAMS))
        pin(pkg.read(key+"FROZEN_day0_production.py"),frozen.DAY0)
    assert metadata["model"]=="NHL_DAY0_THREE_MARKET_K200_PRIOR_THROUGH_2025"
    assert metadata["implementation_sha256"]==frozen.DAY0 and metadata["controls_sha256"]==frozen.CONTROL
    assert metadata["max_training_season_end"]==2025 and metadata["coefficients"]==params
    return scorer,params


def board(row,quotes,source):
    assert len(quotes)==6 and len({r["outcome_id"] for r in quotes})==6
    assert len({r["price_id"] for r in quotes})==6
    assert len({r["market_id"] for r in quotes})==3
    a,h = row["game"].split("@")
    for q in quotes:
        assert (q["away"],q["home"])==(a,h)
        assert all(row[k]==q[k] for k in ("date","nhl_id","event_id","observed","official_start"))
        assert q["capture_sha256"]==source["sqlite_capture_sha256"] and q["observed"]==source["observed"]
        assert q["stored_scores"]=="UNSCORED" and q["enrollment"]=="BLOCKED"
        assert dt.fromisoformat(q["observed"])<=dt.fromisoformat(q["saved"])<min(
            dt.fromisoformat(q["book_start"]),dt.fromisoformat(q["official_start"]))
    book_start, = {q["book_start"] for q in quotes}
    for stamp in (row["official_start"],book_start):
        assert (dt.fromisoformat(stamp)-timedelta(hours=6)).date().isoformat()==row["date"]
    by_side = {(r["market"],r["side"]):r for r in quotes}
    def values(team,side):
        ml,pl,ou = by_side["ML",team],by_side["PL",team],by_side["OU",side]
        assert num(ml["line"]) is None and num(ou["line"])==num(row["line"])
        return dict(ml_price=int(ml["american"]),pl_price=int(pl["american"]),pl_line=float(pl["line"]),
                    total_price=int(ou["american"]),total_line=float(ou["line"]))
    left,right = values(a,"Over"),values(h,"Under")
    assert left["pl_line"]==-right["pl_line"] and abs(right["pl_line"])==1.5
    return dict(game_id=row["event_id"],away=a,home=h,start_utc=book_start,quote_away=left,quote_home=right)


def outcomes(away,home,home_line,total):
    assert away!=home and abs(home_line)==1.5
    return {"ML":int(home>away),"PL":int(home+home_line>away),
            "OU":None if home+away==total else int(home+away>total)}


def distributions(win,push,loss):
    assert all(math.isfinite(x) for x in (win,push,loss))
    assert 0<win<1 and 0<loss<1 and 0<=push<1
    bench.close(win+push+loss,1)
    return win/(1-push)


def matched(g,row,final,scorer,params):
    # Use original code unchanged. Its legacy date and book literals are not evidence.
    output,checks = scorer([g],params)
    audit, = checks
    assert audit["favorite_margin_constraint"] and max(abs(audit[k]) for k in (
        "ml_complement_residual","pl_complement_residual","total_probability_residual"))<1e-12
    pairs = [x for x in output if x["model_role"]=="CHAMPION"]
    assert len(pairs)==6 and all(x["authorized_stake_usd"]==0 for x in pairs)
    a,h = g["away"],g["home"]
    assert (final["awayTeam"]["abbrev"],final["homeTeam"]["abbrev"])==(a,h)
    assert final["gameState"]=="OFF" and final["startTimeUTC"]==row["official_start"]
    assert str(final["id"])==row["nhl_id"]
    ag,hg = final["awayTeam"]["score"],final["homeTeam"]["score"]
    assert ag+hg==int(row["final_total"])
    line,total = g["quote_home"]["pl_line"],float(row["line"])
    labels = outcomes(ag,hg,line,total)
    results = []
    for market,label in labels.items():
        target = "Over" if market=="OU" else h
        first, = [x for x in pairs if x["market"]==market and x["selection"].split()[0]==target]
        second, = [x for x in pairs if x["market"]==market and x is not first]
        for x in (first,second):
            assert x["model"]=="NHL-"+market+"-DAY0-V1-2026-10-25"
            assert x["start_utc"]==g["start_utc"] and x["game_id"]==g["game_id"]
            side = "away" if x["selection"].split()[0] in (a,"Over") else "home"
            field = {"ML":"ml","PL":"pl","OU":"total"}[market]
            assert x["american_odds"]==g["quote_"+side][field+"_price"]
            assert x["line"]==g["quote_"+side].get(field+"_line")
        bench.close(first["model_p_loss"],second["model_p_win"])
        bench.close(first["model_p_push"],second["model_p_push"])
        bench.close(first["no_vig_p"]+second["no_vig_p"],1)
        straight = first["model_p_win"]
        push = first["model_p_push"]
        conditional = distributions(straight,push,first["model_p_loss"])
        v15,vpush = None,None
        if market=="OU":
            vpush = float(row["p_push"])
            v15 = distributions(float(row["p_over"]),vpush,float(row["p_under"]))
            bench.close(v15,float(row["conditional_over"]))
            bench.close(first["no_vig_p"],float(row["market_over"]))
            assert (push>0)==(vpush>0)==total.is_integer()
        else:
            assert push==0 and label is not None
        results.append(dict(date=row["date"],nhl_id=row["nhl_id"],game=row["game"],event_id=row["event_id"],
            observed=row["observed"],book_start=g["start_utc"],official_start=row["official_start"],
            away_goals=ag,home_goals=hg,market=market,target=target,line=first["line"],outcome=label,
            market_p=first["no_vig_p"],day0=conditional,day0_push=push,v15=v15,v15_push=vpush,
            release=first["model"],evidence="RECONSTRUCTION_ONLY",native_pair="BLOCKED"))
    return results

def three_way(row,method):
    p = row[method]
    push = row[method+"_push"]
    y = row["outcome"]
    realized = push if y is None else (1-push)*(p if y else 1-p)
    if not 0<realized<=1:
        raise ValueError("Invalid realized probability")
    return -math.log(realized)


def evaluate(rows):
    result = []
    for m in ("ML","PL","OU"):
        group = [r for r in rows if r["market"]==m]
        if not group:
            continue
        assert len(group)==len({r["nhl_id"] for r in group})
        dates = sorted({r["date"] for r in group})
        for mode in ["games","dates",*dates]:
            keep = [r for r in group if r["date"]!=mode]
            decisive = [r for r in keep if r["outcome"] is not None]
            def average(data,fn):
                if mode!="dates":
                    return mean(map(fn,data))
                return mean(mean(fn(r) for r in data if r["date"]==d) for d in sorted({r["date"] for r in data}))
            market_loss = average(decisive,lambda r:bench.scores(r["outcome"],r["market_p"])[1])
            day_loss = average(decisive,lambda r:bench.scores(r["outcome"],r["day0"])[1])
            for method in (("market_p","day0","v15") if m=="OU" else ("market_p","day0")):
                b,l = [average(decisive,lambda r:bench.scores(r["outcome"],r[method])[i]) for i in (0,1)]
                pred = average(decisive,lambda r:r[method])
                rate = average(decisive,lambda r:r["outcome"])
                full = m=="OU" and method!="market_p"
                result.append(dict(market=m,method=method,weight_or_omitted=mode,games=len(keep),decisions=len(decisive),
                    mean_p=pred,rate=rate,bias=pred-rate,brier=b,log_loss=l,loss_minus_market=l-market_loss,
                    loss_minus_day0=l-day_loss,three_way_log_loss=average(keep,lambda r:three_way(r,method)) if full else None,
                    unweighted_expected_pushes=sum(r[method+"_push"] for r in keep) if full else None,
                    actual_pushes=len(keep)-len(decisive)))
    return result


def run(root,data):
    if not __debug__:
        raise RuntimeError("Assertions required")
    scorer,params = release(data)
    recovered.run(root,data)
    games = saved("direct_v15_games.csv",GAMES)
    quotes = saved("nov22_clocks.csv",CLOCKS)
    sources = {r["date"]:r for r in saved("direct_v15_sources_verified.csv",SOURCE)}
    assert set(sources)==set(recovered.SOURCES)
    results = {}
    for d,s in sources.items():
        path = root/"NHL_NOV24_LINEAGE_20261229T122523Z"/(d[-2:]+".json")
        official = json.loads(pin(path.read_bytes(),s["final_sha256"]))["games"]
        for g in official:
            key = d,str(g["id"])
            assert key not in results
            results[key] = g
    assert len(results)==len(games)==20 and len(quotes)==120
    rows = []
    for r in games:
        q = [x for x in quotes if x["nhl_id"]==r["nhl_id"]]
        g = board(r,q,sources[r["date"]])
        final = results.pop((r["date"],r["nhl_id"]))
        rows.extend(matched(g,r,final,scorer,params))
    assert not results and Counter(r["market"] for r in rows)=={"ML":20,"PL":20,"OU":20}
    metrics = evaluate(rows)
    assert len(metrics)==35
    for key,output in (("games",rows),("metrics",metrics)):
        write_once("direct_day0_"+key,table(output))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
