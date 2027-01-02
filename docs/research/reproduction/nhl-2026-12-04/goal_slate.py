"""Check complete head-to-head publisher slates without retrieving outcomes or prices."""
from datetime import datetime as dt
from decimal import Decimal as D
import json
from pathlib import Path
import sys

from count_forward import HERE,local,table
import goal_display as parent
from november_linkage import pin,write_once

PLAN = "6d0791b93caed775159c15d061b28d9d155c574face2f14b10661356b45823b0"
PINS = {
    "games":"354ba997323142321ec4808081268ff063a9941536e69028753c0b1619293744",
    "sources":"66ff5bce9d0177bb89c16f114466992f9e07e722284f553d8c9186ffb17f2deb",
    "summary":"d2ead37a13b9e8ccd782bbaa33969fb5379a1ce633fa8560a15f466d5e6ebd17",
    "effects":"ebd182d8acf8d9479d9ad847874d2eeac3bc4b5d6b7d62988a67c8fbb704ef90",
}
TOL = D("1e-12")
CLOCKS = ("received","league_received","m_received","m_league_received")


def coverage(rows,source,feeds):
    day = source["day"]
    assert rows and len(feeds)==2 and all(r["day"]==day for r in rows)
    chosen = {r["game_id"]:(r["away"],r["home"],r["start_utc"]) for r in rows}
    duplicate = len(rows)-len(chosen)
    counts,issues,starts = [],set(),[]
    missing,extra,moved = set(),set(),set()
    for data in feeds:
        if data["currentDate"]!=day:
            issues.add("date")
        expected, = [d["numberOfGames"] for d in data["gameWeek"] if d["date"]==day]
        counts.append(expected)
        games = data["games"]
        if len(games)!=expected:
            issues.add("daily_count")
        ids = {str(g["id"]) for g in games}
        duplicate += len(games)-len(ids)
        missing.update(ids-chosen.keys())
        extra.update(chosen.keys()-ids)
        for g in games:
            gid = str(g["id"])
            starts.append(dt.fromisoformat(g["startTimeUTC"]))
            if g["gameType"]!=2 or g["gameDate"]!=day or g["gameState"] not in ("FUT","PRE"):
                issues.add("ineligible_game")
            if g["gameScheduleState"]!="OK" or (gid in chosen and chosen[gid][2]!=g["startTimeUTC"]):
                moved.add(gid)
            if gid in chosen and chosen[gid][:2]!=(g["awayTeam"]["abbrev"],g["homeTeam"]["abbrev"]):
                issues.add("teams")
    first = min(starts+[dt.fromisoformat(r["start_utc"]) for r in rows])
    last = max(dt.fromisoformat(source[k]) for k in CLOCKS)
    if last>=first:
        issues.add("late")
    for condition,name in ((missing,"missing"),(extra,"extra"),(duplicate,"duplicate"),(moved,"changed_start")):
        if condition:
            issues.add(name)
    return dict(day=day,games=len(rows),p_count=counts[0],m_count=counts[1],first=first.isoformat(),
                last_receipt=last.isoformat(),lead_seconds=(first-last).total_seconds(),
                missing="|".join(sorted(missing)),extra="|".join(sorted(extra)),duplicates=duplicate,
                changed="|".join(sorted(moved)),status="|".join(sorted(issues)) or "ELIGIBLE")


def sums(rows):
    def total(k,group=rows):
        return sum((D(r[k]) for r in group),D(0))
    visible = [r for r in rows if r["visible"]]
    omitted = [r for r in rows if not r["visible"]]
    assert all((r["p_card_sum"] is not None)==bool(r["visible"]) for r in rows)
    out = dict(visible=len(visible),omitted=len(omitted),omitted_total=total("p_total",omitted),
               visible_total=total("p_total",visible),visible_card_sum=total("p_card_sum",visible),
               m_card_sum=total("m_card_sum"),m_pure_total=total("m_pure_total"))
    for pub in ("p","m"):
        a,h,t = (total(pub+"_"+k) for k in ("away","home","total"))
        assert min(a,h,t)>0
        bound = D(".01") if pub=="p" else TOL
        assert all(abs(r[pub+"_total"]-r[pub+"_away"]-r[pub+"_home"])<=bound for r in rows)
        out.update({pub+"_away":a,pub+"_home":h,pub+"_total":t,pub+"_margin":h-a,
                    pub+"_rounding":t-a-h})
    assert out["p_total"]==out["visible_total"]+out["omitted_total"]
    out["p_visible_rounding"] = out["visible_card_sum"]-out["visible_total"]
    out["m_card_rounding"] = out["m_card_sum"]-out["m_total"]
    out["m_market_shift"] = out["m_total"]-out["m_pure_total"]
    return out


def compare(rows,means,k):
    assert k in ("margin","total") and rows
    n = len(rows)
    gap = means["p_"+k]-means["m_"+k]
    absolute_sum = sum(abs(r[k]) for r in rows)
    assert abs(sum(r[k] for r in rows)-gap)<TOL
    offset = absolute_sum-abs(gap)
    assert offset>=0
    return dict(metric=k,delta=gap,absolute=abs(gap),per_game=gap/n,absolute_per_game=abs(gap)/n,
                sum_abs_game=absolute_sum,avg_abs_game=absolute_sum/n,cancelled=offset,
                fraction_cancelled=offset/absolute_sum if absolute_sum else None)


def summarize(rows):
    n = sum(r["games"] for r in rows)
    assert n>0 and len({r["day"] for r in rows})==len(rows)
    def total(k):
        return sum(r[k] for r in rows)
    def average(k):
        return total(k)/len(rows)
    return dict(dates=len(rows),games=n,mean_slate_delta=average("delta"),
                mean_slate_absolute=average("absolute"),date_equal_delta=average("per_game"),
                date_equal_absolute=average("absolute_per_game"),game_weighted_delta=total("delta")/n,
                game_weighted_absolute=total("absolute")/n,game_mean_absolute=total("sum_abs_game")/n,
                cancelled=total("cancelled"),sum_abs_game=total("sum_abs_game"),
                fraction_cancelled=total("cancelled")/total("sum_abs_game") if total("sum_abs_game") else None)


def run(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-30-nhl-goal-slate-protocol.md",PLAN)
    data = parent.run(root)
    for name,digest in PINS.items():
        assert table(data[name]).encode()==local(HERE/("goal_display_"+name+".csv"),digest)
    out = dict(clock=[],means=[],gaps=[],summary=[])
    for src in data["sources"]:
        day = src["day"]
        rows = [r for r in data["games"] if r["day"]==day]
        feeds = [json.loads(pin((root/src[k]/"score.json").read_bytes(),src[h]))
                 for k,h in (("directory","league_sha"),("m_dir","m_league"))]
        check = coverage(rows,src,feeds)
        out["clock"].append(check)
        if check["status"]!="ELIGIBLE":
            continue
        key = dict(day=day,games=len(rows))
        estimates = sums(rows)
        out["means"].append(dict(**key,**estimates))
        for k in ("total","margin"):
            out["gaps"].append(dict(**key,**compare(rows,estimates,k)))
    for k in ("total","margin"):
        base = [r for r in out["gaps"] if r["metric"]==k]
        for day in [""]+[r["day"] for r in base]:
            keep = [r for r in base if r["day"]!=day]
            if keep:
                out["summary"].append(dict(metric=k,omit=day,**summarize(keep)))
    return out


if __name__=="__main__":
    for name,rows in run(Path(sys.argv[1])).items():
        print(name,len(rows))
        if rows and "--save" in sys.argv:
            write_once("goal_slate_"+name,table(rows))
