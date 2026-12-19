"""PR #73 semantic parity: every mutation of a real archived NFL sheet row is detected; inventory and NaN fail closed."""
import copy
import csv
import json
import math
import tempfile
import unittest
from pathlib import Path

from gambling.pipeline import nfl_semantic
from gambling.pipeline.nfl_dualrun import compare, ours_from_v1

FIXTURE = Path(__file__).parent / "fixtures" / "betsheets" / "NFL_20261110_072712CST_betsheet.csv"

# the 13 mutations of the research record (12 escaped the six-field projection)
MUTATIONS = {
    "p_win_given_decisive": lambda v: str(float(v) + 0.01),
    "probability_basis": lambda v: "UNCONDITIONAL",
    "push_probability_status": lambda v: "ZERO_BY_LINE",
    "release_wager_authorized": lambda v: "False" if str(v).lower() in ("true", "1") else "True",
    "release_role": lambda v: "CHALLENGER" if v != "CHALLENGER" else "CHAMPION",
    "action_class": lambda v: (v or "") + "_X",
    "status": lambda v: (v or "") + "_X",
    "ev_basis": lambda v: (v or "") + "_X",
    "adjusted_kelly": lambda v: str(float(v or 0) + 0.01),
    "american_odds": lambda v: str(float(v) - 5),
    "line": lambda v: str(float(v) + 0.5),
    "p_push": lambda v: str(float(v or 0) + 0.01),
    "ev": lambda v: str(float(v) + 0.01),
}


