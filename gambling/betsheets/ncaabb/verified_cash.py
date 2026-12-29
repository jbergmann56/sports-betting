"""Verified NCAABB cash for the daily common rows, plus the shared tracked-start rule.

``add_cash(rows, history_config)`` mutates the daily (``build_live_sheet`` /
translated Phase 4) common rows in place and adds ``four_bets``, ``four_pnl``,
``year_bets``, ``year_pnl``, ``cash_as_of``, ``cash_start`` and ``history_note``.
It reuses, and does not reimplement, the existing machinery:

* ``gambling.accounts.ncaabb_history.refresh`` -- the one reconciled, fingerprinted
  history snapshot (original pre-bet links only; one settlement per ticket);
* ``gambling.betsheets.ncaabb.running_cash.apply_history`` (through
  ``ncaabb_history.apply``) -- exact release + market + structural-segment attribution;
* ``gambling.betsheets.ncaabb_operational.delivery.apply_history`` -- the requested
  reporting start applied to a passed snapshot.

Only an ORIGINAL, fully scored V4 champion row (exact release, ``model_status == SCORED``,
a numeric price, probability and EV, a recorded structural segment) is eligible. V5/shadow,
challenger/research, retrospective, blocked, unscored and not-evaluated rows keep every cash
field ``None``. A period with no settled ticket is ``None``, never ``0``: a verified zero
requires a settled ticket. Nothing is matched by market alone, by cohort or by price.

``tracked_start(history, config)`` is the single reporting-start rule for every NCAABB export
(docs/betsheets/tracked-cash.md): September 19, 2026 Central, or -- when the first verified
export begins at September 20 midnight Central -- that boundary with the missing day treated as
unknown; January 1 Central from 2027 on. The whole period must be continuously covered by
reconciled, complete account windows; an interior gap raises ``TrackedCoverageError``. Nothing
before the start (the July/August data) is ever counted.

Not added here: the T-Rank external baseline, Bet Status, or look-back columns.
"""
from __future__ import annotations

import json
import math
from datetime import datetime, time
from pathlib import Path
from typing import Any, Iterable, Optional
from zoneinfo import ZoneInfo

from gambling.accounts import cash_windows, ncaabb_attribution, ncaabb_history
from gambling.betsheets.ncaabb import running_cash

CT = ZoneInfo("America/Chicago")
# The model release carried on a sheet row. NOT the same string as the history record's
# ``version`` (``running_cash.V4_RELEASE``); the registry aliases that version to this release.
V4_MODEL_RELEASE = "NCAABB_V4_PROD_THROUGH2025"
CASH_FIELDS = ("four_bets", "four_pnl", "year_bets", "year_pnl", "cash_as_of", "cash_start", "history_note")
MARKET_NAMES = {"moneyline": "Moneyline", "spread": "Spread", "total": "Total"}
STATUS_SCORED = "SCORED"


class TrackedCoverageError(ValueError):
    """The tracked reporting period is not continuously covered by reconciled account windows."""


# ----------------------------------------------------------------------------- tracked start
def _merged_spans(history: dict, config: Path) -> list[tuple[datetime, datetime]]:
    """Complete reconciled coverage from the account snapshot behind ``history`` (read only)."""
    from contextlib import closing

    cfg = json.loads(Path(config).read_text(encoding="utf-8-sig"))
    with closing(ncaabb_attribution.read(cfg["accounts"])) as db:
        if ncaabb_attribution.require_current(db) != history["dq"]:
            raise ValueError("Account run changed")
        raw = db.execute(
            "select from_utc,to_utc from coverage_windows where covers=1 and status='COMPLETE' order by from_utc"
        ).fetchall()
    spans: list[list[datetime]] = []
    for a, b in raw:
        a, b = ncaabb_attribution.ts(a), ncaabb_attribution.ts(b)
        if spans and a <= spans[-1][1]:
            spans[-1][1] = max(b, spans[-1][1])
        else:
            spans.append([a, b])
    return [(a, b) for a, b in spans]


def _start_from(history: dict, spans: list[tuple[datetime, datetime]]) -> datetime:
    _first, _stop, year, end, _complete = history["span"]
    start = cash_windows.tracked_start(end, spans).astimezone(CT)
    if year.astimezone(CT) != start:
        raise ValueError(f"History year start {year.isoformat()} disagrees with tracked start {start.isoformat()}")
    if not any(lo <= start and end <= hi for lo, hi in spans):
        raise TrackedCoverageError(
            f"Tracked period from {start.date()} to {end.isoformat()} is not continuously covered "
            "by reconciled account windows"
        )
    return start


