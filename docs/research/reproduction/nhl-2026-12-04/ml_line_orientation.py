"""Audit line orientation and price overlap for the frozen 163 ML games."""
from fractions import Fraction
from pathlib import Path
import sys

from kelly_margin import fair
from ml_pair_coverage import CONTRACTS, HERE, MARKET, ROLES, local, records, sample, table, write_once

PLAN = "7c1a3879c344b46adce801fc16e792d4ff0b691de73c9e93d21cb42d69141dff"
EDITIONS = "c01d044e0fd7a91fc0f2ea065faea65f1b85bf35bd840b3ddb80929848b227fb"
FIELDS = ("game_id","season","role","date","away","home","start_utc","cutoff_utc",
          "book_start_ms","capture_utc","event_id","response_sha256","original_url","replay_url",
          "request_utc","retrieved_utc")
CATEGORIES = ("home_minus","home_plus","other_line","failed_eligibility","absent")
SIDES = ("favorite","even","underdog")


def probability(first,second):
    def decimal(price):
        n = 100 if price=="EVEN" else int(price)
        assert abs(n)>=100
        return 1+(Fraction(n,100) if n>0 else Fraction(100,-n))
    a,b = decimal(first),decimal(second)
    return b/(a+b)


def selected(rows):
    result = {}
    for q in rows:
        if q["edition"]!="selected" or q["market"] not in ("ML","PL"):
            continue
        key = q["game_id"],q["market"]
        assert key not in result
        assert q["selected_utc"]==q["capture_utc"] and q["selected_event"]==q["event_id"]
        assert q["side"]=="H" and q["other"]=="A" and q["market_id"]
        assert q["forecast_issuance"]=="UNVERIFIED" and q["replay"]=="BLOCKED"
        for k in ("outcome_id","price_id"):
            assert q[k] and q["other_"+k] and q[k]!=q["other_"+k]
        assert float(probability(q["american"],q["other_american"]))==fair(q["american"],q["other_american"])
        result[key] = q
    return result


def classify(ml,pl):
    if pl is None:
        return "absent"
    assert all(ml[k]==pl[k] for k in FIELDS)
    assert pl["market_id"]!=ml["market_id"]
    line = Fraction(pl["handicap"])
    assert line==-Fraction(pl["other_handicap"])
    assert pl["contract_match"]==str(int(line==Fraction(-3,2)))
    failed = bool(pl["missing_team"] or pl["pending_league"] or pl["team_clock"]!="1")
    assert pl["structural_candidate"]==str(int(not failed and pl["contract_match"]=="1"))
    if failed:
        return "failed_eligibility"
    return {Fraction(-3,2):"home_minus",Fraction(3,2):"home_plus"}.get(line,"other_line")


def describe(p):
    assert 0<p<1
    return "even" if p==Fraction(1,2) else "favorite" if p>Fraction(1,2) else "underdog"


def support(a,b):
    assert all(0<p<1 for p in a+b)
    low = max(min(a),min(b)) if a and b else None
    high = min(max(a),max(b)) if a and b else None
    overlap = low is not None and low<=high
    prices = set(a)&set(b)
    row = dict(common_low=float(low) if overlap else None,common_high=float(high) if overlap else None,
               common_values=len(prices))
    for key,vals in (("paired",a),("remaining",b)):
        row[key+"_n"] = len(vals)
        row[key+"_min"] = float(min(vals)) if vals else None
        row[key+"_max"] = float(max(vals)) if vals else None
        row[key+"_inside"] = sum(low<=p<=high for p in vals) if overlap else 0
        row[key+"_exact"] = sum(p in prices for p in vals)
    return row


def audit(root):
    local(HERE/"../../decisions/2026-12-31-nhl-ml-pair-coverage-results.md",PLAN)
    raw = records(local(HERE/"edition_market_pairs.csv",EDITIONS))
    assert len(raw)==792 and sum(r["edition"]=="selected" for r in raw)==654
    index = selected(raw)
    frozen = {(r["game_id"],r["market"]):r for r in records(local(HERE/"anchor_market_pairs.csv",CONTRACTS))}
    games = []
    for g in sample(root):
        gid = g["game"]
        ml,pl = index[gid,"ML"],index.get((gid,"PL"))
        for key in ((gid,"ML"),(gid,"PL")):
            if key in frozen:
                q,r = index[key],frozen[key]
                assert all(q[k]==r[k] for k in q.keys()&r.keys())
        category = classify(ml,pl)
        assert (category=="home_minus")==g["paired"]==((gid,"PL") in frozen)
        p = probability(ml["american"],ml["other_american"])
        assert float(p)==g[MARKET] and ml["structural_candidate"]=="1"
        games.append(dict(game_id=gid,season=g["season"],role=ROLES[g["season"]][0],
                          category=category,side=describe(p),p=p,block=g["block"]))
    return games


def aggregate(games):
    assert len(games)==len({g["game_id"] for g in games})
    counts,overlap = [],[]
    for season in ROLES:
        group = [g for g in games if g["season"]==season]
        for category in CATEGORIES:
            rows = [g for g in group if g["category"]==category]
            counts.append(dict(season=season,role=ROLES[season][0],category=category,n=len(rows),
                               blocks=len({r["block"] for r in rows}),
                               **{k:sum(r["side"]==k for r in rows) for k in SIDES}))
        a = [g["p"] for g in group if g["category"]=="home_minus"]
        b = [g["p"] for g in group if g["category"]!="home_minus"]
        overlap.append(dict(season=season,role=ROLES[season][0],**support(a,b)))
    assert sum(x["n"] for x in counts)==len(games)
    assert all(sum(r[k] for k in SIDES)==r["n"] for r in counts)
    return counts,overlap


def reports(root):
    counts,overlap = aggregate(audit(root))
    assert [(r["paired_n"],r["remaining_n"]) for r in overlap]==[(41,32),(54,36)]
    return {"ml_line_orientation":table(counts),"ml_price_overlap":table(overlap)}


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    assert len(sys.argv)==2 or (len(sys.argv)==3 and sys.argv[2]=="--save")
    for name,body in reports(Path(sys.argv[1])).items():
        print(name,len(body.splitlines())-1)
        if len(sys.argv)==3:
            write_once(name,body)
