import hashlib
import io
import unittest
import zipfile

import oct27_authority as a


class OctoberAuthorityTests(unittest.TestCase):
    def test_exact_member_hash_and_duplicates(self):
        digest = hashlib.sha256(b"example").hexdigest()
        with zipfile.ZipFile(io.BytesIO(), "w") as z:
            z.writestr("one", b"example")
            log = {}
            a.linked(z, {"model": digest}, log)
            self.assertEqual(log["model"]["path"], "one")
            with self.assertRaises(AssertionError):
                a.linked(z, {"source": "absent"}, log)
            z.writestr("two", b"example")
            with self.assertRaises(AssertionError):
                a.linked(z, {"ambiguous": digest}, log)

    def test_null_sizing_cannot_be_zero_filled(self):
        blocked = dict(status="SIZING_BLOCKED_NO_CALIBRATED_POSTERIOR", adjusted_kelly="", recommended_stake="")
        self.assertEqual(a.sizing_status(blocked), blocked["status"])
        with self.assertRaises(AssertionError):
            a.sizing_status(dict(blocked, adjusted_kelly="0"))
        with self.assertRaises(AssertionError):
            a.sizing_status(dict(blocked, status="NO_NORMAL_WAGER", adjusted_kelly="0", recommended_stake="1"))
        with self.assertRaises(ValueError):
            a.sizing_status(dict(blocked, status="UNKNOWN"))

    def test_source_identity_and_push_mass(self):
        game = dict(id=1, startTimeUTC="2026-10-28T00:30:00Z", awayTeam={"abbrev": "A"}, homeTeam={"abbrev": "B"})
        quote = dict(date=a.DAY, away="A", home="B", total="6", over_price="-110")
        row = dict(game_id="1", start_utc=game["startTimeUTC"], game="A @ B", selection="Over", market="OU",
                   date=a.DAY, line=6, model=a.CHALLENGER, american_odds=-110, source_label="BetUS direct page",
                   model_p_win=.5, model_p_push=.1, model_p_loss=.4)
        h = dict(game="A @ B", selection="Over", line=6, american_odds=-110, v15_p=.5, wager_authorized=False)
        v = dict(game="A@B", date=a.DAY, selection="Over", total="6", odds="-110", p_win=".5", p_loss=".4", p_push=".1")
        args = quote, game, h, v, {"model_p_win": None}
        self.assertEqual(a.paired(row, *args), [.5, .4, .1])
        for mutation in (dict(model_p_push=0), dict(source_label="Bovada"), dict(american_odds=110),
                         dict(line=6.5), dict(start_utc=""), dict(game_id="2"), dict(game="B @ A")):
            with self.assertRaises(AssertionError):
                a.paired(dict(row, **mutation), *args)
