"""betsheet_run_v1 (N2): one row per quoted side x release, NBA extension, D1-D3 resolved.

Layer 1 (always runs): column maps, vocabularies, validator and view logic on small synthetic rows.
Layer 2 (needs the pinned model environment): the Nov 28 golden board through both NBA paths
(``gambling daily NBA`` 54-column sheet and ``nba_runtime`` 66-column rows) merged into v1.
"""
import csv
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from gambling.betsheets import contract as c
from gambling.scoring.sheet import COLUMNS
from tests.test_nba_adapter import MODEL_ENV
from tests.test_nba_n1_parity import GOLDEN, HISTORY, SNAPSHOT_AS_OF, read


def v1_row(**kw):
    row = dict.fromkeys(c.V1_COLUMNS)
    row.update(sport="NBA", event_id="1", quote_id="BOVADA:1", model_release_id="R", market="Spread", side="Away",
               model_status="SCORED", original_tier="B", status="PRODUCTION_QUALIFIED")
    row.update(kw)
    return row


class ColumnMaps(unittest.TestCase):
    def test_v1_core_extends_the_54_shared_columns_in_order(self):
        self.assertEqual(len(COLUMNS), 54)
        self.assertEqual(c.V1_COLUMNS[:54], COLUMNS)
        self.assertEqual(len(c.V1_COLUMNS), len(set(c.V1_COLUMNS)))

    def test_every_runtime_column_has_exactly_one_documented_destination(self):
        from gambling.pipeline.nba_fullmarket import ORDER
        self.assertEqual(len(ORDER), 68)  # +2: Forecast Card EV/Status (2026-12-26, Berg decision)
        self.assertEqual(set(c.RUNTIME_COLUMN_MAP), set(ORDER), "a new runtime column needs a contract decision")
        for col, (kind, dest) in c.RUNTIME_COLUMN_MAP.items():
            self.assertIn(kind, c.MAP_KINDS, col)
            if kind in ("ext", "core", "research"):
                self.assertIn(dest, c.V1_COLUMNS, col)

    def test_nba_extension_columns_are_prefixed_and_disjoint_from_core(self):
        self.assertTrue(c.NBA_EXTENSION_COLUMNS)
        self.assertTrue(all(x.startswith("nba_") for x in c.NBA_EXTENSION_COLUMNS))
        self.assertFalse(set(c.NBA_EXTENSION_COLUMNS) & set(c.CORE_COLUMNS))

    def test_not_evaluated_reason_is_the_runtime_literal(self):
        from gambling.pipeline import nba_fullmarket
        self.assertEqual(c.RUNTIME_NOT_EVALUATED_REASON, nba_fullmarket.NOT_EVALUATED_REASON)


class AdjustedKellyVocabulary(unittest.TestCase):
    def test_runtime_status_text_maps_to_one_vocabulary(self):
        t = ("SHADOW_ONLY: native frozen portfolio optimizer (SHADOW_CONDITIONAL_DEPENDENCE_MODEL); "
             "not certified; existing open exposure NOT SUPPLIED")
        self.assertEqual(c.parse_runtime_adjusted_kelly_status(t),
                         ("LEGACY_NOT_PORTFOLIO_CERTIFIED", "OPEN_EXPOSURE_NOT_SUPPLIED"))
        self.assertEqual(c.parse_runtime_adjusted_kelly_status("UNAVAILABLE: no validated joint optimizer"),
                         (None, None))

    def test_unknown_status_text_is_refused_not_guessed(self):
        with self.assertRaises(c.ContractError):
            c.parse_runtime_adjusted_kelly_status("PORTFOLIO_CERTIFIED?? maybe")


