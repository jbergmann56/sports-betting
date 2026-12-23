"""NCAABB historical attribution. Read-only sources; no retrospective matching by price alone."""

import collections
import csv
import hashlib
import io
import json
import sqlite3
import zipfile
from contextlib import closing
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo

CT = ZoneInfo("America/Chicago")
VERSION = "NCAABB_V4_THROUGH2025"
SEED = "6be3b12364a51ccb67b6f74ad9f3ca16574988cf3ea8e01485afe854ad51660a"


def check(test, msg):
    if not test:
        raise ValueError(msg)


def ts(s):
    d = datetime.fromisoformat(s)
    check(d.tzinfo is not None, "Naive source time")
    return d


def read(p):
    c = sqlite3.connect(Path(p).resolve().as_uri() + "?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    c.execute("BEGIN")
    return c


def digest(p):
    with Path(p).open("rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def number(v):
    return None if v in (None, "") else 100.0 if v == "EVEN" else float(v)


def archive(t, leg, files):
    p = files[t["batch"]]
    with zipfile.ZipFile(p) as z:

        def get(n):
            return z.read(next(i for i in z.namelist() if i.endswith(n)))

        def pick(data):
            (x,) = [
                x
                for x in csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
                if x["game_id"].split("_")[-1] == t["event"]
                and x["market"] == t["market"]
            ]
            return x

        data = get("V4_scored_markets.csv")
        check(
            hashlib.sha256(data).hexdigest() == t["source_sha256"],
            "Wrong original scores",
        )
        s = pick(data)
        if "DUAL" in p.name:
            a = pick(get("V5_predictions.csv"))
            check(
                a["snapshot_id"] + "/" + s["game_id"] + "/" + s["market"]
                == t["score_ids"]
                and a["authoritative_version"] == "V4_PRODUCTION_CANDIDATE"
                and a["v4_stake_eligible"] == "True"
                and a["v4_selected_side"] == s["selected_side"]
                and a["v4_tier"] == s["tier"]
                and ts(a["start_time_utc"]) == ts(leg["event_date"])
                and ts(t["quote_utc"])
                <= ts(a["quote_timestamp_utc"])
                <= ts(a["scored_timestamp_utc"])
                == ts(t["scored_utc"]),
                "Dual V4 evidence",
            )
        (e,) = [
            e
            for a in json.loads(get("bovada_raw.json"))
            for e in a["events"]
            if str(e["id"]) == t["event"]
        ]
        hits = [
            "/".join(map(str, (m["id"], u["id"], u["price"]["id"])))
            for g in e["displayGroups"]
            for m in g["markets"]
            if m["description"]
            == {"Moneyline": "Moneyline", "Spread": "Point Spread"}[t["market"]]
            and m["period"]["description"] == "Game"
            and not m["period"]["live"]
            and m["status"] == "O"
            for u in m["outcomes"]
            if u["type"] == t["direction"][0]
            and u["status"] == "O"
            and number(u["price"].get("handicap")) == number(t["line"])
            and number(u["price"]["american"]) == number(t["price_american"])
        ]
        check(
            hits == [t["quote_id"]]
            and s["stake_eligible"] == "True"
            and s["selected_side"] == t["direction"]
            and s["tier"] == t["tier"]
            and s["full_segment"] == t["segment"]
            and number(s["quoted_odds"]) == number(t["price_american"]),
            "Raw quote mismatch",
        )


def keep_score(out, k, s):
    # Old snapshots predate release_id. No other source or gate drift is allowed.
    original = out.setdefault(k, s)
    for row in (original, s):
        check(
            row.get("release_id") in (None, "NCAABB_V4_PROD_THROUGH2025"),
            "Unexpected champion release",
        )
    check(
        {a: original.get(a) for a in original.keys() | s.keys() if a != "release_id"}
        == {a: s.get(a) for a in original.keys() | s.keys() if a != "release_id"},
        "Conflicting ID " + k,
    )


def scores(paths):
    out = {}
    for path in paths:
        with closing(read(path)) as c:
            for row in c.execute(
                """select s.*,q.period,q.side,q.line,q.odds_american,q.quote_status,q.quote_captured_utc as qt,e.start_utc,e.pregame_quote from model_scores s join market_quotes q using(quote_id,batch_id,event_id,sport) join events e on q.event_id=e.event_id and q.batch_id=e.batch_id and q.sport=e.sport where s.sport='NCAABB' and s.model_role='CHAMPION'"""
            ):
                s = dict(row)
                k = s["score_id"]
                keep_score(out, k, s)
    return out


def eligible(s, r, leg, line, legacy=False):
    f = json.loads(s["source_row_json"])
    return (
        s["model_version"] in (VERSION, "NCAABB_V4_FROZEN")
        and s["model_role"] == "CHAMPION"
        and s["action_status"] == "PRODUCTION_QUALIFIED"
        and s["production_authorized"] == 1
        and str(s["event_id"]) == str(leg["event_id"])
        and s["market"] == r["market"]
        and s["selection_side"] == s["side"] == r["direction"] == f["selected_side"]
        and s["quoted_line"] == line == s["line"]
        and s["quoted_odds"]
        == s["odds_american"]
        == r["price_american"]
        == number(f["quoted_odds"])
        and s["period"] == "Full game"
        and s["pregame_quote"] == 1
        and (
            s["quote_status"] == "OFFERED_PREGAME"
            or legacy
            and s["quote_status"] == "USER_SUPPLIED_CORROBORATED"
        )
        and (
            s["scored_time_provenance"] == "RUN_COMPLETION_TIMESTAMP"
            or legacy
            and s["scored_time_provenance"] == "OUTPUT_FILE_MODIFICATION_TIMESTAMP"
        )
        and ts(s["qt"])
        == ts(s["quote_captured_utc"])
        <= ts(s["scored_at_utc"])
        <= ts(r["placed_utc"])
        < min(ts(s["start_utc"]), ts(leg["event_date"]))
        and len(s["source_sha256"] or "") == 64
        and str(f["stake_eligible"]).lower() == "true"
        and f["tier"] == s["tier"]
        and bool(f["full_segment"])
    )


def verify_pin(t, r, leg, line, index, files):
    k = r["bovada_reference"]
    check(
        t["version"] == VERSION
        and t["event"] == str(leg["event_id"])
        and number(t["line"]) == line
        and number(t["price_american"]) == r["price_american"]
        and int(t["stake_cents"]) == r["risk_cents"]
        and all(
            t[v] == r[v]
            for v in [
                "selection",
                "market",
                "direction",
                "placed_utc",
                "bovada_reference",
            ]
        ),
        "Ticket drift " + k,
    )
    is_archive = t["batch"].startswith(("NCAABB_BOVADA_API_DUAL", "NCAABB_CAPTURE"))
    if is_archive:
        archive(t, leg, files)
    for ident, h, q, at, qt, tier in zip(
        *(
            t[a].split(" | ")
            for a in [
                "score_ids",
                "source_sha256",
                "quote_id",
                "scored_utc",
                "quote_utc",
                "tier",
            ]
        ),
        strict=True,
    ):
        check(
            ts(qt) <= ts(at) <= ts(r["placed_utc"]) < ts(leg["event_date"]),
            "Timing " + k,
        )
        if t["batch"].startswith("NCAABB_BOVADA_API_DUAL"):
            continue
        s = index[ident]
        check(
            eligible(s, r, leg, line, True)
            and s["source_sha256"] == h
            and (is_archive or s["quote_id"] == q)
            and s["tier"] == tier
            and json.loads(s["source_row_json"])["full_segment"] == t["segment"],
            "Score drift " + ident,
        )


def inputs(model, cfg):
    files = {}
    for key, item in cfg["evidence"].items():
        path = Path(item["path"])
        check(digest(path) == item["sha256"], "Changed evidence: " + key)
        files[key] = path
    pin = files["review"]
    check(digest(pin) == SEED, "Unexpected reviewed ledger")
    with pin.open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    prior = {t["bovada_reference"]: t for t in rows}
    check(
        len(prior) == len(rows) and sum(bool(t["segment"]) for t in rows) == 56,
        "Incomplete review",
    )
    return prior, scores([files["archive_a"], files["archive_b"], model]), files


def classify(r, t, index, by_event, assigned, files=None):
    if r["ticket_status"] != "SETTLED":
        return r["ticket_status"], None
    if r["legs"] != 1 or r["bet_type"] != "Single":
        return "Multiple legs", None
    (leg,) = json.loads(r["legs_json"])
    if r["is_live"]:
        return "Live ticket", None
    if leg["period"] != "Game" or r["market_scope"] != "MODEL_MARKET":
        return "Outside scope", None
    if r["market"] not in ("Spread", "Moneyline", "Total"):
        return "Outside scope", None
    if any(
        r[k] != leg[k]
        for k in ("selection", "market", "direction", "price_american", "sport")
    ):
        return "Leg conflict", None
    try:
        line = None if r["market"] == "Moneyline" else float(r["selection"].split()[-1])
    except ValueError:
        return "No line", None
    if t and t["segment"]:
        check(
            not assigned or assigned.issubset(set(t["score_ids"].split(" | "))),
            "Competing recorded prediction",
        )
        verify_pin(t, r, leg, line, index, files)
        return "Verified historical", t
    event = by_event.get(str(leg["event_id"]), [])
    same = [
        s for s in event if s["market"] == r["market"] and s["side"] == r["direction"]
    ]
    match = [
        s
        for s in same
        if s["quoted_line"] == line and s["quoted_odds"] == r["price_american"]
    ]
    if not event:
        return "No champion event", None
    if not same:
        return "Market or side differs", None
    if not match:
        return "Line or odds differ", None
    if not any(s["production_authorized"] == 1 for s in match):
        return "No authorization", None
    ok = [s for s in match if eligible(s, r, leg, line)]
    if not ok:
        return "Timing or source gate", None
    linked = [s for s in ok if s["score_id"] in assigned]
    if len(assigned) != 1 or len(linked) != 1:
        return "Original link missing or disputed", None
    s = linked[0]
    return "Verified original", {
        "score_ids": s["score_id"],
        "segment": json.loads(s["source_row_json"])["full_segment"],
        "version": VERSION,
        "quote_id": s["quote_id"],
        "source_sha256": s["source_sha256"],
        "scored_utc": s["scored_at_utc"],
        "quote_utc": s["qt"],
        "tier": s["tier"],
        "batch": s["batch_id"],
    }


def windows(c):
    spans = []
    for a, b in c.execute(
        "select from_utc,to_utc from coverage_windows where covers=1 and status='COMPLETE' order by from_utc"
    ):
        a, b = ts(a), ts(b)
        if spans and a <= spans[-1][1]:
            spans[-1][1] = max(b, spans[-1][1])
        else:
            spans.append([a, b])
    check(spans, "No completed account coverage")
    start, end = spans[-1]
    local = end.astimezone(CT)
    monday = local.date() - timedelta(days=local.weekday())
    first = monday - timedelta(weeks=4)
    from .cash_windows import TRACKING_START, tracked_start
    year = tracked_start(end, spans)
    check(
        max(start, TRACKING_START) <= datetime.combine(first, datetime.min.time(), CT),
        "Insufficient continuous four-week coverage",
    )
    return first, monday, year, end, start <= year <= end


def require_current(c):
    """Imports must have been cleansed before their coverage can extend a window."""
    row = c.execute(
        "select run_id,status,started_utc,raw_transactions from dq_runs order by run_id desc limit 1"
    ).fetchone()
    check(row is not None and row[1] == "PASSED", "No passing current DQ")
    rid, _, started, count = row
    imported = c.execute(
        "select started_utc from import_runs order by import_id desc limit 1"
    ).fetchone()
    check(
        imported is not None
        and ts(imported[0]) <= ts(started)
        and count == c.execute("select count(*) from raw_transactions").fetchone()[0]
        and c.execute("select run_id from latest_passed_run").fetchone()[0] == rid,
        "Stale account DQ",
    )
    return rid


def reconcile(c, prior, index, explicit=(), files=None):
    rid = require_current(c)
    by_event = collections.defaultdict(list)
    for s in index.values():
        by_event[str(s["event_id"])].append(s)
    keys = collections.defaultdict(set)
    for ref, sid in c.execute(
        """select w.bovada_reference,l.score_id from c_wagers w join c_wager_links l using(run_id,wager_key)
      where w.run_id=? and w.sport='NCAABB' and l.score_role='CHAMPION' and l.match_grade='PREBET_EXACT_CONTRACT_AND_PRICE'""",
        (rid,),
    ):
        keys[ref].add(sid)
    for ref, sid in c.execute(
        "select bovada_reference,saved_score_id from pnl_baseline_sportsbook_wagers where sport='NCAABB' and saved_score_id is not null"
    ):
        if sid:
            keys[ref].add(sid)
    for ref, sid in explicit:
        keys[ref].add(sid)
    tx = {
        x[0]: x
        for x in c.execute(
            "select transaction_id,delta_total,timestamp_utc from raw_transactions"
        )
    }
    first, monday, year, end, complete = windows(c)
    records = []
    refs = set()
    seen = set()
    for row in c.execute(
        "select * from c_raw_tickets where run_id=? and sport='NCAABB' order by placed_utc,bovada_reference",
        (rid,),
    ):
        r = dict(row)
        k = r["bovada_reference"]
        t = prior.get(k)
        check(k and k not in refs, "Duplicate reference")
        refs.add(k)
        ids = json.loads(r["raw_transaction_ids"])
        check(
            ids and len(set(ids)) == len(ids) and not seen.intersection(ids),
            "Duplicate settlement",
        )
        seen.update(ids)
        amt = sum(Decimal(tx[i][1]) for i in ids) * 100
        if r["ticket_status"] in ("SETTLED", "VOID"):
            check(
                amt == r["net_pnl_cents"]
                and r["placed_utc"] in [tx[i][2] for i in ids]
                and ts(r["placed_utc"]) <= ts(r["settled_utc"]) <= end,
                "Settlement mismatch " + k,
            )
        reason, ev = classify(r, t, index, by_event, keys[k], files)
        dt = ts(r["settled_utc"]).astimezone(CT) if r["settled_utc"] else None
        rec = {
            "ref": k,
            "selection": r["selection"],
            "market": r["market"],
            "state": r["ticket_status"],
            "placed": r["placed_utc"],
            "settled": r["settled_utc"],
            "stake": r["risk_cents"],
            "net": r["net_pnl_cents"],
            "decision": reason,
            "prior_review": t["reason"] if t else None,
            "transactions": r["raw_transaction_ids"],
            "four": int(bool(dt and first <= dt.date() < monday)),
            "year": int(bool(dt and year <= dt <= end)) if complete else None,
        }
        for field in [
            "score_ids",
            "segment",
            "version",
            "quote_id",
            "source_sha256",
            "scored_utc",
            "quote_utc",
            "tier",
            "batch",
        ]:
            rec[field] = ev[field] if ev else None
        records.append(rec)
    check(
        {k for k, t in prior.items() if t["segment"]}
        <= {r["ref"] for r in records if r["segment"]},
        "Historical link missing",
    )
    return rid, records, (first, monday, year, end, complete)


def run(accounts, model, cfg):
    with closing(read(model)) as m:
        for version in (VERSION, "NCAABB_V4_FROZEN"):
            aliases = m.execute(
                "select market,release_id,evidence_level from model_release_aliases where sport='NCAABB' and model_version=?",
                (version,),
            ).fetchall()
            check(
                aliases
                and all(
                    release == "NCAABB_V4_PROD_THROUGH2025"
                    and evidence in ("DOCUMENTED", "USER_CONFIRMED")
                    for _, release, evidence in aliases
                )
                and (
                    "*" in {r[0] for r in aliases}
                    or {"Spread", "Moneyline", "Total"} <= {r[0] for r in aliases}
                ),
                "Release changed",
            )
        links = m.execute(
            "select l.wager_id,l.score_id from wager_links l join model_scores s using(score_id) where l.basis='original_prebet' and s.sport='NCAABB'"
        ).fetchall()
    with closing(read(accounts)) as c:
        refs = {
            r[0]: r[1]
            for r in c.execute(
                "select wager_id,bovada_reference from pnl_baseline_sportsbook_wagers where sport='NCAABB'"
            )
        }
        explicit = [(refs[k], sid) for k, sid in links if refs.get(k)]
    prior, index, files = inputs(model, cfg)
    with closing(read(accounts)) as c:
        return reconcile(c, prior, index, explicit, files)
