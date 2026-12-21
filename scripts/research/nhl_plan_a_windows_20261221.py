"""Locked analysis of already adjudicated NHL pairs. Do not feed interim outcomes."""
from datetime import date, timedelta
from itertools import product
from math import fsum, isfinite
import random
from statistics import quantiles

START = date(2026, 12, 21)
RELEASES = ("NHL-OU-DAY0-V1-2026-10-25", "NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22")


def require(value):
    if not value:
        raise ValueError("incomplete window or invalid adjudicated pair")


def evaluate(rows, *, through, coverage_closed, ordered):
    """Input one validated row per game after adjudication, in Over/push/Under order.

    The caller verifies immutable timing, first snapshot, official start, cancellation
    disposition and final grading. through is the last fully closed league date.
    The two studies have separate windows and denominators. Never combine results.
    """
    weeks = 4 if ordered else 8
    end = START + timedelta(days=weeks*7-1)
    require(coverage_closed is True and through >= end)
    seen = set()
    blocks = [[] for _ in range(weeks)]
    for row in rows:
        require(row["eligible"] is True and row["game_id"] not in seen)
        seen.add(row["game_id"])
        played = date.fromisoformat(row["date"])
        line, goals = row["line"], row["final_goals"]
        require(START <= played <= end and line > 0 and line*2 == int(line*2))
        require((ordered or line == 6.5) and type(goals) is int and goals >= 0)
        losses, gaps = [], []
        for release in RELEASES:
            over, push, under = row[release]
            require(all(isfinite(v) and 0 <= v <= 1 for v in (over,push,under)))
            require(abs(over+push+under-1)<=1e-10 and (line%1 == 0 or push == 0))
            gaps.append((goals>line)-over)
            losses.append((gaps[-1]**2 + (under-(goals<line))**2)/2 if ordered else gaps[-1]**2)
        blocks[(played-START).days//7].append((*losses,*gaps))
    active = [j for j,b in enumerate(blocks) if b]
    summary = dict(n=len(seen), block_sizes=list(map(len,blocks)), interval=None,
                   draws=0, leave_one_out=[], by_week=[None]*weeks, paired=None)
    if not active:
        return summary
    sums = [[fsum(col) for col in zip(*b)] for b in blocks]
    def average(ids, col):
        return fsum(sums[j][col] for j in ids)/sum(len(blocks[j]) for j in ids)
    def diff(ids):
        return average(ids,1)-average(ids,0)
    summary["paired"] = diff(active)
    summary["model_means"] = [average(active,c) for c in (0,1)]
    if not ordered:
        summary["observed_minus_forecast"] = [average(active,c) for c in (2,3)]
    for i in active:
        summary["by_week"][i] = diff([i])
    if len(active) >= 2:
        summary["leave_one_out"] = [diff([j for j in active if j!=i]) for i in active]
        summary["omit_range"] = [min(summary["leave_one_out"]),max(summary["leave_one_out"])]
    if len(active) < (4 if ordered else 2):
        return summary
    rng = random.Random(20261219)
    samples = (product(active,repeat=4) if ordered else
               (rng.choices(active,k=len(active)) for _ in range(10000)))
    vals = [diff(sample) for sample in samples]
    q = quantiles(vals,n=40,method="inclusive")
    return dict(summary, interval=[q[0],q[-1]], draws=len(vals))
