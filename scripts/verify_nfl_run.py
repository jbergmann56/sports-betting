"""Read-only NFL run verification. Run from the repository with python -m scripts.verify_nfl_run."""
import argparse
import csv
import hashlib
import json
import sqlite3
from collections import Counter
from contextlib import closing
from itertools import product
from datetime import datetime, timezone
from gambling.scoring.sheet import Authority
from gambling.pipeline.nfl_v1 import qualification
from pathlib import Path

from gambling.core.quotes import SIDES
from gambling.pipeline.nfl import SHEET_RELEASES
from gambling.pipeline.nfl_archive import reproduce_nfl_run
from gambling.pipeline.run_archive import verify


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def key(row):
    return row["quote_id"], row["model_release_id"]


def number(x):
    return None if x in ("", None) else float(x)


def eligible_basis(r):
    if r["model_status"] == "SCORED":
        return r.get("probability_basis") != "CONDITIONAL_DECISIVE"
    line = number(r["line"])
    return (r["model_status"] == "CONDITIONAL_SCORED" and r["market"] in ("Spread", "Total")
            and r.get("probability_basis") == "CONDITIONAL_DECISIVE"
            and line is not None and line.is_integer())


def check_rows(quotes, rows, games=None):
    """Check prices and the Cartesian product, including excluded model rows."""
    sides = {(market, side) for market, choices in SIDES.items() for side in choices}
    events = {q["event_id"] for q in quotes}
    require(events and (games is None or len(events) == games), "unexpected game count")
    expected = Counter((e, m, s) for e in events for m, s in sides)
    require(Counter((q["event_id"], q["market"], q["side"]) for q in quotes) == expected,
            "missing or duplicate main-market side")
    require(Counter(map(key, rows)) == Counter(product([q["quote_id"] for q in quotes], SHEET_RELEASES)),
            "wrong release or quote population")
    lookup = {q["quote_id"]: q for q in quotes}
    require(len(lookup) == len(quotes), "duplicate quote ID")
    for r in rows:
        q = lookup[r["quote_id"]]
        if r["status"] == "PRODUCTION_QUALIFIED":
            require(r["release_role"] == "CHAMPION" and str(r.get("release_scoring_authority")).lower() == "true"
                    and str(r.get("release_wager_authorized")).lower() == "true" and r.get("action_class") == "QUALIFIED"
                    and eligible_basis(r) and r.get("quote_status") == "OFFERED_PREGAME", ("unauthorized", key(r)))
        for field in ("event_id", "market", "side", "quote_as_of_utc"):
            require(q[field] == r[field], (key(r), field))
        if "quote_status" in q:
            require(q["quote_status"] == r["quote_status"], ("offer status", key(r)))
        for field in ("line", "american_odds"):
            require(number(q[field]) == number(r[field]), (key(r), field))
        if r["model_status"] in ("BLOCKED", "UNSCORED"):
            require(r["status_reason"] and not any(r[k] for k in
                    ("p_win", "p_win_given_decisive", "ev", "full_kelly", "adjusted_kelly")), key(r))
    return dict(games=len(events), sides=len(quotes), rows=len(rows),
                roles=Counter(r["release_role"] for r in rows), statuses=Counter(r["status"] for r in rows))


def verify_authority(rows, v1, authority, started):
    """Use the registry history effective at each quote, never the latest role."""
    by_key = {key(r): r for r in v1}
    for r in rows:
        stamp = r["quote_as_of_utc"]
        if stamp:
            require(datetime.fromisoformat(stamp.replace("Z", "+00:00")) <= started, "future quote")
        if r["market"] == "Moneyline":
            require(r["status"] != "PRODUCTION_QUALIFIED", "v4 lacks an unconditional tie model")
        a = authority.at(r["model_release_id"], stamp) if stamp else None
        flags = (a.role, str(a.scoring_authority), str(a.wagering_authorized)) if a else ("", "", "")
        require(flags == (r["release_role"], r["release_scoring_authority"].capitalize(), r["release_wager_authorized"].capitalize()),
                ("registry mismatch", key(r)))
        if r["quote_status"] != "OFFERED_PREGAME" or not r["american_odds"]:
            expected = "QUOTE_NOT_OFFERED"
        elif r["model_status"] in ("UNSCORED", "BLOCKED", "NOT_EVALUATED_BY_MODEL"):
            expected = r["model_status"]
        elif r["action_class"] == "QUALIFIED":
            allowed = (a and a.role == "CHAMPION" and a.scoring_authority and a.wagering_authorized
                       and r["market"] != "Moneyline" and eligible_basis(r))
            expected = "PRODUCTION_QUALIFIED" if allowed else "QUALIFIED_NOT_WAGER_AUTHORIZED"
        else:
            expected = r["action_class"] or "EVALUATED_NO_ACTION"
        require(r["status"] == expected, ("classification", key(r)))
        view = by_key[key(r)]
        for field in ("status", "action_class", "model_status", "release_role", "release_scoring_authority",
                      "release_wager_authorized", "original_tier", "model_action", "ev", "full_kelly", "adjusted_kelly"):
            if field in ("release_scoring_authority", "release_wager_authorized"):
                require(r[field].lower() == view[field].lower(), (key(r), field))
            elif field in ("ev", "full_kelly", "adjusted_kelly"):
                require(number(r[field]) == number(view[field]), (key(r), field))
            else:
                require(r[field] == view[field], (key(r), field))
        require(view["nfl_qualification"] == qualification(r), ("qualification", key(r)))


