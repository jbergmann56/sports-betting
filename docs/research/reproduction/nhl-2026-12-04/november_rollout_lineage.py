"""Verify November comparator lineage without fitting or scoring a segment."""
import csv
import hashlib
import io
import json
import sys
import zipfile
from collections import Counter
from pathlib import Path

def sha(data):
    return hashlib.sha256(data).hexdigest()

def decode_rows(data):
    return csv.DictReader(io.StringIO(data.decode("utf-8-sig")))

outer = Path(sys.argv[1]).read_bytes()
assert sha(outer) == "c3ed7bf45765d96fcec202672df3366e93814d9c41f4f65f915777c204a9f0be"
with zipfile.ZipFile(io.BytesIO(outer)) as archive:
    rollout = archive.read("NHL_EXTERNAL_BASELINES_2026-11-17/inputs/nhl_models/NHL_DAY0_PRODUCTION_ROLLOUT_OCT27_2026_10_26.zip")
assert sha(rollout) == "c6fadc43611f616b348b8e03983606901cca043d66277f045c00da50ba978e91"
with zipfile.ZipFile(io.BytesIO(rollout)) as archive:
    params = json.loads(archive.read("nhl_rebuild/day0_first_slate_2026_10_27/DAY0_2026_27_FROZEN_SEGMENT_PARAMETERS.json"))
    controls = archive.read("nhl_rebuild/day0_recovered/expanded/OBSERVED_PRICE_ALL_CONTROLS.csv")
    assert sha(controls) == params["controls_sha256"]
    assert sha(archive.read("nhl_rebuild/day0_production.py")) == params["implementation_sha256"]
    nested = archive.read("NHL_DAY0_CHAMPION_AUTHORITY_V13_PACKAGE.zip")
with zipfile.ZipFile(io.BytesIO(nested)) as authority:
    spec = json.loads(authority.read("NHL_OU_DAY0_MODEL_SPEC_V5.json"))
    registry = list(decode_rows(authority.read("NHL_OU_V13_SEGMENT_REGISTRY.csv")))
    print(spec["ou_authority_id"], [r["segment_id"] for r in registry])
counts = Counter()
ids = set()
years = set()
for row in decode_rows(controls):
    counts["|".join(row[k] for k in ("market","side","segment"))] += 1
    ids.add(row["game_id"])
    years.add(int(row["year"]))
coeff = params["coefficients"]
assert counts == Counter({key: value["training_quotes"] for key,value in coeff.items()})
assert max(years) == params["max_training_season_end"] == 2025
selected = Path(__file__).with_name("wayback_pregame_boards_v4_selection.csv")
for season in ("2022-23","2023-24","2024-25"):
    cohort = {r["game_id"] for r in decode_rows(selected.read_bytes()) if r["season"] == season}
    print(season, len(cohort & ids), "/", len(cohort))
print("controls / unique games / coefficient groups / season ends",sum(counts.values()), len(ids), len(coeff),sorted(years))
