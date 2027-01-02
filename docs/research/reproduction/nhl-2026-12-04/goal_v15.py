"""Compare explicit issued Count V6 means on complete external slates, without outcomes."""
from datetime import datetime as dt
from decimal import Decimal as D
import json
from pathlib import Path
import sys

from count_forward import HERE, local, records, table
import dec29_native as native
import dec30_export
import goal_slate
from november_linkage import pin, write_once

REPORTS = {
    "clock":"3ad9e2cc087567b7a5d6bb550926c4f973774e79445c52cd34e7ffa672255c70",
    "means":"fd9e38c07de74fe87c3dc84190d701d2102e69272f6a16ff706caf24f9db0fba",
    "gaps":"090c740f6e784bfc900cb7e20be1cb33a666ca01671001a08c230bdec0597eed",
    "summary":"e48383560d111eb60b7de833ed097d24efa72586b6560a603085b4880c0afa8e",
}
PAIRS = {
    "dec29_native_pairs":"83fcce803d16f8cdc3a53ed6b6bb30335bad11493a1dbfb9be60b662b7397eb8",
    "dec30_export_pairs":"cb3e0fd8a4d3bc78d61cf995da3cbba9eac205ba6ecc25066e0b1bc63046f239",
}
FILE = native.S+"v15_all.csv"


def issued(pair,game,sides):
    day,a,h = (game[k] for k in ("day","away","home"))
    assert pair["date"]==pair["cutoff"]==day and pair["id"]==game["game_id"]
    assert all(pair[k]==game[k] for k in ("away","home","start_utc"))
    assert pair["day0_release"]==native.D0 and pair["v15_release"]==native.V15
    assert len(sides)==2 and {s["selection"] for s in sides}=={"Over","Under"}
    vectors = {}
    for s in sides:
        assert s["game_id"]=="NHL:"+day+":"+a+"@"+h and s["game"]==a+" @ "+h
        assert s["date"]==day and s["market"]=="OU" and s["model_version"]==native.V15
        assert D(s["line"])==D(pair["line"])
        vectors[s["selection"]] = tuple(s["model_p_"+k] for k in ("win","push","loss"))
    v = native.vector(vectors,pair["line"])
    assert all(D(x)==D(pair["v15_"+k]) for x,k in zip(v,("over","push","under")))
    mean, = {D(s["expected_goals"]) for s in sides}
    assert mean.is_finite() and mean>0
    return mean


def join(games,pairs,sides,src,received,sha):
    first = min(dt.fromisoformat(g["start_utc"]) for g in games)
    assert len({g["game_id"] for g in games})==len(games)==len(pairs)==len(sides)//2
    assert len(sides)==2*len(games)
    times = [dt.fromisoformat(t) for t in (received,src["received"],src["m_received"])]
    assert all(t.date().isoformat()==src["day"] and t<first for t in times)
    for g in games:
        assert g["day"]==src["day"]
        p, = [p for p in pairs if p["id"]==g["game_id"]]
        mean = issued(p,g,[s for s in sides if s["game"]==g["away"]+" @ "+g["home"]])
        row = dict(day=g["day"],game_id=p["id"],away=p["away"],home=p["home"],line=p["line"],
                   start_utc=p["start_utc"],release=native.V15,v_received=received,v_sha=sha,v=mean)
        for pub,field,t in zip(("p","m"),("received","m_received"),times[1:]):
            value = D(g[pub+"_total"])
            row.update({pub:value,pub+"_received":src[field],pub+"_gap":mean-value,
                        pub+"_v_lag_seconds":(times[0]-t).total_seconds()})
        yield row


