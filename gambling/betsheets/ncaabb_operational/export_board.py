import argparse
import csv
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

from cash_cohorts import load
from delivery import apply_history, deliver, forecast_status, index, validate_board
from delivery import number as num


def read(p):
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


parser = argparse.ArgumentParser()
parser.add_argument("run_dir", type=Path)
parser.add_argument("--data-root", type=Path, required=True)
parser.add_argument("--previous", type=Path)
parser.add_argument("--output", type=Path, required=True)
parser.add_argument("--provenance", type=Path)
parser.add_argument("--payload-only", action="store_true")
parser.add_argument("--ncaabb-history", type=Path)
parser.add_argument("--legacy-cohorts", action="store_true")
parser.add_argument("--historical-export", action="store_true")
parser.add_argument("--history-start")
parser.add_argument(
    "--retrospective", type=Path, help="Private, pinned research comparison manifest"
)
args = parser.parse_args()
default_config = Path(__file__).resolve().parents[3] / "data/accounts/ncaabb.json"
if args.legacy_cohorts and (
    args.ncaabb_history or args.history_start or args.retrospective
):
    parser.error("Use a single cash source")
history_config = args.ncaabb_history or (
    default_config if not args.legacy_cohorts and default_config.is_file() else None
)
if not history_config and not args.legacy_cohorts:
    parser.error(
        "Missing NCAABB history configuration. For historical replay only use --legacy-cohorts."
    )
history = None


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


report_path = args.run_dir / "report.json"
report = json.loads(report_path.read_bytes())
if "hashes" not in report and not args.historical_export:
    raise ValueError("Unsealed legacy run requires explicit --historical-export")
if not args.payload_only and args.output.suffix.lower() != ".xlsx":
    parser.error("Specify an .xlsx output")

files = [
    "v5pred.csv",
    "board.csv",
    "v4.csv",
    "v5opp.csv",
    "receipts.json",
    "source_paste.txt",
    "source_reference.csv",
    "inputs.csv",
]
hashes = {
    name: digest(args.run_dir / name)
    for name in files
    if (args.run_dir / name).is_file()
}
if "hashes" in report and hashes != {
    k: v for k, v in report["hashes"].items() if k in files
}:
    raise ValueError("Scoring files changed since replay")
if "receipts.json" in hashes and "hashes" in report:
    sources = json.loads((args.run_dir / "receipts.json").read_bytes())["sources"]
    folder = args.run_dir / "sources"
    if sources != json.loads((folder / "manifest.json").read_bytes()):
        raise ValueError("Source manifest changed")
    for entry in sources:
        if (
            Path(entry["file"]).name != entry["file"]
            or digest(folder / entry["file"]) != entry["sha256"]
        ):
            raise ValueError("Archived source changed")
board = read(args.run_dir / "board.csv")
if "source_paste.txt" in hashes:
    from bovada_paste import parse
    from delivery import MATCH_FIELDS

    quotes = parse((args.run_dir / "source_paste.txt").read_text(encoding="utf-8-sig"))
    for g, q in zip(board, quotes, strict=True):
        if any(num(g[k]) != num(q[k]) for k in MATCH_FIELDS) or any(
            g[k] != q[k] for k in ("away_team", "home_team")
        ):
            raise ValueError("Mismatch with archived paste")
        if not g.get("tip_source"):
            g["tip_source"] = (
                "Pasted"
                if q["tip_local"]
                else "ESPN schedule reference"
                if g.get("espn_game_id")
                else "Schedule reference"
            )

validate_board(board)
if history_config:
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    from gambling.accounts.ncaabb_history import refresh

    history = refresh(history_config)


def predictions(name, *fields):
    path = args.run_dir / name
    return index(read(path), "game_id", "market", *fields) if path.exists() else {}


v4 = predictions("v4.csv")
v5 = predictions("v5opp.csv", "side")
prev = (
    index(read(args.previous), "Game ID", "Market", "Side", "Model")
    if args.previous
    else {}
)
lookup = None if history else load(args.data_root)
manifest = (
    {"as_of_date": str(history["span"][3].date())}
    if history
    else json.loads((args.data_root / "cash_manifest.json").read_text())
)
context = json.loads(args.provenance.read_text()) if args.provenance else {}
forecast_dates = sorted({g["provider_date"] for g in board if g.get("provider_date")})


def profit(o):
    return o / 100 if o > 0 else -100 / o


