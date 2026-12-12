"""Descriptive, research-only segment support; never changes model authority."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile

from scipy.stats import beta, fisher_exact

PRIMARY = "slope_calibration_oct23/frozen_primary_population.csv"
PRIMARY_SHA = "cb85b4d2119d18e9dbfcece2f8db5fc079a806541797c6660860cf2fd50041c2"
OUTER = "slope_calibration_oct23/outer_predictions.csv"
OUTER_SHA = "974a7794f48253e9d24e50614b799ad69a4340a23e6f11f722743b72a3e5ab32"


def binomial_interval(wins, n):
    if not isinstance(wins, int) or not isinstance(n, int) or not 0 <= wins <= n:
        raise ValueError("INVALID_COUNTS")
    if n == 0:
        return None
    return [0.0 if wins == 0 else float(beta.ppf(.025, wins, n - wins + 1)),
            1.0 if wins == n else float(beta.ppf(.975, wins + 1, n - wins))]


def summarize(rows):
    cells = {}
    for code, label in [("0", "Moderate"), ("1", "Strong")]:
        selected = [r for r in rows if r["group"] == code]
        n = len(selected)
        wins = sum(r["Grade"] == "W" for r in selected)
        cells[label] = {"n": n, "wins": wins, "losses": n - wins,
                        "rate": wins / n if n else None,
                        "nominal95_clopper_pearson": binomial_interval(wins, n)}
    moderate, strong = cells["Moderate"], cells["Strong"]
    complete = bool(moderate["n"] and strong["n"])
    comparison = {"status": "DESCRIPTIVE" if complete else "MISSING_GROUP",
                  "strong_minus_moderate": strong["rate"] - moderate["rate"] if complete else None,
                  "two_sided_fisher_p_unadjusted": float(fisher_exact([
                      [strong["wins"], strong["losses"]],
                      [moderate["wins"], moderate["losses"]]]).pvalue) if complete else None}
    return {"n": len(rows), "segments": cells, "comparison": comparison}


def load(archive):
    with zipfile.ZipFile(archive) as z:
        blobs = {name: z.read(name) for name in [PRIMARY, OUTER]}
    for name, expected in [(PRIMARY, PRIMARY_SHA), (OUTER, OUTER_SHA)]:
        if hashlib.sha256(blobs[name]).hexdigest() != expected:
            raise ValueError("SOURCE_HASH_MISMATCH")
    rows = list(csv.DictReader(io.StringIO(blobs[PRIMARY].decode())))
    outer = list(csv.DictReader(io.StringIO(blobs[OUTER].decode())))
    if len(rows) != 41 or len({r["GameID"] for r in rows}) != 41:
        raise ValueError("PRIMARY_IDENTITY_COUNT")
    for r in rows:
        if r["group"] not in ("0", "1") or r["Grade"] not in ("W", "L"):
            raise ValueError("UNSUPPORTED_SEGMENT_OR_OUTCOME")
        if (abs(float(r["Z"])) >= 1.75) != (r["group"] == "1"):
            raise ValueError("STORED_GROUP_CONFLICT")
    ids = {r["GameID"] for r in outer}
    if len(outer) != 78 or len(ids) != 26 or ids != {r["GameID"] for r in rows if r["Year"] in ("2024", "2025")}:
        raise ValueError("OUTER_POPULATION_CONFLICT")
    return rows, ids


def analyze(archive):
    rows, outer_ids = load(archive)
    seasons = [{"season": year, **summarize([r for r in rows if r["Year"] == year])}
               for year in sorted({r["Year"] for r in rows})]
    deletion = [{"omitted_season": year, **summarize([r for r in rows if r["Year"] != year])}
                for year in sorted({r["Year"] for r in rows})]
    return {"source_member_hashes": {PRIMARY: PRIMARY_SHA, OUTER: OUTER_SHA},
            "seasons": seasons, "original41_calibration": summarize(rows),
            "original26_outer_test_slice": summarize([r for r in rows if r["GameID"] in outer_ids]),
            "leave_one_season_out": deletion,
            "interval_limit": "Nominal marginal independent-Bernoulli intervals; not simultaneous or team/week-cluster robust",
            "test_limit": "Fisher association tests are unadjusted and exploratory on retrospectively selected segments",
            "outer_slice_limit": "The26 games are contained in41; not independent additive evidence or untouched validation",
            "new_prospective_games": 0, "model_or_authority_changed": False,
            "actual_cash_pnl_computed": False, "modeldata_import": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(analyze(args.archive), indent=2, sort_keys=True, allow_nan=False))
