"""Descriptive movements on archived, unmerged complete pregame boards."""
from collections import defaultdict
from datetime import date, timedelta
from fractions import Fraction
from statistics import mean, median
from pathlib import Path

import complete_lines as c
import slate_starts as s
from count_forward import HERE, local, records, table
from november_linkage import write_once
from selected_market_provenance import line, odds

PLAN = "ce4763a26760db8961d5c6cbf09f42e783a6cf89d55b52b1e672b58fd0209270"
PAIRS = "f1311d2bee79bd347adbb10b89ed54f4723b8795e8994f88734f7973d6ef4bd0"
FIELDS = ("capture_utc","response_sha256","event_id","market_id","outcome_id","other_outcome_id",
          "price_id","other_price_id","handicap","other_handicap","american","other_american")
FIXED = ("game_id","date","season","role","away","home","market","side","other")


def fair(q):
    def prob(x):
        n = odds(x)
        return Fraction(100 if n>0 else -n,100+abs(n))
    p,o = prob(q["american"]),prob(q["other_american"])
    return p/(p+o)


def terms(q):
    a,b = line(q["handicap"]),line(q["other_handicap"])
    h = q["market"]
    if h=="ML":
        assert a is b is None
    elif h=="PL":
        assert a is not None and a == -b
    else:
        assert h=="OU" and a is not None and a==b
    assert (q["side"],q["other"])==(("O","U") if h=="OU" else ("H","A"))
    return a,b


def pair(q,last):
    assert all(q[k]==last[k] for k in FIXED)
    seconds = int((s.utc(last["capture_utc"])-s.utc(q["capture_utc"])).total_seconds())
    assert seconds>0
    same = terms(q)==terms(last)
    ids,change = s.ed.editions.compare(q,last)
    p,r = fair(q),fair(last)
    out = {k:q[k] for k in FIXED}
    for label,v in (("early",q),("last",last)):
        out.update({label+"_"+k:v[k] for k in FIELDS})
    for key in ("event","market","outcome","price"):
        group = [key+"_id"]
        if key in ("outcome","price"):
            group.append("other_"+key+"_id")
        out[key+"_changed"] = int(any(q[k]!=last[k] for k in group))
    return dict(**out,elapsed=seconds,id_comparison=ids,term_comparison=change,
        same_line=int(same),early_fair=float(p),last_fair=float(r),
        change_pp=float(100*(r-p)) if same else None,
        absolute_pp=float(100*abs(r-p)) if same else None)


def trajectory(group):
    rows = sorted(group,key=lambda q:q["capture_utc"])
    assert len({r["capture_utc"] for r in rows})==len(rows)>=2
    first,last = rows[0],rows[-1]
    out = pair(first,last)
    prices = [fair(r) for r in rows if terms(r)==terms(first)]
    spread = max(prices)-min(prices)
    endpoints_equal = out["term_comparison"]=="SAME_TERMS"
    different = any(terms(r)!=terms(first) for r in rows)
    varied = any(s.ed.editions.compare(first,r)[1]!="SAME_TERMS" for r in rows)
    return dict(**out,editions=len(rows),line_ever_changed=int(different),
        line_reverted=int(different and out["same_line"]),terms_reverted=int(endpoints_equal and varied),
        original_line_editions=len(prices),range_pp=float(100*spread),
        wider_than_endpoints=int(spread>abs(prices[-1]-prices[0])) if out["same_line"] else None)


def link(rows):
    # Connect weeks transitively if even one edition is shared, including intermediate ones.
    def monday(day):
        d = date.fromisoformat(day)
        return (d-timedelta(days=d.weekday())).isoformat()
    groups = {}
    for r in rows:
        week = monday(r["date"])
        keys = {week,r["response_sha256"],r["capture_utc"][:8]}
        joint = keys.union(*(groups.get(k,set()) for k in keys))
        for k in joint:
            groups[k] = joint
    return {r["game_id"]:min(k for k in groups[monday(r["date"])] if len(k)==10) for r in rows}


def summary(rows):
    assert len({r["game_id"] for r in rows})==len(rows)
    exact = [r for r in rows if r["same_line"]]
    out = dict(market=rows[0]["market"],games=len(rows),dates=len({r["date"] for r in rows}),
        blocks=len({r["block"] for r in rows}),comparable=len(exact),
        price_move=sum(r["term_comparison"]=="PRICE_CHANGED" for r in rows),
        flat=sum(r["term_comparison"]=="SAME_TERMS" for r in rows),
        relabeled_flat=sum(r["term_comparison"]=="SAME_TERMS" and r["id_comparison"]!="SAME_IDS" for r in rows))
    for k in ("event_changed","market_changed","outcome_changed","price_changed",
              "line_ever_changed","line_reverted","terms_reverted","wider_than_endpoints"):
        out[k] = sum(r[k] or 0 for r in rows)
    return dict(**out,signed_pp=mean(r["change_pp"] for r in exact) if exact else None,
        abs_pp=mean(r["absolute_pp"] for r in exact) if exact else None,
        median_abs_pp=median(r["absolute_pp"] for r in exact) if exact else None,
        max_abs_pp=max((r["absolute_pp"] for r in exact),default=None),
        mean_range_pp=mean(r["range_pp"] for r in rows if r["original_line_editions"]>1)
            if any(r["original_line_editions"]>1 for r in rows) else None)

def reports(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-29-nhl-whole-board-protocol.md",PLAN)
    reference = c.inventory(root)
    assert table(reference).encode()==local(HERE/"complete_lines_pairs.csv",PAIRS)
    chosen = {(r["game_id"],r["market"]):s.key(r) for r in reference}
    boards = {(r["game_id"],r["capture"],r["response"]):r for r in
              records(local(HERE/"slate_starts_games.csv",c.PINS["games"])) if r["complete"]=="1"}
    groups = defaultdict(list)
    for q in s.ed.read("edition_market_pairs"):
        if s.key(q) in boards:
            groups[q["game_id"],q["market"]].append(q)
    comparisons,series,eligible = [],[],[]
    for k,items in sorted(groups.items()):
        if len(items)<2:
            continue
        items.sort(key=lambda r:r["capture_utc"])
        last = items[-1]
        b = boards[s.key(last)]
        assert b["latest_complete"]=="1"
        ready = []
        for q in items[:-1]:
            a = boards[s.key(q)]
            assert a["latest_complete"]=="0"
            ok = a["all_ready"]==b["all_ready"]=="1"
            out = pair(q,last)
            comparisons.append(dict(**out,first=int(q is items[0]),early_board_ready=a["all_ready"],
                latest_board_ready=b["all_ready"],eligible=int(ok),issuance="UNVERIFIED",replay="BLOCKED"))
            if ok:
                assert chosen[k]==s.key(last)
                assert a["feature_ready"]==b["feature_ready"]=="1"
                ready.append(q)
        if ready:
            ready.append(last)
            eligible.extend(ready)
            series.append(dict(**trajectory(ready),issuance="UNVERIFIED",replay="BLOCKED"))
    linked = link(eligible)
    for r in series:
        r["block"] = linked[r["game_id"]]
    totals = [summary([r for r in series if r["market"]==m]) for m in ("ML","PL","OU")]
    assert len(comparisons)==108 and sum(r["eligible"] for r in comparisons)==63
    return comparisons,series,totals


if __name__=="__main__":
    for k,data in zip(("comparisons","games","summary"),reports(Path.home()/"Documents/ChatGPT/Gambling/outputs"),strict=True):
        write_once("whole_board_"+k,table(data))
