"""Apply verified NCAABB V4 actual-cash history to an exported board payload.

The adapter only attributes reconciled one-per-ticket Bovada cash to scored V4
contracts whose recorded original score carries the exact frozen release,
market and structural segment plus explicit original score IDs.  Periods that
are empty, unsupported or not continuously covered are null; there is no
market-only or cohort fallback.  Model/score columns are never modified.
"""

import math
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from gambling.accounts.cash_windows import FIRST_EXPORT, TRACKING_START

CHICAGO = ZoneInfo("America/Chicago")
V4_RELEASE = "NCAABB_V4_THROUGH2025"
MARKETS = {"Moneyline", "Spread", "Total"}
STATES = {"SETTLED", "VOID", "OPEN"}
RECORD_KEYS = {
    "ref",
    "state",
    "settled",
    "version",
    "market",
    "segment",
    "net",
    "stake",
    "score_ids",
}

BASE_HEADERS = (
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
)
PERIOD_HEADERS = ("4W bets", "4W P&L ($)", "YTD bets", "YTD P&L ($)")
HEADERS = BASE_HEADERS + PERIOD_HEADERS

MARKET, MODEL, PROB, EV, SEGMENT = 2, 7, 9, 11, 17
LEVEL, BETS, STAKE, PER_BET, ROI, CASH = 19, 20, 21, 22, 23, 25
W_BETS, W_PNL, Y_BETS, Y_PNL = 26, 27, 28, 29
HISTORY_COLUMNS = (LEVEL, BETS, STAKE, PER_BET, ROI, CASH, W_BETS, W_PNL, Y_BETS, Y_PNL)
PROTECTED_COLUMNS = tuple(
    i for i in range(len(BASE_HEADERS)) if i not in HISTORY_COLUMNS
)

LEVEL_VERIFIED = "Exact V4 segment - verified settled cash"
LEVEL_EMPTY = "Unavailable - no verified exact V4 cash"
LEVEL_UNSUPPORTED = "Unavailable - not a scored V4 contract"


def _aware(value, label):
    if (
        not isinstance(value, datetime)
        or value.tzinfo is None
        or value.utcoffset() is None
    ):
        raise ValueError(label + " must be a timezone-aware datetime")
    return value


def _parse_utc(value, ref):
    try:
        stamp = datetime.fromisoformat(value)
    except (AttributeError, TypeError, ValueError) as exc:
        raise ValueError("Invalid settled timestamp for " + repr(ref)) from exc
    if stamp.tzinfo is None or stamp.utcoffset() is None:
        raise ValueError("Naive settled timestamp for " + repr(ref))
    return stamp


def _cents(value, label):
    if type(value) is not int:
        raise ValueError("Invalid integer cents: " + label)
    return value


def _number(value):
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
        and value not in (float("inf"), float("-inf"))
    )


def _validate_records(records):
    """Return unique validated records keyed by ticket reference."""
    if not isinstance(records, list):
        raise ValueError("records must be a list")  # noqa: TRY004 - uniform board validation errors
    unique = {}
    for record in records:
        if not isinstance(record, dict) or set(record) != RECORD_KEYS:
            raise ValueError("Cash record has missing or unexpected keys")
        ref = record["ref"]
        if not isinstance(ref, str) or not ref.strip():
            raise ValueError("Cash record lacks a ticket reference")
        if record["state"] not in STATES:
            raise ValueError("Unknown cash state for " + repr(ref))
        _cents(record["stake"], "stake " + ref)
        _cents(record["net"], "net " + ref)
        if record["stake"] < 0:
            raise ValueError("Negative stake for " + repr(ref))
        if record["version"] is not None and not isinstance(record["version"], str):
            raise ValueError("Invalid model version for " + repr(ref))
        if record["score_ids"] is not None and not isinstance(record["score_ids"], str):
            raise ValueError("Invalid score IDs for " + repr(ref))
        if record["market"] is not None and record["market"] not in MARKETS:
            raise ValueError("Unknown market for " + repr(ref))
        if record["segment"] is not None and not isinstance(record["segment"], str):
            raise ValueError("Invalid segment for " + repr(ref))
        settled = None
        if record["state"] == "SETTLED":
            settled = _parse_utc(record["settled"], ref)
        elif record["settled"] is not None:
            _parse_utc(record["settled"], ref)
        previous = unique.get(ref)
        if previous is not None:
            if previous[0] != record:
                raise ValueError("Inconsistent duplicate cash record for " + repr(ref))
            continue
        unique[ref] = (dict(record), settled)
    return unique


def _attributable(record):
    return (
        record["state"] == "SETTLED"
        and record["version"] == V4_RELEASE
        and record["market"] in MARKETS
        and isinstance(record["segment"], str)
        and record["segment"] != ""
        and isinstance(record["score_ids"], str)
        and record["score_ids"].strip() != ""
    )


def _scored_v4(row):
    return (
        row[MODEL] == "V4"
        and row[MARKET] in MARKETS
        and isinstance(row[SEGMENT], str)
        and row[SEGMENT] != ""
        and _number(row[PROB])
        and _number(row[EV])
    )


