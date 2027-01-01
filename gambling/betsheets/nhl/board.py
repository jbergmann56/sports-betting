"""One verified NHL V11 delivery for every view (decision 2026-12-26-nhl-betsheet-parity, docs/sports/nhl.md).

``project(rows, ...)`` turns the run's full V11 ledger (``betsheet_v1.csv``, every contract exactly as scored) into
one projection. The master workbook, the eight-column inline board (``docs/betsheets/all-sports-inline.md``) and the
receipt all consume that projection. Nothing here scores, refits, re-tiers or authorizes.

Presentation and authority are separate. Each row keeps its original V11 model name, source role, full tier, scoring
status, authorized stake ($0, CHALLENGER release) and diagnostic Kelly. It also gets a display role:

* Regular season from Week 8 (slates on or after 2026-12-20): Week 8 Structural is the comparison Champion, Day-0 is
  a Challenger, and V15 Conditional Count is a totals-only Challenger.
* Weeks 1-7: Day-0 first.
* Grand Salami rows are always Research.

An issued board is never rewritten. ``publish`` writes ``board/<revision>/`` with ``inline.json``,
``nhl_inline.html`` and ``receipt.json``. The receipt holds:

* SHA-256 of the ledger, master CSV/XLSX, quotes, state snapshot, release archive and external specs;
* the renderer commit;
* the account import and link run IDs with the cash cutoff.

A refresh (for example after a new account link run) adds a new revision. ``load_verified(run_dir)`` re-hashes the
newest revision against its receipt and the run's files before anything is shown.
"""
from __future__ import annotations

import csv
import hashlib
import json
import subprocess
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Optional
from zoneinfo import ZoneInfo

CT = ZoneInfo("America/Chicago")
WEEK8_START = date(2026, 12, 20)          # NHL regular-season Week 8 (owner decision, PR #189)
REGULAR_SEASON = (date(2026, 9, 29), date(2027, 4, 10))
TEMPLATE = Path(__file__).resolve().parents[3] / "docs" / "betsheets" / "all-sports-inline.html"
LEDGER = "betsheet_v1.csv"
BOARD_DIR = "board"
FORMAT = "nhl-board/1"
MARKET_NAMES = {"ML": "Moneyline", "PL": "Puck Line", "OU": "Total"}
KELLY_NOTE = "Adjusted Kelly not computed: no validated joint slate-level solver (NHL policy)"
# Labels match the ChatGPT chat view (scripts/research/nhl_sheet_parity.py) so role filters agree across clients.
DISPLAY = {   # model -> (display role, rank) from Week 8 onward
    "Week 8 Structural": ("Champion", 0),
    "Day-0 Champion": ("Challenger", 1),
    "V15 Conditional Count": ("Challenger", 2),
}
EARLY = {     # Weeks 1-7: Day-0 first
    "Day-0 Champion": ("Champion", 0),
    "Week 8 Structural": ("Challenger", 1),
    "V15 Conditional Count": ("Challenger", 2),
}
ROLE_NOTE = {"Week 8 Structural": "comparison lead from Week 8 (exact Legacy SegmentChampion research track)",
             "Day-0 Champion": "registered Day-0 champion, shown as comparison Challenger from Week 8",
             "V15 Conditional Count": "totals-only Challenger"}


def _f(v) -> Optional[float]:
    try:
        x = None if v in (None, "") else float(v)
    except (TypeError, ValueError):
        return None
    return x if x is None or x == x else None


