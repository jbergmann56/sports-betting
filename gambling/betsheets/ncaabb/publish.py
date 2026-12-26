"""NCAABB shared publish step: one common ledger, the master sheet and the eight-column inline board.

``publish`` is the single entry point the daily pipeline and the Phase 4 translation both call, so the
operational betsheet and the research betsheet use the same rows, the same master-sheet writer and the same
shared template (``docs/betsheets/all-sports-inline.html``, spec ``all-sports-inline.md``).

What it writes into ``run_dir``:
  * ``ledger.json``  -- every input row, unmodified apart from JSON safety (NaN/inf -> null), in input order.
                        Blocked, unscored and non-positive rows stay; nothing is rescored or re-tiered here.
  * ``inline.html``  -- the shared template, byte-for-byte, with the root id swapped for a scoped stable id and
                        ``__PAYLOAD__`` replaced by compact JSON (``<`` escaped). One record per original signal;
                        the template opens on Positive EV and "All rows" shows the rest.
  * the master sheet via ``master_sheet.write`` (CSV/XLSX/notes), called with ``payload_only`` passed through.

Nothing here scores, authorizes, or invents values. A missing field is a dash or null with its own detail line.
Cash windows come only from the exact row keys ``four_bets``/``four_pnl``/``year_bets``/``year_pnl`` (verified
original tickets). Research or retrospective numbers appear as labeled text in the expanded details and, when a
reviewed comparison packet is present (row field ``comparison_cash``), as the template's optional History views:
"Verified original" is always first/default, "Similar tickets" and "Retrospective segment" are labeled research
views. They never replace, feed or add to the original cash windows or the master sheet.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Optional

from gambling.betsheets.ncaabb import master_sheet

DASH = "—"
TEMPLATE = Path(__file__).resolve().parents[3] / "docs/betsheets/all-sports-inline.html"
TRACKED_START = "2026-09-19"  # docs/betsheets/tracked-cash.md: Central date; nothing earlier is allowed
BENCHMARK = "T-Rank"
SEALED = "run_archive.json"
DEFAULT_SUBTITLE = "Central time · American odds · original signals"
VIEW_DEFAULT, VIEW_NO_SCORES_FIRST = 'View:["Positive EV","All rows"]', 'View:["All rows","Positive EV"]'
COMPARISON_CSS = Path(__file__).resolve().parents[1] / "ncaabb_operational" / "comparison.css"
CASH_VIEWS = {"Verified original": "verified", "Similar tickets": "similar", "Retrospective segment": "matched"}
CASH_NOTES = {
    "verified": "Verified original V4 tickets only, from the reconciled account ledger. No verified shadow history.",
    "similar": "Optional research view, not original cash: same model, market, side and line or price sign across "
               "season stages, including historical boards with unverified times. Never add to other views.",
    "matched": "Optional research view, not original cash: same market, model, segment and season stage with "
               "original tickets excluded. Never add to other views.",
}
NO_SCORES_NOTE = "No model rows scored. Expand a matchup for the reason. "

# The exact extras keys a row may carry; anything else is ignored for cash/benchmark purposes.
EXTRAS = ("external_ev", "four_bets", "four_pnl", "year_bets", "year_pnl", "cash_as_of", "cash_start",
          "history_note", "comparison_note")
STATUS_LABELS = {
    "PRODUCTION_QUALIFIED": "Production qualified",
    "QUALIFIED_NOT_WAGER_AUTHORIZED": "Qualified, not wager-authorized",
    "RESEARCH_POSITIVE_EV": "Research positive EV",
    "RESEARCH_ONLY": "Research only",
    "LEAN": "Lean", "PASS": "Pass", "EVALUATED_NO_ACTION": "Evaluated, no action",
    "NOT_EVALUATED_BY_MODEL": "Not evaluated by model", "UNSCORED": "Unscored", "BLOCKED": "Blocked",
    "QUOTE_NOT_OFFERED": "Quote not offered",
}
SIGNAL_LABELS = {"NEW": "New", "NO_PREVIOUS_SHEET": "No previous sheet", "UNCHANGED": "Unchanged",
                 "PRICE_CHANGED": "Changed", "LINE_CHANGED": "Changed", "STATUS_CHANGED": "Changed",
                 "REMOVED": "Removed"}
MOVEMENT_LABELS = {"NEW": "No previous signal", "NO_PREVIOUS_SHEET": "No previous signal", "UNCHANGED": "Unchanged",
                   "PRICE_CHANGED": "Price", "LINE_CHANGED": "Line", "STATUS_CHANGED": "Status",
                   "NO_PREVIOUS_POSITIVE_ROW": "No previous signal"}
ROLE_LABELS = {"CHAMPION": "Champion", "CHALLENGER": "Challenger", "SHADOW": "Shadow", "RESEARCH": "Research"}
PRIOR_KEYS = {"line": ("prior_line", "previous_line", "prev_line"),
              "odds": ("prior_odds", "previous_odds", "prev_odds", "prior_american_odds"),
              "ev": ("prior_ev", "previous_ev", "prev_ev"),
              "bet": ("prior_bet", "previous_bet"),
              "status": ("prior_status", "previous_status", "prev_status")}


# --------------------------------------------------------------------------------------------- small helpers
def _blank(v: Any) -> bool:
    return v is None or (isinstance(v, str) and not v.strip()) or (isinstance(v, float) and not math.isfinite(v))


def _f(v: Any) -> Optional[float]:
    if _blank(v) or isinstance(v, bool):
        return None
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def _i(v: Any) -> Optional[int]:
    x = _f(v)
    return int(x) if x is not None and x == int(x) else None


def _s(v: Any) -> str:
    return DASH if _blank(v) else str(v).strip()


def _first(r: dict, keys: tuple) -> Any:
    for k in keys:
        if not _blank(r.get(k)):
            return r[k]
    return None


def _num(x: float) -> Any:
    return int(x) if x == int(x) else x


def _pct(x: Optional[float], signed: bool = False) -> str:
    return DASH if x is None else (f"{x:+.2%}" if signed else f"{x:.2%}")


def _truthy(v: Any) -> Optional[bool]:
    if isinstance(v, bool):
        return v
    if _blank(v):
        return None
    t = str(v).strip().lower()
    return True if t in ("true", "1", "yes") else False if t in ("false", "0", "no") else None


def _utc(v: Any) -> Optional[datetime]:
    if _blank(v):
        return None
    try:
        d = datetime.fromisoformat(str(v).strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def _time_ct(r: dict) -> str:
    """Central start text from the one shared rule (``master_sheet.start_ct``): same value as the master sheet."""
    return master_sheet.start_ct(r) or DASH


def _model_name(r: dict) -> str:
    rid = r.get("model_release_id")
    m = re.search(r"(?:^|_)(V\d+)(?:_|$)", str(rid or ""))
    return m.group(1) if m else _s(rid)


def _role(r: dict) -> str:
    raw = _first(r, ("release_role", "recorded_role", "model_role"))
    if raw is None:
        return DASH
    key = str(raw).strip().upper()
    return ROLE_LABELS.get(key, str(raw).strip().title())


def _status(r: dict) -> str:
    raw = _first(r, ("status", "model_status"))
    return DASH if raw is None else STATUS_LABELS.get(str(raw).strip().upper(), str(raw).strip())


def _line_text(r: dict) -> str:
    """Signed spread line, plain total line; a moneyline has no line (a stray 0 is never shown)."""
    market = str(r.get("market") or "").strip().lower()
    line = _f(r.get("line"))
    if line is None or market == "moneyline":
        return ""
    return f"{line:+g}" if market == "spread" else f"{line:g}"


def _bet(r: dict) -> str:
    sel = _s(r.get("selection"))
    line = _line_text(r)
    return sel if not line or sel.endswith(line) else f"{sel} {line}"


def _contract(r: dict) -> str:
    """One contract per event, market, selection and line, shared by every model row on it."""
    return json.dumps([r.get("event_id") or "", r.get("market") or "", r.get("selection") or "",
                       "" if _blank(r.get("line")) else str(r["line"]).strip()])


def _cash(window: Optional[tuple]) -> Optional[dict]:
    """Template cash cell from a ``master_sheet.verified_cash`` window (``(bets, pnl)`` or None)."""
    return None if window is None else {"bets": window[0], "pnl": window[1]}


def _safe(v: Any) -> Any:
    """JSON-safe copy: NaN/inf -> null, dates -> ISO text, unknown objects -> text; keys and values preserved."""
    if isinstance(v, float):
        return v if math.isfinite(v) else None
    if isinstance(v, (str, int, bool)) or v is None:
        return v
    if isinstance(v, dict):
        return {str(k): _safe(x) for k, x in v.items()}
    if isinstance(v, (list, tuple, set)):
        return [_safe(x) for x in (sorted(v, key=str) if isinstance(v, set) else v)]
    if isinstance(v, (datetime, date)):
        return v.isoformat()
    return str(v)


def _compact(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False).replace("<", "\\u003c")


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


# --------------------------------------------------------------------------------------------- row -> record
def _movement(r: dict) -> str:
    line, odds = _f(r.get("line")), _f(r.get("american_odds"))
    p_line, p_odds = _f(_first(r, PRIOR_KEYS["line"])), _f(_first(r, PRIOR_KEYS["odds"]))
    if p_line is not None or p_odds is not None:
        if p_line is not None and line is not None and p_line != line:
            return "Line"
        if p_odds is not None and p_odds != odds:  # a prior price that is no longer quoted is a price change
            return "Price"
        return "Unchanged"
    prior_status = _first(r, PRIOR_KEYS["status"])
    if prior_status is not None and str(prior_status).strip().upper() in MOVEMENT_LABELS:
        return MOVEMENT_LABELS[str(prior_status).strip().upper()]  # previous sheet supplied, no matching row
    raw = r.get("new_vs_previous")
    return MOVEMENT_LABELS.get(str(raw).strip().upper(), DASH) if not _blank(raw) else DASH


def _signal(r: dict) -> str:
    raw = _first(r, ("signal_status", "new_vs_previous"))
    return DASH if raw is None else SIGNAL_LABELS.get(str(raw).strip().upper(), str(raw).strip())


def _probability_line(r: dict) -> str:
    """Same probabilities as the master sheet. A conditional row shows P(win | decisive) and only the push/loss
    the row itself carries; a loss is never derived for it and a push is never assumed 0."""
    basis, p_win, p_push, p_loss = master_sheet.probabilities(r)
    status = f" · push status {_s(r.get('push_probability_status'))}"
    if basis is not None and basis.startswith("CONDITIONAL"):
        return (f"Probability (conditional on a decisive result): win given decisive {_pct(p_win)} · push "
                f"{_pct(p_push)} · loss {_pct(p_loss)} (not derived)" + status)
    cond = _f(r.get("p_win_given_decisive"))
    return (f"Probability: win {_pct(p_win)} · push {_pct(p_push)} · loss {_pct(p_loss)}"
            + (f" · win given decisive {_pct(cond)}" if cond is not None else "") + status)


def _details(r: dict, ev: Optional[float], external: Optional[float], four: Optional[dict], year: Optional[dict],
             cash: dict) -> list[str]:
    year_note = cash["year_note"]
    authorized, scoring = _truthy(r.get("release_wager_authorized")), _truthy(r.get("release_scoring_authority"))
    perm = {True: "recorded True", False: "recorded False", None: "not recorded"}
    d: list[str] = [
        f"Model release {_s(r.get('model_release_id'))} · role {_s(_first(r, ('release_role', 'recorded_role', 'model_role')))}"
        f" · original tier {_s(r.get('original_tier'))} (frozen, unchanged)",
        f"Status {_s(r.get('status'))} · model status {_s(r.get('model_status'))} · action {_s(r.get('model_action'))}"
        f" · reason {_s(r.get('status_reason'))}",
        f"Permissions: release wager authorization {perm[authorized]} · scoring authority {perm[scoring]}"
        " · display only, not a wager authorization",
        "Qualification (recorded row status, role shown separately): " + master_sheet.qualification(r),
        _probability_line(r),
        f"Model EV {_pct(ev, True)} · basis {_s(r.get('ev_basis'))}",
        f"Kelly basis: Full {_pct(_f(r.get('full_kelly')))} per {_s(r.get('ev_basis'))} EV · Adjusted "
        f"{_pct(_f(r.get('adjusted_kelly')))} method {_s(r.get('adjusted_kelly_method'))} · certification "
        f"{_s(r.get('adjusted_kelly_certification'))}"
        + (f" · null reason {r['adjusted_kelly_null_reason']}" if not _blank(r.get("adjusted_kelly_null_reason")) else "")
        + " · as supplied by the release, shrinkage not re-applied",
        f"Quote {_s(r.get('quote_id'))} · {_s(r.get('bookmaker'))} · as of {_s(r.get('quote_as_of_utc'))} UTC"
        f" · {_s(r.get('quote_status'))} · freshness {_s(r.get('quote_freshness'))}",
        f"Score as of {_s(r.get('score_as_of_utc'))} UTC · start {_s(r.get('start_time_utc'))} UTC"
        f" · start source {_s(_first(r, ('start_time_source', 'tip_time_source')))}",
        f"Provenance: event {_s(r.get('event_id'))} · source {_s(r.get('source_kind'))} · run {_s(r.get('run_id'))}"
        f" · board sha256 {_s(r.get('board_sha256'))}",
        "Structural segment: " + _s(_first(r, ("structural_segment", "segment", "original_segment", "v4_segment"))),
    ]
    prior = {k: _first(r, v) for k, v in PRIOR_KEYS.items()}
    d.append("Previous " + " · ".join(f"{k} {_s(v)}" for k, v in prior.items())
             + f" · signal {_s(r.get('new_vs_previous'))}")
    shadow = sorted(k for k in r if k.lower().startswith(("v5_shadow", "shadow_")) and not _blank(r[k]))
    if shadow:
        d.append("V5 shadow (research only): " + " · ".join(f"{k}={r[k]}" for k in shadow))
    if not _blank(r.get("week_gate_note")):
        d.append(str(r["week_gate_note"]))
    if not _blank(r.get("trank_forecast_status")) and str(r.get("market") or "").lower() == "moneyline":
        d.append(f"{BENCHMARK} forecast status: {r['trank_forecast_status']}")
    d.append(f"{BENCHMARK} EV {_pct(external, True)}" + ("" if external is not None else " (no comparable sourced value)"))
    as_of, start = cash["as_of"], cash["start"]
    d.append(f"Original cash: 4W {_cash_text(four)} · tracked YTD {_cash_text(year)} · through "
             f"{as_of.isoformat() if as_of else DASH} · from {start.isoformat() if start else DASH} CT")
    if year_note:
        d.append(year_note)
    if not _blank(r.get("history_note")):
        d.append("History: " + str(r["history_note"]))
    manual = master_sheet.manual_history(r)
    if manual:
        d.append(manual)
    if not _blank(r.get("comparison_note")):
        d.append("Research comparison (not original cash, do not sum): " + str(r["comparison_note"]))
    return d


def _cash_text(c: Optional[dict]) -> str:
    return DASH if c is None else f"{c['bets']} bets / {c['pnl']:+,.2f} USD"


def _comparison_views(r: dict, verified: list) -> dict:
    """Template ``History`` views for one row: ``[four, year]`` per view, each a cash object or None.

    ``verified`` is the row's original-cash pair. Research windows come only from the row's structured
    ``comparison_cash`` packet, are re-checked with the shared cash rule and are never merged into ``verified``.
    """
    packet = r.get("comparison_cash")
    packet = packet if isinstance(packet, dict) else {}

    def pair(name: str) -> list:
        side = packet.get(name)
        side = side if isinstance(side, dict) else {}
        out = []
        for window in ("four", "year"):
            w = side.get(window)
            out.append(_cash(master_sheet.cash_window(w.get("bets"), w.get("pnl"))) if isinstance(w, dict) else None)
        return out

    return {"verified": verified, "matched": pair("matched"), "similar": pair("similar")}


def record(r: dict, views: bool = False) -> dict:
    """One shared-template record for one original signal row (nothing dropped, nothing invented).

    ``views`` adds the three History view pairs the template needs on every row when it offers the selector."""
    ev, external = _f(r.get("ev")), _f(r.get("external_ev"))
    full, adjusted = _f(r.get("full_kelly")), _f(r.get("adjusted_kelly"))
    cash = master_sheet.verified_cash(r)
    four, year = _cash(cash["four"]), _cash(cash["year"])
    certified = str(r.get("adjusted_kelly_certification") or "").strip().upper() == "PORTFOLIO_CERTIFIED"
    conditional = str(r.get("ev_basis") or "").upper().startswith("CONDITIONAL")
    diagnostic = full is not None and (conditional or (adjusted is not None and not certified))
    odds = _f(r.get("american_odds"))
    extra = _comparison_views(r, [four, year]) if views else {}
    return {
        "utc": None if _blank(r.get("start_time_utc")) else str(r["start_time_utc"]).strip(),
        "time": _time_ct(r),
        "game": f"{_s(r.get('away'))} @ {_s(r.get('home'))}",
        "contract": _contract(r),
        "bet": _bet(r), "market": _s(r.get("market")),
        "odds": None if odds is None else _num(odds),
        "model": _model_name(r), "tier": _s(r.get("original_tier")),
        "ev": ev, "external": external, "full": full, "adjusted": adjusted, "diagnostic": diagnostic,
        "role": _role(r), "status": _status(r), "signal": _signal(r), "movement": _movement(r),
        "betStatus": _s(r.get("bet_status")),
        "four": four, "year": year,
        "details": _details(r, ev, external, four, year, cash),
        "comparison": ("Positive " + BENCHMARK) if external is not None and external > 0
        else ("Other " + BENCHMARK) if external is not None else "Unavailable",
        **extra,
    }


def _sort_key(rec: dict):
    d = _utc(rec["utc"])
    return (d is None, d or datetime.max.replace(tzinfo=timezone.utc), rec["game"], rec["market"], rec["bet"],
            rec["model"], -(rec["ev"] if rec["ev"] is not None else -1e9))


# --------------------------------------------------------------------------------------------- publishing
def build_payload(rows: list[dict], *, subtitle: str = "") -> dict:
    packet = any(isinstance(r.get("comparison_cash"), dict) for r in rows)  # reviewed comparison packet present
    records = sorted((record(r, packet) for r in rows), key=_sort_key)
    dates = sorted({x["time"].split(" ")[0] for x in records if x["time"] != DASH})
    checked = [master_sheet.verified_cash(r) for r in rows]  # the same validated start/cutoff the master sheet shows
    asof = sorted({c["as_of"].isoformat() for c in checked if c["as_of"]})
    start = sorted({c["start"].isoformat() for c in checked if c["start"]})
    cash = ("Verified original cash through " + ", ".join(asof) + (" · tracked YTD from " + ", ".join(start) + " CT"
            if start else "")) if asof else "Original cash windows unavailable (—): no reconciled account export supplied"
    positive = sum(1 for x in records if x["ev"] is not None and x["ev"] > 0)
    scored = any(x["ev"] is not None for x in records)
    gated = next((str(r["week_gate_note"]) for r in rows if not _blank(r.get("week_gate_note"))), None)
    note = (gated + " " if gated else "") + (NO_SCORES_NOTE if records and not scored else "") + \
        ("* Diagnostic Kelly. " if any(x["diagnostic"] for x in records) else "") + \
        (cash + ". 4W and YTD show verified original tickets only; — means unavailable. " if records else "") + \
        ("No positive-EV rows: choose All rows to see blocked or unscored signals. " if records and not positive else "") + \
        "Display only, not a wager authorization; research comparisons are labeled in details."
    subtitle = subtitle or DEFAULT_SUBTITLE
    if gated and "Week 8 transition uncertified" not in subtitle:
        subtitle += " · Week 8 transition uncertified (inferred-week research only)"
    data = {"title": "NCAABB" + (" · " + " / ".join(dates) if dates else ""),
            "subtitle": subtitle, "benchmark": BENCHMARK, "rows": records,
            "showRole": True, "note": note}
    if packet:  # Verified original stays first, hence the default History view
        data["cashViews"] = dict(CASH_VIEWS)
        data["cashNotes"] = dict(CASH_NOTES)
    if any(x["external"] is not None for x in records):
        data["comparisonFilter"] = True
    return data


def render_inline(data: dict, *, run_id: str = "", template_path: Path = TEMPLATE) -> tuple[str, str]:
    """Return ``(html, root_id)``. The root id is stable for a run id plus payload content (rows, cash, history)."""
    template = Path(template_path).read_text(encoding="utf-8-sig")
    if template.count("__PAYLOAD__") != 1 or "sports-board" not in template:
        raise ValueError("Shared inline template changed: expected one __PAYLOAD__ and the sports-board root id")
    payload = _compact(data)
    root = "ncaabb-" + _sha256((run_id + "\n" + payload).encode("utf-8"))[:16]
    if data.get("cashViews"):  # same standalone styling the manual route used for the History selector
        template = template.replace("</style>", COMPARISON_CSS.read_text(encoding="utf-8-sig") + "</style>", 1)
    rows = data.get("rows") or []
    if rows and not any(x.get("ev") is not None for x in rows):  # nothing scored: open on All rows with reasons
        if template.count(VIEW_DEFAULT) != 1:
            raise ValueError("Shared inline template changed: View selector not found")
        template = template.replace(VIEW_DEFAULT, VIEW_NO_SCORES_FIRST)
    return template.replace("sports-board", root).replace("__PAYLOAD__", payload), root


def publish(run_dir: Path, rows: list[dict], *, features_csv=None, run_id: str = "", subtitle: str = "",
            payload_only: bool = False) -> dict:
    """Write ``ledger.json`` and ``inline.html`` and the master sheet for ``rows``; return their notes.

    ``rows`` are common-contract rows (or Phase 4 rows translated to it). ``payload_only`` is passed to the master
    sheet writer unchanged; the ledger and inline payload are always written because they are the payload.
    A sealed run folder (``run_archive.json`` present) is never rewritten.
    """
    run_dir = Path(run_dir)
    if (run_dir / SEALED).exists():
        raise ValueError(f"{run_dir} is sealed ({SEALED}); publish before sealing, never overwrite")
    rows = [dict(r) for r in rows]
    run_dir.mkdir(parents=True, exist_ok=True)

    ledger = {"schema": "ncaabb_common_ledger/1", "run_id": run_id, "row_count": len(rows),
              "rows": [_safe(r) for r in rows]}
    ledger_bytes = (json.dumps(ledger, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")
    (run_dir / "ledger.json").write_bytes(ledger_bytes)

    data = build_payload(rows, subtitle=subtitle)
    html, root = render_inline(data, run_id=run_id)
    html_bytes = html.encode("utf-8")
    (run_dir / "inline.html").write_bytes(html_bytes)

    master_note = master_sheet.write(run_dir, rows, features_csv=features_csv, run_id=run_id,
                                     payload_only=payload_only)
    positive = sum(1 for x in data["rows"] if x["ev"] is not None and x["ev"] > 0)
    inline_note = {
        "rows": len(data["rows"]), "positive_rows": positive, "blocked_or_unscored_rows": sum(
            1 for r in rows if str(r.get("status") or "").upper() in ("BLOCKED", "UNSCORED")),
        "root_id": root, "html": "inline.html", "html_sha256": _sha256(html_bytes),
        "ledger": "ledger.json", "ledger_rows": len(rows), "ledger_sha256": _sha256(ledger_bytes),
        "benchmark": BENCHMARK, "external_ev_rows": sum(1 for x in data["rows"] if x["external"] is not None),
        "cash_four_rows": sum(1 for x in data["rows"] if x["four"] is not None),
        "cash_year_rows": sum(1 for x in data["rows"] if x["year"] is not None),
    }
    return {"master_betsheet_pos_ev": master_note, "inline": inline_note}
