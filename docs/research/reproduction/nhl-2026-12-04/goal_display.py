"""Six pregame publisher editions. No result fields, grading or probability conversion."""
from collections import Counter
from datetime import datetime as dt
from decimal import Decimal as D
import json
from pathlib import Path
import re
import sys

from count_forward import HERE,local,records,table
import dec30_goals as last
import momentum_editions as me
from november_linkage import pin,write_once
import puckcast_editions as pc

PLAN = "fdfc5eb29c36fbf31bc2d094279af1b3b90983907b97f892aa58b8219f9ed335"
M30 = "727bb1013c8e36c75fa220e2ec25fa43da6522f993a9aefee7dd05c51ab8481b"
P30 = "30e9771a868898a2b7597e7d60d6d6f1213a359d538f439e49eec4375f39a614"
PAST = "48b5b6a638e2e6b7f2cf7ed11a24036c04fd44e66b2f8df53e05eb7f5904503d"
DAYS = {"19":9,"20":9,"21":5,"28":7,"29":11,"30":5}
METRICS = ("total","margin","home_pp","abs_total","abs_margin","abs_home_pp","disagree")


def momentum(root,day,spec):
    directory,name,digest,ledger = spec
    folder = root/directory
    path = folder/("receipts.json" if (folder/"receipts.json").exists() else "captures.json")
    meta = json.loads(pin(path.read_bytes(),digest).decode("utf-8-sig"))
    nhl,pub = meta if isinstance(meta,list) else (meta["score.json"],meta["momentum.html"])
    stamp = pub.get("received",pub.get("retrieved_utc"))
    league = nhl.get("received",nhl.get("retrieved_utc"))
    assert nhl["url"].split("?")[0]=="https://api-web.nhle.com/v1/score/"+day
    assert pub["url"].split("?")[0]=="https://www.renenunez.dev/nhl/games"
    soup = me.BeautifulSoup(pin((folder/"momentum.html").read_bytes(),pub["sha256"]),"html.parser")
    items = me.index(me.predictions(soup),lambda r:r["projection"]["game_id"])
    cards = me.index(re.findall(me.CARD," ".join(soup.stripped_strings)),lambda r:(r[3],r[5]))
    official = json.loads(pin((folder/"score.json").read_bytes(),nhl["sha256"]))
    games = me.index(official["games"],lambda g:str(g["id"]))
    rows = me.index(records(local(HERE/name,ledger)),lambda r:r["game_id"])
    assert games.keys()==items.keys()==rows.keys() and len(rows)==len(cards)
    out = {}
    for key,r in rows.items():
        p = items[key]["projection"]
        assert p["game_date"]==day and p["model_version"]=="nhl-poisson-v2.2" and not p["missing_input_count"]
        assert dt.fromisoformat(p["as_of"])<=dt.fromisoformat(stamp)
        card = cards[r["away"],r["home"]]
        home = me.verify_pregame(games[key],items[key],r,card,(dt.fromisoformat(stamp),dt.fromisoformat(league)))
        assert abs(p["home_win_prob"]+p["away_win_prob"]-1)<=me.TOL
        a,h = p["away_lambda"],p["home_lambda"]
        assert min(a,h)>0 and abs(a+h-p["model_total"])<=me.TOL
        out[key] = dict(game_id=key,day=day,away=r["away"],home=r["home"],start_utc=r["start_utc"],
                        m_display=home,m_raw=p["home_win_prob"],m_pure=p["pure_home_win_prob"],
                        m_market=me.classify(p),m_away=a,m_home=h,m_total=p["model_total"],
                        m_pure_total=p["pure_model_total"],m_card_sum=D(card[1])+D(card[2]))
    return out,dict(m_dir=directory,m_url=pub["url"],m_received=stamp,m_receipt=digest,
                    m_page=pub["sha256"],m_league_received=league,m_league=nhl["sha256"],m_ledger=ledger)


def gaps(r):
    assert all(0<r[k]<1 and r[k]!=D(".5") for k in ("p_win","m_display"))
    margin = (r["p_home"]-r["p_away"])-(r["m_home"]-r["m_away"])
    values = dict(total=r["p_total"]-r["m_total"],margin=margin,home_pp=100*(r["p_win"]-r["m_display"]))
    return dict(**values,**{"abs_"+k:abs(v) for k,v in values.items()},
                disagree=int((r["p_win"]>D(".5"))!=(r["m_display"]>D(".5"))))


