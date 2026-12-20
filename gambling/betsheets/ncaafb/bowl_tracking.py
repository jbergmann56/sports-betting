"""Read-only time series of archived bowl forecasts, with no wager attribution."""

import csv
import json
from collections import defaultdict
from math import fsum

from ...scoring.pricing import net_multiple
from .bowl_inputs import CENTRAL, code, stamp
from .r13_bridge import ARCHIVE_SHA, sha


def prior_rows(root, before):
    """Only published live runs and the pinned Dec 15 v4 ledger. Never count offline replays."""
    for path in sorted(root.glob("????-??-??/*/run_receipt.json")):
        receipt = json.loads(path.read_bytes())
        if receipt.get("mode") == "RESEARCH_REFRESH" and receipt.get("archive_sha256") == ARCHIVE_SHA:
            name = "all.csv"
            clock = receipt["score_utc"]
        elif (
            receipt.get("model_archive_sha256") == ARCHIVE_SHA
            and receipt.get("files", {}).get("all_model_rows.csv")
            == "9ff4d137c2f0b0cb5bd3b49c70a1dab63000712cd44becec4a5d315f0bc551c3"
        ):
            name = "all_model_rows.csv"
            clock = receipt["generated_utc"]
        else:
            continue
        if stamp(clock) >= before:
            continue
        ledger = path.parent / name
        if sha(ledger.read_bytes()) != receipt["files"][name]:
            raise ValueError(f"History digest failure in {ledger}")
        with ledger.open(encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                if r["production"] != "NO":
                    raise ValueError("Expected research-only history")
                if name != "all.csv":
                    r.update(
                        score_utc=clock,
                        start_utc=r["tip"],
                        quote_id=r["price_id"],
                        matchup_status="PENDING" if r["market_condition"] else "CONFIRMED",
                    )
                yield dict(r, run=path.parent.name, ledger_sha256=receipt["files"][name])


def key(r):
    return (r["event_id"], r["market"], r["side"], r["model_version"])


def positive(r):
    return bool(r and r["ev"] not in (None, "") and float(r["ev"]) > 0)


def movements(previous, current):
    old = {key(r): r for r in previous}
    new = {key(r): r for r in current}
    for k in sorted(old.keys() | new.keys()):
        a, b = old.get(k), new.get(k)
        r = b or a

        def value(row, field):
            return float(row[field]) if row and row[field] not in (None, "") else None

        l0, l1 = (value(i, "line") for i in (a, b))
        p0, p1 = (value(i, "odds") for i in (a, b))
        change = (
            "ADDED"
            if not a
            else "REMOVED"
            if not b
            else "LINE"
            if l0 != l1
            else "PRICE"
            if p0 != p1
            else "STATUS"
            if a["matchup_status"] != b["matchup_status"]
            else "UNCHANGED"
        )
        signal = (
            "NEW_POSITIVE"
            if positive(b) and not positive(a)
            else "DROPPED_POSITIVE"
            if positive(a) and not positive(b)
            else "STILL_POSITIVE"
            if positive(b)
            else ""
        )
        yield dict(
            event_id=k[0],
            matchup=r["matchup"],
            market=k[1],
            side=k[2],
            model=k[3],
            change=change,
            signal=signal,
            old_line=l0,
            line=l1,
            old_odds=p0,
            odds=p1,
            old_ev=value(a, "ev"),
            ev=value(b, "ev"),
            previous_quote=(a or {}).get("quote_id"),
            quote=(b or {}).get("quote_id"),
            previous_utc=(a or {}).get("quote_as_of_utc"),
            quote_utc=(b or {}).get("quote_as_of_utc"),
        )


def grade(row, game):
    away, home = map(code, row["matchup"].split(" @ "))
    if not away or not home or {away, home} != {game["away"], game["home"]}:
        raise ValueError("Unmatched settlement participants")
    points = {game[side]: game[side + "_points"] for side in ("away", "home")}
    market, side = row["market"], row["side"]
    if market == "Total" and side in ("Over", "Under"):
        edge = (sum(points.values()) - float(row["line"])) * (1 if side == "Over" else -1)
    elif market in ("Spread", "Moneyline") and side in ("Away", "Home"):
        edge = (points[away] - points[home]) * (1 if side == "Away" else -1)
        if market == "Spread":
            edge += float(row["line"])
    else:
        raise ValueError("Unsupported result contract")
    return (
        ("WIN", net_multiple(float(row["odds"])))
        if edge > 0
        else (("LOSS", -1.0) if edge < 0 else ("PUSH", 0.0))
    )


def settlements(history, schedule):
    """Keep one last genuinely pregame observation per physical game, side and model."""
    latest = {}
    for r in history:
        if (
            r["matchup_status"] != "CONFIRMED"
            or not (r["ev"] or r.get("conditional_ev"))
            or not r["quote_id"]
        ):
            continue
        tip, scored, quote = map(stamp, (r["start_utc"], r["score_utc"], r["quote_as_of_utc"]))
        if not quote <= scored < tip:
            continue
        pair = list(map(code, r["matchup"].split(" @ ")))
        games = [
            g
            for g in schedule
            if {g["away"], g["home"]} == set(pair)
            and (
                g["espn_id"] == r["espn_id"]
                if r.get("espn_id")
                else stamp(g["start"]).astimezone(CENTRAL).date() == tip.astimezone(CENTRAL).date()
            )
        ]
        if len(games) != 1:
            continue
        (g,) = games
        if (
            g["status"] != "STATUS_FINAL"
            or scored >= stamp(g["start"])
            or any(g[k] is None for k in ("home_points", "away_points"))
        ):
            continue
        identity = pair[0 if r["side"] == "Away" else 1] if r["market"] != "Total" else r["side"]
        k = (g["espn_id"], r["market"], identity, r["model_version"])
        if k not in latest or (quote, scored) > latest[k][:2]:
            latest[k] = quote, scored, r, g
    for _, _, r, g in latest.values():
        result, units = grade(r, g)
        if r.get("conditional_ev"):
            # Only evaluate a conditional probability on decisive games.
            if result == "PUSH":
                continue
            r = dict(
                r,
                segment=(r["segment"] or "") + " (decisive only)",
                ev=r["conditional_ev"],
                p_win=r["conditional_probability"],
            )
        fields = (
            "run",
            "event_id",
            "quote_id",
            "quote_as_of_utc",
            "score_utc",
            "matchup",
            "market",
            "side",
            "line",
            "odds",
            "model_version",
            "segment",
            "tier",
            "ev",
            "full_kelly",
            "adjusted_kelly",
            "p_win",
            "p_push",
        )
        yield dict(
            {k: r[k] for k in fields},
            espn_id=g["espn_id"],
            result=result,
            flat_units=units,
            positive=positive(r),
            scope="HYPOTHETICAL_ONLY",
        )


def performance(rows):
    groups = defaultdict(list)
    for r in rows:
        for cohort in ["ALL", "POSITIVE"] if r["positive"] else ["ALL"]:
            groups[r["model_version"], r["market"], r["segment"], cohort].append(r)
    for (model, market, segment, cohort), items in groups.items():
        n = len(items)

        def mean(seq):
            return fsum(seq) / n

        def kelly(field):
            if any(r[field] in ("", None) for r in items):
                return None
            return mean(float(r[field]) * r["flat_units"] for r in items)

        yield dict(
            model=model,
            market=market,
            segment=segment,
            cohort=cohort,
            rows=n,
            games=len({r["espn_id"] for r in items}),
            wins=sum(r["result"] == "WIN" for r in items),
            pushes=sum(r["result"] == "PUSH" for r in items),
            mean_p=mean(float(r["p_win"]) for r in items),
            win_rate=mean(r["result"] == "WIN" for r in items),
            win_brier=mean((float(r["p_win"]) - (r["result"] == "WIN")) ** 2 for r in items),
            mean_ev=mean(float(r["ev"]) for r in items),
            paper_units=fsum(r["flat_units"] for r in items),
            flat_roi=mean(r["flat_units"] for r in items),
            mean_full_kelly_return=kelly("full_kelly"),
            mean_adj_kelly_return=kelly("adjusted_kelly"),
        )


def track(root, at, rows, schedule, history=None):
    if history is None:
        history = list(prior_rows(root, at))
    last = max((r["score_utc"] for r in history), default=None)
    previous = [r for r in history if r["score_utc"] == last]
    settled = list(settlements(history, schedule))
    return {
        "previous_score_utc": last,
        "changes": list(movements(previous, rows)),
        "paper_settlements": settled,
        "paper_performance": list(performance(settled)),
    }