def verify_pins(folder, pins):
    expected = {"betsheet_v1.csv", "manifest.json", "inputs/board.json", "inputs/board_capture.csv",
                "inputs/board_raw.csv", "inputs/games_snapshot.csv", "inputs/nfelo_games.csv"}
    require(Counter(name for name, _ in pins) == Counter(expected), "incomplete scheduled input pins")
    for name, checksum in pins:
        require(digest(folder / name) == checksum, "scheduled pin hash mismatch " + name)


def verify_model_only_pins(folder, pins):
    """The model-only pins must be exactly the model-only view rebuilt from the sealed run folder."""
    from gambling.modeldata.nfl_exchange import build_view
    view = {name: hashlib.sha256(data).hexdigest() for name, data in build_view(folder)["files"].items()}
    require(Counter(name for name, _ in pins) == Counter(view.keys()), "incomplete model-only pins")
    for name, checksum in pins:
        require(view[name] == checksum, "model-only pin hash mismatch " + name)


def verify_certification(replay, has_previous):
    previous = replay["previous"]
    if has_previous:
        previous_ok = previous["status"] == "EXACT" and previous.get("previous_run") is not None
    else:  # first run of a week: no context file (older runs), or a context naming no previous sheet
        previous_ok = (previous["status"] == "NO_PREVIOUS_RUN_CONTEXT" or
                       (previous["status"] == "EXACT" and previous.get("previous_run") is None))
    require(replay["certification"]["status"] == "CERTIFIED" and
            replay["semantic"]["status"] == replay["v1_model_only"]["status"] == "EXACT" and
            replay["views"]["status"] == "CONSERVED" and previous_ok,
            "scheduled semantic replay not certified")


