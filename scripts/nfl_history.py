"""Observed Bovada price paths. No model fitting, rescoring or ticket inference."""
from collections import defaultdict
from contextlib import closing
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from gambling.bovada.parse import parse_feed
from scripts.verify_nfl_run import digest, number, read, require

CT = ZoneInfo("America/Chicago")
FRESH = timedelta(minutes=15)
EMPTY = (None, None)


def utc(value):
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(stamp.tzinfo is not None, "timezone required")
    return stamp.astimezone(timezone.utc)


@dataclass(frozen=True)
class Tick:
    stamp: datetime
    receipt: datetime
    kickoff: datetime
    line: float | None
    price: int
    attempt: str
    quote: str

    def label(self):
        line = "" if self.line is None else f"{self.line:+g} at "
        return f"{self.stamp.astimezone(CT):%m/%d %I:%M:%S %p %Z} · {line}{self.price:+g}"


def transition(old, new):
    a, b = old[0], new[0]
    if a is None or b is None:
        return "EV change unavailable"
    if not old[1] or old[1] != new[1]:
        return "EV change unavailable (basis differs)"
    if b > 0:
        tag = "Newly positive" if a <= 0 else "Remains positive"
    else:
        tag = "Lost edge" if a > 0 else "Nonpositive"
    return f"{tag} · EV {a:+.2%} → {b:+.2%} ({(b-a)*100:+.2f} pp)"


def decimal(price):
    return 1 + (price / 100 if price > 0 else 100 / -price)


def describe(ticks, scores, current, asof, cutoff):
    if not current or not current.stamp <= current.receipt <= asof:
        return ["Missing verified current quote · history unavailable"]
    visible = [t for t in ticks if t.stamp <= current.stamp and t.receipt <= asof]
    kickoff = min([current.kickoff] + [t.kickoff for t in visible])
    if asof >= kickoff:
        return ["Blocked · at or after earliest known kickoff"]
    if asof-current.stamp > FRESH:
        return ["Stale current quote · movement and CLV unavailable"]
    history = {}
    for t in sorted(visible, key=lambda v: (v.stamp, v.receipt, v.attempt, v.quote)):
        old = history.setdefault(t.stamp, t)
        require((old.line, old.price) == (t.line, t.price), "conflicting simultaneous prices")
        if t in scores:
            history[t.stamp] = t
    history[current.stamp] = current
    path = list(history.values())
    lines = ["Opening observed · "+path[0].label(),
             "Previous observed · "+(path[-2].label() if len(path)>1 else "unavailable"),
             "Current · "+current.label()]
    if len(path)>1:
        prior = path[-2]
        for name, base in (("Since opening", path[0]), ("Since previous", prior)):
            delta = "" if current.line is None or base.line is None else f"line {current.line-base.line:+g} · "
            lines.append(f"{name} · {delta}decimal odds {decimal(current.price)-decimal(base.price):+.3f}")
        change = transition(scores.get(prior, EMPTY), scores.get(current, EMPTY))
        lines.append(change + (" · line changed" if current.line != prior.line else ""))
    else:
        lines.append("EV change unavailable · no earlier observation")
    lines.append("Price history · original release EV")
    for t in path:
        ev = scores.get(t, EMPTY)[0]
        value = "—" if ev is None else f"{ev:+.2%}"
        lines.append(f"{t.label()} · EV {value} · {t.attempt} / {t.quote}")
    if not cutoff:
        return lines + ["Close pending · CLV unavailable"]
    # This retrospective overlay never supplies pregame history, features or scores.
    known = [t for t in ticks if t.receipt <= cutoff]
    earliest = min([kickoff] + [t.kickoff for t in known])
    if cutoff < earliest:
        return lines + ["Close pending · CLV unavailable"]
    later = [t for t in known if t.stamp > current.stamp]
    if earliest <= asof:
        return lines + ["CLV unavailable · earlier kickoff"]
    candidates = [t for t in later if earliest-FRESH <= t.stamp <= t.receipt < earliest]
    if not candidates:
        return lines + ["CLV unavailable · no fresh later pregame observation"]
    last = max(candidates, key=lambda t: (t.stamp, t.receipt, t.attempt))
    require(all((t.price, t.line) == (last.price, last.line) for t in candidates
                if t.stamp == last.stamp), "ambiguous close")
    clv = ("CLV unavailable · line changed" if last.line != current.line else
           f"CLV {decimal(current.price)/decimal(last.price)-1:+.2%}")
    return lines + [f"Last observed pregame · {last.label()} · {last.attempt} / {last.quote} · {clv}"]


