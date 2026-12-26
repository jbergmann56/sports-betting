"""Reconciled original-signal cash. One settlement per ticket in each release view."""
from datetime import datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

CT = ZoneInfo("America/Chicago")
TRACKING_START = datetime(2026, 9, 19, tzinfo=CT)
FIRST_EXPORT = TRACKING_START + timedelta(days=1)


def tracked_start(as_of, spans):
    """Owner's all-sport reporting floor. Only the documented opening day may be missing."""
    jan = as_of.astimezone(CT).replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
    if jan > TRACKING_START:
        return jan
    earliest = min((lo for lo, hi in spans if hi > TRACKING_START), default=None)
    return FIRST_EXPORT if earliest == FIRST_EXPORT else TRACKING_START


FIELDS = ("4w_bets", "4w_pnl", "ytd_bets", "ytd_pnl", "4w_status", "ytd_status",
          "4w_start_ct", "4w_end_ct", "ytd_start_ct", "cutoff_utc", "import_id", "link_run_id", "cohort")
HEADERS = ("4W bets", "4W P&L ($)", "YTD bets", "YTD P&L ($)", "4W coverage", "YTD coverage",
           "4W start CT", "4W end CT", "YTD start CT", "Cash cutoff UTC", "Cash import", "Cash link run", "Cash cohort")


def instant(value):
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return dt.astimezone(timezone.utc) if dt.tzinfo else None
    except (ValueError, OverflowError):
        return None


def distinct_links(rows):
    """Resolve duplicates privately before serializing the account context. Never expose reference IDs."""
    seen = {}
    for r in rows:
        key = (r["release_id"], r["market"], r["segment"], r["bovada_reference"])
        stake, net = r["risk_cents"], r["net_pnl_cents"]
        item = dict(release_id=key[0], market=key[1], segment=key[2], settled_utc=r["settled_utc"],
                    cents=net, stake=stake / 100 if isinstance(stake, int) else None,
                    pnl=net / 100 if isinstance(net, int) else None)
        names = r.keys() if hasattr(r, "keys") else ()
        if "side" in names:              # kept for exact sub-cohorts (NHL game totals: side and line)
            item["side"] = r["side"]
        if "line_placed" in names:
            item["line"] = r["line_placed"]
        if not key[3] or key in seen and seen[key] != item:
            item["invalid"] = True
        seen[key] = item
    return list(seen.values())


def _covered(spans, first, end):
    cursor = first
    for lo, hi in spans:
        if lo > cursor:
            break
        cursor = max(cursor, hi)
    return cursor >= end


def windows(actual, key, quote, match=None):
    """Return independent, DST-aware settlement windows, never reaching beyond the observed quote.

    ``match`` optionally narrows the cohort to links for which ``match(link)`` is true (for example an exact side
    and line within a model/market/tier cohort). It never widens it."""
    result = dict.fromkeys(FIELDS)
    result["cohort"] = " / ".join(key) if key and all(key) else None

    def unavailable(reason):
        result["4w_status"] = result["ytd_status"] = reason
        return result

    links = (actual or {}).get("sheet_links")
    if not links:
        return unavailable("NO_VERIFIED_LINK_RUN")
    result.update(import_id=links["accounts_run_id"], link_run_id=links["link_run_id"])
    if links.get("blocked") or actual.get("run_id") != links["accounts_run_id"]:
        return unavailable(links.get("blocked") or "RELINK_REQUIRED")
    at = instant(quote)
    if not at:
        return unavailable("MISSING_QUOTE_TIME")
    spans = [(instant(lo), instant(hi)) for lo, hi in links.get("spans", [])]
    spans = sorted((lo, hi) for lo, hi in spans if lo and hi and lo < hi)
    if not spans:
        return unavailable("NO_RECONCILED_COVERAGE")
    cutoff = min(at, max(hi for _, hi in spans))
    from .weekly_report import report_week
    last = report_week(cutoff)[1]
    start = last - timedelta(days=27)
    year_start = tracked_start(at, spans).date()
    result.update({"4w_start_ct": start.isoformat(), "4w_end_ct": last.isoformat(),
                   "ytd_start_ct": year_start.isoformat(), "cutoff_utc": cutoff.isoformat()})
    if not key:
        return unavailable("NOT_APPLICABLE")
    cohort = [r for r in links["links"] if (r["release_id"], r["market"], r["segment"]) == key
              and (match is None or match(r))]
    if any(r.get("invalid") or not instant(r["settled_utc"]) for r in cohort):
        return unavailable("INVALID_SETTLEMENT")

    def midnight(day):
        return datetime.combine(day, time.min, CT).astimezone(timezone.utc)

    for label, lo, hi in (("4w", midnight(start), midnight(last + timedelta(days=1))),
                          ("ytd", midnight(year_start), cutoff)):
        if lo < TRACKING_START or hi < lo or not _covered(spans, lo, hi):
            status = "INCOMPLETE_COVERAGE"
        else:
            amounts = [r.get("cents") for r in cohort if lo <= (ts := instant(r["settled_utc"]))
                       and (ts < hi if label == "4w" else ts <= hi)]
            if not amounts:
                status = "NO_VERIFIED_LINKS"
            elif any(not isinstance(n, int) for n in amounts):
                status = "MISSING_SETTLEMENT_CENTS"
            else:
                result[label + "_bets"] = len(amounts)
                result[label + "_pnl"] = sum(amounts) / 100
                status = "VERIFIED_TRACKED" if label == "ytd" and year_start.year == 2026 else "VERIFIED"
        result[label + "_status"] = status
    return result