def instant(utc: str) -> datetime:
    t = datetime.fromisoformat(str(utc).replace("Z", "+00:00"))
    if t.tzinfo is None:
        raise ValueError(f"start time without a timezone: {utc!r}")
    return t.astimezone(timezone.utc)


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def read_ledger(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def display_role(r: dict, slate_day: date) -> tuple[str, int]:
    if (r.get("market") or "").startswith("GS"):
        return "Research", 8
    late = slate_day >= WEEK8_START and REGULAR_SEASON[0] <= slate_day <= REGULAR_SEASON[1]
    table = DISPLAY if late else EARLY
    return table.get(r.get("model") or "", (r.get("role") or "Research", 5))


def contract(r: dict) -> str:
    """Model-independent contract (game, market, selection, line) used for agreement and movement."""
    return "|".join([r["game"], r["market"], r["selection"], r.get("line") or ""])


def _day(r: dict) -> str:
    return instant(r["start_utc"]).astimezone(CT).date().isoformat()


def _prev_key(r: dict) -> tuple:
    return (_day(r), r["model"], r["game"], r["market"], r["selection"])


def project(rows: list[dict], *, slate_date: str, previous: Optional[list[dict]] = None,
            actual: Optional[dict] = None, quote_time_utc: Optional[str] = None,
            context: Optional[dict] = None) -> list[dict]:
    """Every ledger row once, in start-instant order, with display role, agreement, movement and cash.

    ``previous`` is the earlier run's ledger (same slate) for NEW/EXISTING/CHANGED/REMOVED. Previous EV is shown
    only for the same model, game, market, side and handicap. Removed signals (positive before, not positive now)
    appear once with status REMOVED and no current EV."""
    from gambling.accounts import nhl_cash
    day = date.fromisoformat(slate_date)
    ctx = context or {}
    positive = {}
    for r in rows:
        if (_f(r.get("internal_ev")) or 0) > 0:
            positive.setdefault((r["game"], r["market"]), []).append(r)
    games = {(_day(r), r["game"]) for r in rows}          # same Central date and game only
    prev_rows = [p for p in previous or [] if (_day(p), p["game"]) in games]
    prev = {_prev_key(p): p for p in prev_rows}
    out = []

    def one(r: dict, *, removed: bool = False) -> dict:
        ev = None if removed else _f(r.get("internal_ev"))
        role, rank = display_role(r, day)
        same_market = [x for x in positive.get((r["game"], r["market"]), []) if x is not r] if not removed else []
        agree = sorted({x["model"] for x in same_market if contract(x) == contract(r)})
        oppose = sorted({f"{x['model']}: {x['selection']}" for x in same_market if x["selection"] != r["selection"]})
        p = prev.get(_prev_key(r))
        if removed:
            signal = "REMOVED"
        elif ev is None or ev <= 0:
            signal = "NOT SIGNAL"
        elif previous is None:
            signal = "NEW (no earlier run supplied)"
        elif p is None or (_f(p.get("internal_ev")) or 0) <= 0:
            signal = "NEW"
        else:
            same = (p.get("line") or "") == (r.get("line") or "") and str(p["american_odds"]) == str(r["american_odds"]) \
                and abs((_f(p.get("internal_ev")) or 0) - (ev or 0)) < 1e-12
            signal = "EXISTING" if same else "CHANGED"
        same_line = p is not None and (p.get("line") or "") == (r.get("line") or "")
        prev_odds = _f(p.get("american_odds")) if p else None
        prev_ev = _f(p.get("internal_ev")) if same_line else None
        if p is None:
            movement = "no earlier price"
        elif not same_line:
            movement = f"line moved {p.get('line') or '—'} → {r.get('line') or '—'}"
        else:
            odds_now = _f(r.get("american_odds"))
            movement = "no change" if prev_odds == odds_now else f"odds {prev_odds:+g} → {odds_now:+g}"
        cash = nhl_cash.cash_views(actual, r, quote_time_utc)
        bet = nhl_cash.bet_status(actual, r, quote_time_utc) if not removed else "—"
        start = instant(r["start_utc"])
        return {
            "start": start, "rank": rank, "row": r, "removed": removed,
            "display_role": role, "source_role": r.get("role"), "model": r["model"], "tier": r.get("tier"),
            "scoring_status": r.get("scoring_status"), "authorized_stake_usd": r.get("authorized_stake_usd"),
            "ev": ev, "p_win": _f(r.get("p_win")), "p_push": _f(r.get("p_push")),
            "full_kelly": None if removed else _f(r.get("full_kelly_diagnostic")),
            "puckcast_ev": None if removed else _f(r.get("puckcast_ev")),
            "momentum_ev": None if removed else _f(r.get("momentum_ev")),
            "agree": agree, "oppose": oppose, "signal": signal, "movement": movement,
            "prev_odds": prev_odds, "prev_ev": prev_ev, "cash": cash, "bet_status": bet,
            "contract": contract(r) + "|" + r["model"],
            "momentum_status": ctx.get("momentum_status"), "puckcast_status": ctx.get("puckcast_status"),
        }

    for r in rows:
        out.append(one(r))
    current_pos = {_prev_key(r) for r in rows if (_f(r.get("internal_ev")) or 0) > 0}
    for k, p in prev.items():
        if (_f(p.get("internal_ev")) or 0) > 0 and k not in current_pos:
            out.append(one(p, removed=True))
    out.sort(key=lambda x: (x["start"], x["row"]["game"], x["rank"], x["row"]["market"], x["row"]["selection"],
                            -(x["ev"] or -9)))
    return out


def _money(w: dict, label: str) -> Optional[dict]:
    n, pnl = w.get(label + "_bets"), w.get(label + "_pnl")
    return dict(bets=n, pnl=pnl) if n and pnl is not None else None


def _ct(t: datetime) -> str:
    c = t.astimezone(CT)
    return f"{c:%Y-%m-%d} {c.strftime('%I:%M %p').lstrip('0')} CT"


def inline_rows(projection: list[dict]) -> list[dict]:
    rows = []
    for x in projection:
        r = x["row"]
        # Puck-line selections already carry their handicap ("CGY +1.5"); totals and Grand Salami lines do not.
        line = f" {r['line']}" if r.get("line") and r["market"] in ("OU", "GS Total", "GS Spread") else ""
        bet = f"{r['selection']}{line} · {MARKET_NAMES.get(r['market'], r['market'])}"
        c, e = x["cash"]["cohort"], x["cash"]["exact"]
        details = [
            f"{x['model']} · source role {x['source_role']} · tier {x['tier']} · {x['scoring_status']}",
            f"Display role {x['display_role']}{' — ' + ROLE_NOTE[x['model']] if x['model'] in ROLE_NOTE else ''} "
            f"(presentation only; release NHL_V11_BETSHEET_AUTHORITY_20261128, "
            f"CHALLENGER, authorized ${x['authorized_stake_usd'] or 0})",
            f"P(win) {x['p_win'] if x['p_win'] is not None else '—'} · P(push) {x['p_push'] if x['p_push'] is not None else '—'}"
            f" · {KELLY_NOTE}",
            f"Agree: {', '.join(x['agree']) or 'none'} · Opposing: {', '.join(x['oppose']) or 'none'}",
            f"Previous odds {x['prev_odds'] if x['prev_odds'] is not None else '—'} · previous EV "
            f"{x['prev_ev'] if x['prev_ev'] is not None else '— (no same-handicap earlier price)'} · {x['movement']}",
            f"PuckCast EV {x['puckcast_ev'] if x['puckcast_ev'] is not None else '—'} ({x['puckcast_status'] or 'PuckCast status not recorded'})"
            f" · MomentumNHL EV {x['momentum_ev'] if x['momentum_ev'] is not None else '—'} "
            f"({x['momentum_status'] or 'MomentumNHL status not recorded'})",
            f"Cash {x['cash']['scope']}: 4W {c.get('4w_status')} · YTD {c.get('ytd_status')} · through "
            f"{c.get('cutoff_utc') or '—'} · import {c.get('import_id') or '—'} · link run {c.get('link_run_id') or '—'}",
        ]
        if e is not None:
            ex4, exy = _money(e, "4w"), _money(e, "ytd")
            details.append(f"Exact {r['selection']} {r.get('line')}: 4W {ex4 or e.get('4w_status')} · "
                           f"YTD {exy or e.get('ytd_status')}")
        rows.append(dict(
            utc=x["start"].isoformat().replace("+00:00", "Z"), time=_ct(x["start"]), game=r["game"],
            contract=x["contract"], bet=bet, market=MARKET_NAMES.get(r["market"], r["market"]),
            odds=_f(r.get("american_odds")), model=x["model"], tier=x["tier"], ev=x["ev"], external=x["puckcast_ev"],
            full=x["full_kelly"], adjusted=None, diagnostic=True, role=x["display_role"],
            status="Research" if x["display_role"] == "Research" else "Challenger (not wager-authorized)",
            signal=x["signal"], movement=x["movement"], betStatus=x["bet_status"],
            four=_money(c, "4w"), year=_money(c, "ytd"), details=details))
    return rows


def inline_payload(projection: list[dict], *, slate_date: str, run_id: str) -> dict:
    rows = inline_rows(projection)
    return dict(title=f"NHL · {slate_date}",
                subtitle=f"Central time · American odds · V11 run {run_id} · CHALLENGER release, $0 authorized",
                benchmark="PuckCast", rows=rows, showRole=True,
                comparisonFilter=any(r["external"] is not None for r in rows),
                note="* Diagnostic Kelly (Adjusted Kelly not computed). Display roles are presentation only; original "
                     "V11 roles, tiers and authorization are in each row's details. Cash: settled, reconciled original "
                     "pre-bet links from sealed NHL runs, tracked from 2026-09-19 Central; — = no verified sample.")


def render(payload: dict, *, root_id: str, template: Path = TEMPLATE) -> str:
    html = Path(template).read_text(encoding="utf-8-sig")
    if html.count("__PAYLOAD__") != 1 or "sports-board" not in html:
        raise ValueError("shared inline template changed: expected one __PAYLOAD__ and the sports-board root id")
    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":"), allow_nan=False).replace("<", "\\u003c")
    return html.replace("sports-board", root_id).replace("__PAYLOAD__", data)


