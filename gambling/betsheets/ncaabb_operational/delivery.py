"""Build all delivery formats from one checked, read-only scoring revision."""

import csv
import hashlib
import json
import math
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

CT = ZoneInfo("America/Chicago")
MATCH_FIELDS = (
    "away_spread",
    "spread_away_odds",
    "home_spread",
    "spread_home_odds",
    "away_moneyline",
    "home_moneyline",
    "total_line",
    "over_odds",
    "under_odds",
)


def stamp(raw):
    value = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    if value.utcoffset() is None:
        raise ValueError("Timezone required")
    return value


def number(value):
    if value in (None, ""):
        return None
    result = 100.0 if str(value).upper() == "EVEN" else float(value)
    if not math.isfinite(result):
        raise ValueError("Invalid numeric field")
    return result


def index(rows, *keys):
    out = {}
    for row in rows:
        k = tuple(row[field] for field in keys)
        if k in out or not all(k):
            raise ValueError("Duplicate or missing identity")
        out[k] = row
    return out


def validate_board(board):
    if not board or len({g["game_date"] for g in board}) != 1:
        raise ValueError("Expected one nonempty slate")
    index(board, "game_id")
    for g in board:
        tip = stamp(g["start_time_utc"]).astimezone(CT)
        if (
            tip.date().isoformat() != g["game_date"]
            or tip.strftime("%I:%M %p").lstrip("0") != g["tip"]
        ):
            raise ValueError("Tip and Central slate differ")
        values = [number(g[k]) for k in MATCH_FIELDS]
        if (
            values[0] is None
            or values[2] != -values[0]
            or values[6] is None
            or values[6] <= 0
        ):
            raise ValueError("Invalid main line")
        for i in (1, 3, 4, 5, 7, 8):
            x = values[i]
            if x is None and i in (4, 5) and values[4] == values[5]:
                continue
            if x is None or abs(x) < 100 or not x.is_integer():
                raise ValueError("Invalid or unpaired odds")


def forecast_status(g):
    # Archived benchmarks are descriptive. A missing receipt cannot create EV.
    try:
        a, h = number(g.get("trank_away")), number(g.get("trank_home"))
        if (
            a is None
            or h is None
            or not 0 < a < 1
            or not 0 < h < 1
            or abs(a + h - 1) > 1e-7
        ):
            return "Missing or invalid forecast pair"
        if stamp(g["provider_date"]) >= stamp(g["start_time_utc"]):
            return "Late forecast"
    except (KeyError, ValueError, TypeError, AttributeError):
        return "Missing or invalid forecast timestamp"
    return "Pre-tip forecast • pasted quote time unverified"


def coverage(history):
    first, stop, year, end, complete = history["span"]
    settled = [x for x in history["rows"] if x["state"] == "SETTLED"]
    linked = [x for x in settled if x["segment"]]
    rows = []
    for label, group in [
        ("All settled", settled),
        ("Verified original", linked),
        ("Unattributed", [x for x in settled if not x["segment"]]),
    ]:
        line = [label]
        for key in ("four", "year"):
            matches = [x for x in group if x[key]]
            line.extend(
                [None, None]
                if key == "year" and not complete
                else [
                    len(matches),
                    sum(x["net"] for x in matches) / 100 if matches else None,
                ]
            )
        rows.append(line)
    return dict(
        rows=rows,
        first=str(first),
        stopExclusive=str(stop),
        yearStart=year.date().isoformat(),
        yearComplete=complete,
        cutoff=end.isoformat(),
        dq=history["dq"],
        fingerprint=history["fingerprint"],
    )


def subtitle(payload, games, cov=None, inferred=False):
    """Research label plus run mode, so archive and inferred boards stay distinct."""
    text = f"{games} games · Research only"
    if payload.get("runMode"):
        text += " • " + payload["runMode"]
    if "comparisons" in payload:
        text += f" • 4W from {cov['first']} • YTD from {cov['yearStart']} • Through {payload['cashAsOf']}"
        if inferred:
            text += " • Week 8 uncertified"
    return text


