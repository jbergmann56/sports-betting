"""Berg's 2026-12-25 override: the W8 postseason model is NCAAFB's 2026 postseason moneyline champion and the
regular-season models are challengers, from 2026-12-26 05:19 UTC. Earlier rows keep their roles; sealed release
records are unchanged; the champion has no validated sizing."""
import tempfile
import unittest
from pathlib import Path

from gambling.betsheets.ncaafb import master_sheet as ms
from gambling.betsheets.ncaafb import model_comparison as mc
from gambling.db.migrate import apply_migrations, connect

W8 = "NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220"
PP = "NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028"
ML = "EXISTING-W8PLUS-ML-UNCHANGED"
P6 = "NCAAFB_JOINT_ANALOG_P6_20261219_V1"
BEFORE, AFTER = "2026-12-25T13:30:12+00:00", "2026-12-26T13:30:12+00:00"


def row(model, score=AFTER, ev="0.25", production="NO", tier="Research only", **kw):
    base = dict(matchup="UTSA @ Air Force", market="Moneyline", side="Away", line="", odds="290",
                model_version=model, tier=tier, segment="", p_win="0.52", p_push="0", ev=ev,
                numeric_score_status="SCORED_EV", event_id="500", quote_id="Q1",
                quote_as_of_utc=score, score_utc=score, production=production, full_kelly="0.1")
    base.update(kw)
    return base


class Roles(unittest.TestCase):
    def test_champion_and_challengers_after_the_override(self):
        self.assertEqual(mc.role(row(W8)), ("Postseason champion", "Production"))
        self.assertEqual(mc.role(row(PP)), ("Regular-season challenger", "Challenger"))
        self.assertEqual(mc.role(row(ML))[1], "Challenger")

    def test_rows_scored_before_the_override_keep_their_original_roles(self):
        self.assertEqual(mc.role(row(W8, score=BEFORE)), ("Postseason challenger", "Research"))
        self.assertEqual(mc.role(row(PP, score=BEFORE)), ("Champion", "Production"))
        self.assertFalse(mc.overridden(row(W8, score=BEFORE)))

    def test_exact_effective_time_and_unparseable_times(self):
        self.assertTrue(mc.overridden(row(W8, score=mc.OVERRIDE_UTC)))
        self.assertTrue(mc.overridden(row(W8, score="2026-12-26T05:19:00Z")))
        self.assertFalse(mc.overridden(row(W8, score="")))
        self.assertFalse(mc.overridden(row(W8, score="not a time")))

    def test_other_models_are_untouched(self):
        self.assertEqual(mc.role(row(P6)), ("Phase 6", "Research"))
        self.assertFalse(mc.overridden(row(P6)))

    def test_comparison_columns_keep_their_names(self):
        self.assertEqual(mc.ROLES[W8][0], "Postseason challenger")  # column labels are identities, not roles


class Sheet(unittest.TestCase):
    def table(self, rows):
        return [r for r in ms.table(rows, [], None) if r["Matchup"] != "NOTE"]

    def test_positive_champion_row_is_production_qualified_without_sizing(self):
        out, = self.table([row(W8)])
        self.assertEqual(out["Model"], "Postseason champion")
        self.assertEqual(out["Model Role"], "Production")
        self.assertEqual(out["Qualification"], "Production-qualified (user override 2026-12-25)")
        self.assertEqual(out["Adjusted Kelly"], ms.DASH)
        self.assertIn("no validated sizing", out["Adjusted Kelly Basis"])

    def test_regular_season_row_flagged_by_its_own_release_becomes_challenger(self):
        out, = self.table([row(PP, production="YES", tier="B")])
        self.assertEqual(out["Qualification"], "Challenger (user override 2026-12-25)")
        self.assertEqual(out["Model Role"], "Challenger")

    def test_before_the_override_the_original_qualification_stands(self):
        early, = self.table([row(W8, score=BEFORE)])
        self.assertEqual(early["Qualification"], "Research")
        original, = self.table([row(PP, score=BEFORE, production="YES", tier="B")])
        self.assertEqual(original["Qualification"], "Production-qualified")

    def test_sealed_fields_are_not_rewritten(self):
        r = row(W8)
        before = dict(r)
        self.table([r])
        self.assertEqual(r, before)

    def test_note_explains_the_override(self):
        note = ms.table([row(W8)], [], None)[-1]["Selection"]
        self.assertIn("Berg's override", note)
        self.assertIn("kept this model in research", note)


