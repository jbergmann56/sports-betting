"""Research-only refresh for the December 2026 R13 bowl cohort."""

import csv
import json
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from ...bovada import fetch_board, replay_run
from ...bovada.capture import load_attempts
from ...bovada.parse import SIDES
from ...bovada.transport import feed_events
from ...config import PACKAGE_ROOT
from ..ncaafb_daily import render_ledger, write_views
from .bowl_cash import account_report, apply_links
from .bowl_inputs import (
    BOARD_SHA,
    CENTRAL,
    FIRST_BOARD,
    FREEZE,
    code,
    extend_bracket,
    feature_schedule,
    postseason,
    save,
    scoreboards,
    stamp,
)
from .bowl_report import report as write_analysis
from .bowl_report import spplus_view
from .bowl_spplus import capture, compare
from .bowl_tracking import prior_rows, track
from .r13_bridge import ARCHIVE_SHA, sha, verified_members

ARCHIVE = PACKAGE_ROOT / ".local_archive/NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip"
SCOPE = "R13_2026_BOWL_RESEARCH_V1"


def write_csv(path, rows, columns=None):
    with path.open("x", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, columns or list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def decision(event, schedule, targets, at):
    """Require the same two schools on the same CT date and both clocks pregame."""
    start = event["start_utc"]
    if not event["physical_game"] or event["live"] or not start or stamp(start) <= at:
        return "EXCLUDED_STARTED_OR_SPECIAL", None
    a, h = code(event["away"] or ""), code(event["home"] or "")
    if (a, h) not in targets:
        return "OUTSIDE_REFERENCE_BOARD", None
    day = stamp(start).astimezone(CENTRAL).date()
    matches = [
        g
        for g in schedule
        if stamp(g["start"]).astimezone(CENTRAL).date() == day and {a, h} == {g["away"], g["home"]}
    ]
    if len(matches) != 1:
        pending = any(
            stamp(g["start"]).astimezone(CENTRAL).date() == day
            and None in (g["away"], g["home"])
            and {a, h} & {g["away"], g["home"]}
            for g in schedule
        )
        return ("PENDING_PLAYOFF_OPPONENT" if pending else "SCHEDULE_UNRESOLVED"), None
    (game,) = matches
    if game["state"] != "pre" or stamp(game["start"]) <= at:
        return "EXCLUDED_STARTED_OR_FINAL", game
    if game["status"] != "STATUS_SCHEDULED":
        return "SCHEDULE_UNRESOLVED", game
    return "CONFIRMED", game


def cohort(reference, events, schedule, targets, at):
    """Account for all original matchups, including those missing from today's book."""
    current = {
        (code(e["away"]), code(e["home"])): e
        for e in events
        if e["physical_game"] and e["away"] and e["home"]
    }
    for ref in reference:
        e = current.get((code(ref["away"]), code(ref["home"])))
        state, game = decision(e or ref, schedule, targets, at)
        yield dict(
            reference_id=ref["event_id"],
            matchup=ref["description"],
            event_id=e["event_id"] if e else None,
            listing="LISTED" if e else "NOT_LISTED",
            matchup_status=state,
            espn_id=game["espn_id"] if game else None,
        )


def prepare(events, schedule, targets, at, notes):
    board, links, audit = [], {}, []
    for e in events:
        state, game = decision(e, schedule, targets, at)
        prov = e.get("provenance") or {}
        key = (prov.get("attempt_id"), e["event_id"])
        info = dict(
            event_id=e["event_id"],
            start_utc=e["start_utc"],
            description=e["description"],
            matchup_status=state,
            espn_id=game["espn_id"] if game else None,
            espn_start=game["start"] if game else None,
            book_notes=notes.get(key),
        )
        audit.append(info)
        if state.startswith("EXCLUDED"):
            continue
        away, home = e["away"] or "Unknown away", e["home"] or "Unknown home"
        tip = stamp(e["start_utc"]).astimezone(CENTRAL).strftime("%Y-%m-%d %H:%M CT")
        ref = targets.get((code(away), code(home)))
        q = {(x["market"], x["side"]): x for x in e["quotes"]}
        if len(e["quotes"]) != 6 or set(q) != {(m, s) for m in SIDES for s in SIDES[m]}:
            raise ValueError("Incomplete normalized board")
        asof = stamp(prov["snapshot_as_of_utc"])
        received = stamp(prov["received_utc"])
        if not asof <= received <= at or not prov.get("url") or key not in notes:
            raise ValueError("Quote receipt or chronology mismatch")
        if (at - asof).total_seconds() > 900:
            raise ValueError("Stale Bovada capture")
        blocked = {} if state == "CONFIRMED" else dict.fromkeys(SIDES, state)
        for market, pair in SIDES.items():
            first, second = (q[market, side] for side in pair)
            for x in (first, second):
                if x["quote_status"] == "OFFERED_PREGAME" and not all(
                    x.get(k) for k in ("market_id", "outcome_id", "price_id", "odds_american")
                ):
                    blocked[market] = "INCOMPLETE_QUOTE_ID"
            if market == "Moneyline":
                continue
            one, two = first["line"], second["line"]
            if one is None or two is None or one != (-two if market == "Spread" else two):
                blocked.setdefault(market, "MISSING_OR_INCONSISTENT_PAIR")

        def value(market, side, field="odds_american"):
            x = q[market, side]
            if market not in blocked and x["quote_status"] == "OFFERED_PREGAME":
                return x[field]
            return None

        identity = (tip, away + " @ " + home)
        if identity in links:
            raise ValueError("Duplicate bookmaker matchup")
        links[identity] = (info, prov, q, blocked)
        board.append(
            dict(
                sport="NCAAFB",
                tip=tip,
                away=away,
                home=home,
                period="Full Game",
                reference_id=ref,
                source=prov["url"],
                away_line=value("Spread", "Away", "line"),
                away_spread_odds=value("Spread", "Away"),
                home_spread_odds=value("Spread", "Home"),
                away_ml=value("Moneyline", "Away"),
                home_ml=value("Moneyline", "Home"),
                total=value("Total", "Over", "line"),
                over_odds=value("Total", "Over"),
                under_odds=value("Total", "Under"),
            )
        )
    return board, links, audit


def enrich(row, links, scored_at):
    info, prov, quotes, blocked = links[row["tip"], row["matchup"]]
    market = row["market"]
    quote = quotes[market, row["side"]]
    reason = blocked.get(market)
    if quote["quote_status"] != "OFFERED_PREGAME":
        reason = quote["quote_status"]
    if reason:
        if row["ev"] is not None or row["conditional_ev"] is not None:
            raise ValueError("Unexpected forecast on blocked market")
        row.update(line=quote["line"], odds=quote["odds_american"], tier="Unscored", status=reason)
    elif (row["line"], row["odds"]) != (quote["line"], quote["odds_american"]):
        raise ValueError("Frozen output differs from captured contract")
    if row["ev"] is not None:
        status = "SCORED_EV"
    elif row["conditional_ev"] is not None:
        status = "SCORED_CONDITIONAL_EV"
    elif row["tier"] == "Pass":
        status = "EVALUATED_NO_PROBABILITY"
    else:
        status = "UNSCORED"
    row.update(
        info,
        numeric_score_status=status,
        status_reason=row["status"],
        quote_id=quote["price_id"],
        market_id=quote["market_id"],
        outcome_id=quote["outcome_id"],
        quote_status=quote["quote_status"],
        source_attempt_id=prov["attempt_id"],
        quote_as_of_utc=prov["snapshot_as_of_utc"],
        received_utc=prov["received_utc"],
        score_utc=scored_at,
        scope=SCOPE,
        baseline_status="NO_VERIFIED_SPPLUS",
        cash_attribution_status="NO_VERIFIED_SEGMENT_LINK",
    )
    if row["p_win"] is not None:
        row["p_loss"] = 1 - row["p_win"] - row["p_push"]
    else:
        row["p_loss"] = None
    return row


def run_frozen(members, out, observed, freeze=FREEZE):
    """Run the R13 worker on out/model_input.csv + board_input.json. `freeze` defaults to this release's cutoff;
    reproduce passes the cutoff a stored run recorded."""
    with tempfile.TemporaryDirectory(prefix="bowls-r13-") as tmp:
        for name, data in members.items():
            dest = Path(tmp) / name
            dest.parent.mkdir(exist_ok=True, parents=True)
            dest.write_bytes(data)
        subprocess.run(
            [
                sys.executable,
                "-B",
                str(Path(__file__).with_name("bowl_worker.py").resolve()),
                tmp,
                str(out.resolve()),
                freeze,
                observed,
            ],
            cwd=tmp,
            check=True,
        )
    return json.loads((out / "frozen_output.json").read_bytes())["rows"]


def game_coverage(rows, *, expected_rows=10):
    """Count side/model rows separately from unique priced contracts."""
    groups = defaultdict(list)
    for row in rows:
        groups[row["event_id"]].append(row)
    for group in groups.values():
        r = group[0]
        if len(group) != expected_rows:
            raise ValueError("Incomplete model coverage for event " + r["event_id"])
        counts = Counter(x["numeric_score_status"] for x in group)
        offers = {(x["market"], x["side"]) for x in group if x["quote_status"] == "OFFERED_PREGAME"}
        reasons = sorted({x["status_reason"] for x in group if x["numeric_score_status"] == "UNSCORED"})
        yield {
            "Kickoff CT": r["tip"],
            "Matchup": r["matchup"],
            "Schedule": r["matchup_status"],
            "Sides offered": len(offers),
            "EV rows": counts["SCORED_EV"],
            "Conditional EV rows": counts["SCORED_CONDITIONAL_EV"],
            "Pass without P": counts["EVALUATED_NO_PROBABILITY"],
            "Unscored": counts["UNSCORED"],
            "Positive EV rows": sum(x["ev"] is not None and x["ev"] > 0 for x in group),
            "Unscored reason": " / ".join(reasons),
            "Bovada ID": r["event_id"],
        }


def refresh(paths, replay=None, *, combined=False):
    members = verified_members(ARCHIVE)
    now = datetime.now(timezone.utc)
    out = (
        paths.data_dir
        / "daily"
        / "NCAAFB"
        / now.astimezone(CENTRAL).date().isoformat()
        / (now.strftime("%Y%m%dT%H%M%SZ") + "_" + uuid4().hex[:8])
    )
    out.mkdir(parents=True)
    batches, observed = scoreboards(out, replay)
    reference = paths.captures / FIRST_BOARD / "board.json"
    ids, targets = feature_schedule(members, batches, reference, out)
    schedule = postseason(batches["bowls"], ids)
    save(out / "postseason.json", schedule)
    if replay:
        source = json.loads((replay / "run_receipt.json").read_bytes())
        if (
            source["scope"] != SCOPE
            or not re.fullmatch(r"\d{8}T\d{6}Z_[0-9a-f]{6}", source["capture"])
            or sha((replay / "sources.json").read_bytes()) != source["files"]["sources.json"]
        ):
            raise ValueError("Mismatched research run receipt")
        for filename in ("published_spplus.xlsx", "spplus_source.json"):
            item = replay / filename
            if (sha(item.read_bytes()) if item.exists() else None) != source["files"].get(filename):
                raise ValueError("Published forecast evidence mismatch")
        published = capture(out, replay)
        cap = replay_run(paths.captures / source["capture"])
        at = stamp(source["selection_utc"])
        if sha(cap.quotes_csv().encode()) != source["quotes_sha256"]:
            raise ValueError("Replayed quote hash mismatch")
    else:
        published = capture(out)
        cap = fetch_board(["NCAAFB"], paths.captures)
        at = datetime.now(timezone.utc)
    if stamp(observed) > at or cap.finished_utc > at:
        raise ValueError("Unsafe input chronology")
    if not cap.ok:
        if not replay:
            tracking, account = side_reports(paths, out, False, None, at, [], schedule)
            write_analysis(
                out,
                dict(selection_utc=at.isoformat(), capture=cap.run_id),
                schedule,
                [],
                tracking,
                account,
            )
            save(out / "blocked.json", dict(status="BLOCKED_CAPTURE", capture=cap.run_id))
        raise ValueError(f"Failed Bovada capture. See {out}")
    notes = {}
    for meta, body in load_attempts(cap.run_dir):
        if meta["outcome"] == "OK":
            for event in feed_events(json.loads(body)) or []:
                notes[meta["attempt_id"], str(event["id"])] = event.get("notes", "")
    events = cap.board()
    extension = extend_bracket(events, schedule, targets, out)
    board, links, audit = prepare(events, schedule, targets, at, notes)
    write_csv(
        out / "cohort.csv",
        list(cohort(json.loads(reference.read_bytes()), events, schedule, targets, at)),
    )
    save(out / "board_input.json", board)
    save(out / "event_audit.json", audit)
    if not board:
        tracking, account = side_reports(
            paths, out, replay, source if replay else None, at, [], schedule
        )
        write_analysis(
            out, dict(selection_utc=at.isoformat(), capture=cap.run_id), schedule, [], tracking, account
        )
        summary = dict(
            status="RESULTS_ONLY",
            # The 8 a.m. review still needs the sealed final scoreboard on an empty slate.
            mode="REPLAY" if replay else "RESEARCH_REFRESH",
            score_utc=datetime.now(timezone.utc).isoformat(),
            scope=SCOPE,
            production="NO",
            capture=cap.run_id,
            selection_utc=at.isoformat(),
            quotes_sha256=sha(cap.quotes_csv().encode()),
            files={p.name: sha(p.read_bytes()) for p in out.iterdir() if p.is_file()},
        )
        save(out / "run_receipt.json", summary)
        return dict(status=summary["status"], output=str(out))
    frozen = run_frozen(members, out, observed)
    if replay:
        for name in ("model_input.csv", "features.csv", "board_input.json", "frozen_output.json"):
            if sha((out / name).read_bytes()) != source["files"][name]:
                raise ValueError(f"Replay divergence in {name}")
    scored = datetime.now(timezone.utc).isoformat()
    rows = [enrich(r, links, scored) for r in frozen]
    if not replay and any(
        stamp(r["start_utc"]) <= stamp(scored)
        or (r["espn_start"] and stamp(r["espn_start"]) <= stamp(scored))
        for r in rows
    ):
        raise ValueError("Kickoff during refresh. Run again for remaining games.")
    rows.sort(key=lambda r: (r["start_utc"], r["event_id"], r["market"], r["side"], r["model_version"]))
    rows = compare(rows, published)
    tracking, account = side_reports(paths, out, replay, source if replay else None, at, rows, schedule)
    apply_links(rows, account)
    return publish(
        out,
        replay,
        cap,
        at,
        scored,
        observed,
        rows,
        tracking,
        account,
        schedule,
        extension,
        audit,
        board,
        combined=combined,
    )


def side_reports(paths, out, replay, source, at, rows, schedule):
    if replay:
        reports = {}
        for name in ("tracking.json", "account_summary.json"):
            if name in source["files"]:
                content = (replay / name).read_bytes()
                if sha(content) != source["files"][name]:
                    raise ValueError("Invalid report checksum")
                reports[name] = json.loads(content)
        tracking = reports.get("tracking.json", {})
        account = reports.get("account_summary.json", {})
    else:
        history = list(prior_rows(out.parent.parent, at))
        tracking = track(out.parent.parent, at, rows, schedule, history)
        account = account_report(paths.data_dir / "accounts/accounts.sqlite", history)
    save(out / "tracking.json", tracking)
    save(out / "account_summary.json", account)
    for report in ("changes", "paper_settlements", "paper_performance"):
        if tracking.get(report):
            write_csv(out / (report + ".csv"), tracking[report])
    return tracking, account


def publish(
    out, replay, cap, at, scored, observed, rows, tracking, account, schedule, extension, audit, board,
    *, combined=False,
):
    # Keep the sealed history ledger and scoreboard at their original paths.
    views = out / "original_r13" if combined else out
    if combined:
        views.mkdir()
    write_csv(out / "all.csv", rows)
    coverage = list(game_coverage(rows))
    write_csv(views / "coverage.csv", coverage)
    positive = [r for r in rows if r["ev"] is not None and r["ev"] > 0]
    write_csv(views / "positive_ev.csv", positive, list(rows[0]))
    counts = Counter(r["numeric_score_status"] for r in rows)
    summary = dict(
        scope=SCOPE,
        production="NO",
        mode="REPLAY" if replay else "RESEARCH_REFRESH",
        capture=cap.run_id,
        selection_utc=at.isoformat(),
        score_utc=scored,
        feature_basis="Retrospective regular season extrapolation to postseason",
        first_quote_utc=min(r["quote_as_of_utc"] for r in rows),
        last_quote_utc=max(r["quote_as_of_utc"] for r in rows),
        scheduled_games=sum(i["matchup_status"] == "CONFIRMED" for i in audit),
        listed_events=len(board),
        model_rows=len(rows),
        positive_rows=len(positive),
        playoffs_added=extension,
        previous_score=tracking.get("previous_score_utc"),
        price_or_line_moves=len(
            {
                (r["event_id"], r["market"], r["side"])
                for r in tracking.get("changes", [])
                if r["change"] in ("LINE", "PRICE")
            }
        ),
        new_positive=sum(r["signal"] == "NEW_POSITIVE" for r in tracking.get("changes", [])),
        spplus_games=len(
            {r["event_id"] for r in rows if r["published_spplus_status"] == "NORMALIZED_UNVERIFIED"}
        ),
        settled_paper_rows=len(tracking.get("paper_settlements", [])),
        cash_status=account.get("status"),
        cash_through=account.get("as_of"),
        **counts,
    )
    chat, export, presentation = render_ledger(out / "all.csv")
    export["game_coverage"] = coverage
    export["reports"] = {
        "SP+ unverified": list(spplus_view(rows)),
        "Changes": [
            r for r in tracking.get("changes", []) if r["change"] != "UNCHANGED" or r["signal"]
        ],
        "Paper results": tracking.get("paper_settlements"),
        "Paper performance": tracking.get("paper_performance"),
        "Account only": account.get("summary"),
    }
    if chat["eligible_records"] != len(positive) or len(rows) != len(export["rows"]):
        raise ValueError("Presentation parity failed")
    write_views(views, chat, export, summary | presentation, True)
    write_analysis(views, summary, schedule, rows, tracking, account)
    receipt = dict(
        summary,
        archive_sha256=ARCHIVE_SHA,
        reference_sha256=BOARD_SHA,
        implementation={
            name: sha(Path(__file__).with_name(name).read_bytes())
            for name in (
                "bowl_inputs.py",
                "bowl_worker.py",
                "bowls.py",
                "bowl_spplus.py",
                "bowl_cash.py",
                "bowl_tracking.py",
                "bowl_report.py",
            )
        },
        feature_cutoff=FREEZE,
        observed=observed,
        quotes_sha256=sha(cap.quotes_csv().encode()),
        files={p.relative_to(out).as_posix(): sha(p.read_bytes())
               for p in out.rglob("*") if p.is_file()},
    )
    save(out / "run_receipt.json", receipt)
    return dict(summary, output=str(out))
