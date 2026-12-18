"""Descriptive check of whole-number spread support. No parameter estimation."""
import csv
import hashlib
import io
import json
from pathlib import Path
import sys

SOURCE = "3e9f0027c5e4e5a11aa1d373c07eef0df7712888dad63847ecf67bbf95f1ad30"
PAIRS = "a20009fcc24db689afa4018001fa4bf7db4138d2d2f9963ebfccd8f64ed90572"


def read(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("changed input")
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))


def counts(lines):
    whole = [(x, m) for x, m in lines if x.is_integer()]
    key = [(x, m) for x, m in whole if abs(x) in (3, 7)]
    if any(not (2*x).is_integer() or not m.is_integer() for x, m in lines):
        raise ValueError("invalid score margin or handicap")
    pushes = sum(x+m == 0 for x, m in whole)
    key_push = sum(x+m == 0 for x, m in key)
    return dict(games=len(lines), whole=len(whole), pushes=pushes,
                key_lines=len(key), key_pushes=key_push, other_lines=len(whole)-len(key),
                other_pushes=pushes-key_push)


def expected(rows):
    mass = [1.0]
    expected_count = 0
    observed = 0
    for row in rows:
        p = float(row["p_push"])
        observed += int(float(row["line"]) + float(row["away_margin"]) == 0)
        expected_count += p
        mass = [v*(1-p)+u*p for v, u in zip(mass+[0], [0]+mass)]
    return dict(whole=len(rows), observed=observed, expected=expected_count,
                independent_tail=sum(mass[observed:]))


def audit(path):
    historical = read(path, SOURCE)
    paired = read(Path(__file__).with_name("paired.csv"), PAIRS)
    if len({(r["year"],r["week"],r["game"]) for r in historical}) != len(historical):
        raise ValueError("duplicate archived game")
    data = {}
    for row in historical:
        cohort = row["cohort"]
        line = float(row["away_line"])
        margin = float(row["margin"])
        data.setdefault(cohort + "/" + row["year"], []).append((line, margin))
        if cohort == "HOLDOUT_2024":
            data.setdefault("holdout_week_" + row["week"], []).append((line, margin))
    for row in paired:
        pair = (float(row["line"]), float(row["away_margin"]))
        data.setdefault("week_" + row["week"], []).append(pair)
        data.setdefault("weeks12_13", []).append(pair)
    result = {name: counts(pairs) for name, pairs in data.items()}
    holdout = [r for r in historical if r["cohort"] == "HOLDOUT_2024"]
    clocks = {key: sum(bool(r[key]) for r in holdout) for key in ("quote_utc","score_utc","start_utc")}
    whole = [r for r in paired if float(r["line"]).is_integer()]
    key = [r for r in whole if abs(float(r["line"])) in (3, 7)]
    other = [r for r in whole if abs(float(r["line"])) not in (3, 7)]
    return dict(source_sha256=SOURCE, holdout_nonempty=clocks, counts=result,
                shadow_weeks12_13=dict(all_whole=expected(whole), key=expected(key), other=expected(other)))


if __name__ == "__main__":
    print(json.dumps(audit(Path(sys.argv[1])), indent=2, sort_keys=True))
