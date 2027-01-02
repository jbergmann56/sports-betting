"""Read-only verification of the V27 recovery against private historical inputs."""
import csv
import hashlib
import io
import json
import math
from zipfile import ZipFile
from xml.etree import ElementTree


def _check(condition):
    if not condition:
        raise ValueError("V27 evidence did not reconcile")


def _rows(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


def _index(records):
    result = {row["Game_Key"]: row for row in records}
    _check(len(result) == len(records) and all(result))
    return result


def _metrics(rows):
    columns = [[] for _ in range(6)]
    for row in rows:
        p = float(row["moneyline_structural"])
        y = float(row["home_win"])
        margin = abs(float(row["spread_structural"]) - float(row["home_margin_actual"]))
        total = abs(float(row["total_structural"]) - float(row["total_actual"]))
        _check(0 < p < 1 and y in (0, 1))
        errors = ((p-y)**2, -math.log(p if y else 1-p), margin, margin**2, total, total**2)
        for column, value in zip(columns, errors, strict=True):
            column.append(value)
    means = [math.fsum(col) / len(rows) for col in columns]
    for i in (3, 5):
        means[i] = math.sqrt(means[i])
    return means


def verify(master, config, workbook, recovery, independent, r3, r4):
    """Accept seven pathlib.Path inputs. Return aggregate diagnostics only."""
    inputs = (master, config, workbook, recovery, independent, r3, r4)
    digests = (
        "f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485",
        "df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771",
        "3a19e8ac08734764237cecde64738dc190b72325686c47b9dee4045da0ec0588",
        "8db0597a7d5dc7c670d2a5317bf31f4dd0e64aefb4791d292011384938d180ee",
        "b80eef7441958f3bd00c1438dd5503fccf0377483e020458f16df93073d3ece6",
        "4c1463c7a38b93c40af031bfa4ae6f1b8221b3c5b4adba8f32d5e6280b50dbb2",
        "41ba946be54fc4b6203df0f799b891ebd3a6164014bf070a713e187ce00193d6",
    )
    for path, digest in zip(inputs, digests, strict=True):
        _check(hashlib.sha256(path.read_bytes()).hexdigest() == digest)
    with ZipFile(recovery) as archive:
        def read(name):
            return archive.read("NBA_V27_FORENSIC_RECOVERY/" + name)

        manifest = json.loads(read("MANIFEST_SHA256.json"))
        _check(len(manifest) == 18)
        for name, digest in manifest.items():
            _check(hashlib.sha256(read(name)).hexdigest() == digest)
        for path in (master, config, workbook):
            _check(path.read_bytes() == read("data/" + path.name))
        recovered = _index(_rows(read("recovered_predictions.csv")))
        checks = _rows(read("parity_checks.csv"))
        summaries = _rows(read("structural_metrics.csv"))
    for release, member in (
        (r3, "nba_authoritative_r3/data/v27_coefficients.json"),
        (r4, "nba_previous_production_r4/production/data/v27_coefficients.json"),
    ):
        with ZipFile(release) as archive:
            _check(archive.read(member) == config.read_bytes())
    gaps = [abs(float(r["actual"]) - float(r["expected"])) for r in checks]
    _check(len(gaps) == 216 and all(v <= 1e-10 for v in gaps))
    source = _index(_rows(master.read_bytes()))
    replay = _index(_rows(independent.read_bytes()))
    seasons = sorted({r["Season"] for r in source.values()})
    _check(len(source) == 8909 and len(seasons) == 7 and seasons[-1] == "2024/2025")
    expected = {k for k, r in source.items() if r["Season"] != seasons[0]}
    _check(len(expected) == 7597 and expected == recovered.keys() == replay.keys())
    for key, row in source.items():
        hold = row["Season"] == seasons[-1]
        _check(row["Training_Eligible"] == str(not hold) and row["Holdout_Flag"] == str(hold))
        if key in expected:
            for col in ("Date", "Season", "Away", "Home"):
                _check(row[col] == recovered[key][col] == replay[key][col])
            for col, field in (("_home_score", "home_score"), ("_away_score", "away_score")):
                _check(float(row[col]) == float(recovered[key][field]) == float(replay[key][field]))
            h, a = float(row["_home_score"]), float(row["_away_score"])
            _check(float(recovered[key]["home_win"]) == (h > a))
            _check(float(recovered[key]["home_margin_actual"]) == h-a)
            _check(float(recovered[key]["total_actual"]) == h+a)
    folds = {}
    for season in seasons[1:]:
        train = [r["Date"] for r in source.values() if r["Season"] < season]
        test = [r for r in replay.values() if r["Season"] == season]
        _check({r["train_last"] for r in test} == {max(train)})
        start = min(r["Date"] for r in test)
        _check(max(train) < start)
        folds[season] = (len(train), max(train), start, len(test))
    # Count exposure to same-date results in the reconstructed totals feature.
    exposure = {"oos": 0, "holdout": 0}
    changed = dict.fromkeys(exposure, 0)
    for season in seasons[1:]:
        rows = sorted((r for r in source.values() if r["Season"] == season),
                      key=lambda r: (r["Date"], r["Physical_Game_ID"]))
        day, total = None, 0
        group = "holdout" if season == seasons[-1] else "oos"
        for i, row in enumerate(rows):
            avg = total / i if i else 220.0
            actual = float(recovered[row["Game_Key"]]["league_avg_total"])
            _check(abs(avg - actual) <= 1e-10)
            if day != row["Date"]:
                day, prior = row["Date"], avg
            else:
                exposure[group] += 1
                changed[group] += abs(avg - prior) > 1e-10
            total += float(row["_home_score"]) + float(row["_away_score"])
    fields = ("ml_brier", "ml_logloss", "spread_mae", "spread_rmse", "total_mae", "total_rmse")
    metrics, errors = {}, []
    for summary in summaries:
        label = summary["population"]
        group = [r for r in recovered.values() if label in
                 (r["Season"], "holdout" if r["Season"] == seasons[-1] else "oos")]
        _check(len(group) == int(summary["n"]))
        metrics[label] = dict(zip(fields, _metrics(group), strict=True))
        errors.extend(abs(v - float(summary[k])) for k, v in metrics[label].items())
    _check(set(metrics) == set(seasons[1:]) | set(exposure))
    _check(len(errors) == 48 and all(x <= 1e-10 for x in errors))
    # The pinned authority workbook's ninth sheet is FOLD_METRICS.
    with ZipFile(workbook) as book:
        sheets = ElementTree.fromstring(book.read("xl/workbook.xml")).findall(".//{*}sheet")
        _check(sheets[8].attrib["name"] == "FOLD_METRICS")
        sheet = ElementTree.fromstring(book.read("xl/worksheets/sheet9.xml"))
        values = {c.attrib["r"]: c.findtext("{*}v") for c in sheet.findall(".//{*}c")}
    original = json.loads(config.read_bytes())["models"]["moneyline_structural"]
    reference_errors = []
    for i, season in enumerate(seasons[1:-1], start=5):
        _check(int(values[f"A{i}"]) == int(season[:4]))
        _check(int(values[f"B{i}"]) == folds[season][-1])
        for col, field in zip("CDEFGH", fields, strict=True):
            reference_errors.append(abs(metrics[season][field] - float(values[f"{col}{i}"])))
    for label in exposure:
        n = sum(info[-1] for s, info in folds.items() if (s == seasons[-1]) == (label == "holdout"))
        _check(n == original[label]["n"])
        for field in fields:
            reference_errors.append(abs(metrics[label][field] - original[label][field]))
    _check(len(reference_errors) == 42 and all(x <= 1e-10 for x in reference_errors))
    return dict(max_authority_gap=max(reference_errors), folds=folds, metrics=metrics, max_error=max(errors), max_parity_gap=max(gaps),
                same_day=exposure, changed=changed)
