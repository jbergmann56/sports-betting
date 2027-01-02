"""Availability of the extra league results used by the seasonal adjustments.

Separate from model scoring. A passing history screen cannot establish issuance.
"""
from datetime import date, datetime, timedelta
from hashlib import sha256
from pathlib import Path
import sys

from alternate_bovada_editions import utc
from count_forward import HERE, local, records, table
from league_srs_clock import end_report

PINS = {
    "historical_market_recovery_index":"604a13e8975fc72729fded2796e6bb439f95ecf2be4606d22f7d0dd3da3a0861",
    "v3_strength_reports":"ca87997b7ee71a5e192916ee1379aeb70b369d51821096326113d19831645547",
    "edition_market_pairs":"c01d044e0fd7a91fc0f2ea065faea65f1b85bf35bd840b3ddb80929848b227fb",
    "count_recency_history":"5db22d90be4e5f050c241ccbf14b7c3d915bf292ff94dd6d098d66f3dd69b8c9",
}


def read(name):
    return records(local(HERE/(name+".csv"),PINS[name]))


def available(start,cap,finish=None):
    if start>=cap:
        return False
    if cap-start>timedelta(hours=24):
        return True
    if finish is None or finish<start:
        raise ValueError("End minute required within one day of the capture")
    return finish+timedelta(minutes=1)<=cap


def audit(root=None):
    schedule = read("historical_market_recovery_index")
    history = {(r["date"],r["model"]):r for r in read("count_recency_history")}
    ends = {g["game_id"]:g for g in read("v3_strength_reports")}
    observations = [r for r in read("edition_market_pairs") if r["market"]=="OU" and r["season"]!="2022-23"]
    assert len(observations)==243
    verified = set()
    result = []
    for r in observations:
        cap = utc(r["capture_utc"])
        cutoff = (date.fromisoformat(r["date"])-timedelta(days=3)).isoformat()
        year = int(r["game_id"][:4])
        prior = [g for g in schedule if int(g["game_id"][:4])==year-1]
        current = [g for g in schedule if int(g["game_id"][:4])==year and g["date"]<=cutoff]
        assert max(g["date"] for g in prior)<=cutoff
        for k in ("PRIOR","POOL","DECAY60"):
            h = history[r["date"],k]
            use = [] if k=="PRIOR" else current
            assert int(h["prior_games"])==len(prior) and int(h["current_games"])==len(use)
            assert h["history_through"]==max(g["date"] for g in prior+use)
        pending,checked = [],[]
        latest = None
        for game in prior+current:
            gid = game["game_id"]
            start = datetime.fromisoformat(game["start_time_utc"])
            latest = start if latest is None else max(start,latest)
            finish = None
            if cap-timedelta(hours=24)<=start<cap:
                checked.append(gid)
                report = ends[gid]
                if root is not None and gid not in verified:
                    raw = end_report(root/"NHL_EARLY_SRS_CLOCK_20261229T0617Z",game)
                    assert {k:str(v) for k,v in raw.items()}==report
                    verified.add(gid)
                finish = datetime.fromisoformat(report["end_minute_utc"])
            if not available(start,cap,finish):
                pending.append(gid)
        base = r["team_clock"]=="1" and not r["pending_league"]
        prior_ok = all(int(gid[:4])==year for gid in pending)
        result.append(dict(game_id=r["game_id"],date=r["date"],edition=r["edition"],
            capture_utc=r["capture_utc"],response_sha256=r["response_sha256"],event_id=r["event_id"],
            market_id=r["market_id"],latest_calibration_start=latest.isoformat(),
            history_through=history[r["date"],"POOL"]["history_through"],
            checked_end_minutes=" ".join(sorted(checked)),pending=" ".join(sorted(pending)),
            parent_pass=int(base),prior_pass=int(base and prior_ok),pool_decay_pass=int(base and not pending),
            issuance="UNVERIFIED",replay="BLOCKED"))
    return result


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    body = table(audit(Path(sys.argv[1])))
    path = HERE/"count_recency_clock.csv"
    if path.exists():
        assert path.read_text(encoding="utf8")==body,path
    else:
        with path.open("x",encoding="utf8",newline="") as stream:
            stream.write(body)
    print(path.name,sha256(body.encode()).hexdigest())
