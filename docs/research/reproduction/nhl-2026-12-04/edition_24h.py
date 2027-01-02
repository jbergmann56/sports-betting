"""Use the same 24-hour prior-start screen for every retained NHL quote edition."""
from collections import defaultdict
from datetime import datetime,timedelta
from hashlib import sha256
from pathlib import Path
import sys

import edition_market_provenance as editions
from alternate_bovada_editions import CACHE, utc
from count_forward import HERE, local, records, table
from league_srs_clock import end_report
from nhl_club_clock import index

PINS = {
    "league_srs_end_reports":"6a0b4d667cf92f9397965425c352cacc184718cd4d77b87d2b3c654ca9496c00",
    "alternate_bovada_end_reports":"9ec31a1ce69d394ab825aa7d8a8912a332eadb470c5d6d44260d111bb915fb6c",
    "league_srs_clock":"48ec025d74b04e8448101036f4e288bcf56ea53eb6c98ae21ec808c35453247b",
    "edition_market_pairs":"c01d044e0fd7a91fc0f2ea065faea65f1b85bf35bd840b3ddb80929848b227fb",
}
NEW = "NHL_ALL_EDITIONS_24H_20261229"
dt = datetime.fromisoformat


def read(k):
    return records(local(HERE/(k+".csv"),PINS[k]))


def needs(rows,schedule):
    regimes = {r["game_id"]:r["regime"] for r in read("league_srs_clock")}
    regular = defaultdict(list)
    for game in schedule.values():
        if game["game_id"][4:6]=="02":
            regular[game["season_label"]].append((dt(game["start_time_utc"]),game))
    groups = defaultdict(list)
    for q in rows:
        groups[tuple(q[k] for k in ("game_id","capture_utc","response_sha256","event_id"))].append(q)
    assert len(groups)==264
    for (gid,stamp,h,eid),board in sorted(groups.items()):
        assert len(board)==3 and {r["market"] for r in board}=={"ML","PL","OU"}
        game = schedule[gid]
        for r in board:
            assert (game["season_label"],game["date"],game["away_abbr"],game["home_abbr"])==(
                r["season"],r["date"],r["away"],r["home"])
            assert all(r[k]==board[0][k] for k in ("team_clock","pending_league","edition"))
            assert r["forecast_issuance"]=="UNVERIFIED" and r["replay"]=="BLOCKED"
        cap = utc(stamp)
        assert cap<dt(game["start_time_utc"])
        assert regimes[gid] in ("previous_season","current_season_pregame")
        matches = {}
        if regimes[gid]=="current_season_pregame":
            matches = {g["game_id"]:start for start,g in regular[game["season_label"]]
                     if start>=cap-timedelta(hours=24) and g["date"]<game["date"]}
        yield board,cap,matches


def sources(root,schedule,required):
    evidence,added = {},[]
    for name,folder in (("league_srs_end_reports","NHL_SRS_LEAGUE_CLOCK_20261229T0446Z"),
                        ("alternate_bovada_end_reports",CACHE+"/ends")):
        for record in read(name):
            gid = record["game_id"]
            raw = end_report(root/folder,schedule[gid])
            assert {k:str(v) for k,v in raw.items()}==record
            if gid in evidence:
                assert evidence[gid]["sha256"]==record["sha256"]
            evidence[gid]=record
    assert len(evidence)==117 and set(evidence)<=required
    for gid in sorted(required-set(evidence)):
        r = end_report(root/NEW,schedule[gid])
        assert r["effective_url"]==r["url"] and dt(r["request_utc"])<=dt(r["received"])
        added.append(r)
        evidence[gid]=r
    assert len(evidence)==161 and len(added)==44
    return evidence,added


def reconcile(groups,evidence):
    result = []
    for board,cap,matched in groups:
        ref = board[0]
        old = 12 if ref["edition"]=="selected" else 24
        extra = {gid for gid,start in matched.items() if start<cap-timedelta(hours=old)}
        remaining,done = set(),[]
        for gid in sorted(matched):
            r = evidence[gid]
            assert r["game_id"]==gid and int(r["status"])==200
            end = dt(r["end_minute_utc"])+timedelta(minutes=1)
            assert dt(r["start_utc"])<end
            if end>cap:
                remaining.add(gid)
            if gid in extra:
                done.append(int((cap-end).total_seconds()))
        assert remaining-extra==set(ref["pending_league"].split())
        common = ref["team_clock"]=="1" and not remaining
        row = {k:ref[k] for k in ("game_id","season","date","edition","capture_utc","response_sha256","event_id")}
        row.update(original_hours=old,checked=" ".join(sorted(matched)),extra=" ".join(sorted(extra)),
                   min_extra_clear_seconds=min(done,default=""),pending=" ".join(sorted(remaining)),
                   changed=int(bool(remaining&extra)),common_clock=int(common))
        for gate in ("common_candidate","structural_candidate","price_candidate"):
            eligible = []
            for q in board:
                if gate=="price_candidate":
                    passed = common and q["price_contract"]==editions.EXACT
                else:
                    timing = q["team_clock"]=="1" if gate=="structural_candidate" and q["market"]=="OU" else common
                    passed = timing and q["contract_match"]=="1"
                if not row["changed"]:
                    assert passed==(q[gate]=="1")
                if passed:
                    eligible.append(q["market"])
            row[gate]=" ".join(sorted(eligible))
        result.append(dict(**row,forecast_issuance="UNVERIFIED",replay="BLOCKED"))
    return result


def reports(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    editions.check_raw(root)
    rows = editions.build()
    assert table(rows).encode()==local(HERE/"edition_market_pairs.csv",PINS["edition_market_pairs"])
    schedule = {k:v for games in index().values() for k,v in games.items()}
    groups = list(needs(rows,schedule))
    evidence,added = sources(root,schedule,{k for _,_,ids in groups for k in ids})
    return dict(reports=table(added),boards=table(reconcile(groups,evidence)))


if __name__=="__main__":
    for suffix,body in reports(Path(sys.argv[1])).items():
        path = HERE/f"edition_24h_{suffix}.csv"
        if path.exists():
            assert path.read_text(encoding="utf8")==body,path
        else:
            with path.open("x",encoding="utf8",newline="") as f:
                f.write(body)
        print(path.name,sha256(body.encode()).hexdigest())