def _validate_window(first, monday, year, end):
    for value, label in ((first, "first"), (monday, "monday")):
        if not isinstance(value, date) or isinstance(value, datetime):
            raise ValueError(label + " must be a datetime.date")  # noqa: TRY004 - uniform board validation errors
    if monday.weekday() != 0 or first != monday - timedelta(days=28):
        raise ValueError(
            "Four-week window must be four full CT weeks ending on a Monday"
        )
    year, end = _aware(year, "year"), _aware(end, "end")
    year_ct = year.astimezone(CHICAGO)
    # Allowed starts only: January 1 00:00 CT of the cutoff's year (frozen
    # historical replay) or the owner's 2026 tracked-cash floor, which is either
    # September 19 (opening day covered) or September 20 (first export) CT.
    if (
        year_ct.replace(tzinfo=None) != datetime(year_ct.year, 1, 1)
        and year != TRACKING_START
        and year != FIRST_EXPORT
    ):
        raise ValueError(
            "year must be January 1 00:00 America/Chicago or the tracked-cash "
            "start (2026-09-19 or 2026-09-20 00:00 CT)"
        )
    if end < year or end.astimezone(CHICAGO).year != year_ct.year:
        raise ValueError("Coverage cutoff must fall in the YTD year")
    window_start = datetime.combine(first, time.min, CHICAGO)
    window_end = datetime.combine(monday, time.min, CHICAGO)
    return year, end, window_start, window_end


def apply_history(
    payload, records, first, monday, year, end, complete, *, four_complete=None
):
    """Update ``payload`` in place with verified V4 cash history and return it.

    ``complete`` asserts continuous coverage for the calendar YTD only.
    ``four_complete`` independently asserts coverage of the four-week window:
    ``None`` (default) derives it conservatively from ``complete`` and requires
    the window to lie inside the YTD year; ``True`` permits 4W whenever the
    coverage cutoff reaches the window end, even if YTD is incomplete or the
    window crosses January 1; ``False`` withholds 4W.
    """
    if type(complete) is not bool:
        raise ValueError("complete must be a bool")
    if four_complete is not None and type(four_complete) is not bool:
        raise ValueError("four_complete must be None or a bool")
    year, end, window_start, window_end = _validate_window(first, monday, year, end)
    headers = payload.get("headers")
    rows = payload.get("allContracts")
    if not isinstance(headers, list) or not isinstance(rows, list):
        raise ValueError("Board payload lacks headers or allContracts")  # noqa: TRY004 - uniform board validation errors
    if tuple(headers) == BASE_HEADERS:
        width = len(BASE_HEADERS)
    elif tuple(headers) == HEADERS:
        width = len(HEADERS)
    else:
        raise ValueError("Unexpected board headers")
    if any(not isinstance(row, list) or len(row) != width for row in rows):
        raise ValueError("Contract row width does not match headers")

    unique = _validate_records(records)
    attributed = []
    for record, settled in unique.values():
        if settled is not None and settled > end:
            raise ValueError(
                "Settlement after coverage cutoff for " + repr(record["ref"])
            )
        if _attributable(record):
            attributed.append((record, settled))

    # ``complete`` only asserts coverage from the January start through the
    # cutoff; an explicit ``four_complete`` asserts the four-week window alone.
    cutoff_ok = end >= window_end - timedelta(microseconds=1)
    if four_complete is None:
        four_week_ok = complete and window_start >= year and cutoff_ok
    else:
        four_week_ok = four_complete and cutoff_ok
    totals = {}
    for record, settled in attributed:
        key = (record["market"], record["segment"])
        group = totals.setdefault(key, {"all": [0, 0, 0], "4w": [0, 0], "ytd": [0, 0]})
        group["all"][0] += 1
        group["all"][1] += record["stake"]
        group["all"][2] += record["net"]
        if window_start <= settled < window_end:
            group["4w"][0] += 1
            group["4w"][1] += record["net"]
        if year <= settled <= end:
            group["ytd"][0] += 1
            group["ytd"][1] += record["net"]

    protected = [[row[i] for i in PROTECTED_COLUMNS] for row in rows]
    for row in rows:
        if width == len(BASE_HEADERS):
            row.extend([None] * len(PERIOD_HEADERS))
        for i in HISTORY_COLUMNS:
            row[i] = None
        if not _scored_v4(row):
            row[LEVEL] = LEVEL_UNSUPPORTED
            continue
        group = totals.get((row[MARKET], row[SEGMENT]))
        if group is None:
            row[LEVEL] = LEVEL_EMPTY
            continue
        bets, stake, pnl = group["all"]
        row[LEVEL] = LEVEL_VERIFIED
        row[BETS] = bets
        row[STAKE] = stake / 100
        row[PER_BET] = pnl / bets / 100
        row[ROI] = pnl / stake if stake else None
        row[CASH] = pnl / 100
        if four_week_ok and group["4w"][0]:
            row[W_BETS] = group["4w"][0]
            row[W_PNL] = group["4w"][1] / 100
        if complete and group["ytd"][0]:
            row[Y_BETS] = group["ytd"][0]
            row[Y_PNL] = group["ytd"][1] / 100
    if protected != [[row[i] for i in PROTECTED_COLUMNS] for row in rows]:
        raise AssertionError("Score columns changed during cash history update")
    if width == len(BASE_HEADERS):
        headers.extend(PERIOD_HEADERS)
    payload["positiveSignals"] = [
        row for row in rows if _number(row[EV]) and row[EV] > 0
    ]
    return payload
