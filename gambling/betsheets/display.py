"""Read-only positive-EV presentation for normalized shared betsheet rows.

Native sport-specific inputs must be normalized explicitly by their adapters.
No probabilities, historical P&L, eligibility or Kelly are calculated here.
"""
from collections import Counter
from datetime import datetime, timezone
from math import isfinite
from decimal import Decimal, InvalidOperation


def number(value):
    if value is None or value == "" or isinstance(value, bool):
        return None
    try:
        n = float(value)
    except (ValueError, TypeError, OverflowError):
        return None
    return n if isfinite(n) else None


def contract(row):
    line = row.get("line")
    if line not in (None, ""):
        try:
            line = Decimal(str(line)).normalize()
        except InvalidOperation as exc:
            raise ValueError("Invalid contract line") from exc
        if not line.is_finite():
            raise ValueError("Nonfinite contract line")
    else:
        line = None
    identity = tuple(row.get(k) for k in ("sport", "event_id", "market", "side"))
    if not all(identity):
        raise ValueError("Missing physical contract identity")
    return (*identity, line)


def _start(row):
    raw = row.get("start_time_utc")
    if not raw:
        return datetime.max.replace(tzinfo=timezone.utc)
    dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        raise ValueError("Naive start time")
    return dt.astimezone(timezone.utc)


def display_view(rows, *, model=None, only_new=False, sort="time"):
    """Return a filtered view, preserving source row values and global counts.

    confirmed_new must be explicitly supplied by a provenance-aware comparison
    adapter; legacy NEW / NO_PREVIOUS_SHEET flags alone are insufficient.
    Historical fields use actual_segment_pnl, actual_segment_pnl_per_bet,
    paper_segment_pnl_units; absent values remain null.
    """
    positives = [dict(r) for r in rows
                 if r.get("model_status") in ("SCORED", "CONDITIONAL_SCORED")
                 and number(r.get("ev")) is not None and number(r["ev"]) > 0]
    for r in positives:
        contract(r)
        if not r.get("model_release_id"):
            raise ValueError("Missing model release")
    counts = Counter(r["model_release_id"] for r in positives)
    visible = [r for r in positives if (model is None or r["model_release_id"] == model)
               and (not only_new or r.get("confirmed_new") is True)]
    visible.sort(key=lambda r: (_start(r), str(contract(r)), r["model_release_id"]))
    fields = {"ev": "ev", "pnl": "actual_segment_pnl", "paper": "paper_segment_pnl_units",
              "baseline": "baseline_ev", "kelly": "full_kelly"}
    if sort in fields:
        field = fields[sort]
        def rank(r):
            n = number(r.get(field))
            return (n is None, -n if n is not None else 0)
        visible.sort(key=rank)
    elif sort != "time":
        raise ValueError("Unknown display sort")
    return dict(rows=visible, model_counts=dict(sorted(counts.items())),
                total_signals=len(positives), displayed_signals=len(visible),
                unique_contracts=len({contract(r) for r in visible}),
                mean_ev=sum(number(r["ev"]) for r in visible)/len(visible) if visible else None)