class Registry(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.con = connect(Path(self.tmp.name) / "g.sqlite")
        apply_migrations(self.con)

    def tearDown(self):
        self.con.close()
        self.tmp.cleanup()

    def current(self, release):
        return tuple(self.con.execute("SELECT role, scoring_authority, wagering_authorized, evidence_level "
                                      "FROM current_release_status WHERE release_id = ?", (release,)).fetchone())

    def at(self, release, when):
        return self.con.execute(
            "SELECT role FROM release_status_history WHERE release_id = ? "
            "AND julianday(effective_from_utc) <= julianday(?) "
            "AND (effective_until_utc IS NULL OR julianday(effective_until_utc) > julianday(?))",
            (release, when, when)).fetchone()[0]

    def test_current_roles(self):
        self.assertEqual(self.current(W8), ("CHAMPION", 1, 1, "USER_CONFIRMED"))
        self.assertEqual(self.current("NCAAFB_SPREAD_PP_V2_20261028"), ("CHALLENGER", 0, 0, "USER_CONFIRMED"))
        self.assertEqual(self.current("NCAAFB_ML_W8PLUS_RULE"), ("CHALLENGER", 0, 0, "USER_CONFIRMED"))

    def test_history_is_preserved_for_earlier_quotes(self):
        self.assertEqual(self.at("NCAAFB_SPREAD_PP_V2_20261028", "2026-12-20T12:00:00+00:00"), "CHAMPION")
        self.assertEqual(self.at("NCAAFB_ML_W8PLUS_RULE", "2026-12-20T12:00:00+00:00"), "CHAMPION")
        self.assertEqual(self.at(W8, "2026-12-27T12:00:00+00:00"), "CHAMPION")
        n = self.con.execute("SELECT COUNT(*) FROM model_release_status WHERE release_id = 'NCAAFB_SPREAD_PP_V2_20261028'").fetchone()[0]
        self.assertEqual(n, 2)

    @unittest.skipUnless(__import__('importlib').util.find_spec('numpy'), 'numpy not installed (offline CI)')
    def test_identity_is_pinned_in_the_notes_not_as_artifact_rows(self):
        from gambling.betsheets.ncaafb.morning_challenger import PIN
        notes, = self.con.execute("SELECT artifact_notes FROM model_releases WHERE release_id = ?", (W8,)).fetchone()
        self.assertIn(PIN, notes)
        rows = self.con.execute("SELECT COUNT(*) FROM model_release_artifacts WHERE release_id = ?", (W8,)).fetchone()[0]
        self.assertEqual(rows, 0)  # private files: artifact verification on other machines must not fail

    def test_registry_and_sheet_use_the_same_effective_time(self):
        when = self.con.execute("SELECT effective_from_utc FROM model_release_status WHERE release_id = ? "
                                "AND role = 'CHAMPION'", (W8,)).fetchone()[0]
        self.assertEqual(when, mc.OVERRIDE_UTC)



@unittest.skipUnless(__import__('importlib').util.find_spec('numpy'), 'numpy not installed (offline CI)')
class Board(unittest.TestCase):
    def board(self, r):
        from gambling.betsheets.ncaafb.morning_view import board_row
        r = dict(r, start_utc="2026-12-27T00:00:00Z", status_reason="Research only, zero allocation",
                 quote_status="OFFERED_PREGAME", adjusted_kelly="0.0", selection="UTSA")
        return board_row(r, {}, mc.RESEARCH)

    def test_champion_row_shows_role_and_no_adjusted_kelly(self):
        item = self.board(row(W8))
        self.assertEqual((item["role"], item["adjusted"], item["diagnostic"]), ("Champion", None, False))
        self.assertTrue(any("user override 2026-12-25" in d for d in item["details"]))

    def test_before_the_override_the_row_stays_research(self):
        item = self.board(row(W8, score=BEFORE))
        self.assertEqual((item["role"], item["adjusted"], item["diagnostic"]), ("Research", 0.0, True))


if __name__ == "__main__":
    unittest.main()