def verify_saved(folder, data, games=None, *, strict_scheduled=False):
    from gambling.core.quotes import from_capture_csv
    inputs = folder / "inputs"
    require(verify(folder)["status"] == "INTACT", "archive seal")
    m = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    quotes = [dict(event_id=q.event_id, market=q.market, side=q.side, quote_id=q.quote_id,
                   line=q.line, american_odds=q.american_odds, quote_status=q.quote_status, quote_as_of_utc=q.quote_as_of_utc)
              for q in from_capture_csv(inputs / "board_capture.csv", sport="NFL")]
    rows = read(folder / "betsheet.csv")
    result = check_rows(quotes, rows, games)
    v1 = read(folder / "betsheet_v1.csv")
    check_rows(quotes, v1, games)
    require(Counter(map(key, read(folder / "betsheet_v1_positive_ev.csv"))) ==
            Counter(key(r) for r in rows if float(r["ev"] or 0) > 0), "positive filter")
    run_key = f"NFL:{m['slate_date']}:{m['run_id']}"
    legacy_pin = f"NFL_LIVE_{m['run_id']}_{m['slate_date']}"
    model_only_pin = f"NFL_LIVE_MO_{m['run_id']}_{m['slate_date']}"
    with closing(sqlite3.connect((data.resolve() / "gambling.sqlite").as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("BEGIN")
        if m["pipeline"] in ("gambling.pipeline.nfl/4", "gambling.pipeline.nfl/5"):
            verify_authority(rows, v1, Authority.from_connection(db), datetime.fromisoformat(m["started_utc"]))
        stored = db.execute("SELECT betsheet_sha256,capture_sha256 FROM pipeline_runs WHERE run_key=?",
                            (run_key,)).fetchone()
        require(stored == (digest(folder / "betsheet.csv"), m["inputs"]["capture_quotes_csv"]["sha256"]),
                "SQLite hashes")
        dbrows = [json.loads(j) for j, in db.execute("SELECT row_json FROM pipeline_sheet_rows WHERE run_key=?",
                                                     (run_key,))]
        require(sorted(dbrows, key=key) == sorted(rows, key=key), "SQLite row mismatch")
        # Runs are pinned either as the full run (NFL_LIVE_<run>_<week>, earlier runtimes) or, since the C23
        # model-only exchange, as the model-only view (NFL_LIVE_MO_<run>_<week>); exactly one must exist.
        named = [p for p in (model_only_pin, legacy_pin)
                 if db.execute("SELECT 1 FROM md_run_releases WHERE run_id=? LIMIT 1", (p,)).fetchone()]
        require(len(named) == 1, "model release pins")
        pin = named[0]
        require({r for r, in db.execute("SELECT release_id FROM md_run_releases WHERE run_id=?", (pin,))}
                == set(SHEET_RELEASES), "model release pins")
        pinned = db.execute("SELECT stage_path,source_sha256 FROM md_run_inputs WHERE run_id=?", (pin,)).fetchall()
        require(len(pinned) > 0, "missing input pins")
        if pin == model_only_pin:
            verify_model_only_pins(folder, pinned)
        elif strict_scheduled:
            verify_pins(folder, pinned)
    replay = reproduce_nfl_run(folder)
    require(replay["result"] == "REPRODUCED", replay)
    if strict_scheduled:
        verify_certification(replay, bool(m.get("previous_run")))
    return dict(**result, run=run_key, pipeline=m["pipeline"], pin=pin, pins=len(pinned), sha256=stored[0],
                commit=m.get("code_commit"), dirty=m.get("code_uncommitted_changes"),
                source=m["inputs"]["board"]["source_kind"], replay=replay["result"])


def write_overlay(folder, data, output):
    """Refresh only ticket and cash columns of an immutable v4 snapshot."""
    from gambling.pipeline import nfl_view
    folder, output = folder.resolve(), output.resolve()
    require(not output.is_relative_to(folder) and not output.is_relative_to((data / "daily").resolve()),
            "overlay destination must be outside archives")
    report = verify_saved(folder, data)
    require(report["pipeline"] in ("gambling.pipeline.nfl/4", "gambling.pipeline.nfl/5"), "overlay requires v4 or v5")
    cutoff = datetime.now(timezone.utc).isoformat()
    accounts = nfl_view.linked_accounts(data / "accounts/accounts.sqlite", cutoff)
    require(accounts, "no reconciled link run")
    html = (folder / "betsheet_interactive.html").read_text(encoding="utf-8")
    payload, _ = json.JSONDecoder().raw_decode(html.split("const data=", 1)[1])
    source = read(folder / "betsheet_v1.csv")
    lookup = {(r["contract_id"], r["model_release_id"]): r for r in source}
    require(len(lookup) == len(payload["rows"]) == len(source), "overlay population")
    from gambling.accounts.sheet_links import signal_links
    from gambling.pipeline.nfl_v1 import bet_status, load_nfl_tickets
    acc = data / "accounts/accounts.sqlite"
    current = (signal_links(acc) or {}) if acc.is_file() else {}
    spans = [hi for _, hi in current.get("spans") or []]
    contract_status = (dict(nfl_tickets=load_nfl_tickets(acc, current["link_run_id"]),
                            nfl_tickets_cutoff=max(spans) if spans else None)
                       if current and not current.get("blocked") else None)
    for row in payload["rows"]:
        r = lookup.pop((row["Contract"], row["Model"]))
        require(report["run"] == f"NFL:2026-W{int(r['nfl_week']):02d}:{r['run_id']}"
                and payload["run"] == r["run_id"], "overlay run identity")
        nfl_view.apply_links(r, accounts)
        if contract_status is not None and "nfl_cash_4w_status" in r:     # nfl/5: per-contract status
            r["nfl_bet_status"] = bet_status(contract_status, r)
        row.update({"Bet status": r["nfl_bet_status"], "Bets": r["cash_n_bets"],
                    "Segment P&L / bet": r["cash_pnl_per_bet"]})
    payload["links"] = (f"{accounts['link_run_id']} | retrospective | import "
                        f"{accounts['accounts_run_id']} | checked {cutoff}")
    template = Path(nfl_view.__file__).with_name("nfl_view.html").read_text(encoding="utf-8")
    with output.open("x", encoding="utf-8") as f:
        f.write(template.replace("__PAYLOAD__", json.dumps(payload, allow_nan=False).replace("<", "\\u003c")))
    return dict(**report, overlay=str(output), sha256_overlay=digest(output), checked=cutoff,
                link_run_id=accounts["link_run_id"], accounts_run_id=accounts["accounts_run_id"])


def latest_run(data):
    """Newest sealed NFL run folder (data/daily/NFL/<week>/<YYYYMMDDTHHMMSSZ>/run_archive.json)."""
    runs = sorted((p.parent for p in (Path(data) / "daily/NFL").glob("*-W*/*Z/run_archive.json")),
                  key=lambda p: p.name)
    if not runs:
        raise SystemExit("no sealed NFL run found")
    return runs[-1]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", help="run folder; omit with --latest")
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--latest", action="store_true", help="verify the newest sealed NFL run under <data>/daily/NFL")
    parser.add_argument("--games", type=int)
    parser.add_argument("--overlay", type=Path, help="New retrospective HTML outside the archive")
    args = parser.parse_args()
    if args.latest:
        if args.folder:
            parser.error("use either a folder or --latest")
        args.folder = latest_run(args.data)
    elif not args.folder:
        parser.error("pass a run folder or --latest")
    if args.overlay and args.games is not None:
        parser.error("use --games separately from --overlay")
    print(json.dumps(write_overlay(args.folder, args.data, args.overlay) if args.overlay else
                     verify_saved(args.folder, args.data, args.games), indent=2))