headers = [
    "Tip CT",
    "Matchup",
    "Market",
    "Side",
    "Bet",
    "Line",
    "Odds",
    "Model",
    "Original tier",
    "Conditional P(win)",
    "Push P",
    "EV",
    "EV basis",
    "Full Kelly",
    "Adjusted Kelly",
    "Status",
    "New vs previous",
    "Structural segment",
    "T-Rank EV",
    "Cash attribution level",
    "Historical bets",
    "Historical stake ($)",
    "Historical P&L per bet ($)",
    "Historical ROI",
    "Game ID",
    "Historical cash P&L ($)",
]
rows = []
baseline = []
positives = []
for g in board:
    for m, sd, ls, od in [
        (
            "Spread",
            ["Away", "Home"],
            ["away_spread", "home_spread"],
            ["spread_away_odds", "spread_home_odds"],
        ),
        (
            "Moneyline",
            ["Away", "Home"],
            [None, None],
            ["away_moneyline", "home_moneyline"],
        ),
        (
            "Total",
            ["Over", "Under"],
            ["total_line", "total_line"],
            ["over_odds", "under_odds"],
        ),
    ]:
        s = v4.get((g["game_id"], m))
        if s and (
            s["away_team"] != g["away_team"]
            or s["home_team"] != g["home_team"]
            or s["game_date"] != g["game_date"]
            or any(num(s[k]) != num(g[k]) for k in ("away_spread", "total_line"))
        ):
            raise ValueError("V4 identity or line mismatch")
        for i, side in enumerate(sd):
            line = num(g[ls[i]]) if ls[i] else None
            o = num(g[od[i]])
            team = g["away_team" if i == 0 else "home_team"]
            bet = (
                (team + (" ML" if m == "Moneyline" else f" {line:+g}"))
                if m != "Total"
                else f"{side} {line:g}"
            )
            tr = None
            if m == "Moneyline" and o is not None:
                p = (
                    num(g["trank_away" if i == 0 else "trank_home"])
                    if forecast_status(g).startswith("Pre-tip")
                    else None
                )
                tr = p * profit(o) - (1 - p) if p is not None else None
                baseline.append(
                    [
                        g["tip"],
                        team,
                        o,
                        p,
                        tr,
                        g["provider_date"],
                        g["provider_forecast"],
                    ]
                )
            for model in ["V4", "V5"]:
                tier = seg = p = push = ev = full = adj = None
                basis = None
                if o is None:
                    status = "NOT OFFERED"
                elif g["block_reason"]:
                    status = "BLOCKED - " + g["block_reason"]
                elif model == "V4" and s is None:
                    status = "UNSCORED - missing adapter row"
                elif model == "V5" and (g["game_id"], m, side) not in v5:
                    status = "UNSCORED - missing adapter row"
                elif model == "V4":
                    if side != s["selected_side"]:
                        status = "NOT EVALUATED BY MODEL"
                    else:
                        tier = s["tier"]
                        seg = s["full_segment"]
                        p = num(s["selected_probability"])
                        push = num(s["estimated_push_probability"])
                        ev = num(s["expected_unit_net_at_quote"])
                        full = num(s["full_kelly"])
                        adj = num(s["final_recommended_kelly"])
                        basis = "Refund-adjusted"
                        status = "RESEARCH ONLY - quote timing unverified"
                        if (
                            num(s["quoted_odds"]) != o
                            or abs(ev - (1 - push) * (p * profit(o) - (1 - p))) >= 1e-9
                        ):
                            raise ValueError("V4 price/EV mismatch")
                else:
                    a = v5[g["game_id"], m, side]
                    tier = a["shadow_research_tier"]
                    seg = a["matched_side_segment_ids"]
                    p = num(a["shadow_p"])
                    decisive_ev = num(a["shadow_ev"])
                    full = num(a["shadow_full_kelly"])
                    push = (
                        num(s["estimated_push_probability"])
                        if m != "Moneyline" and line is not None and line % 1 == 0 and s
                        else (
                            None
                            if m != "Moneyline" and line is not None and line % 1 == 0
                            else 0
                        )
                    )
                    ev = (
                        decisive_ev * (1 - push)
                        if decisive_ev is not None and push is not None
                        else None
                    )
                    basis = (
                        "Refund-adjusted"
                        if push is not None
                        else "Push estimate unavailable"
                    )
                    status = (
                        "RESEARCH ONLY - shadow"
                        if ev is not None
                        else "UNSCORED - push estimate missing"
                    )
                    if a["game_date"] != g["game_date"] or num(a["offered_odds"]) != o:
                        raise ValueError("V5 price mismatch")
                    if (
                        ev is not None
                        and abs(ev - (1 - push) * (p * profit(o) - (1 - p))) >= 1e-9
                    ):
                        raise ValueError("V5 EV mismatch")
                new = (
                    (
                        "Existing positive"
                        if (g["game_id"], m, side, model) in prev
                        else ("New positive" if args.previous else "No previous sheet")
                    )
                    if ev is not None and ev > 0
                    else None
                )
                l, r = (
                    lookup(
                        {
                            "Market": m,
                            "Model": model,
                            "Side": side,
                            "Original tier": tier,
                            "Exact structural segment": seg,
                        }
                    )
                    if ev is not None and lookup
                    else ("Unavailable", None)
                )
                if r:
                    n = int(r["bets"])
                    cash = int(r["pnl_cents"]) / 100
                    stake = int(r["risk_cents"]) / 100
                    h = [l, n, stake, cash / n, cash / stake if stake else None, cash]
                else:
                    h = [l, None, None, None, None, None]
                row = (
                    [
                        g["tip"],
                        g["away_team"] + " / " + g["home_team"],
                        m,
                        side,
                        bet,
                        line,
                        o,
                        model,
                        tier,
                        p,
                        push,
                        ev,
                        basis,
                        full,
                        adj,
                        status,
                        new,
                        seg,
                        tr,
                    ]
                    + h[:-1]
                    + [g["game_id"], h[-1]]
                )
                rows.append(row)
                if ev is not None and ev > 0:
                    positives.append(row)
