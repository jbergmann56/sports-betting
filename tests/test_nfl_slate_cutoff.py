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

from gambling.db.migrate import apply_migrations, connect
from gambling.models.nfl import live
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
        self.assertEqual(cur["NFL_W8_FULL_SLOPE_20261026"], ("CHALLENGER", 0, 0))
        self.assertEqual(n_new, n_old)            # same frozen files
        self.assertEqual(before, "CHAMPION")      # history before the decision is unchanged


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

    def test_frozen_fallback_does_not(self):
        want, got = self._run("w12", live.CUTOFF_FROZEN)
        self.assertGreaterEqual(len(_mismatches(want, got)), 10)


if __name__ == "__main__":
    unittest.main()