def deliver(payload, board, output, history, previous):
    rows = payload["allContracts"]
    if len(rows) != 12 * len(board) or len(
        {(x[24], x[2], x[3], x[7]) for x in rows}
    ) != len(rows):
        raise ValueError("Incomplete contract inventory")
    if any(len(x) != len(payload["headers"]) for x in rows):
        raise ValueError("Row width mismatch")
    payload["positiveSignals"] = [x for x in rows if x[11] is not None and x[11] > 0]
    payload["matchBoard"] = [
        [
            g["tip"],
            g["away_team"],
            g["home_team"],
            *[number(g[k]) for k in MATCH_FIELDS],
        ]
        for g in board
    ]
    if history:
        payload["cashCoverage"] = coverage(history)
        cov = payload["cashCoverage"]
        payload["provenance"].extend(
            [
                ["Ledger revision", str(cov["dq"]) + " / " + cov["fingerprint"]],
                ["Cash cutoff", cov["cutoff"]],
                ["4W", cov["first"] + " to " + cov["stopExclusive"] + " (exclusive)"],
            ]
        )
    inferred = any(int(g.get("season_week") or 0) >= 8 for g in board)
    if inferred:
        payload["provenance"].append(
            [
                "Feature gate",
                "Week 8 transition uncertified. Any scores are inferred-week research only.",
            ]
        )
    receipts = []
    by_game = {g["game_id"]: g for g in board}
    for g in board:
        source = g.get("tip_source") or (
            "Pasted" if g.get("tip_local") else "Schedule reference"
        )
        receipts.append(
            [
                g["game_id"],
                g["start_time_utc"],
                source,
                g.get("provider_date") or None,
                forecast_status(g),
            ]
        )
    payload["receipts"] = receipts
    revision = hashlib.sha256(
        json.dumps(payload, sort_keys=True, allow_nan=False).encode()
    ).hexdigest()
    payload["revision"] = revision
    payload["provenance"].append(["Board revision", revision])

    def cash(x, i):
        if len(x) <= i or x[i] is None:
            return None
        return dict(bets=x[i], pnl=x[i + 1])

    records = []
    for i, x in enumerate(rows):
        g = by_game[x[24]]
        prev = previous.get((x[24], x[2], x[3], x[7]))
        move = "No previous signal"
        desc = "No previous positive row"
        if prev:
            move = (
                "Line"
                if number(prev.get("Line")) != x[5]
                else "Price"
                if number(prev.get("Odds")) != x[6]
                else "Unchanged"
            )
            desc = f"Previous positive • {prev.get('Bet')} • odds {prev.get('Odds')} • EV {prev.get('EV')}"
        signal = x[16] or ("Unscored" if x[11] is None else "Nonpositive")
        model = (
            "NCAABB_V4_PROD_THROUGH2025"
            if x[7] == "V4"
            else "NCAABB_V5_PROSPECTIVE_SHADOW"
        )
        detail = [
            desc,
            move,
            model,
            x[15],
            x[12] or "EV unavailable",
            x[17] or "No segment",
            x[19],
            "Research only • no wager authorization",
        ]
        comparison = {}
        if "comparisons" in payload:
            values = payload["comparisons"][i]
            comparison = dict(
                verified=[cash(x, 26), cash(x, 28)],
                matched=[cash(values, 0), cash(values, 2)],
                similar=[cash(values, 4), cash(values, 6)],
            )
            if x[11] is None:
                detail.append("History unavailable for blocked or unscored contracts")
            elif not history["span"][4]:
                detail.append("Incomplete reporting coverage")
            elif x[7] == "V5":
                detail.append("Shadow only. Original verified cash is unavailable.")
            elif x[28] is None:
                detail.append(
                    "No verified original tickets in this segment for the reporting period"
                )
            detail.append(
                "Retrospective results use positive ticket-side model EV. Both-model matches overlap. Do not sum rows."
            )
        if prev:
            detail.append("Previous line " + str(prev.get("Line")))
        if inferred:
            detail.append("Week 8 transition uncertified")
        if x[2] == "Moneyline":
            detail.append(forecast_status(g))
        records.append(
            dict(
                utc=stamp(g["start_time_utc"]).isoformat(),
                time=f"{g['game_date']} · {x[0]} CT",
                game=g["away_team"] + " @ " + g["home_team"],
                contract=json.dumps([x[24], x[2], x[3], x[5]]),
                bet=x[4],
                market=x[2],
                odds=x[6],
                model=x[7],
                tier=x[8],
                ev=x[11],
                external=x[18],
                diagnostic=None,
                full=x[13],
                adjusted=x[14],
                role="Candidate" if x[7] == "V4" else "Shadow",
                status=x[15],
                signal=signal,
                movement=move,
                betStatus="Research only",
                four=cash(x, 26),
                year=cash(x, 28),
                details=detail,
                **comparison,
            )
        )
    data = dict(
        title="NCAABB · " + payload["boardDate"],
        subtitle=subtitle(
            payload, len(board), payload.get("cashCoverage"), inferred
        ),
        benchmark="T-Rank",
        revision=revision,
        rows=records,
        note="Account history through "
        + payload["cashAsOf"]
        + " • "
        + payload["cashAttribution"],
    )
    if history:
        data["note"] += (
            f" • 4W starts {cov['first']} • YTD starts {cov['yearStart']} • {cov['rows'][1][3]} verified links"
            if cov["yearComplete"]
            else " • Incomplete calendar coverage"
        )
    if "comparisons" in payload:
        data["cashViews"] = {
            "Similar tickets": "similar",
            "Verified original": "verified",
            "Retrospective segment": "matched",
        }
        data["cashNotes"] = {
            "similar": "Research comparison across season stages. Same model, market, side and line or price sign. Includes historical boards with unverified times.",
            "verified": "Original V4 links only. No verified shadow history.",
            "matched": "Research comparison for the same market, model, segment and season stage. Original tickets excluded.",
        }
    if inferred:
        data["note"] = "Week 8 transition uncertified. " + data["note"]
    template = (
        Path(__file__).resolve().parents[3] / "docs/betsheets/all-sports-inline.html"
    )
    html = template.read_text(encoding="utf-8-sig")
    if "comparisons" in payload:
        css = Path(__file__).with_name("comparison.css").read_text(encoding="utf-8-sig")
        html = html.replace("</style>", css + "</style>", 1)
    html = html.replace("sports-board", "ncaabb-" + revision[:16])
    if not any(x[11] is not None for x in rows):
        data["note"] = (
            "No model rows scored. Expand a matchup for the reason. " + data["note"]
        )
        html = html.replace(
            'View:["Positive EV","All rows"]', 'View:["All rows","Positive EV"]'
        )
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.with_suffix(".html").write_text(
        html.replace(
            "__PAYLOAD__", json.dumps(data, allow_nan=False).replace("<", r"\u003c")
        ),
        encoding="utf8",
    )
    with output.with_suffix(".positive.csv").open(
        "w", newline="", encoding="utf8"
    ) as fp:
        w = csv.writer(fp)
        w.writerow(payload["headers"] + payload.get("comparisonHeaders", []))
        if "comparisons" in payload:
            for row, extra in zip(rows, payload["comparisons"], strict=True):
                if row[11] is not None and row[11] > 0:
                    w.writerow(row + extra)
        else:
            w.writerows(payload["positiveSignals"])
    output.with_suffix(".json").write_text(
        json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf8"
    )


