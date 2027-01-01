"""M9e. Direct seasonal changes of paired M9a/b within-week loss contrasts."""
from hashlib import sha256
from pathlib import Path

import pandas as pd

from scripts.research.ncaabb import spread_calendar_brier_terms as brier
from scripts.research.ncaabb import spread_calendar_log_terms as log
from scripts.research.ncaabb.spread_calendar_season_shift import contrast
from scripts.research.ncaabb.spread_week_blocks import require

KEYS = ("effects", "omissions")
PINS = {
    "30-ncaabb-05-effects": "f67aa7fee1d45cacc731be8965fff1687b18b8b2c7bfa13c1e0258d2ee3e0084",
    "30-ncaabb-05-omissions": "c88037d45770b249f1216ad9c61c8c500d2b1cb7483d7f6a16ae80cab42ab96b",
    "31-ncaabb-22-weeks": "daed8583ee217f5e8d671f13c8396270135130c32e2f1c57843821d8e36214d1",
    "31-ncaabb-23-weeks": "ebdc47605caca3ed7891fcbdf279062205f728ef7f3e7809b025c2b06c50a5df",
}


def pinned(repo, key, **kwargs):
    path = repo/f"docs/research/implementations/2026-12-{key}.csv"
    require(sha256(path.read_bytes()).hexdigest() == PINS[key], key)
    return pd.read_csv(path, **kwargs)


def paired(values, other):
    """Subtract signed terms before computing intervals, keeping draw covariance."""
    linear = values["contrast", "linear"]
    second = values["contrast", other]
    total = values["contrast", "total"]
    require(linear.shape == second.shape == total.shape == (10022,), "draw layout")
    brier.check(linear+second, total)
    return {"linear": linear, other: second, "linear_minus_"+other: linear-second,
            "total": total}


def verify_total(row, omitted, reference, audit):
    for field, val in row.items():
        if field == "score":
            require(reference[field] == val, "wrong score")
        else:
            brier.check(val, reference[field])
    pd.testing.assert_frame_equal(omitted.reset_index(drop=True),
                                  audit.reset_index(drop=True), rtol=0, atol=1e-12)


def analyze(package, repo=Path(".")):
    ref = pinned(repo, "30-ncaabb-05-effects").set_index(["base", "score"], drop=False)
    audit = pinned(repo, "30-ncaabb-05-omissions", parse_dates=["week"])
    weekly = {s: pinned(repo, f"31-ncaabb-{slot}-weeks", parse_dates=["week"])
              for s, slot in (("brier", 22), ("log", 23))}
    estimates, calendars = {}, {}
    for year, z, grid, freq, baseline in log.cohort(package, repo):
        for score, model in (("brier", brier), ("log", log)):
            w = model.blocks(z, grid)
            saved = weekly[score].query("year == @year").reset_index(drop=True)
            pd.testing.assert_frame_equal(w.rename_axis("week").reset_index().assign(year=year),
                                          saved, rtol=0, atol=1e-12)
            current = paired(model.estimates(w, freq), model.TERMS[1])
            brier.check(current["total"], baseline[score])
            estimates[year, score] = current
            calendar = pd.DataFrame(dict(year=year, week=grid, informative=w.mass.to_numpy() > 0))
            if year in calendars:
                pd.testing.assert_frame_equal(calendar, calendars[year])
            calendars[year] = calendar

    rows, omissions = [], []
    for base in (2024, 2023):
        calendar = pd.concat([calendars[2025], calendars[base]], ignore_index=True)
        for score in ("brier", "log"):
            for term, x in estimates[2025, score].items():
                stats, checks = contrast(x, estimates[base, score][term])
                row = dict(year=2025, base=base, score=score,
                           informative=calendar.informative.sum(), **stats)
                dropped = calendar.assign(base=base, score=score, shift=checks)
                if term == "total":
                    verify_total(row, dropped, ref.loc[(base, score)],
                                 audit.query("base == @base and score == @score"))
                rows.append(dict(term=term, **row))
                omissions.append(dropped.assign(term=term))
    return pd.DataFrame(rows), pd.concat(omissions, ignore_index=True)
