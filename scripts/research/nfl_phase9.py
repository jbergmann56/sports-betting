"""Read-only December comparison of original NFL forecasts, without any role changes."""
from collections import Counter, defaultdict
from contextlib import closing
from hashlib import sha256
from itertools import combinations
import json
import math
from pathlib import Path
import sqlite3
from types import SimpleNamespace

from gambling.bovada.parse import parse_feed
from gambling.pipeline.run_archive import verify
from gambling.results import espn
from scripts.research.nfl_phase6 import ID, digest, instant, load_csv, normalized, require, score_result

LAST = "20261219T133107Z"
ROLES = {ID["CHAMPION"]:"CHAMPION", ID["CHALLENGER"]:"CHALLENGER",
         "NFL_REV2_CAL_20261024":"SHADOW", "NFL_W8_FULL_SLOPE_20261026":"SHADOW"}
PAIRS = list(combinations(ROLES, 2))


def encode(value):
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",",":")).encode()


def fingerprint(value):
    return sha256(encode(value)).hexdigest()


def original(r, raw, meta, finish):
    rel = r["model_release_id"]
    require(ROLES.get(rel) == r["release_role"] and rel in ROLES, "wrong role")
    enabled = "TRUE" if rel == ID["CHAMPION"] else "FALSE"
    require(r["release_scoring_authority"] == r["release_wager_authorized"] == enabled, "authority")
    p = r["p_win"] or r["p_win_given_decisive"]
    if not p:
        return None
    require(r["quote_status"]=="OFFERED_PREGAME" and 0<=float(p)<=1, "original probability")
    q = raw[r["quote_id"]]
    receipt = meta[q["source_attempt_id"]]
    require(q["market_id"] and q["outcome_id"] and q["start_utc"]==r["start_time_utc"]
            and all(q[k]==r[k] for k in ("event_id","market","side","quote_status"))
            and float(q["odds_american"])==float(r["american_odds"])
            and ((not q["line"] and not r["line"]) or float(q["line"])==float(r["line"])), "quote identity")
    require(q["snapshot_as_of_utc"]==receipt["snapshot_as_of_utc"]==r["quote_as_of_utc"]
            and instant(r["quote_as_of_utc"])<=instant(receipt["received_utc"])<=instant(r["score_as_of_utc"])
            <=instant(finish)<instant(q["start_utc"]), "invalid timing")
    opposite = [z for z in raw.values() if z["source_attempt_id"]==q["source_attempt_id"]
                and z["event_id"]==q["event_id"] and z["market_id"]==q["market_id"]
                and z["market"]==q["market"] and z["quote_status"]=="OFFERED_PREGAME" and z["side"]!=q["side"]]
    require(len(opposite)==1, "other side")
    other = opposite[0]
    if q["line"]:
        require(float(q["line"])==float(other["line"])*(-1 if r["market"]=="Spread" else 1), "line pair")
    return dict(release=rel, role=ROLES[rel], tier=r["original_tier"], event=q["event_id"],
                quote=r["quote_id"], side=r["side"], market=r["market"], line=r["line"],
                price=r["american_odds"], snapshot=r["quote_as_of_utc"], time=r["score_as_of_utc"],
                start=r["start_time_utc"], basis=r["probability_basis"], p=float(p),
                market_p=float(normalized(q["odds_american"],other["odds_american"])))


def freeze(rows):
    """Select first common quote per game and market, before seeing any outcomes."""
    common, singles, seen = defaultdict(dict), {}, set()
    for r in sorted(rows,key=lambda r: (instant(r["time"]),r["quote"])):
        unit = r["game"],r["market"]
        identity = unit+(r["run"],r["event"],r["quote"],r["side"],r["line"],r["price"],
                         r["snapshot"],r["time"],r["start"],r["basis"])
        require((r["release"],r["run"],*unit) not in seen, "duplicate original")
        seen.add((r["release"],r["run"],*unit))
        singles.setdefault((r["release"],*unit),r)
        common[identity][r["release"]] = r
    matches, counts = {}, Counter()
    for key, group in common.items():
        for a,b in PAIRS:
            if a in group and b in group:
                name = a+" vs "+b
                counts[name] += 1
                matches.setdefault((name,*key[:2]),[group[a],group[b]])
    return dict(first=list(singles.values()), pairs=list(matches.values()), repeated=dict(counts))


# Supplemental review pin, separate from the original pre-result LOCK.
BOOK_EVIDENCE = "a359b9df54c0101d46f70991745c60f68e5cb1fe6bb32b6269580f3322f855c0"


def verify_evidence(inventory):
    require(fingerprint(inventory) == BOOK_EVIDENCE, "bookmaker evidence changed")


