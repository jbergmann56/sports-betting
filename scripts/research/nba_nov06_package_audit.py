"""N25-02. Inventory selected frozen NBA inputs without executing archive code."""
import csv
import hashlib
import io
import json
from collections import Counter
from datetime import date
from pathlib import Path
from zipfile import ZipFile

ARCHIVE = "41ba946be54fc4b6203df0f799b891ebd3a6164014bf070a713e187ce00193d6"
PINS = {
    "r3_core": "d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e",
    "r4_core": "774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864",
    "coefficients": "df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771",
    "corrected_master": "2b9ce96b7f63140468e2e03acecf58dff8080ce553676e4ba0f4e007858e692a",
}
ROOT = "nba_previous_production_r4/"
NESTED = "nba_authoritative_r3/"


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def member(z, name, expected=None):
    check(z.namelist().count(name) == 1, "missing or repeated member")
    data = z.read(name)
    check(expected is None or digest(data) == expected, "member hash")
    return data


def history(data):
    fields = "game_key date season away home away_score home_score".split()
    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""))
    check(all(reader.fieldnames.count(k) == 1 for k in fields), "history schema")
    result = {}
    for raw in reader:
        row = {k: raw[k] for k in fields}
        check(None not in raw and all(row.values()), "missing field")
        date.fromisoformat(row["date"])
        check(row["away"] != row["home"], "same team")
        check(row["game_key"] == "|".join(row[k] for k in ["date", "away", "home"]), "key")
        check(row["game_key"] not in result, "duplicate key")
        for k in ["away_score", "home_score"]:
            v = float(row[k])
            check(v >= 0 and v.is_integer(), "invalid score")
        result[row["game_key"]] = row
    check(result, "empty history")
    counts = Counter(r["date"] for r in result.values())
    return result, dict(rows=len(result), first_date=min(counts), last_date=max(counts),
                        duplicate_keys=0, season_2026_2027_rows=sum(
                            r["season"] == "2026/2027" for r in result.values()))


def compare(a, b):
    shared = a.keys() & b.keys()
    fields = ["date", "season", "away", "home", "away_score", "home_score"]
    return dict(shared_keys=len(shared), only_baseline_keys=len(a.keys()-b.keys()),
                only_comparison_keys=len(b.keys()-a.keys()),
                rows_differing_in_identity_or_score=sum(
                    any(a[k][f] != b[k][f] for f in fields) for k in shared))


def audit(path):
    data = Path(path).read_bytes()
    check(digest(data) == ARCHIVE, "archive hash")
    pins = {}
    with ZipFile(io.BytesIO(data)) as z:
        def read(name, key=None):
            b = member(z, ROOT+name, PINS.get(key))
            pins[name] = dict(bytes=len(b), sha256=digest(b))
            return b
        read("production/scoring_core.py", "r4_core")
        read("production/data/v27_coefficients.json", "coefficients")
        read("production/data/corrected_historical_master.csv", "corrected_master")
        prod, ps = history(read("production/data/history.csv"))
        override, cs = history(read("challenger_history.csv"))
        revision = json.loads(read("production/ACTIVE_RELEASE.json"))["revision"]
        check(revision == "NBA_PREVIOUS_PRODUCTION_R4_20261030", "R4 revision")
        adapter = read("score_both.py").decode()
        check("a.production_history" in adapter and "a.challenger_history" in adapter
              and "challenger_history.csv" in adapter, "history overrides")
        nested = read("R3_CHALLENGER_ARCHIVE.zip")
        with ZipFile(io.BytesIO(nested)) as r:
            def inner(name, key=None):
                b = member(r, NESTED+name, PINS.get(key))
                pins["R3_CHALLENGER_ARCHIVE.zip!/"+name] = dict(bytes=len(b), sha256=digest(b))
                return b
            inner("scoring_core.py", "r3_core")
            inner("data/v27_coefficients.json", "coefficients")
            inner("data/corrected_historical_master.csv", "corrected_master")
            r3, rs = history(inner("data/history.csv"))
            r3_revision = json.loads(inner("ACTIVE_RELEASE.json"))["revision"]
            check(r3_revision == "NBA_AUTHORITATIVE_R3_20261029", "R3 revision")
            extension = "NBA_R4_history_through_20261105.csv"
            present = [n for n in z.namelist() if Path(n).name == extension]
            present += [n for n in r.namelist() if Path(n).name == extension]
    return dict(archive_sha256=ARCHIVE, archive_bytes=len(data), source_library_id=
                "libfile_dd03ce69b438819193f171717b4556c7", library_version=0,
                source_name="NBA_PREVIOUS_PRODUCTION_R4_20261030.zip",
                nested_revision=r3_revision, production_revision=revision,
                pinned_core_matches=2, coefficient_pin_matches=2, corrected_master_pin_matches=2,
                selected_member_fingerprints=pins, histories={
                    "R4_default": ps, "paired_adapter_R3_default": cs, "nested_R3_default": rs},
                history_comparisons={"R4_vs_adapter_R3": compare(prod, override),
                                     "R4_vs_nested_R3": compare(prod, r3)},
                missing_exact_extension=not bool(present), extension_name=extension,
                feature_cutoff_authenticated=False, first_ten_coverage_verified=False,
                new_forecasts_reproduced=0, new_evaluation_games=0, new_certified_oos_games=0)


def validate(path):
    before = digest(Path(path).read_bytes())
    result = audit(path)
    check(result == audit(path), "repeat")
    fixture = b"game_key,date,season,away,home,away_score,home_score\n2026-10-29|A|B,2026-10-29,2026/2027,A,B,90,100\n"
    a, _ = history(fixture)
    check(compare(a, a)["rows_differing_in_identity_or_score"] == 0, "self comparison")
    b, _ = history(fixture.replace(b",90,100", b",91,100"))
    check(compare(a, b)["rows_differing_in_identity_or_score"] == 1, "score change")
    check(compare(a, {})["only_baseline_keys"] == 1, "missing key")
    cases = [
        ("duplicate key", lambda: history(fixture+fixture.splitlines(True)[1])),
        ("bad date", lambda: history(fixture.replace(b"2026-10-29", b"2026-99-29"))),
        ("wrong key", lambda: history(fixture.replace(b"|A|B", b"|X|B"))),
        ("nonfinite score", lambda: history(fixture.replace(b",90,100", b",nan,100"))),
        ("fractional score", lambda: history(fixture.replace(b",90,100", b",90.5,100"))),
        ("negative score", lambda: history(fixture.replace(b",90,100", b",-90,100"))),
    ]
    zbuf = io.BytesIO()
    with ZipFile(zbuf, "w") as z:
        z.writestr("core.py", b"unexecuted")
    with ZipFile(io.BytesIO(zbuf.getvalue())) as z:
        cases.extend([("wrong digest", lambda: member(z, "core.py", "0"*64)),
                      ("missing member", lambda: member(z, "absent.py"))])
        for name, function in cases:
            try:
                function()
            except ValueError:
                continue
            raise AssertionError(name)
    check(digest(Path(path).read_bytes()) == before == ARCHIVE, "unchanged archive")
    result["validation"] = dict(deterministic=True, input_unchanged=True,
                                synthetic_positive_checks=3,
                                synthetic_rejections=[name for name, _ in cases])
    return result