def _opening(spans: list[tuple[datetime, datetime]]) -> datetime:
    """The 2026 opening boundary (Sept 19, or Sept 20 when that is the first verified export).

    The four-week window must lie inside tracked history as a whole, so it is bounded by this
    opening and not by a later January 1 reset of the YTD period.
    """
    return cash_windows.tracked_start(datetime(2026, 12, 31, tzinfo=CT), spans).astimezone(CT)


def tracked_start(history: dict, config: Path) -> datetime:
    """Verified start of the tracked YTD period, as an aware America/Chicago datetime.

    ``history`` is an ``ncaabb_history.refresh`` result; ``config`` the same history config
    file (it names the read-only account snapshot whose coverage windows are checked).
    Raises ``TrackedCoverageError`` unless ``[start, history cutoff]`` lies inside one
    continuous complete coverage span, so an interior gap fails closed and nothing is inferred.
    """
    return _start_from(history, _merged_spans(history, config))


def start_label(start: datetime) -> str:
    """Plain-language label for the verified start (the missing opening day stays unknown)."""
    day = start.astimezone(CT).date()
    if day == cash_windows.FIRST_EXPORT.date():
        return (f"{day} CT (first verified export day; {cash_windows.TRACKING_START.date()} unknown, "
                "not inferred as zero)")
    return f"{day} CT"


# ----------------------------------------------------------------------------- row eligibility
def _num(value: Any) -> Optional[float]:
    if value is None or isinstance(value, bool):
        return None
    try:
        x = float(value.strip()) if isinstance(value, str) else float(value)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def _truthy(value: Any) -> bool:
    return value is True or (isinstance(value, str) and value.strip().lower() in ("true", "1", "yes"))


def _market(value: Any) -> Optional[str]:
    return MARKET_NAMES.get(value.strip().lower()) if isinstance(value, str) else None


def _retrospective(row: dict) -> bool:
    if any(_truthy(row.get(k)) for k in ("retrospective", "is_retrospective")):
        return True
    return any("retro" in str(row.get(k) or "").lower() for k in ("source_kind", "row_source", "row_origin"))


def classify(row: dict) -> tuple[Optional[dict], Optional[str]]:
    """``({market, probability, ev, segment}, None)`` for an eligible row, else ``(None, reason)``."""
    release = row.get("model_release_id")
    if release != V4_MODEL_RELEASE:
        return None, ("Shadow or non-original model row. Original verified cash is unavailable."
                      if release else "Model release not recorded. Verified cash unavailable.")
    if _retrospective(row):
        return None, "Retrospective or research comparison row. It is not an original pre-bet score."
    if row.get("model_status") != STATUS_SCORED:
        return None, "History unavailable for blocked, unscored or not-evaluated contracts."
    market = _market(row.get("market"))
    # The live V4 scorer is unconditional (p_win), so p_win_given_decisive is normally blank.
    probability = _num(row.get("p_win_given_decisive"))
    if probability is None:
        probability = _num(row.get("p_win"))
    ev = _num(row.get("ev"))
    if market is None or probability is None or ev is None or _num(row.get("american_odds")) is None:
        return None, "History unavailable: no complete scored V4 price, probability and EV."
    segment = row.get("structural_segment")
    if not isinstance(segment, str) or not segment.strip():
        return None, "History unavailable: the original structural segment was not recorded."
    return dict(market=market, probability=probability, ev=ev, segment=segment), None


def _payload(rows: list[dict], eligible: list[Optional[dict]]) -> dict:
    """A running_cash board payload with one contract row per input row, same order."""
    width = len(running_cash.BASE_HEADERS)
    contracts = []
    for r, e in zip(rows, eligible, strict=True):
        c: list[Any] = [None] * width
        c[0], c[2], c[24] = r.get("start_time_ct"), r.get("market"), r.get("event_id")
        if e:
            c[running_cash.MARKET], c[running_cash.MODEL] = e["market"], "V4"
            c[running_cash.PROB], c[running_cash.EV], c[running_cash.SEGMENT] = (
                e["probability"], e["ev"], e["segment"])
        else:
            c[running_cash.MODEL] = "NOT_V4_ORIGINAL"
        contracts.append(c)
    return dict(headers=list(running_cash.BASE_HEADERS), allContracts=contracts, positiveSignals=[],
                provenance=[], boardDate=None)


def _board(rows: Iterable[dict]) -> list[dict]:
    """The slate stub ``delivery.apply_history`` uses for its first-tip cutoff test."""
    return [{"start_time_utc": r["start_time_utc"]} for r in rows if r.get("start_time_utc")]


def _blank_fields(row: dict, note: Optional[str]) -> None:
    for k in CASH_FIELDS:
        row[k] = None
    row["history_note"] = note


def _freshness_block(history_config: Path) -> Optional[str]:
    """The shared freshness verdict (gambling.accounts.freshness) for the account DB the history config names."""
    from gambling.accounts.freshness import blocking_reason
    try:
        accounts = json.loads(Path(history_config).read_text(encoding="utf-8-sig")).get("accounts")
    except (OSError, ValueError):
        return None
    return blocking_reason(Path(accounts)) if accounts and Path(accounts).is_file() else None