def verify_offers(body, receipt, quotes):
    events = parse_feed(json.loads(body), "NFL", instant(receipt["snapshot_as_of_utc"]))
    fields = ("market_id", "outcome_id", "price_id", "market", "side", "selection",
              "line", "odds_american", "odds_decimal", "quote_status")
    offers = {}
    for event in events:
        for offer in event.quotes:
            if not offer.price_id:
                continue
            require(offer.price_id not in offers, "ambiguous raw price")
            offers[offer.price_id] = (event.event_id, event.start_utc, *(
                "" if value is None else str(value)
                for value in (getattr(offer, k) for k in fields)))
    for q in quotes:
        expected = (q["event_id"], q["start_utc"], *(q[k] for k in fields))
        require(offers.get(q["price_id"]) == expected, "raw offer mismatch")


def bookmaker_inputs(cap):
    groups = defaultdict(list)
    raw, meta, evidence = {}, {}, {}
    for q in load_csv(cap):
        if q["price_id"]:
            key = "BOVADA:" + q["price_id"]
            require(key not in raw, "duplicate capture price")
            raw[key] = q
            groups[q["source_attempt_id"]].append(q)
    for path in cap.parent.glob("*.meta.json"):
        metadata = path.read_bytes()
        a = json.loads(metadata)
        attempt = a["attempt_id"]
        if attempt not in groups:
            continue
        require(attempt not in meta, "duplicate attempt")
        name = a["body_file"]
        require(Path(name).name == name and name.endswith(".body"), "raw response path")
        body = (cap.parent/name).read_bytes()
        body_hash = sha256(body).hexdigest()
        require(a["url"] and a["outcome"] == "OK" and 0 <= a["cdn_age_seconds"] <= 900
                and body_hash == a["body_sha256"], "raw response")
        verify_offers(body, a, groups[attempt])
        meta[attempt] = a
        evidence[attempt] = [sha256(metadata).hexdigest(), body_hash]
    require(meta.keys() == groups.keys(), "missing attempt")
    return raw, meta, evidence


def collect(db, data):
    rows, sources, counts = [], {}, Counter()
    registry, evidence = {}, {}
    for rel,role in ROLES.items():
        status = db.execute("""SELECT role,scoring_authority,wagering_authorized FROM model_release_status
            WHERE release_id=? AND effective_from_utc<=? ORDER BY effective_from_utc DESC LIMIT 1""",
            (rel,"2026-12-19T14:15:00+00:00")).fetchone()
        require(status==(role,int(role=="CHAMPION"),int(role=="CHAMPION")), "registry")
        registry[rel] = dict(role=role,training_cutoff=db.execute(
            "SELECT training_cutoff FROM model_releases WHERE release_id=?",(rel,)).fetchone()[0],
            artifacts=[list(row) for row in db.execute("SELECT artifact_role,sha256 FROM model_release_artifacts WHERE release_id=? "
                                 "ORDER BY artifact_role,sha256",(rel,))])
    for key,run,week,sh,ch in db.execute("""SELECT run_key,run_id,slate_date,betsheet_sha256,capture_sha256
            FROM pipeline_runs WHERE sport='NFL' AND slate_date IN ('2026-W14','2026-W15')
            AND run_id<=? ORDER BY run_id""",(LAST,)):
        root = data/"daily/NFL"/week/run
        m = json.loads((root/"manifest.json").read_bytes())
        require(verify(root)["status"]=="INTACT" and m["run_id"]==run and m["slate_date"]==week,"archive")
        sheet = load_csv(root/"betsheet.csv")
        require(digest(root/"betsheet.csv")==sh and sheet==[json.loads(x[0]) for x in db.execute(
            "SELECT row_json FROM pipeline_sheet_rows WHERE run_key=? ORDER BY row_no",(key,))],"ledger")
        pin = f"NFL_LIVE_{run}_{week}"
        require({x[0] for x in db.execute("SELECT release_id FROM md_run_releases WHERE run_id=?",(pin,))}
                ==set(ROLES), "release pins")
        inputs = list(db.execute("SELECT stage_path,source_sha256 FROM md_run_inputs WHERE run_id=? ORDER BY stage_path",
                                 (pin,)))
        require(len(inputs)>=6 and all(digest(root/k)==v for k,v in inputs), "run inputs")
        sources[run] = dict(sheet=sh,capture=ch,manifest=digest(root/"manifest.json"),pins=fingerprint(inputs))
        counts["all_rows"] += len(sheet)
        if m["inputs"]["board"]["source_kind"]!="PUBLIC_FEED_CAPTURE":
            counts["manual"] += len(sheet)
            continue
        cap = Path(m["inputs"]["capture_quotes_csv"]["path"])
        require(digest(cap)==ch==digest(root/"inputs/board_raw.csv"),"capture")
        raw, meta, evidence[run] = bookmaker_inputs(cap)
        for row in sheet:
            record = original(row,raw,meta,m["finished_utc"])
            if record is None:
                counts["no_original"] += 1
                continue
            rows.append(dict(record,run=run,game=f"2026_{week[-2:]}_{row['away']}_{row['home']}"))
    verify_evidence(evidence)
    require(len(sources)==18 and LAST in sources, "run census")
    counts["numerical"] = len(rows)
    return dict(sources=sources,registry=registry,counts=dict(counts),selection=freeze(rows))


