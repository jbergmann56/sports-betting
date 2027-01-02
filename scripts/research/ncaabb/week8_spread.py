"""A9-S1/S2 retrospective early SRS and archived spread errors."""
import io
import json
from pathlib import Path
import zipfile

import numpy as np
import pandas as pd

from scripts.research.ncaabb.week8_margin import paired_games, check, summarize
from scripts.research.ncaabb.week8_residual import estimate


def cohort(package, repo=Path(".")):
    # paired_games pins the ZIP, both CSVs, game keys, input routing and as-of dates.
    base = paired_games(package, repo)
    pins = json.loads((repo/"tests/golden/fixtures/NCAABB_V4_20261101/MANIFEST.json").read_text())
    member = next(i["package_path"] for i in pins["external_inputs"]
                  if i["package_path"].endswith("REBUILT_2021_2025.csv"))
    cols = ("game_id season game_date away_id home_id spread_time_status spread_snapshot_utc "
            "start_time_utc spread_bookmaker away_spread home_spread spread_price_complete").split()
    with zipfile.ZipFile(package) as z:
        lines = pd.read_csv(io.BytesIO(z.read(package.stem+"/"+member)), usecols=cols,
                            dtype={"game_id": str}, parse_dates=["game_date"], low_memory=False)
    keys = ["game_id", "game_date", "season", "away_id", "home_id"]
    g = base.merge(lines, on=keys, how="left", validate="one_to_one", indicator=True)
    check(len(g) == 2177 and g._merge.eq("both").all(), "market identity")
    tip, snap = [pd.to_datetime(g[col], utc=True, format="mixed", errors="coerce")
                 for col in ("start_time_utc", "spread_snapshot_utc")]
    g["lead"] = (tip-snap).dt.total_seconds()
    g["eligibility"] = np.select(
        [g.spread_time_status.eq("Missing") | ~np.isfinite(g[["away_spread", "home_spread"]]).all(axis=1),
         g.spread_time_status.ne("Verified before scheduled tip"), ~g.lead.gt(0),
         ~np.isclose(g.away_spread, -g.home_spread, rtol=0, atol=1e-9)],
        ["missing", "unverified", "bad_time", "sign_mismatch"], default="eligible")
    return g


def matched(g):
    m = g[g.eligibility.eq("eligible")].copy()
    m["market"] = -m.away_spread
    m["actual"] = m.margin
    m["x"] = m.current - m.prior
    m["y"] = m.actual - m.market
    check(np.allclose(m.y, m.actual-m.home_spread, atol=1e-9, rtol=0), "spread direction")
    check(m.game_id.is_unique and np.isfinite(m[["x", "y"]]).all().all(), "invalid pair")
    return m


def comparisons(m):
    groups = [("all", m)]
    for year, part in m.groupby("season"):
        groups.extend([(str(year), part), (f"omit_{year}", m[m.season.ne(year)])])
    slopes = pd.DataFrame([estimate(g, name, center) for name, g in groups for center in (True, False)])
    errors = []
    for name, g in groups:
        for ref, alt in [("prior", "current"), ("market", "prior"), ("market", "current")]:
            data = g.assign(prior=g[ref], current=g[alt])
            row = summarize(data, name, np.random.default_rng(27052025))
            errors.append(dict(reference=ref, comparison=alt,
                               **{k.replace("prior_", "reference_").replace("current_", "comparison_"): v
                                  for k, v in row.items()}))
    return slopes, pd.DataFrame(errors)
