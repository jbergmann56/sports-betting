"""Independent fixtures for the archived row selection and version checks."""
import unittest
import workbook_price_conflicts as c


def row(i,away=110,home=-130,repair=0,review=0,rev=0):
    return dict(source_row=i,source_ml_away=away,source_ml_home=home,
                opponent_repair=repair,identity_requires_review=review,reversed_orientation=rev)


class Selection(unittest.TestCase):
    def test_first_eligible_pair(self):
        group = [row(8),row(2,repair=1),row(4,review=1),row(5,130,-150)]
        self.assertEqual(c.pick(group),(5,(130,-150)))

    def test_no_pooling(self):
        self.assertIsNone(c.pick([row(1,home=None),row(2,away=None)]))

    def test_reverse(self):
        self.assertEqual(c.pick([row(1,rev=1)]),(1,(-130,110)))

    def test_combined_price_gate(self):
        self.assertIsNone(c.pick([row(1,450,450),row(2,-450,-450)]))


class History(unittest.TestCase):
    start = "2022-11-20T03:30:00Z"
    pre = "2022-11-20T03:29:59Z"
    picked = dict(ML=(-160,135),PL=(160,-185,-1.5),OU=(-115,-105,6))
    game = dict(chosen=picked,alternate=(-160,145),labels=("A","B"),
                record=dict(date="2022-11-19",away="A",home="B",start_utc=start,ML_row="1"))

    def entry(self,a="-160",b="135",day="11/19/2022",teams=("A","B")):
        return [day,*teams,"160","-185","-1.5",a,b,"6","-115/-105"]

    def check(self,rows,at=None):
        return c.inspect("g",self.game,"r",at or self.pre,c.projection_index(rows))

    def test_exact_cutoff(self):
        self.assertEqual(self.check([self.entry()])["before"],1)
        self.assertEqual(self.check([self.entry()],"2022-11-19T21:30:00-06:00")["before"],0)
        self.assertEqual(self.check([self.entry()],"2022-11-20T03:30:01Z")["before"],0)
        with self.assertRaises(AssertionError):
            c.before("2022-11-19T21:29:00",self.start)

    def test_identity(self):
        x = self.check([self.entry(day="11/20/2022"),self.entry(teams=("B","A"))])
        self.assertEqual(x["ML"],"ABSENT")

    def test_both_in_one_export(self):
        x = self.check([self.entry(),self.entry(b="145")])
        self.assertEqual((x["ML"],x["PL"],x["OU"]),("CONFLICT","SELECTED","SELECTED"))
        self.assertEqual((x["selected_seen"],x["alternate_seen"]),(1,1))

    def test_duplicate_same_prices(self):
        self.assertEqual(self.check([self.entry()]*2)["ML"],"SELECTED")

    def test_incomplete_duplicate(self):
        self.assertEqual(self.check([self.entry(),self.entry(a="")])["ML"],"INCOMPLETE")
        self.assertEqual(self.check([self.entry(a=""),self.entry(b="")])["ML"],"INCOMPLETE")

    def test_alternate_and_neither(self):
        self.assertEqual(self.check([self.entry(b="145")])["ML"],"ALTERNATE")
        self.assertEqual(self.check([self.entry(b="140")])["ML"],"NEITHER")

    def test_separate_versions(self):
        group = [self.check([self.entry()]),self.check([self.entry(b="145")])]+[self.check([])]*20
        self.assertEqual(c.summarize("g",self.game,group)["pregame_ML"],"BOTH_IN_SEPARATE_VERSIONS")

    def test_late_does_not_resolve_missing(self):
        group = [self.check([self.entry()],self.start)]+[self.check([])]*21
        r = c.summarize("g",self.game,group)
        self.assertEqual((r["pregame_ML"],r["later_selected"]),("MISSING",1))