def snapshot(data):
    with closing(sqlite3.connect((data.resolve()/"gambling.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        db.execute("BEGIN")
        return collect(db,data)


LOCK = "f875dd0a69b45cf40fe3487ea480ace4bd49c6d73cc6fb9966f54723dc492d70"
SCHEDULE = "30b6c74150efc081ea5c1ae77a6e5511db74cc20fc708fc3a59f0ad72f026709"
RECEIPTS = "34049980d102bc6ff5ad9e1fdf370a0822b72d07581aff99b8c6ec4af27d490c"


def independent_scores(data, folder, selection):
    source = data/"daily/NFL/2026-W15"/LAST/"inputs/games_snapshot.csv"
    require(digest(source)==SCHEDULE, "schedule hash")
    calendar = {r["game_id"]:r for r in load_csv(source)}
    paths = sorted(folder.glob("*.raw"))
    require(fingerprint({p.stem:digest(p) for p in paths})==RECEIPTS, "result inventory")
    aliases = {"WSH":"WAS","LAR":"LA"}
    games = {}
    for path in paths:
        meta = json.loads(path.with_suffix(".json").read_bytes())
        sha = meta.pop("sha256")
        cap = espn.Capture(**meta,body=path.read_bytes())
        require(cap.capture_id==path.stem and cap.body_sha256==sha and cap.sport=="NFL"
                and cap.url==espn.scoreboard_url("NFL",cap.requested_date), "receipt")
        obs = {r.espn_game_id:r for r in espn.parse(cap)}
        for event in json.loads(cap.body)["events"]:
            r = obs[event["id"]]
            teams = {c["homeAway"]:c["team"]["abbreviation"] for c in event["competitions"][0]["competitors"]}
            key = (r.game_date, *(aliases.get(teams[k],teams[k]) for k in ("away","home")))
            require(key not in games and r.game_date==cap.requested_date, "ambiguous event")
            games[key] = r,instant(cap.retrieved_utc)
    finals = {}
    for entry in selection["first"]+[x for pair in selection["pairs"] for x in pair]:
        game = entry["game"]
        g = calendar[game]
        r,received = games[g["gameday"],g["away_team"],g["home_team"]]
        require(instant(r.start_utc)==instant(entry["start"]), "kickoff mismatch "+game)
        if r.is_final:
            require(r.status_name=="STATUS_FINAL" and received>instant(r.start_utc)
                    and (r.home_score,r.away_score)==(int(g["home_score"]),int(g["away_score"])), "disputed result")
            finals[game] = SimpleNamespace(result=r.home_score-r.away_score,total=r.home_score+r.away_score)
        else:
            require(r.status_name=="STATUS_SCHEDULED" and not g["result"], "unknown result status")
    return finals


def losses(p, y):
    mass = p if y>0 else 1-p
    return (1-mass)**2, -math.log(mass) if mass>0 else math.inf


def mean(values):
    if not values:
        return None
    return "INFINITE" if any(math.isinf(v) for v in values) else math.fsum(values)/len(values)


def describe(rows, finals):
    scored = [(r,score_result(r,finals[r["game"]])) for r in rows if r["game"] in finals]
    decisive = [(r,y) for r,y in scored if y]
    result = dict(n=len(rows),pending=len(rows)-len(scored),refunds=len(scored)-len(decisive),
                  decisive=len(decisive),wins=sum(y>0 for _,y in decisive))
    for key in ("p","market_p"):
        values = [losses(r[key],y) for r,y in decisive]
        result[key] = dict(brier=mean([b for b,l in values]),log_loss=mean([l for b,l in values]))
    return result


def compare(selection, finals):
    first = selection["first"]
    releases = {}
    for rel in ROLES:
        rows = [r for r in first if r["release"]==rel]
        segments = defaultdict(list)
        for r in rows:
            segments[r["market"]+"/"+r["tier"]].append(r)
        releases[rel] = dict(overall=describe(rows,finals),
                             segments={k:describe(v,finals) for k,v in segments.items()})
    pairs = {}
    for a,b in PAIRS:
        name = a+" vs "+b
        selected = [(x,y) for x,y in selection["pairs"] if (x["release"],y["release"])==(a,b)]
        pairs[name] = dict(snapshots=selection["repeated"].get(name,0),
                           equal=sum(x["p"]==y["p"] for x,y in selected),
                           games=len({x["game"] for x,y in selected}),
                           left=describe([x for x,y in selected],finals), right=describe([y for x,y in selected],finals))
    return dict(releases=releases, pairs=pairs)


def evaluate(data, folder):
    s = snapshot(data)
    require(fingerprint(s)==LOCK, "locked inventory changed")
    selection = s["selection"]
    finals = independent_scores(data, folder, selection)
    return dict(scope="RESEARCH_ONLY",lock=LOCK, schedule=SCHEDULE, receipts=RECEIPTS, through=LAST,
                sources=s["sources"],registry=s["registry"],counts=s["counts"], completed_games=len(finals),
                physical_games=len({r["game"] for r in selection["first"]}),
                prospective_admitted=0, authority_change=False, **compare(selection,finals))
