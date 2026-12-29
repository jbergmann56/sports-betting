"""Keep shared NHL Bovada captures together in chronological research. No scores or forecasts."""
from collections import Counter,defaultdict
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path
import sys

import edition_24h as timing
from count_forward import HERE,local,table
from structural_calibration import PINS

ROLES = {"2022-23":"selection","2023-24":"forward","2024-25":"inspected_test"}
LEVELS = ("game_id","event_id","market_id","outcome_id","price_id")


def week(day):
    d = date.fromisoformat(day)
    return (d-timedelta(days=d.weekday())).isoformat()


def identities(rows):
    """Track both sides through independent receipt timestamps. Reused prices must retain their terms."""
    chain = defaultdict(set)
    appearances = defaultdict(list)
    for r in rows:
        assert r["forecast_issuance"]=="UNVERIFIED" and r["replay"]=="BLOCKED" and r["registry_v01"]=="MISSING"
        assert r["role"]==("holdout_2025" if r["season"]=="2024-25" else "development")
        assert r["season"] in ROLES and int(r["season"][:4])==int(r["game_id"][:4])
        assert r["price_id"]!=r["other_price_id"] and r["outcome_id"]!=r["other_outcome_id"]
        assert r["capture_utc"]<=r["selected_utc"]
        for prefix in ("","other_"):
            side = r["other" if prefix else "side"]
            oid,pid = r[prefix+"outcome_id"],r[prefix+"price_id"]
            chain["game_id",r["game_id"]].add((r["season"],r["date"],r["away"],r["home"]))
            chain["event_id",r["event_id"]].add(r["game_id"])
            chain["market_id",r["market_id"]].add((r["event_id"],r["market"]))
            chain["outcome_id",oid].add((r["market_id"],side))
            chain["price_id",pid].add((oid,r[prefix+"handicap"],r[prefix+"american"]))
            appearances[pid].append((r["capture_utc"],r["response_sha256"]))
    for key,v in chain.items():
        assert len(v)==1 and key[1],(key,v)
    assert all(len(seq)==len(set(seq)) for seq in appearances.values())
    return chain,appearances


def blocks(rows):
    """Union all observed Monday weeks linked by source body or UTC capture date, across editions."""
    weeks = {week(r["date"]) for r in rows}
    parent = {w:w for w in weeks}
    def root(w):
        while w!=parent[w]:
            w = parent[w]
        return w
    links = defaultdict(set)
    for r in rows:
        for field,value in (("game",r["game_id"]),("body",r["response_sha256"]),("day",r["capture_utc"][:8])):
            links[field,value].add(week(r["date"]))
    for group in links.values():
        roots = {root(w) for w in group}
        for a in roots:
            parent[a] = min(roots)
    return {w:root(w) for w in sorted(weeks)},links


def audit(rows):
    chain,appearances = identities(rows)
    mapping,links = blocks(rows)
    assert Counter(k for k,v in chain)==dict(zip(LEVELS,(218,220,660,1320,1468)))
    assert sum(map(len,appearances.values()))==1584
    receipts,groups,epochs = defaultdict(list),defaultdict(list),defaultdict(list)
    for r in rows:
        block = mapping[week(r["date"])]
        receipts[r["response_sha256"]].append(r)
        groups[block].append(r)
        epochs[r["season"]].append(r)
    for part in groups.values():
        assert len({r["season"] for r in part})==1
    for left,right in zip(list(ROLES),list(ROLES)[1:]):
        assert max(r["date"] for r in epochs[left])<min(r["date"] for r in epochs[right])
        assert max(r["capture_utc"] for r in epochs[left])<min(r["capture_utc"] for r in epochs[right])
    bodies = []
    for key,part in sorted(receipts.items(),key=lambda kv:kv[1][0]["capture_utc"]):
        meta, = {(r["season"],r["capture_utc"],r["original_url"],r["replay_url"],r["request_utc"],
                  r["retrieved_utc"]) for r in part}
        s,stamp,url,replay,requested,retrieved = meta
        weeks = sorted(links["body",key])
        bodies.append(dict(season=s,role=ROLES[s],capture_utc=stamp,response_sha256=key,
            original_url=url,replay_url=replay,request_utc=requested,retrieved_utc=retrieved,
            games=len({r["game_id"] for r in part}),pairs=len(part),selected=sum(r["edition"]=="selected" for r in part),
            days="|".join(sorted({r["date"] for r in part})),weeks="|".join(weeks),block=mapping[weeks[0]]))
    assert len(bodies)==len({r["capture_utc"] for r in bodies})==39
    reports = []
    for s in ROLES:
        for name,part in (("all_editions",epochs[s]),
                          ("selected",[r for r in epochs[s] if r["edition"]=="selected"]),
                          ("structural_selected",[r for r in epochs[s] if r["edition"]=="selected" and r["structural_candidate"]=="1"])):
            def distinct(field):
                return len({r[field] for r in part})
            reports.append(dict(season=s,role=ROLES[s],sample=name,games=distinct("game_id"),pairs=len(part),
                game_dates=distinct("date"),weeks=len({week(r["date"]) for r in part}),
                capture_days=len({r["capture_utc"][:8] for r in part}),bodies=distinct("response_sha256"),
                blocks=len({mapping[week(r["date"])] for r in part}),
                events=distinct("event_id"),prices=len({r[p+"price_id"] for p in ("","other_") for r in part}),
                first_capture=min(r["capture_utc"] for r in part),last_capture=max(r["capture_utc"] for r in part),
                issuance_verified=0))
    ledger = []
    for key,part in sorted(groups.items()):
        s, = {r["season"] for r in part}
        candidates = [r for r in part if r["edition"]=="selected" and r["structural_candidate"]=="1"]
        ledger.append(dict(block=key,season=s,role=ROLES[s],
            weeks="|".join(sorted({week(r["date"]) for r in part})),
            days="|".join(sorted({r["date"] for r in part})),
            capture_days="|".join(sorted({r["capture_utc"][:8] for r in part})),
            games=len({r["game_id"] for r in part}),pairs=len(part),
            captures=len({r["response_sha256"] for r in part}),
            **{k:sum(r["market"]==k for r in candidates) for k in ("ML","PL","OU")}))
    ids = Counter(map(len,appearances.values()))
    reuse = [dict(captures=n,unique_price_ids=ids[n],side_observations=n*ids[n]) for n in sorted(ids)]
    return dict(receipts=table(bodies),blocks=table(ledger),summary=table(reports),reuse=table(reuse))


def reports(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    for k,body in timing.reports(root).items():
        name = "edition_24h_"+k
        assert body.encode()==local(HERE/(name+".csv"),PINS[name])
    return audit(timing.read("edition_market_pairs"))


if __name__=="__main__":
    for suffix,body in reports(Path(sys.argv[1])).items():
        path = HERE/f"edition_blocks_{suffix}.csv"
        if path.exists():
            assert path.read_text(encoding="utf8")==body,path
        else:
            with path.open("x",encoding="utf8",newline="") as f:
                f.write(body)
        print(path.name,sha256(body.encode()).hexdigest())