def add_cash(rows: list[dict], history_config: Path) -> dict:
    """Add verified original-V4 four-week and tracked-YTD cash to ``rows`` in place.

    Returns a safe summary (status, fingerprint, as-of, verified start, counts): no ticket
    references, paths or amounts. ``status`` is ``VERIFIED``, or ``BLOCKED`` when the cash
    cutoff falls after the first tip of the slate (a settlement could postdate a quote) -- every
    cash field is then ``None`` with the reason in ``history_note``. A snapshot whose coverage
    cannot support the tracked YTD still reports a four-week value that lies wholly inside
    continuous tracked coverage, and withholds only the YTD (``year_withheld`` in the summary).
    A failure of the history refresh itself is not caught.
    """
    from gambling.betsheets.ncaabb_operational import delivery

    rows = list(rows) if not isinstance(rows, list) else rows
    history_config = Path(history_config)
    history = ncaabb_history.refresh(history_config)
    first, stop, _year, end, _complete = history["span"]
    summary: dict[str, Any] = dict(status="VERIFIED", fingerprint=history["fingerprint"],
                                   cash_as_of=end.astimezone(CT).date().isoformat(), verified_start=None,
                                   four_week=f"{first} to {stop} (exclusive)", rows=len(rows))
    tips = [delivery.stamp(r["start_time_utc"]) for r in rows if r.get("start_time_utc")]
    if not tips or end > min(tips):
        summary["status"] = "BLOCKED"
        summary["reason"] = ("History cutoff is after the first tip of the slate" if tips
                             else "No tip times to test the history cutoff against")
        for r in rows:
            _blank_fields(r, "Verified cash unavailable: " + summary["reason"] + ".")
        return summary

    stale = _freshness_block(history_config)
    if stale:
        summary["status"] = "BLOCKED"
        summary["reason"] = f"Cash history {stale} (see cash_reconciliation_receipt.json)"
        for r in rows:
            _blank_fields(r, "Verified cash unavailable: " + summary["reason"] + ".")
        return summary

    eligible, reasons = [], []
    for r in rows:
        e, why = classify(r)
        eligible.append(e)
        reasons.append(why)
    payload = _payload(rows, eligible)
    snapshot = dict(history, rows=[dict(x) for x in history["rows"]])  # delivery tags rows in place

    spans = _merged_spans(history, history_config)
    year_block = None
    try:
        start = _start_from(history, spans)
    except TrackedCoverageError as exc:
        start, year_block = None, str(exc)
    four_start = datetime.combine(first, time.min, CT)
    four_ok = four_start >= _opening(spans)  # the whole window inside tracked history
    if start is not None:
        delivery.apply_history(payload, snapshot, history_config, start.date().isoformat(), _board(rows))
        summary["verified_start"] = start.date().isoformat()
        summary["verified_start_note"] = start_label(start)
    else:
        ncaabb_history.apply(payload, snapshot)
        summary["year_withheld"] = year_block
    summary["cash_as_of"] = payload["cashAsOf"]

    note_year = (f"Tracked YTD from {start_label(start)}" if start is not None
                 else f"Tracked YTD withheld: {year_block}")
    note = (f"Verified original V4 exact market and segment cash through {summary['cash_as_of']} CT. "
            f"4W {first} to {stop} (exclusive). {note_year}. Fingerprint {history['fingerprint'][:12]}.")
    counts = dict(eligible=0, with_four=0, with_year=0)
    for r, e, why, c in zip(rows, eligible, reasons, payload["allContracts"], strict=True):
        _blank_fields(r, why)
        if not e:
            continue
        counts["eligible"] += 1
        r["cash_as_of"] = summary["cash_as_of"]
        r["cash_start"] = summary["verified_start"]
        four = (c[running_cash.W_BETS], c[running_cash.W_PNL]) if four_ok else (None, None)
        year = (c[running_cash.Y_BETS], c[running_cash.Y_PNL]) if start is not None else (None, None)
        if four[0] is not None and four[1] is not None:
            r["four_bets"], r["four_pnl"] = four
            counts["with_four"] += 1
        if year[0] is not None and year[1] is not None:
            r["year_bets"], r["year_pnl"] = year
            counts["with_year"] += 1
        r["history_note"] = note if (r["four_bets"] is not None or r["year_bets"] is not None) else (
            "No verified settled original V4 ticket in this exact market and segment for the "
            "reporting windows (not a zero). " + note_year + ".")
    summary.update(counts)
    return summary


__all__ = ["CASH_FIELDS", "TrackedCoverageError", "V4_MODEL_RELEASE", "add_cash", "classify", "start_label",
           "tracked_start"]