def renderer_commit() -> dict:
    root = Path(__file__).resolve().parents[3]
    try:
        head = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True,
                              timeout=20).stdout.strip() or None
        dirty = bool(subprocess.run(["git", "-C", str(root), "status", "--porcelain", "--untracked-files=no"],
                                    capture_output=True, text=True, timeout=20).stdout.strip())
    except (OSError, subprocess.SubprocessError):
        head, dirty = None, None
    return {"commit": head, "dirty": dirty}


def _inputs(out: Path) -> dict:
    """Hashes of what the run scored from, where the run kept them (absent files are recorded as None)."""
    run_dir = out.parents[1] if out.name == "scored" and out.parent.name == "capture" else None
    files = {
        "quotes": out / "paste_intake" / "board.json",
        "grand_salami_spec": out / "paste_intake" / "gs.json",
        "state_snapshot": out / "native" / "state_snapshot" / "nhl.sqlite",
        "actual_snapshot": out / "native" / "state_snapshot" / "actual.sqlite",
        "daily_receipt": out / "native" / "daily_receipt.json",
    }
    if run_dir is not None:
        files.update(official_schedule=run_dir / "schedule" / "schedule.json",
                     puckcast_spec=run_dir / "puckcast_spec.json", momentum_spec=run_dir / "momentum_spec.json",
                     morning_receipt=run_dir / "morning_receipt.json")
    hashes = {k: (sha(p) if p.is_file() else None) for k, p in files.items()}
    release = None
    try:
        daily = json.loads(files["daily_receipt"].read_text(encoding="utf-8"))
        release = {k: daily.get(k) for k in ("frozen_assets_verified", "quote_status", "source", "status")}
    except (OSError, ValueError):
        pass
    return {"hashes": hashes, "daily": release}


