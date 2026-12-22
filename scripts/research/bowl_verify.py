"""Independent outcome-only audit of saved candidate estimates without fitting or importing the scorer."""

import csv
import hashlib
import itertools
import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

from .bowl_history import read

PIN = "c24438cbf5e3bc4e5eee7f15e53016cc8a5abf42dd551a53fb2dd0f54766981e"


def verify(root, run):
    receipt = json.loads((run / "research_receipt.json").read_bytes())
    for file, digest in receipt["files"].items():
        if hashlib.sha256((run / file).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Changed artifact {file}")
    raw = (run / "parameters.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != PIN:
        raise ValueError("Unpinned parameters")
    p = json.loads(raw)
    if max(p["years"]) >= 2023 or p["production"] != "NO":
        raise ValueError("Invalid training scope")
    snapshots = {}
    for year in (2023, 2024, 2025):
        for e in read(root, year, "post"):
            if e["status"]["type"]["name"] == "STATUS_FINAL":
                snapshots[e["id"]] = (
                    year,
                    {c["homeAway"]: int(c["score"]) for c in e["competitions"][0]["competitors"]},
                )
    grouped = defaultdict(list)
    seen = set()
    with (run / "holdout.csv").open() as f:
        for r in csv.DictReader(f):
            key = r["id"]
            year, score = snapshots[key]
            if key in seen or year != int(r["year"]):
                raise ValueError("Duplicate or mismatched test game")
            seen.add(key)
            margin = score["away"] - score["home"]
            total = score["home"] + score["away"]
            win = int(margin > 0)
            srs, slope, pfpa = [float(r[k]) for k in ("srs", "slope", "pfpa")]
            pred_margin = p["margin"][0] * srs + p["margin"][1] * slope
            pred_total = p["total"][0] + p["total"][1] * pfpa
            pred_win = 1 / (1 + math.exp(-p["win"][0] * srs - p["win"][1] * slope))
            for field, val in dict(
                pred_margin=pred_margin,
                pred_total=pred_total,
                pred_win=pred_win,
                win=win,
                margin=margin,
                total=total,
            ).items():
                if abs(float(r[field]) - val) > 1e-10:
                    raise ValueError(f"Mismatch at {key} {field}")
            grouped[year].append(
                (
                    abs(pred_margin - margin) - abs(srs - margin),
                    abs(pred_total - total) - abs(pfpa - total),
                    (win - pred_win) ** 2 - (win - p["constant_win"]) ** 2,
                )
            )
    if len(seen) != receipt["holdout"]["n"] or len(grouped) != 3:
        raise ValueError("Incomplete validation")
    deltas = {}
    for i, label in enumerate(("margin", "total", "win")):
        # Exactly enumerate the equal-season bootstrap. Three clusters support descriptive ranges only.
        means = [statistics.mean(x[i] for x in rows) for rows in grouped.values()]
        boot = sorted(statistics.mean(sample) for sample in itertools.product(means, repeat=3))
        deltas[label] = dict(
            mean=statistics.mean(means),
            min=boot[0],
            max=boot[-1],
            seasons_improved=sum(x < 0 for x in means),
        )
    return dict(verified=len(seen), paired_loss_changes=deltas, parameter_sha256=PIN)


if __name__ == "__main__":
    audit = verify(Path(sys.argv[1]), Path(sys.argv[2]))
    with (Path(sys.argv[2]) / "independent_check.json").open("x") as f:
        json.dump(audit, f, indent=2)
    print(audit)
