"""NFL slate-cutoff champion (decision 2026-12-08, migration 0013).

* The SLATE driver differs from the frozen-literal driver only in the feature call.
* Parity: the frozen REV2-CAL/W8 files on slate-cutoff features reproduce ChatGPT NFL Authority V1
  (Week 11, Nov 17, Nov 18, Week 12 replays) exactly: selection, tier and calibrated probability.
* The FROZEN fallback does not (the reason for the decision).
* The registry has the slate release as champion and the old release as a SHADOW comparison.
"""
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from gambling.core.quotes import QuoteSide
from gambling.db.migrate import apply_migrations, connect
from gambling.models.nfl import live
from gambling.models.nfl.rev2_legacy import (CHALLENGER, CHALLENGER_SLATE, CHAMPION, CHAMPION_SLATE,
                                             adapt_dual_sheet)
from gambling.pipeline.nfl import RUN_MAPPINGS, SHEET_RELEASES
from tests.test_nba_adapter import MODEL_ENV

FIX = Path(__file__).parent / "fixtures" / "chatgpt_nfl_authority_v1"
FROZEN_CALL = "features=team_features(completed,2026,12,{})"
SLATE_CALL = ("features=team_features(pd.concat([completed,raw[(raw.season==2026)&(raw.week==12)]"
              ".assign(away_score=np.nan,home_score=np.nan)],ignore_index=True),2026,12,{})")


def _ours(rows):
    out = {}
    for r in rows:
        g = f"{r['away']}@{r['home']}|{r['market']}"
        if r["champion_selection"]:
            out["CHAMPION|" + g] = dict(selection=r["champion_selection"], tier=r["champion_tier"],
                                        p=float(r["champion_p"]) if r["champion_p"] else None)
        if r["challenger_selection"]:
            out["CHALLENGER|" + g] = dict(selection=r["challenger_selection"], tier=None,
                                          p=float(r["challenger_p"]) if r["challenger_p"] else None)
    return out


def _mismatches(want, got):
    bad = []
    for k, w in want.items():
        g = got.get(k)
        if g is None or g["selection"] != w["selection"] or g["tier"] != w["tier"] \
                or (w["p"] is None) != (g["p"] is None) or (w["p"] is not None and abs(w["p"] - g["p"]) > 1e-12):
            bad.append(k)
    bad += [k for k in got if k.startswith("CHALLENGER|") and k not in want]
    return bad


class SlateDriverTextTests(unittest.TestCase):
    def test_slate_driver_changes_only_the_feature_call(self):
        frozen = live.driver_text(12, "2026-11-25", 13)
        slate = live.driver_text(12, "2026-11-25", 13, feature_cutoff=live.CUTOFF_SLATE)
        self.assertEqual(frozen.count(FROZEN_CALL), 1)
        self.assertEqual(slate, frozen.replace(FROZEN_CALL, SLATE_CALL))

    def test_unknown_cutoff_is_refused(self):
        with self.assertRaises(ValueError):
            live.driver_text(12, "2026-11-25", 13, feature_cutoff="LATEST")