def _context(out: Path, rows: list[dict]) -> dict:
    run_dir = out.parents[1] if out.name == "scored" and out.parent.name == "capture" else None
    momentum = puckcast = None
    if run_dir is not None:
        try:
            steps = json.loads((run_dir / "morning_receipt.json").read_text(encoding="utf-8")).get("steps", {})
            base = steps.get("baselines") or {}
            momentum, puckcast = base.get("MomentumNHL"), base.get("PuckCast")
        except (OSError, ValueError, AttributeError):
            pass
    if any(_f(r.get("momentum_ev")) is not None for r in rows):
        momentum = momentum or "captured"
    if any(_f(r.get("puckcast_ev")) is not None for r in rows):
        puckcast = puckcast or "captured (pregame moneyline only)"
    return {"momentum_status": momentum or "MomentumNHL not supplied for this run",
            "puckcast_status": puckcast or "PuckCast not supplied for this run"}


def publish(out: Path, *, slate_date: str, previous: Optional[list[dict]] = None, previous_dir=None,
            actual: Optional[dict] = None, quote_time_utc: Optional[str] = None) -> dict:
    """Write a new board revision for a scored folder from its sealed ``betsheet_v1.csv``. Returns the receipt.
    Never overwrites a revision. ``previous`` is the earlier run's ledger (``previous_dir`` is only recorded)."""
    out = Path(out)
    ledger = out / LEDGER
    rows = read_ledger(ledger)
    if previous is None and previous_dir and (Path(previous_dir) / LEDGER).is_file():
        previous = read_ledger(Path(previous_dir) / LEDGER)
    ctx = _context(out, rows)
    proj = project(rows, slate_date=slate_date, previous=previous, actual=actual, quote_time_utc=quote_time_utc,
                   context=ctx)
    run_id = out.parents[1].name if out.name == "scored" and out.parent.name == "capture" else out.name
    payload = inline_payload(proj, slate_date=slate_date, run_id=run_id)
    data = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    ledger_sha = sha(ledger)
    revision = hashlib.sha256((ledger_sha + "\n" + data).encode()).hexdigest()[:16]
    root_id = "nhl-" + revision
    target = out / BOARD_DIR / revision
    if target.exists():                       # identical content already issued: reuse, never rewrite
        return json.loads((target / "receipt.json").read_text(encoding="utf-8"))
    tmp = out / BOARD_DIR / f".{revision}.tmp"
    tmp.mkdir(parents=True, exist_ok=False)
    (tmp / "inline.json").write_text(data + "\n", encoding="utf-8")
    (tmp / "nhl_inline.html").write_text(render(payload, root_id=root_id), encoding="utf-8")
    sl = (actual or {}).get("sheet_links") or {}
    products = {n: (sha(out / n) if (out / n).is_file() else None)
                for n in (LEDGER, "master_betsheet_pos_ev.csv", "master_betsheet_pos_ev.xlsx", "display_view.json")}
    counts = {"ledger_rows": len(rows), "board_rows": len(payload["rows"]),
              "positive": sum(1 for x in proj if (x["ev"] or 0) > 0),
              "removed": sum(1 for x in proj if x["removed"]),
              "display_roles": {k: sum(1 for x in proj if x["display_role"] == k)
                                for k in sorted({x["display_role"] for x in proj})}}
    receipt = {
        "format": FORMAT, "run_id": run_id, "slate_date": slate_date, "revision": revision, "root_id": root_id,
        "created_utc": datetime.now(timezone.utc).isoformat(), "ledger_sha256": ledger_sha, "products": products,
        "files": {"inline.json": sha(tmp / "inline.json"), "nhl_inline.html": sha(tmp / "nhl_inline.html")},
        "inputs": _inputs(out), "renderer": renderer_commit(), "counts": counts, "context": ctx,
        "previous_run": str(previous_dir) if previous_dir else None,
        "accounts": {"import_id": sl.get("accounts_run_id"), "link_run_id": sl.get("link_run_id"),
                     "blocked": sl.get("blocked"),
                     "cutoff_utc": max((hi for _, hi in sl.get("spans") or []), default=None)},
        "authority": "NHL_V11_BETSHEET_AUTHORITY_20261128 (CHALLENGER, $0); display roles are presentation only",
    }
    (tmp / "receipt.json").write_text(json.dumps(receipt, indent=2, default=str) + "\n", encoding="utf-8")
    tmp.rename(target)
    return receipt