def side(r):
    return r["event_id"], r["market"], r["side"]


def load_offers(folder, a):
    name = a["body_file"]
    require(name and Path(name).name == name and name.endswith(".body"), "invalid response path")
    body = (folder / name).read_bytes()
    require(a["outcome"] == "OK" and a["http_status"] == 200 and a["sport"] == "NFL"
            and urlsplit(a["url"]).hostname in ("www.bovada.lv", "bovada.lv")
            and hashlib.sha256(body).hexdigest() == a["body_sha256"], "invalid Bovada response")
    stamp, received = utc(a["snapshot_as_of_utc"]), utc(a["received_utc"])
    if a["cdn_age_seconds"] is None or not (0 <= a["cdn_age_seconds"] <= FRESH.total_seconds() and stamp <= received <= stamp+FRESH):
        return {}
    offers = {}
    for e in parse_feed(json.loads(body), "NFL", stamp):
        if not e.physical_game or e.live or not e.start_utc or received >= utc(e.start_utc):
            continue
        for q in e.quotes:
            if q.period != "Game" or q.quote_status != "OFFERED_PREGAME" or not q.price_id:
                continue
            require(q.market_id and q.outcome_id and q.odds_american and q.price_id not in offers,
                    "incomplete or duplicate Bovada offer")
            t = Tick(stamp, received, utc(e.start_utc), number(q.line), int(q.odds_american),
                     a["attempt_id"], q.price_id)
            offers[q.price_id] = ((e.event_id, q.market, q.side), t, q.market_id, q.outcome_id)
    return offers


def capture_history(db, data, events, until):
    ticks = defaultdict(set)
    attempts = {}
    params = ",".join("?" for _ in events)
    query = f"""SELECT q.*,a.*,q.received_utc AS quote_receipt,a.received_utc AS response_receipt
                FROM market_quotes q JOIN fetch_attempts a ON q.attempt_id=a.attempt_id
                JOIN capture_batches b ON b.batch_id=q.batch_id
                WHERE q.sport='NFL' AND q.event_id IN ({params}) AND q.period='Game'
                AND b.source_name='BOVADA_PUBLIC_EVENT_FEED' AND q.quote_status='OFFERED_PREGAME'
                AND q.batch_id=a.run_id AND a.sport='NFL'"""
    for row in db.execute(query, tuple(events)):
        if utc(row["response_receipt"]) > until:
            continue
        aid = row["attempt_id"]
        require(row["quote_receipt"] == row["response_receipt"], "inconsistent receipt time")
        if aid not in attempts:
            require(Path(row["batch_id"]).name == row["batch_id"], "batch path")
            attempts[aid] = load_offers(data / "captures" / row["batch_id"], row)
        offers = attempts[aid]
        if not offers:
            continue
        require(row["price_id"] in offers, "missing archived quote")
        key, tick, market, outcome = offers[row["price_id"]]
        require(key == side(row) and tick.stamp == utc(row["quote_captured_utc"])
                and (market, outcome, tick.line, tick.price) ==
                (row["market_id"], row["outcome_id"], row["line"], row["odds_american"]), "SQLite offer mismatch")
        ticks[key].add(tick)
    return ticks


