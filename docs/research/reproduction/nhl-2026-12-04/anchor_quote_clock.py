"""Check training-date and grouped capture eligibility without grading a forecast."""
from collections import defaultdict
from datetime import datetime,timezone,timedelta
from hashlib import sha256

from count_forward import HERE,local,records,table
from edition_blocks import week
from edition_24h import read
from nhl_club_clock import index


def audit():
    fits = records(local(HERE/"anchor_season_dates.csv",
        "8f23937fc6b3db114696392c988da085e6401b16eabe3443e89186efc0cc243e"))
    params = {(r["date"],r["market"]):r for r in fits}
    assert len(params)==len(fits)==1368
    groups = records(local(HERE/"edition_blocks_receipts.csv",
        "950094f7bea951f62347f3d0ac6e14dfb4d32624f488cb65bd3a1aa6285ad550"))
    blocks = {r["response_sha256"]:r for r in groups}
    by_year = defaultdict(list)
    for d,games in index().items():
        for gid,r in games.items():
            by_year[int(gid[:4])+1].append((d,datetime.fromisoformat(r["start_time_utc"]),gid))
    evidence = []
    for r in read("edition_market_pairs"):
        if r["season"]=="2022-23" or r["edition"]!="selected" or r["structural_candidate"]!="1":
            continue
        info = blocks[r["response_sha256"]]
        assert info["capture_utc"]==r["capture_utc"] and week(r["date"]) in info["weeks"].split("|")
        receipt = datetime.strptime(r["capture_utc"],"%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
        y = int(r["game_id"][:4])+1
        f = params[r["date"],r["market"]]
        assert int(f["year"])==y
        prior = by_year[y-1]
        current = [g for g in by_year[y] if g[0]<=f["cutoff_inclusive"]]
        assert len(prior)==int(f["prior_games"]) and len(current)==int(f["current_games"])
        assert max(prior)[0]==f["prior_through"] and max(prior+current)[0]==f["through"]
        _,last,gid = max(prior+current,key=lambda g:g[1])
        gap = receipt-last
        evidence.append(dict(game_id=r["game_id"],date=r["date"],market=r["market"],year=y,
            week=f["week"],block=info["block"],capture_utc=r["capture_utc"],response_sha256=r["response_sha256"],
            through=f["through"],prior_games=len(prior),current_games=len(current),last_input_game=gid,
            latest_input_start_utc=last.isoformat(),gap_seconds=int(gap.total_seconds()),
            schedule_screen="CLEAR_24H" if gap>timedelta(hours=24) else "NEEDS_END_RECEIPT",
            issuance=r["forecast_issuance"],replay=r["replay"]))
    assert len(evidence)==len({(r["game_id"],r["market"]) for r in evidence})==326
    return sorted(evidence,key=lambda r:(r["date"],r["game_id"],r["market"]))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    path = HERE/"anchor_quote_clock.csv"
    body = table(audit())
    if path.exists():
        assert path.read_text(encoding="utf8")==body
    else:
        with path.open("x",encoding="utf8",newline="") as f:
            f.write(body)
    print(path.name,sha256(body.encode()).hexdigest())