def verify(revision_dir: Path) -> dict:
    """Re-hash one revision and the run files it names. ``{"status": "VERIFIED"|"FAILED", "problems": [...]}``."""
    d = Path(revision_dir)
    out = d.parents[1]
    problems = []
    try:
        receipt = json.loads((d / "receipt.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return {"status": "FAILED", "problems": [f"receipt unreadable: {exc}"]}
    for name, digest in receipt["files"].items():
        if not (d / name).is_file() or sha(d / name) != digest:
            problems.append(f"{name} changed")
    if not (out / LEDGER).is_file() or sha(out / LEDGER) != receipt["ledger_sha256"]:
        problems.append("ledger changed")
    for name, digest in receipt["products"].items():
        if digest is not None and (not (out / name).is_file() or sha(out / name) != digest):
            problems.append(f"{name} changed")
    try:
        payload = json.loads((d / "inline.json").read_text(encoding="utf-8"))
        utc = [r["utc"] for r in payload["rows"]]
        if utc != sorted(utc, key=lambda u: instant(u)):
            problems.append("rows not in start order")
        if len(payload["rows"]) != receipt["counts"]["board_rows"]:
            problems.append("row count differs from receipt")
    except (OSError, ValueError, KeyError) as exc:
        problems.append(f"inline.json unreadable: {exc}")
    return {"status": "FAILED" if problems else "VERIFIED", "problems": problems, "receipt": receipt}


def load_verified(out: Path) -> dict:
    """Newest verified revision of a scored folder; raises when none verifies (show the failure, not a board)."""
    base = Path(out) / BOARD_DIR
    revs = sorted((p for p in base.glob("*") if p.is_dir() and not p.name.startswith(".")),
                  key=lambda p: json.loads((p / "receipt.json").read_text(encoding="utf-8"))["created_utc"]
                  if (p / "receipt.json").is_file() else "", reverse=True) if base.is_dir() else []
    failures = []
    for p in revs:
        v = verify(p)
        if v["status"] == "VERIFIED":
            return dict(v, path=str(p))
        failures.append({p.name: v["problems"]})
    raise ValueError(f"no verified NHL board in {out}: {failures or 'none issued'}")
