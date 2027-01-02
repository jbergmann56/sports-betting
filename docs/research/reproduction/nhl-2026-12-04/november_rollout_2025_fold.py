"""Audit identities and fold membership without using prices or evaluating outcomes."""
import csv
import hashlib
import io
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path


def member_rows(archive, name):
    body = archive.read("nhl_rebuild/day0_recovered/expanded/" + name)
    print(name, hashlib.sha256(body).hexdigest())
    return list(csv.DictReader(io.StringIO(body.decode("utf-8-sig"))))


def group(row):
    return row["market"], row["side"], row["segment"]


outer = Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(outer).hexdigest() == "c3ed7bf45765d96fcec202672df3366e93814d9c41f4f65f915777c204a9f0be"
with zipfile.ZipFile(io.BytesIO(outer)) as z:
    inner = z.read("NHL_EXTERNAL_BASELINES_2026-11-17/inputs/nhl_models/NHL_DAY0_PRODUCTION_ROLLOUT_OCT27_2026_10_26.zip")
assert hashlib.sha256(inner).hexdigest() == "c6fadc43611f616b348b8e03983606901cca043d66277f045c00da50ba978e91"
with zipfile.ZipFile(io.BytesIO(inner)) as z:
    controls = member_rows(z, "OBSERVED_PRICE_ALL_CONTROLS.csv")
    fits = member_rows(z, "ROLLING_TRAINED_SEGMENTS.csv")
    predictions = member_rows(z, "CHRONOLOGICAL_DAY0_PREDICTIONS.csv")
prior = Counter()
current = Counter()
for r in controls:
    year = int(r["year"])
    if year < 2025:
        prior[group(r)] += int(r["push"] == "0")
    elif year == 2025:
        current[(r["game_id"], group(r))] += 1
fold = {group(r): r for r in fits if r["prediction_year"] == "2025"}
test = [r for r in predictions if r["year"] == "2025"]
assert Counter((r["game_id"], group(r)) for r in test) == current
assert all(v == 1 for v in current.values())
test_counts = Counter(group(r) for r in test)
for key, fit in fold.items():
    assert int(fit["training_nonpush"]) == prior[key]
    assert int(fit["test_count"]) == test_counts[key]
for r in test:
    assert float(r["calibration_offset"]) == float(fold[group(r)]["shrunken_probability_delta"])
path = Path(__file__).with_name("wayback_pregame_boards_v4_selection.csv")
with path.open(newline="", encoding="utf-8-sig") as source:
    selected = {r["game_id"] for r in csv.DictReader(source) if r["season"] == "2024-25"}
markets = defaultdict(set)
for r in test:
    if r["game_id"] in selected:
        markets[r["game_id"]].add(r["market"])
print("fold groups / test side rows / selected games",len(fold),len(test),len(selected))
print("overlap by market", {m: sum(m in v for v in markets.values()) for m in ("ML","PL","OU")})
print("any / all markets",len(markets),sum(v == {"ML","PL","OU"} for v in markets.values()))
print("fold side rows by market", dict(Counter(r["market"] for r in test)))
