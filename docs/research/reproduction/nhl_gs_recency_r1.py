"""Research-only, pre-registered Grand Salami integer-split recency sensitivity.

No sportsbook I/O, model authorization, stake calculation, or production import.
The private historical CSV stays outside Git. See the 2026-12-05 protocol.
"""

import csv
import datetime as dt
import hashlib
import math
from collections import defaultdict
from pathlib import Path


SOURCE_SHA256 = "bbb0a6944bae7c4993079d842c3d28732ff9e9e5ccec6ccfc68c1d67f99eae4e"
SOURCE_CUTOFF = dt.date(2025, 4, 17)
HALF_LIFE_DAYS = 730
SHRINKAGE = 50
RESEARCH_ID = "GS_INTEGER_SPLIT_RECENCY_730D_R1"


def load_history(path):
    """Return eligible frozen rows and explicit excluded-date reasons."""
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("historical source hash mismatch")
    eligible, excluded = [], []
    for row in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        date = dt.date.fromisoformat(row["date"])
        if row["phase"] != "regular":
            excluded.append((row["date"], "NON_REGULAR"))
            continue
        if date > SOURCE_CUTOFF:
            excluded.append((row["date"], "AFTER_SOURCE_CUTOFF"))
            continue
        try:
            size = int(row["games"])
            line = float(row["sum_individual_totals"])
            goals_float = float(row["actual_goals"])
            confidence = float(row["mean_market_weight"])
            if (size < 1 or not math.isfinite(line) or line <= 0
                    or 2 * line != round(2 * line)
                    or not math.isfinite(goals_float) or goals_float < 0
                    or goals_float != int(goals_float)
                    or not math.isfinite(confidence) or not 0 < confidence <= 1):
                raise ValueError("invalid source values")
            eligible.append((date, size, line, int(goals_float), confidence))
        except (TypeError, ValueError):
            excluded.append((row["date"], "INVALID_SOURCE_VALUES"))
    if len({r[0] for r in eligible}) != len(eligible):
        raise ValueError("duplicate regular-season date")
    return eligible, excluded


def _bucket(size):
    return min((size - 1) // 3, 4)


def distribution(history, target_date, games, sum_lines):
    """Use only frozen earlier history; return legal integer-goal PMF."""
    if (not isinstance(target_date, dt.date) or isinstance(target_date, dt.datetime)
            or type(games) is not int or games < 1
            or not math.isfinite(sum_lines) or sum_lines <= 0
            or 2 * sum_lines != round(2 * sum_lines)):
        raise ValueError("invalid target slate")
    pooled, local = defaultdict(float), defaultdict(float)
    local_recency_mass = 0.0
    seen = set()
    for date, size, line, actual, confidence in history:
        if (not isinstance(date, dt.date) or isinstance(date, dt.datetime)
                or date in seen or date > SOURCE_CUTOFF or date >= target_date
                or type(size) is not int or size < 1
                or not math.isfinite(line) or line <= 0
                or 2 * line != round(2 * line)
                or type(actual) is not int or actual < 0
                or not math.isfinite(confidence) or not 0 < confidence <= 1):
            raise ValueError("invalid, duplicate, or future historical row")
        seen.add(date)
        recency = 2 ** (-(target_date - date).days / HALF_LIFE_DAYS)
        weight = confidence * recency
        projected = sum_lines + actual - line
        lower = math.floor(projected)
        fraction = projected - lower
        same = _bucket(size) == _bucket(games)
        if same:
            local_recency_mass += recency
        for goal, share in ((max(0, lower), 1 - fraction),
                            (max(0, lower + 1), fraction)):
            if share:
                pooled[goal] += weight * share
                if same:
                    local[goal] += weight * share
    if not pooled:
        raise ValueError("no eligible historical evidence")
    alpha = local_recency_mass / (local_recency_mass + SHRINKAGE)
    pooled_total, local_total = sum(pooled.values()), sum(local.values())
    pmf = {goal: (1 - alpha) * mass / pooled_total
           + (alpha * local[goal] / local_total if local_total else 0.0)
           for goal, mass in pooled.items()}
    total = sum(pmf.values())
    return {goal: pmf[goal] / total for goal in sorted(pmf)}


def probabilities(pmf, direct_line):
    """Three legal outcomes, ordered Over, Under, Push."""
    if (not math.isfinite(direct_line) or direct_line <= 0
            or 2 * direct_line != round(2 * direct_line)):
        raise ValueError("invalid direct line")
    if (not pmf or any(type(g) is not int or g < 0 or p < 0
                       or not math.isfinite(p) for g, p in pmf.items())
            or abs(sum(pmf.values()) - 1) > 1e-12):
        raise ValueError("invalid integer-goal PMF")
    return (sum(p for g, p in pmf.items() if g > direct_line),
            sum(p for g, p in pmf.items() if g < direct_line),
            sum(p for g, p in pmf.items() if g == direct_line))
