"""N27-04. Compare declarations with source counts, without reading any game rows."""
import json
import unittest
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "docs/research/nba/night-20261227"
PINS = {
    "FOLD_COUNTS_0600.json": "c5b3cf9e50a4059dc7172330b71628841cd5882d3c3d5bbc63fd7eed9271fe03",
    "SEASON_FLAGS_0300.json": "10fa06651b54d70d28413e4ee6a7d71c0363f8238a0f73a823324c868fd2014c",
}


def _load(name):
    raw = (ROOT / name).read_bytes()
    if sha256(raw).hexdigest() != PINS[name]:
        raise ValueError("aggregate pin mismatch")
    return json.loads(raw)


def _season(y):
    return f"{y}/{y + 1}"


def _positive(n):
    return type(n) is int and n > 0


def compare(folds, groups):
    counts = {}
    for row in folds:
        y, n = row["season"], row["n"]
        if type(y) is not int or y in counts or not _positive(n):
            raise ValueError("invalid fold")
        counts[y] = n
    if set(counts) != set(range(2019, 2024)):
        raise ValueError("unexpected fold years")

    dev, hold = {}, {}
    for group in groups:
        label, n = group["Season"], group["records"]
        flags = tuple(group[k] for k in ("Training_Eligible", "Holdout_2024_25", "Holdout_Flag"))
        if label in dev or label in hold or not _positive(n):
            raise ValueError("invalid source group")
        if flags == ("True", "False", "False"):
            dev[label] = n
        elif flags == ("False", "True", "True"):
            hold[label] = n
        else:
            raise ValueError("inconsistent flags")
    if (set(dev) != {_season(y) for y in range(2018, 2024)}
            or sum(dev.values()) != 7588 or hold != {"2024/2025": 1321}):
        raise ValueError("source partition mismatch")

    expected = set(dev) - {"2018/2019"}
    total = sum(counts.values())

    def assess(shift):
        labels = {_season(y + shift) for y in counts}
        rows = []
        for y in sorted(counts):
            label = _season(y + shift)
            rows.append(dict(year=y, mapped=label, declared=counts[y], source=dev[label],
                             difference=counts[y] - dev[label]))
        return dict(rows=rows, missing=sorted(expected - labels), extra=sorted(labels - expected),
                    holdout_overlap=sorted(labels.intersection(hold)),
                    exact_counts=sum(r["difference"] == 0 for r in rows),
                    source_total=sum(dev[k] for k in labels),
                    absolute_difference_sum=sum(abs(r["difference"]) for r in rows))

    start = assess(0)
    remainder = sum(dev.values()) - total
    consistent = (not start["missing"] and not start["extra"] and not start["holdout_overlap"]
                  and start["exact_counts"] == 5 and total == 6276 and remainder == dev["2018/2019"])
    return dict(start_year=start, end_year_contrast=assess(-1), declared_total=total,
                declared_minus_6276=total - 6276, development_remainder=remainder,
                consistent_under_start_year=consistent, execution_verified=False,
                new_certified_oos_games=0, new_evaluations=0)


def evaluate():
    folds, source = (_load(name) for name in PINS)
    if (folds["source_aggregate_sha256"] != PINS["SEASON_FLAGS_0300.json"]
            or folds["status"] != "blocked_season_encoding"):
        raise ValueError("wrong prior checkpoint")
    return dict(inputs=PINS, prior_status=folds["status"],
                **compare(folds["raw_fold_declarations"], source["season_flag_groups"]))


class MappingTests(unittest.TestCase):
    def setUp(self):
        self.f = _load("FOLD_COUNTS_0600.json")["raw_fold_declarations"]
        self.g = _load("SEASON_FLAGS_0300.json")["season_flag_groups"]

    def test_repeat_and_order(self):
        result = evaluate()
        self.assertEqual(result, evaluate())
        self.assertEqual(result["start_year"], compare(self.f[::-1], self.g[::-1])["start_year"])
        self.assertFalse(result["execution_verified"])

    def test_same_sum_wrong_seasons(self):
        self.f[0]["n"] += 1
        self.f[1]["n"] -= 1
        out = compare(self.f, self.g)
        self.assertEqual(out["declared_minus_6276"], 0)
        self.assertFalse(out["consistent_under_start_year"])

    def test_labels_and_counts(self):
        for patch in (dict(season=2020), dict(season="2019"), dict(season=2024),
                      dict(n=True), dict(n=0)):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                compare([{**self.f[0], **patch}] + self.f[1:], self.g)
        with self.assertRaises(ValueError):
            compare(self.f[:-1], self.g)

    def test_partition(self):
        for patch in (dict(Holdout_Flag="False"), dict(records=1320), dict(Season="2023/2024")):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                compare(self.f, self.g[:-1] + [{**self.g[-1], **patch}])

    def test_contrast(self):
        control = evaluate()["end_year_contrast"]
        self.assertEqual(control["missing"], ["2023/2024"])
        self.assertEqual(control["extra"], ["2018/2019"])