def compare(rows,pub,omit=""):
    kept = [r for r in rows if r["day"]!=omit]
    days = sorted({r["day"] for r in kept})
    n,k = len(kept),len(days)
    diffs = [r[pub+"_gap"] for r in kept]
    gross = sum(map(abs,diffs))
    net = sum(diffs)
    absolute = sum(abs(sum(r[pub+"_gap"] for r in kept if r["day"]==d)) for d in days)
    assert abs(net)<=absolute<=gross
    return dict(publisher=pub,omit=omit,days=k,games=n,v_sum=sum(r["v"] for r in kept),
                external_sum=sum(r[pub] for r in kept),higher=sum(x>0 for x in diffs),
                lower=sum(x<0 for x in diffs),ties=diffs.count(0),gap=net,abs_game_sum=gross,
                abs_slate_sum=absolute,game_mean=net/n,game_abs_mean=gross/n,
                slate_mean=net/k,slate_abs_mean=absolute/k,within_offset=gross-absolute,
                within_share=(gross-absolute)/gross if gross else None)


def run(root,data):
    local(HERE/"../../decisions/2026-12-30-nhl-goal-v15-protocol.md",
          "664d0199ed3428d7d2fb54c740e03a7752c85ba8e01005f9e0e0099063ddfc00")
    reports = goal_slate.run(root)
    for key,digest in REPORTS.items():
        assert table(reports[key]).encode()==local(HERE/("goal_slate_"+key+".csv"),digest)
    def display(key):
        return records(local(HERE/("goal_display_"+key+".csv"),goal_slate.PINS[key]))
    games = display("games")
    sources = {r["day"]:r for r in display("sources")}
    first = json.loads(local(HERE/"../../results/2026-12-21-nhl-native-first-pairs.json",
                             "111b1042cb74951109b93f6b0607e4971dd5e28f230804c64cf48616b25b7733"))
    day = first["cutoff_exclusive"]
    v = [r for r in first["rows"] if r["release"]==native.V15 and r["market"]=="OU"]
    assert len(v)==5 and all("expected_goals" not in r for r in v)
    for g in [g for g in games if g["day"]==day]:
        r, = [r for r in v if r["id"]==g["game_id"]]
        assert r["match"]==g["away"]+" @ "+g["home"] and r["scheduled_utc"]==g["start_utc"]
    coverage = [dict(day=day,games=len(v),received=first["source"]["timestamp"],
                     sha=first["source"]["sha256"],status="BLOCKED_NO_EXPLICIT_MEANS_IN_LEDGER")]
    native.run(root,data)
    blobs,meta,_ = native.fetch(data)
    info, = [r for r in meta if r["stage_path"]==FILE]
    exported = dec30_export.run(root)
    result = []
    for key,digest in PAIRS.items():
        raw = local(HERE/(key+".csv"),digest)
        pairs = records(raw)
        day = pairs[0]["date"]
        if day==native.DAY:
            body,received,sha = blobs[FILE],info["registered_utc"],info["sha256"]
        else:
            assert day==dec30_export.DAY and table(exported[key]).encode()==raw
            received,sha = pairs[0]["v15_received"],pairs[0]["v15_sha256"]
            assert all((p["v15_received"],p["v15_sha256"])==(received,sha) for p in pairs)
            body = (root/pairs[0]["run"]/FILE).read_bytes()
        check, = [r for r in reports["clock"] if r["day"]==day]
        assert check["status"]=="ELIGIBLE" and check["games"]==len(pairs)
        daily = list(join([g for g in games if g["day"]==day],pairs,records(pin(body,sha)),
                          sources[day],received,sha))
        ref, = [r for r in reports["means"] if r["day"]==day]
        assert all(sum(r[k] for r in daily)==ref[k+"_total"] for k in ("p","m"))
        result.extend(daily)
        coverage.append(dict(day=day,games=len(daily),received=received,sha=sha,status="ELIGIBLE"))
    days = sorted({r["day"] for r in result})
    summary = [compare(result,k,d) for k in ("p","m") for d in [""]+days]
    return dict(coverage=coverage,games=result,summary=summary)


if __name__=="__main__":
    for name,rows in run(Path(sys.argv[1]),Path(sys.argv[2])).items():
        print(name,len(rows))
        if "--save" in sys.argv:
            write_once("goal_v15_"+name,table(rows))