def verify_receipt(db, receipt, quote, external):
    aid = quote["source_attempt_id"]
    batch = aid.split(":")[0]
    require(receipt["attempt_id"] == aid and receipt["run_id"] == batch
            and receipt["snapshot_as_of_utc"] == quote["snapshot_as_of_utc"]
            and receipt["cdn_age_seconds"] == int(quote["cdn_age_seconds"])
            and receipt["variant"] == quote["source_variant"], "capture receipt identity")
    saved = db.execute("SELECT * FROM fetch_attempts WHERE attempt_id=?", (aid,)).fetchone()
    if saved is not None:
        require(all(receipt.get(k) == saved[k] for k in saved.keys()), "SQLite receipt mismatch")
    else:
        # Matched private copies have a pinned capture CSV but no ingested fetch.
        require(external and not db.execute("SELECT 1 FROM capture_batches WHERE batch_id=?", (batch,)).fetchone(),
                "missing SQLite receipt")
        require(utc(receipt["requested_utc"]) <= utc(receipt["received_utc"])
                and utc(receipt["server_date_utc"]) - timedelta(seconds=receipt["cdn_age_seconds"])
                == utc(receipt["snapshot_as_of_utc"]), "external receipt timing")


def local_capture(recorded, data):
    """A recorded capture path (often Windows) mapped onto this data folder; the caller still checks its hash."""
    path = Path(recorded)
    parts = str(recorded).replace("\\", "/").split("/")
    if "captures" in parts:
        mapped = Path(data).joinpath(*parts[parts.index("captures"):])
        if mapped.is_file() and mapped.resolve().is_relative_to((Path(data) / "captures").resolve()):
            return mapped
    return path


def load_runs(db, data, meta, ticks):
    scores = defaultdict(dict)
    current_prices = {}
    attempts = {}
    runs = db.execute("""SELECT * FROM pipeline_runs WHERE sport='NFL' AND slate_date=?
                         AND run_id<=? ORDER BY run_id""", (meta["slate_date"], meta["run_id"]))
    for run in runs:
        folder = data / "daily" / "NFL" / run["slate_date"] / run["run_id"]
        require(Path(run["run_id"]).name == run["run_id"], "run path")
        require(digest(folder/"manifest.json") == run["manifest_sha256"], "run manifest drift")
        m = json.loads((folder/"manifest.json").read_bytes())
        require(m["run_id"] == run["run_id"] and m["slate_date"] == meta["slate_date"], "week mismatch")
        if m["inputs"]["board"]["source_kind"] != "PUBLIC_FEED_CAPTURE":
            continue
        cap = local_capture(m["inputs"]["capture_quotes_csv"]["path"], data)
        require(digest(cap) == run["capture_sha256"] == digest(folder/"inputs/board_raw.csv"),
                "source CSV mismatch")
        ledger = read(folder/"betsheet.csv")
        saved = db.execute("SELECT row_json FROM pipeline_sheet_rows WHERE run_key=? ORDER BY row_no",
                           (run["run_key"],))
        require(digest(folder/"betsheet.csv") == run["betsheet_sha256"]
                and ledger == [json.loads(r[0]) for r in saved], "original model ledger mismatch")
        raw = {}
        for q in read(cap):
            if q["sport"] == "NFL" and q["price_id"]:
                require(q["price_id"] not in raw, "duplicate price id")
                raw[q["price_id"]] = q
        for r in ledger:
            if r["quote_status"] != "OFFERED_PREGAME" or not r["quote_id"].startswith("BOVADA:"):
                continue
            price = r["quote_id"].removeprefix("BOVADA:")
            q = raw[price]
            aid = q["source_attempt_id"]
            if aid not in attempts:
                batch = aid.split(":")[0]
                require(batch and Path(batch).name == batch, "invalid capture batch")
                source = cap.parent if cap.parent.name == batch else cap.parent/"captures"/batch
                receipts = [json.loads(f.read_bytes()) for f in source.glob("*.meta.json")]
                matches = [a for a in receipts if a["attempt_id"] == aid]
                if not matches:
                    raise FileNotFoundError("missing NFL price receipt")
                require(len(matches) == 1, "duplicate receipt")
                verify_receipt(db, matches[0], q, cap.parent.name != batch)
                attempts[aid] = load_offers(source, matches[0])
            if not attempts[aid]:
                continue
            key, t, market, outcome = attempts[aid][price]
            require(key == side(r) == side(q) and r["bookmaker"] == "Bovada"
                    and (market, outcome) == (q["market_id"], q["outcome_id"])
                    and t.stamp == utc(r["quote_as_of_utc"]) == utc(q["snapshot_as_of_utc"])
                    and t.line == number(r["line"]) == number(q["line"])
                    and t.price == number(r["american_odds"]) == number(q["odds_american"]),
                    "original offer mismatch")
            game = m["inputs"]["board"]["games"][key[0]]
            start = min([t.kickoff] + [utc(game[k]) for k in ("schedule_start_utc","start_utc") if game.get(k)])
            if not r.get("score_as_of_utc"):       # UNSCORED or BLOCKED: no scored price to place in history
                continue
            score_at = utc(r["score_as_of_utc"])
            if not (t.receipt <= score_at < start and score_at <= utc(meta["started_utc"])):
                continue
            t = replace(t, kickoff=start)
            ticks[key].add(t)
            identity = key, r["model_release_id"], r["release_role"]
            if m["run_id"] == meta["run_id"]:
                require(identity not in current_prices, "ambiguous current side")
                current_prices[identity] = t
            value = number(r["ev"]), r["ev_basis"]
            require(scores[identity].setdefault(t, value) == value, "conflicting original EV")
    return scores, current_prices