def apply_history(payload, history, config, report_start, board):
    """Use one passed history snapshot for every window, including a requested partial year.

    ``history["span"][2]`` is the verified tracked start (January 1, or the
    2026-09-19 / 2026-09-20 CT floor). A requested start never reaches before it,
    the four-week columns keep their own window (it may cross January 1), and the
    YTD column headers always name the start date actually applied.
    """
    from contextlib import closing
    from datetime import date, time

    from gambling.accounts.ncaabb_attribution import read, require_current
    from gambling.accounts.ncaabb_history import apply

    if history["span"][3] > min(stamp(x["start_time_utc"]) for x in board):
        raise ValueError("History cutoff after first tip")
    apply(payload, history)
    first, stop, year, end, _ = history["span"]
    start = year
    requested = None
    if report_start:
        requested = datetime.combine(date.fromisoformat(report_start), time.min, CT)
        start = max(year, requested)
    if start != year:
        cursor = start
        cfg = json.loads(Path(config).read_text(encoding="utf-8-sig"))
        with closing(read(cfg["accounts"])) as db:
            if require_current(db) != history["dq"]:
                raise ValueError("Account run changed")
            for a, b in db.execute(
                "select from_utc,to_utc from coverage_windows where covers=1 and status='COMPLETE' order by from_utc"
            ):
                if stamp(a) <= cursor:
                    cursor = max(cursor, stamp(b))
        if cursor < end or start >= end:
            raise ValueError("Requested reporting period not covered")
        for item in history["rows"]:
            item["year"] = bool(
                item["settled"] and start <= stamp(item["settled"]) <= end
            )
        selected = dict(history, rows=[r for r in history["rows"] if r["year"]])
        period = dict(
            headers=list(payload["headers"]),
            allContracts=[list(row) for row in payload["allContracts"]],
        )
        # ``selected`` keeps the verified tracked start in its span; only the
        # settlements on or after ``start`` are in its rows.
        apply(period, selected)
        for row, sub in zip(
            payload["allContracts"], period["allContracts"], strict=True
        ):
            row[28:30] = [sub[20], sub[25]]
        history["span"] = (first, stop, start, end, True)
    payload["headers"][28:30] = [
        f"YTD bets from {start.date()}",
        f"YTD P&L ($) from {start.date()}",
    ]
    if requested is not None:
        note = (
            f"YTD from {start.date()} CT by request. Calendar coverage reported separately."
            if requested >= year
            else f"YTD from {start.date()} CT: requested {report_start} is before the tracked start."
        )
        payload["provenance"].append(["Reporting start", note])
