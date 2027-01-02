import unittest

import live_identity as li


class LiveIdentityTests(unittest.TestCase):
    def setUp(self):
        self.prefix = "https://www.bovada.lv/services/sports/event/coupon/events/A/description/"
        self.event = dict(id=12722419,type="GAMEEVENT",sport="HCKY",competitionId="23142",
            competitors=[dict(home=True,name="Carolina Hurricanes"),
                         dict(home=False,name="New Jersey Devils")],
            description="New Jersey Devils @ Carolina Hurricanes",startTime=720000,live=True)
        self.game = dict(game_id="1",season_label="test",away_abbr="NJD",home_abbr="CAR",
                         start_time_utc="1970-01-01T00:00:00Z")

    def test_scope(self):
        for path,kind in (("","mixed"),("hockey/","hockey"),("hockey/nhl","nhl"),
                          ("hockey/nhl/other",None),("basketball",None)):
            self.assertEqual(li.category(self.prefix+path+"?liveOnly=true"),kind)

    def test_scope_exclusions(self):
        for q in ("liveOnly=false","liveOnly=true&liveOnly=false","other=liveOnly=true",""):
            self.assertIsNone(li.category(self.prefix+"?"+q))
        self.assertIsNone(li.category(self.prefix.replace("bovada.lv","example.org")+"?liveOnly=true"))

    def check_event(self,refs,ids,clock="19700101000500"):
        return li.classify(self.event,clock,[self.game],refs,ids)

    def test_confirm(self):
        row=self.check_event({"12722419":dict(game="1",status="CONTROL")},{"12722419"})
        self.assertEqual((row["status"],row["book_delta"],row["capture_delta"]),("CONFIRMED",720,300))

    def test_conflict(self):
        row=self.check_event({"12722419":dict(game="2",status="CONTROL")},{"12722419"})
        self.assertEqual(row["status"],"CONFLICT")

    def test_no_nearest_id(self):
        self.assertEqual(self.check_event({},{"12722418"})["status"],"UNLISTED")

    def test_new_identity(self):
        row=self.check_event({},{"12722419"})
        self.assertEqual((row["status"],row["eligible_sides"]),("INCREMENTAL",0))

    def test_before_schedule_is_ineligible(self):
        row=self.check_event({},{"12722419"},"19691231235900")
        self.assertLess(row["capture_delta"],0)
        self.assertEqual((row["eligible_sides"],row["replay"]),(0,"BLOCKED"))

    def test_reject_unknown_live_state(self):
        self.event["live"]=False
        with self.assertRaises(AssertionError):
            self.check_event({},set())

    def test_changed_metadata(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as folder:
            with self.assertRaises(AssertionError):
                li.manifest(li.Path(folder))