assert len(rows) == len(board) * 12
assert len({(r[1], r[2], r[3], r[7]) for r in rows}) == len(rows)
assert all(r[11] > 0 for r in positives)

provenance = [
    [
        "Quote",
        "User pasted board; quote timing unverified; no live availability asserted",
    ],
    [
        "Model",
        "Recovered frozen V4 production candidate and V5 prospective research shadow; prior feature snapshot retained",
    ],
    [
        "Cash",
        "Bovada settled ledger through "
        + manifest["as_of_date"]
        + "; exact or labeled fallback cohort, not additive",
    ],
    [
        "Baseline",
        "T-Rank archived forecast captures: "
        + (", ".join(forecast_dates) or "unavailable")
        + "; moneyline only repriced",
    ],
    ["Kelly", "V4 recorded zero authorization; V5 adjusted Kelly unavailable"],
    ["Scope", "Twelve rows per matchup; missing prices and blocked inputs explicit"],
    [
        "Timing",
        "Tip CT from supplied board or reference; current game status not verified",
    ],
    ["Research", "No retraining, promotion or authorized wagers"],
]
for key, label in [
    ("rating_source", "Ratings"),
    ("count_source", "Game counts"),
    ("venue", "Venue"),
    ("season_week", "Week"),
    ("first_tip", "First tip"),
]:
    if context.get(key):
        provenance.append([label, str(context[key])])
payload = {
    "boardDate": board[0]["game_date"],
    "status": "RESEARCH ONLY",
    "cashAsOf": manifest["as_of_date"],
    "cashAttribution": "Labeled cohorts; market-only when exact attribution unavailable",
    "modelSources": context,
    "headers": headers,
    "positiveSignals": positives,
    "allContracts": rows,
    "baseline": baseline,
    "provenance": provenance,
}
payload["inputHashes"] = hashes
payload["runMode"] = report.get("mode", "Historical export • legacy input checks only")
payload["provenance"].append(["Run mode", payload["runMode"]])
if "receipts.json" in hashes:
    audit = json.loads((args.run_dir / "receipts.json").read_bytes())
    payload["sources"] = audit["sources"]
    payload["provenance"].append(
        ["Schedule intake", audit["mode"] + " at " + audit["cutoff"]]
    )
if history:
    start = args.history_start
    if start is None:
        # Shared tracked-cash rule (docs/betsheets/tracked-cash.md), verified against the
        # account coverage windows. An interior gap never yields a guessed start: the
        # YTD columns stay blank (history's own complete flag) and the reason is printed.
        from gambling.betsheets.ncaabb.verified_cash import TrackedCoverageError, tracked_start

        try:
            start = tracked_start(history, history_config).date().isoformat()
        except TrackedCoverageError as exc:
            print("Tracked YTD withheld: " + str(exc), file=sys.stderr)
    apply_history(payload, history, history_config, start, board)
    if args.retrospective:
        from comparison_input import attach

        attach(payload, history, args.retrospective, history_config)
deliver(payload, board, args.output, history, prev)
if not args.payload_only:
    subprocess.run(
        [
            os.environ.get("NODE_BINARY", "node"),
            str(Path(__file__).with_name("build_workbook.mjs")),
            str(args.output.with_suffix(".json")),
            str(args.output),
        ],
        check=True,
    )
paths = [args.output.with_suffix(ext) for ext in (".json", ".positive.csv", ".html")]
if not args.payload_only:
    paths.append(args.output)
args.output.with_suffix(".manifest.json").write_text(
    json.dumps(
        dict(revision=payload["revision"], files={p.name: digest(p) for p in paths}),
        indent=2,
    )
)
print(
    f"Exported {len(rows)} rows and {len(payload['positiveSignals'])} positive signals. Revision {payload['revision']}"
)
