"""M9f. Compare components of the historical within-week Brier shift."""
from hashlib import sha256
from pathlib import Path

import pandas as pd

from scripts.research.ncaabb import spread_calendar_outcome_cov as cov
from scripts.research.ncaabb import spread_calendar_term_shift as shift
from scripts.research.ncaabb.spread_calendar_brier_terms import check
from scripts.research.ncaabb.spread_week_blocks import require

KEYS = ("effects", "omissions")
PINS = {
    "01-weeks": "eeba8b4c4b32d2e1478d72be7281fcc6d3b0888eaa11820a3c7c6df85ac7122c",
    "02-effects": "5f0f574fa50e11c1758b0b6db67f4b125597118a484e4ace9a15c553365a0dba",
    "02-omissions": "6759283747687f4bf13119f7ac26ad1cc8033dc4dbd97bf7aa88a129e67ae00d",
}
PREVIOUS = ("linear", "squared", "total")


def pinned(repo, key):
    path = repo/f"docs/research/implementations/2027-01-01-ncaabb-{key}.csv"
    require(sha256(path.read_bytes()).hexdigest() == PINS[key], key)
    return pd.read_csv(path, parse_dates=[] if key == "02-effects" else ["week"])


def attribution(values):
    """Contrast signed contributions within the same draw before resampling summaries."""
    terms = ("start", "outcome", "means", "covariance") + PREVIOUS
    v = {term: values["contrast", term] for term in terms}
    require(all(x.shape == (10022,) for x in v.values()), "invalid draw layout")
    check(v["means"] + v["covariance"], v["outcome"])
    check(v["start"] + v["outcome"], v["linear"])
    check(v["linear"] + v["squared"], v["total"])
    v["outcome_minus_start"] = v["outcome"] - v["start"]
    v["means_minus_covariance"] = v["means"] - v["covariance"]
    return v


def analyze(package, repo=Path(".")):
    weekly = pinned(repo, "01-weeks")
    ref = pinned(repo, "02-effects").query("score == 'brier'").set_index(
        ["base", "term"], drop=False)
    audit = pinned(repo, "02-omissions").query("score == 'brier'")
    estimates, calendars = {}, {}
    for year, z, grid, freq, baseline in shift.log.cohort(package, repo):
        w = cov.blocks(z, grid)
        saved = weekly.query("year == @year").reset_index(drop=True)
        pd.testing.assert_frame_equal(w.rename_axis("week").reset_index().assign(year=year),
                                      saved, rtol=0, atol=1e-12)
        estimates[year] = attribution(cov.estimates(w, freq))
        check(estimates[year]["total"], baseline["brier"])
        calendars[year] = pd.DataFrame(dict(year=year, week=grid, informative=w.mass.to_numpy() > 0))

    rows, omissions = [], []
    for base in (2024, 2023):
        calendar = pd.concat([calendars[2025], calendars[base]], ignore_index=True)
        for term, x in estimates[2025].items():
            stats, checks = shift.contrast(x, estimates[base][term])
            row = dict(year=2025, base=base, score="brier",
                       informative=calendar.informative.sum(), **stats)
            dropped = calendar.assign(base=base, score="brier", shift=checks)
            if term in PREVIOUS:
                old = audit.query("base == @base and term == @term").drop(columns="term")
                shift.verify_total(row, dropped, ref.loc[(base, term)], old)
            rows.append(dict(term=term, **row))
            omissions.append(dropped.assign(term=term))
    return pd.DataFrame(rows), pd.concat(omissions, ignore_index=True)