def annotate(data, meta, records, rows, cutoff=None):
    asof = utc(meta["started_utc"])
    if cutoff:
        require(asof <= cutoff <= datetime.now(timezone.utc), "invalid closing review time")
    with closing(sqlite3.connect((data.resolve()/"gambling.sqlite").as_uri()+"?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN")
        try:
            ticks = capture_history(db, data, {r["event_id"] for r in records}, cutoff or asof)
            scores, current_prices = load_runs(db, data, meta, ticks)
        except FileNotFoundError:
            # Do not silently move the opening or closing price past a gap.
            for row in rows:
                row["edge"] = "History unavailable"
                row["history"] = dict(summary=["Missing source archive or receipt"], ticks=[], close=None)
            return " Price history and CLV unavailable because a source archive or receipt is missing."
    lookup = {(r["contract_id"], r["model_release_id"]): r for r in records}
    for row in rows:
        r = lookup[row["contract"], row["release"]]
        key = side(r)
        identity = key, r["model_release_id"], r["release_role"]
        values = scores[identity]
        current = current_prices.get(identity)
        if current:
            require(("BOVADA:"+current.quote, current.stamp, current.price, current.line, values[current][0]) ==
                    (r["quote_id"], utc(r["quote_as_of_utc"]), r["american_odds"], r["line"], row["ev"]),
                    "current quote or EV mismatch")
        lines = describe(ticks[key], values, current, asof, cutoff)
        if current is None and r.get("quote_as_of_utc") and asof-utc(r["quote_as_of_utc"]) > FRESH:
            lines = ["Stale current quote · movement and CLV unavailable"]
        marker = "Price history · original release EV"
        split = lines.index(marker) if marker in lines else len(lines)
        row["history"] = dict(summary=lines[:split], ticks=lines[split+1:-1],
                              close=lines[-1] if split < len(lines) else None)
        row["edge"] = next((line.split(" · ")[0] for line in lines
                            if line.startswith(("Newly positive", "Lost edge", "Remains positive",
                                                "Stale", "Missing", "Blocked"))), None)
    return (" Opening is first observed. Times CT. Price changes use decimal odds. "
            "CLV compares the displayed price with a later observed same-line price within 15 minutes of kickoff. "
            "No official close or placed wager is inferred."
            + (f" Retrospective through {cutoff.isoformat()}." if cutoff else ""))
