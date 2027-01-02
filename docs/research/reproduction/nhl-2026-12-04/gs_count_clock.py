"""Supplementary official schedule timing screen for historical full-slate distribution inputs."""
from datetime import datetime,timedelta
from hashlib import sha256
from pathlib import Path
import sys

from count_forward import HERE, local, records, table
from league_srs_clock import end_report
from nhl_club_clock import index

DATES = "2525b099d70e33fda8fb819d66cdc528cc29ea75445492122c60565dec8066d7"
HASHES = {
    "2023020264":"db3d89bb764b27f4d87d847814f4689c07c8239c6b858009c995c5d0bf58d08b",
    "2023020265":"51456261d147ac58dc35f83431d413f03ec83c351c60520371dc22245914e1e2",
    "2023020266":"6a76cb3c4e2aad750c970091925fa82e4db030bf7fcd329bdcca1038a48557ff",
}
dt = datetime.fromisoformat


def audit(source):
    schedule = index()
    rows = records(local(HERE/"gs_count_dates.csv",DATES))
    checks,reports,prior = [],[],[]
    targets = {r["date"]:r for r in rows}
    for day,games in sorted(schedule.items()):
        today = [(dt(r["start_time_utc"]),gid,r) for gid,r in games.items()]
        if day in targets:
            assert set(games)==set(targets[day]["game_ids"].split("|"))
            first = min(today)[0]
            latest = max(prior)[0]
            assert latest<first
            close = []
            for start,gid,r in sorted(prior,reverse=True):
                if first-start>timedelta(hours=12):
                    break
                receipt = source(r)
                assert receipt["game_id"]==gid and receipt["sha256"]==HASHES[gid]
                assert int(receipt["status"])==200 and receipt["url"]==receipt["effective_url"]
                assert dt(receipt["request_utc"])<=dt(receipt["retrieved_utc"])
                assert dt(receipt["start_utc"])<dt(receipt["end_minute_utc"])
                finish = dt(receipt["end_minute_utc"])+timedelta(minutes=1)
                assert finish<=first
                reports.append(dict(**receipt,target_date=day,first_utc=first.isoformat(),
                                    full_minutes_clear=int((first-finish).total_seconds()//60)))
                close.append(gid)
            checks.append(dict(date=day,first_utc=first.isoformat(),latest_prior_start=latest.isoformat(),
                prior_gap_minutes=int((first-latest).total_seconds()//60),
                prior_within_12h="|".join(close),reports=len(close),issuance="UNVERIFIED"))
        prior.extend(today)
    assert len(checks)==456 and len(reports)==3 and {r["game_id"] for r in reports}==set(HASHES)
    return checks,reports


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    cache = Path(sys.argv[1])/"NHL_GS_COUNT_CLOCK_20261229"
    for suffix,rows in zip(("clock","reports"),audit(lambda game:end_report(cache,game)),strict=True):
        path = HERE/f"gs_count_{suffix}.csv"
        body = table(rows)
        if path.exists():
            assert path.read_text(encoding="utf8")==body
        else:
            with path.open("x",encoding="utf8",newline="") as f:
                f.write(body)
        print(path.name,sha256(body.encode()).hexdigest())