def fixture_rows() -> list[dict]:
    with open(FIXTURE, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


class SemanticParity(unittest.TestCase):
    def setUp(self):
        self.rows = fixture_rows()
        # the research example: the positive-EV conditional Spread A row
        self.target = next(i for i, r in enumerate(self.rows) if r["model_status"] == "CONDITIONAL_SCORED"
                           and r["ev"] and float(r["ev"]) > 0)

    def test_fixture_is_identical_to_itself(self):
        r = nfl_semantic.compare_semantic(self.rows, copy.deepcopy(self.rows))
        self.assertEqual((r["status"], r["rows"]), ("EXACT", 144))

    def test_every_mutation_is_detected(self):
        for field, change in MUTATIONS.items():
            fresh = copy.deepcopy(self.rows)
            fresh[self.target][field] = change(fresh[self.target][field])
            r = nfl_semantic.compare_semantic(self.rows, fresh)
            self.assertEqual(r["status"], "DIFFERENT", field)
            self.assertEqual(r["mismatches"], {field: 1}, field)

    def test_blank_and_none_are_the_same_but_nan_never_agrees(self):
        fresh = copy.deepcopy(self.rows)
        blank = next(k for k, v in fresh[0].items() if v == "")
        fresh[0][blank] = None
        self.assertEqual(nfl_semantic.compare_semantic(self.rows, fresh)["status"], "EXACT")
        nan = copy.deepcopy(self.rows)
        nan[self.target]["ev"] = "nan"
        self.assertEqual(nfl_semantic.compare_semantic(self.rows, nan)["mismatches"], {"ev": 1})
        both = copy.deepcopy(self.rows)
        both[self.target]["ev"] = "inf"
        self.assertEqual(nfl_semantic.compare_semantic(both, copy.deepcopy(both))["mismatches"], {"ev": 1})  # never ok
        self.assertFalse(nfl_semantic._num_equal("nan", "nan"))

    def test_blank_keys_and_typed_fields(self):
        blank = copy.deepcopy(self.rows)
        blank[0]["quote_id"] = ""
        r = nfl_semantic.compare_semantic(blank, copy.deepcopy(blank))
        self.assertEqual((r["status"], r["invalid_keys"]), ("DIFFERENT", 2))
        fresh = copy.deepcopy(self.rows)
        fresh[self.target]["original_tier"] = "1"
        rec = copy.deepcopy(self.rows)
        rec[self.target]["original_tier"] = "1.0"            # numeric-looking categorical: exact, no tolerance
        self.assertEqual(nfl_semantic.compare_semantic(rec, fresh)["mismatches"], {"original_tier": 1})
        fresh = copy.deepcopy(self.rows)
        fresh[self.target]["status"] = fresh[self.target]["status"].lower()   # case matters off boolean fields
        self.assertEqual(nfl_semantic.compare_semantic(self.rows, fresh)["mismatches"], {"status": 1})
        ch = next(i for i, r in enumerate(self.rows) if r["model_signal"] and not r["model_signal"][0].isdigit()
                  and not r["model_signal"].startswith("-"))
        fresh = copy.deepcopy(self.rows)
        fresh[ch]["model_signal"] = fresh[ch]["model_signal"].upper()
        self.assertEqual(nfl_semantic.compare_semantic(self.rows, fresh)["mismatches"], {"model_signal": 1})

    def test_boolean_spelling_and_numeric_signal(self):
        fresh = copy.deepcopy(self.rows)
        fresh[0]["release_wager_authorized"] = fresh[0]["release_wager_authorized"].upper()
        fresh[self.target]["model_signal"] = str(float(fresh[self.target]["model_signal"]) + 1e-14)
        self.assertEqual(nfl_semantic.compare_semantic(self.rows, fresh)["status"], "EXACT")
        fresh[self.target]["model_signal"] = str(float(fresh[self.target]["model_signal"]) + 1e-6)
        self.assertEqual(nfl_semantic.compare_semantic(self.rows, fresh)["mismatches"], {"model_signal": 1})

    def test_inventory_missing_extra_duplicate(self):
        r = nfl_semantic.compare_semantic(self.rows, self.rows[1:])
        self.assertEqual((r["status"], r["missing_rows"]), ("DIFFERENT", 1))
        r = nfl_semantic.compare_semantic(self.rows, self.rows + [dict(self.rows[0], quote_id="NEW")])
        self.assertEqual(r["extra_rows"], 1)
        r = nfl_semantic.compare_semantic(self.rows, self.rows + [dict(self.rows[0])])
        self.assertEqual(r["duplicate_rows"], 1)

    def test_previous_run_field_is_excluded(self):
        fresh = copy.deepcopy(self.rows)
        for r in fresh:
            r["new_vs_previous"] = "NEW"
        self.assertEqual(nfl_semantic.compare_semantic(self.rows, fresh)["status"], "EXACT")

    def test_authority_from_archived_context_not_today(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            auth, src = nfl_semantic.archived_authority(d, self.rows)
            self.assertEqual(src, "RECORDED_ROWS (no archived context)")
            rel = self.rows[0]["model_release_id"]
            a = auth.at(rel, self.rows[0]["quote_as_of_utc"])
            self.assertEqual(a.role, self.rows[0]["release_role"])
            ctx = d / "inputs" / "context"
            ctx.mkdir(parents=True)
            (ctx / "registry_roles.json").write_text(json.dumps({rel: {"applied": [
                {"role": "CHAMPION", "scoring_authority": "True", "wager_authorized": "True"},
                {"role": "SHADOW", "scoring_authority": "False", "wager_authorized": "False"}]}}), encoding="utf-8")
            auth, src = nfl_semantic.archived_authority(d, self.rows)
            self.assertIsNone(auth)
            self.assertTrue(src.startswith("AMBIGUOUS"))

    def test_certification_needs_intact_and_exact(self):
        good = {"archive": "INTACT", "inputs": {"status": "HASHES_MATCH"}, "result": "REPRODUCED",
                "semantic": {"status": "EXACT"}, "views": {"status": "CONSERVED"}, "authority_source": "ARCHIVED_CONTEXT",
                "previous": {"status": "EXACT"}, "v1_model_only": {"status": "EXACT"}}
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(nfl_semantic.certification(good, Path(d))["status"], "CERTIFIED")
            for k, v in (("archive", "MODIFIED"), ("archive", "UNSEALED"), ("semantic", {"status": "DIFFERENT"}),
                         ("result", "NOT_REPRODUCED"), ("views", {"status": "NOT_STORED"}),
                         ("previous", {"status": "DIFFERENT"}), ("previous", {"status": "PREVIOUS_RUN_NOT_AVAILABLE"}),
                         ("v1_model_only", {"status": "NOT_CHECKED"})):
                self.assertEqual(nfl_semantic.certification(dict(good, **{k: v}), Path(d))["status"], "NOT_CERTIFIED")
            (Path(d) / "backfill.json").write_text("{}", encoding="utf-8")
            self.assertEqual(nfl_semantic.certification(good, Path(d))["seal"], "BACKFILLED_SEAL")


class DualRunInventory(unittest.TestCase):
    def v1(self, **kw):
        r = dict(nfl_feature_cutoff="SLATE_BOUNDARY", away="ATL", home="MIN", market="Spread", model_release_id="C",
                 model_status="SCORED", p_win="0.55", p_win_given_decisive="", selection="ATL +3", original_tier="A")
        r.update(kw)
        return r

    def test_duplicate_extra_and_nan_fail(self):
        exp = {"CHAMPION|ATL@MIN|Spread": dict(selection="ATL +3", tier="A", p=0.55)}
        got = ours_from_v1([self.v1()], "C", "X")
        self.assertTrue(compare(exp, got)["inventory_exact"])
        got = ours_from_v1([self.v1(), self.v1(p_win="0.56")], "C", "X")
        cmp = compare(exp, got)
        self.assertFalse(cmp["inventory_exact"])
        self.assertIn("duplicate app rows", cmp["mismatches"][0]["verdict"])
        got = ours_from_v1([self.v1(), self.v1(market="Total", selection="Over 44")], "C", "X")
        self.assertEqual(compare(exp, got)["app_only_champion"], ["CHAMPION|ATL@MIN|Total"])
        got = ours_from_v1([self.v1(p_win="nan")], "C", "X")
        self.assertEqual(compare(exp, got)["mismatches"][0]["verdict"], "DIFF: p invalid")
        self.assertTrue(math.isnan(got["CHAMPION|ATL@MIN|Spread"]["p"]))

    def test_both_null_challenger_p_fails(self):
        exp = {"CHALLENGER|ATL@MIN|Spread": dict(selection="ATL +3", tier=None, p=None)}
        got = {"CHALLENGER|ATL@MIN|Spread": dict(selection="ATL +3", tier=None, p=None)}
        self.assertEqual(compare(exp, got)["mismatches"][0]["verdict"], "DIFF: challenger p missing")


if __name__ == "__main__":
    unittest.main()