def inputs(root):
    local(HERE/"../../decisions/2026-12-30-nhl-goal-display-protocol.md",PLAN)
    pc.method(root)
    old = me.index([r for r in records(local(HERE/"puckcast_edition_audit.csv",PAST))
                    if r["edition"]=="GAME_DAY"],lambda r:r["game_id"])
    spec = [s for s in me.SOURCES if s[1]!=me.LATE]
    folder,digest = last.MOMENTUM[0]
    spec.append((folder,"momentum_dec30_pregame.csv",digest,M30))
    ppages = {day:(directory,sha) for day,directory,sha in pc.CAPTURES if directory!="NHL_WINDOW_CHECK_20261229T032350Z"}
    ppages["30"] = last.prior.PC[1][1:]
    games,sources = [],[]
    for short,ms in zip(DAYS,spec,strict=True):
        day = "2026-12-"+short
        rows,src = momentum(root,day,ms)
        info,items,league,extras,cards,visible = pc.load_page(root,short,*ppages[short])
        assert info["edition"]=="GAME_DAY" and info["day"]==day
        assert items.keys()==rows.keys() and len(rows)==DAYS[short]
        sources.append(dict(**info,**src))
        ml = []
        for key,r in rows.items():
            names = r["away"],r["home"]
            forecast = pc.forecast(items[key],league[key],r,info,cards[names])
            ml.append(forecast)
            t = extras[key]["totals"]
            assert t and ("market" in extras[key])
            a,h,total = t["expectedAwayGoals"],t["expectedHomeGoals"],t["expectedTotal"]
            shown = visible.get(names)
            last.check_goals(a,h,total,shown[1:3] if shown else None,D(".01"))
            if short!="30":
                b = old.pop(key)
                assert b["day"]==day and int(b["goals_visible"])==int(bool(shown))
                assert (a,h,total,forecast["p_home"],r["m_display"])==tuple(
                    D(b[k]) for k in ("away_goals","home_goals","total","p_home","momentum_home"))
            r.update(visible=int(bool(shown)),p_away=a,p_home=h,p_total=total,p_win=forecast["p_home"],
                     p_card_sum=D(shown[1])+D(shown[2]) if shown else None,
                     p_market=int(extras[key]["market"] not in (None,"$undefined")))
            r.update(gaps(r))
            games.append(r)
        if short=="30":
            assert table(ml).encode()==local(HERE/"puckcast_dec30_gameday_ml.csv",P30)
    assert not old and len(games)==len({r["game_id"] for r in games})==46
    assert all((r["m_market"]!="NO_FIELDS")==(r["day"]=="2026-12-28") for r in games)
    return games,sources


def mean(rows,k):
    return sum((D(r[k]) for r in rows),D(0))/len(rows) if rows else None


def groups(rows):
    assert rows and all(r["visible"] in (0,1) for r in rows)
    return {"all":rows,"displayed":[r for r in rows if r["visible"]],
            "embedded_only":[r for r in rows if not r["visible"]]}


def decompose(rows,k):
    full,shown,hidden = groups(rows).values()
    a,b,c = (mean(r,k) for r in (full,shown,hidden))
    assert abs(a-(len(shown)*(b or D(0))+len(hidden)*(c or D(0)))/len(full))<D("1e-20")
    shares = Counter(r["day"] for r in shown)
    adjusted = sum(n*mean([r for r in full if r["day"]==d],k) for d,n in shares.items())/len(shown) if shown else None
    change = b-a if shown else None
    mix = adjusted-a if shown else None
    within = b-adjusted if shown else None
    if shown:
        direct = sum((D(r[k])-mean([s for s in full if s["day"]==r["day"]],k)) for r in shown)/len(shown)
        assert abs(direct-within)<D("1e-20") and abs(change-mix-within)<D("1e-20")
    return dict(full=a,visible=b,embedded=c,reweighted=adjusted,change=change,date_mix=mix,within_date=within)


def summarize(rows):
    summary,effects = [],[]
    days = sorted({r["day"] for r in rows})
    for scope,day in [("all","")]+[("only",d) for d in days]+[("omit",d) for d in days]:
        sample = [r for r in rows if not day or (r["day"]==day)==(scope=="only")]
        for group,part in groups(sample).items():
            summary.append(dict(scope=scope,day=day,group=group,games=len(part),dates=len({r["day"] for r in part}),
                                different_favorites=sum(r["disagree"] for r in part) if part else None,
                                **{k:mean(part,k) for k in METRICS}))
        for k in METRICS:
            effects.append(dict(scope=scope,day=day,metric=k,**decompose(sample,k)))
    return summary,effects


def run(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    games,sources = inputs(root)
    summary,effects = summarize(games)
    assert len(summary)==39 and len(effects)==91
    return dict(games=games,sources=sources,summary=summary,effects=effects)


if __name__=="__main__":
    for name,rows in run(Path(sys.argv[1])).items():
        if "--save" in sys.argv:
            write_once("goal_display_"+name,table(rows))
        else:
            print(name,len(rows))