class RegistryTests(unittest.TestCase):
    def test_slate_release_is_champion_and_old_release_is_shadow(self):
        with tempfile.TemporaryDirectory() as d:
            con = connect(Path(d) / "x.sqlite")
            apply_migrations(con)
            cur = {r[0]: r[1:] for r in con.execute(
                "SELECT release_id, role, scoring_authority, wagering_authorized FROM current_release_status "
                "WHERE sport='NFL'")}
            n_new = con.execute("SELECT count(*) FROM model_release_artifacts "
                                "WHERE release_id='NFL_REV2_CAL_SLATE_20261208'").fetchone()[0]
            n_old = con.execute("SELECT count(*) FROM model_release_artifacts "
                                "WHERE release_id='NFL_REV2_CAL_20261024'").fetchone()[0]
            before = con.execute(
                "SELECT role FROM release_status_history WHERE release_id='NFL_REV2_CAL_20261024' "
                "AND julianday(effective_from_utc) <= julianday('2026-11-29T18:00:00+00:00') "
                "AND (effective_until_utc IS NULL OR julianday(effective_until_utc) > "
                "julianday('2026-11-29T18:00:00+00:00'))").fetchone()[0]
            con.close()
        self.assertEqual(cur["NFL_REV2_CAL_SLATE_20261208"], ("CHAMPION", 1, 1))
        self.assertEqual(cur["NFL_REV2_CAL_20261024"], ("SHADOW", 0, 0))
        self.assertEqual(n_new, n_old)            # same frozen files
        self.assertEqual(before, "CHAMPION")      # history before the decision is unchanged

    def test_w8_slate_release_is_challenger_and_old_w8_is_shadow(self):
        """Decision 2026-12-08 (migration 0014): CHALLENGER only, no scoring authority, no wagering."""
        with tempfile.TemporaryDirectory() as d:
            con = connect(Path(d) / "x.sqlite")
            apply_migrations(con)
            cur = {r[0]: r[1:] for r in con.execute(
                "SELECT release_id, role, scoring_authority, wagering_authorized FROM current_release_status "
                "WHERE sport='NFL'")}
            n_new = con.execute("SELECT count(*) FROM model_release_artifacts WHERE release_id=?",
                                (CHALLENGER_SLATE,)).fetchone()[0]
            n_old = con.execute("SELECT count(*) FROM model_release_artifacts WHERE release_id=?",
                                (CHALLENGER,)).fetchone()[0]
            same = con.execute(
                "SELECT count(*) FROM model_release_artifacts a JOIN model_release_artifacts b "
                "ON a.location=b.location AND a.sha256=b.sha256 AND a.artifact_role=b.artifact_role "
                "WHERE a.release_id=? AND b.release_id=?", (CHALLENGER_SLATE, CHALLENGER)).fetchone()[0]
            before = con.execute(
                "SELECT role FROM release_status_history WHERE release_id=? "
                "AND julianday(effective_from_utc) <= julianday('2026-11-29T18:00:00+00:00') "
                "AND (effective_until_utc IS NULL OR julianday(effective_until_utc) > "
                "julianday('2026-11-29T18:00:00+00:00'))", (CHALLENGER,)).fetchone()[0]
            n_champions = con.execute("SELECT count(*) FROM current_release_status WHERE sport='NFL' "
                                      "AND role='CHAMPION'").fetchone()[0]
            con.close()
        self.assertEqual(cur[CHALLENGER_SLATE], ("CHALLENGER", 0, 0))
        self.assertEqual(cur[CHALLENGER], ("SHADOW", 0, 0))
        self.assertEqual(cur[CHAMPION_SLATE], ("CHAMPION", 1, 1))   # untouched by 0014
        self.assertEqual(n_champions, 1)
        self.assertGreater(n_new, 0)
        self.assertEqual(n_new, n_old)            # artifact rows copied from the old W8 release
        self.assertEqual(same, n_old)             # identical location, hash and role
        self.assertEqual(before, "CHALLENGER")    # history before the decision is unchanged


class RunMappingTests(unittest.TestCase):
    def test_slate_run_maps_both_columns_to_slate_releases(self):
        self.assertEqual(RUN_MAPPINGS[live.CUTOFF_SLATE],
                         ((CHAMPION_SLATE, "champion", "CHAMPION"), (CHALLENGER_SLATE, "challenger", "CHALLENGER")))

    def test_frozen_run_maps_both_columns_to_shadow_comparisons(self):
        self.assertEqual(RUN_MAPPINGS[live.CUTOFF_FROZEN],
                         ((CHAMPION, "champion", "SHADOW"), (CHALLENGER, "challenger", "SHADOW")))

    def test_sheet_has_every_release_once(self):
        self.assertEqual(sorted(SHEET_RELEASES), sorted([CHAMPION_SLATE, CHALLENGER_SLATE, CHAMPION, CHALLENGER]))
        mapped = [m[0] for v in RUN_MAPPINGS.values() for m in v]
        self.assertEqual(sorted(mapped), sorted(SHEET_RELEASES))


@unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
class ChatGptAuthorityParityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exp = json.loads((FIX / "expected.json").read_text(encoding="utf-8"))
        cls.games = live.read_games(FIX / "history.csv")
        cls.tmp = tempfile.TemporaryDirectory()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def _run(self, tag, cut):
        run = self.exp["runs"][tag]
        wi = live.week_inputs(self.games, run["week"])
        res = live.run_week_scorer(Path(self.tmp.name) / tag / cut, FIX / run["board"], FIX / "history.csv",
                                   run["week"], wi["cutoff"], wi["prev_games"], feature_cutoff=cut)
        return run["rows"], _ours(res["rows"])

    def test_slate_cutoff_reproduces_chatgpt_authority_v1(self):
        for tag in self.exp["runs"]:
            with self.subTest(run=tag):
                want, got = self._run(tag, live.CUTOFF_SLATE)
                self.assertEqual(_mismatches(want, got), [])

    def test_challenger_slate_release_reproduces_chatgpt_through_the_pipeline_mapping(self):
        """The pipeline's own slate mapping + adapter record the ChatGPT-verified W8 selections under the new release."""
        n_checked = 0
        for tag, run in self.exp["runs"].items():
            with self.subTest(run=tag):
                wi = live.week_inputs(self.games, run["week"])
                board = json.loads((FIX / run["board"]).read_text(encoding="utf-8"))
                quotes = []
                for i, (away, home, sp, sp_a, sp_h, ml_a, ml_h, tot, ov, un) in enumerate(board):
                    ev = f"{tag}-{i}"
                    for mk, sd, sel, line, odds in (
                            ("Spread", "Away", away, sp, sp_a), ("Spread", "Home", home, -sp, sp_h),
                            ("Moneyline", "Away", away, None, ml_a), ("Moneyline", "Home", home, None, ml_h),
                            ("Total", "Over", "Over", tot, ov), ("Total", "Under", "Under", tot, un)):
                        quotes.append(QuoteSide("NFL", ev, "2026-01-01T00:00:00+00:00", away, home, mk, sd, sel,
                                                line, float(odds), f"BOVADA:{ev}:{mk}:{sd}", "2026-01-01T00:00:00+00:00",
                                                "OFFERED_PREGAME", "Bovada", ""))
                res = live.run_week_scorer(Path(self.tmp.name) / ("map" + tag), FIX / run["board"],
                                           FIX / "history.csv", run["week"], wi["cutoff"], wi["prev_games"],
                                           feature_cutoff=live.CUTOFF_SLATE)
                scores = adapt_dual_sheet(res["rows"], quotes, None, "", mapping=RUN_MAPPINGS[live.CUTOFF_SLATE])
                self.assertEqual({s.release_id for s in scores}, {CHAMPION_SLATE, CHALLENGER_SLATE})
                self.assertEqual({s.recorded_role for s in scores if s.release_id == CHALLENGER_SLATE},
                                 {"CHALLENGER"})
                by_quote = {q.quote_id: q for q in quotes}
                for k, w in run["rows"].items():
                    who, game, market = k.split("|")
                    if who != "CHALLENGER":
                        continue
                    away, home = game.split("@")
                    hit = [s for s in scores
                           if s.release_id == CHALLENGER_SLATE and (s.p_win is not None or s.p_win_given_decisive is not None)
                           and (by_quote[s.quote_id].away, by_quote[s.quote_id].home, by_quote[s.quote_id].market,
                                by_quote[s.quote_id].selection) == (away, home, market, w["selection"])]
                    self.assertEqual(len(hit), 1, k)
                    p = hit[0].p_win if hit[0].p_win is not None else hit[0].p_win_given_decisive
                    self.assertAlmostEqual(p, w["p"], delta=1e-12, msg=k)
                    n_checked += 1
        self.assertEqual(n_checked, 16)           # the 16 ChatGPT challenger selections named in the decision record

    def test_frozen_fallback_does_not(self):
        want, got = self._run("w12", live.CUTOFF_FROZEN)
        self.assertGreaterEqual(len(_mismatches(want, got)), 10)


if __name__ == "__main__":
    unittest.main()