class Validator(unittest.TestCase):
    def test_clean_rows_pass(self):
        rows = [v1_row(), v1_row(quote_id="BOVADA:2", side="Home", model_status="NOT_EVALUATED_BY_MODEL",
                                original_tier="NONE", status="NOT_EVALUATED_BY_MODEL")]
        self.assertEqual(c.validate_v1(rows), [])

    def test_duplicate_row_key_is_reported(self):
        self.assertTrue(any("DUPLICATE_ROW_KEY" in p for p in c.validate_v1([v1_row(), v1_row()])))

    def test_not_evaluated_side_may_not_carry_a_tier_or_pricing(self):
        bad = v1_row(model_status="NOT_EVALUATED_BY_MODEL", status="NOT_EVALUATED_BY_MODEL", original_tier="Pass")
        self.assertTrue(any("NOT_EVALUATED_TIER" in p for p in c.validate_v1([bad])))
        bad = v1_row(model_status="NOT_EVALUATED_BY_MODEL", status="NOT_EVALUATED_BY_MODEL", original_tier="NONE",
                     ev=0.1)
        self.assertTrue(any("NOT_EVALUATED_PRICED" in p for p in c.validate_v1([bad])))

    def test_research_values_need_a_source_and_never_authorize(self):
        bad = v1_row(research_p_win=0.5)
        self.assertTrue(any("RESEARCH_WITHOUT_SOURCE" in p for p in c.validate_v1([bad])))
        bad = v1_row(research_p_win=0.5, research_probability_source="BROAD_V3", research_authorization="AUTHORIZED")
        self.assertTrue(any("RESEARCH_AUTHORIZATION" in p for p in c.validate_v1([bad])))

    def test_adjusted_kelly_needs_certification_and_exposure_status(self):
        bad = v1_row(adjusted_kelly=0.02)
        self.assertTrue(any("ADJUSTED_KELLY_UNLABELLED" in p for p in c.validate_v1([bad])))
        bad = v1_row(adjusted_kelly=0.02, adjusted_kelly_certification="SHADOW_ONLY",
                     adjusted_kelly_exposure_status="OPEN_EXPOSURE_NOT_SUPPLIED")
        self.assertTrue(any("ADJUSTED_KELLY_VOCABULARY" in p for p in c.validate_v1([bad])))

    def test_unknown_start_time_is_never_invented(self):
        bad = v1_row(start_time_status="UNKNOWN_NOT_SUPPLIED", start_time_utc="2026-11-28T23:00:00+00:00")
        self.assertTrue(any("START_TIME_INVENTED" in p for p in c.validate_v1([bad])))


class PositiveEvView(unittest.TestCase):
    def test_one_row_per_side_release_with_basis_label(self):
        both = v1_row(quote_id="BOVADA:1", ev=0.02, research_ev=0.05, research_probability_source="BROAD_V3")
        research_only = v1_row(quote_id="BOVADA:2", model_status="EVALUATED", status="PASS", ev=None, research_ev=0.01,
                               research_probability_source="BROAD_V3")
        negative = v1_row(quote_id="BOVADA:3", ev=-0.01, research_ev=-0.02, research_probability_source="BROAD_V3")
        unevaluated = v1_row(quote_id="BOVADA:4", model_status="NOT_EVALUATED_BY_MODEL", original_tier="NONE",
                             status="NOT_EVALUATED_BY_MODEL", research_ev=0.03, research_probability_source="BROAD_V3")
        view = c.positive_ev_view([both, research_only, negative, unevaluated])
        self.assertEqual([(r["quote_id"], r["ev_signal_basis"]) for r in view],
                         [("BOVADA:1", "ORIGINAL_MODEL"), ("BOVADA:2", "RESEARCH_BROAD_V3"),
                          ("BOVADA:4", "RESEARCH_BROAD_V3")])

    def test_view_never_changes_rows(self):
        rows = [v1_row(ev=0.02)]
        before = [dict(r) for r in rows]
        c.positive_ev_view(rows)
        self.assertEqual(rows, before)


@unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
class NbaGoldenMerge(unittest.TestCase):
    """Nov 28 verified board through both NBA paths merged into v1 (resolves N1 divergences D1-D3)."""

    @classmethod
    def setUpClass(cls):
        import json
        from gambling.pipeline import nba_runtime as rt
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        now = json.loads((GOLDEN / "MANIFEST.json").read_text(encoding="utf-8"))["now_utc"][:19] + "+00:00"
        rt.score(GOLDEN / "inputs" / "quotes.csv", root / "capture", HISTORY, date="2026-11-28",
                 verification="VERIFIED", note="native capture", scored_utc=now)
        rt.score(GOLDEN / "expected" / "2026-11-28_nba_quotes.json", root / "paste", HISTORY,
                 as_of_utc=SNAPSHOT_AS_OF, verification="PROVISIONAL", note="same board pasted", scored_utc=now)
        cls.capture = read(root / "capture" / "all_scored.csv")
        cls.paste = read(root / "paste" / "all_scored.csv")
        cls.daily = read(GOLDEN / "expected" / "betsheet.csv")
        cls.v1 = c.merge_nba_runtime(cls.daily, cls.capture)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_row_conservation_and_no_double_counting(self):
        # 64 runtime rows (60 broad + 4 original) and 60 daily rows collapse to 60 v1 rows
        self.assertEqual((len(self.capture), len(self.daily), len(self.v1)), (64, 60, 60))
        self.assertEqual(len({(r["quote_id"], r["model_release_id"]) for r in self.v1}), 60)
        self.assertEqual(c.validate_v1(self.v1), [])
        for r in self.v1:   # core columns are the daily sheet's, unaltered
            d = next(x for x in self.daily if x["quote_id"] == r["quote_id"] and x["model_release_id"] == r["model_release_id"])
            for col in COLUMNS:
                self.assertEqual("" if r[col] is None else str(r[col]), d[col], col)

    def test_d1_unevaluated_sides_keep_none_tier_and_the_v3_label_moves_to_research(self):
        ne = [r for r in self.v1 if r["model_status"] == "NOT_EVALUATED_BY_MODEL"]
        self.assertEqual(len(ne), 30)
        self.assertEqual({r["original_tier"] for r in ne}, {"NONE"})
        self.assertEqual({r["research_tier"] for r in ne}, {"Pass"})
        self.assertTrue(all(r["ev"] in (None, "") and r["full_kelly"] in (None, "") for r in ne))

    def test_d2_one_adjusted_kelly_vocabulary_with_exposure_status(self):
        with_ak = [r for r in self.v1 if r["adjusted_kelly"] not in (None, "")]
        self.assertEqual(len(with_ak), 4)
        self.assertEqual({r["adjusted_kelly_certification"] for r in with_ak}, {"LEGACY_NOT_PORTFOLIO_CERTIFIED"})
        self.assertEqual({r["adjusted_kelly_exposure_status"] for r in with_ak}, {"OPEN_EXPOSURE_NOT_SUPPLIED"})
        self.assertTrue(all(r["adjusted_kelly_exposure_status"] in (None, "") for r in self.v1 if r not in with_ak))

    def test_d3_broad_v3_probability_is_research_only(self):
        self.assertTrue(all(r["research_p_win"] not in (None, "") for r in self.v1))
        self.assertEqual({r["research_authorization"] for r in self.v1}, {"RESEARCH_ONLY_NOT_AUTHORIZED"})
        self.assertEqual({r["research_probability_source"] for r in self.v1}, {"BROAD_V3_CALIBRATED"})
        self.assertEqual({r["research_release_id"] for r in self.v1}, {"NBA_V3_FULL_MARKET_20261122"})
        # frozen-scorer probability columns stay empty where the frozen scorer gave none
        self.assertEqual(sum(1 for r in self.v1 if r["p_win"] in (None, "")), 56)

    def test_columns_dropped_as_derived_are_recomputable_from_kept_fields(self):
        for r in self.capture:
            odds = float(r["American Odds"])
            b = odds / 100 if odds > 0 else 100 / -odds
            pw, pl = float(r["P(Win)"]), float(r["P(Loss)"])
            cond = pw / (pw + pl)
            be = 1 / (1 + b)
            for col, want in (("P(Win|Decisive)", cond), ("Break-even P(Win|Decisive)", be),
                              ("Probability Edge", cond - be), ("EV | Decisive (conditional)", b * cond - (1 - cond))):
                self.assertAlmostEqual(float(r[col]), want, places=12, msg=(col, r["Contract ID"]))
            self.assertTrue(r["EV Basis"].startswith("UNCONDITIONAL_PUSH_AWARE"))
            self.assertAlmostEqual(float(r["EV (per 1u risked)"]), b * pw - pl, places=12)

    def test_paste_and_capture_give_the_same_research_columns(self):
        from_paste = c.merge_nba_runtime(self.daily, self.paste)
        research = [x for x in c.V1_COLUMNS if x.startswith("research_")]
        for a, b in zip(self.v1, from_paste):
            self.assertEqual({k: a[k] for k in research}, {k: b[k] for k in research})

    def test_positive_ev_view_counts_each_contract_release_once(self):
        runtime_positive = [r for r in self.capture if float(r["EV (per 1u risked)"]) > 0]
        view = c.positive_ev_view(self.v1)
        keys = [(r["quote_id"], r["model_release_id"]) for r in view]
        self.assertEqual(len(keys), len(set(keys)))
        both = Counter((r["Event ID"], r["Market"], r["Side"], r["Release ID"]) for r in runtime_positive)
        self.assertEqual(len(view), len(runtime_positive) - sum(1 for n in both.values() if n > 1))
        self.assertTrue(any(n > 1 for n in both.values()), "fixture should exercise the double-count case")

    def test_a_disagreeing_original_row_is_a_conflict_not_a_silent_choice(self):
        tampered = [dict(r) for r in self.capture]
        row = next(r for r in tampered if r["Signal Class"] == "Original production tier")
        row["EV (per 1u risked)"] = str(float(row["EV (per 1u risked)"]) + 0.01)
        with self.assertRaises(c.ContractError):
            c.merge_nba_runtime(self.daily, tampered)

    def test_unmatched_runtime_rows_are_refused(self):
        extra = [dict(r) for r in self.capture] + [dict(self.capture[0], **{"Price ID": "999", "Event ID": "nope",
                                                                           "Contract ID": "nope|x"})]
        with self.assertRaises(c.ContractError):
            c.merge_nba_runtime(self.daily, extra)


if __name__ == "__main__":
    unittest.main()
