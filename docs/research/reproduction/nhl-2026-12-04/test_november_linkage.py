"""Public archive replay and negative checks for historical quote reconciliation."""
from collections import Counter
import csv
from io import StringIO
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

import november_linkage as nl
import november_receipts as nr


def rows(stem):
    return list(csv.DictReader(StringIO((nl.HERE/("november_"+stem+".csv")).read_text(encoding="utf8"))))


class TestNovember(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with TemporaryDirectory() as folder:
            folder = Path(folder)
            archive = "GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip"
            shutil.copyfile(nl.HERE.parents[3]/"data"/archive,folder/archive)
            with ZipFile(folder/archive) as z:
                (folder/"history.sqlite").write_bytes(z.read("GAMBLING_ROLLING_SCORING_HISTORY.sqlite"))
            cls.data = nl.read(folder)
        events,quotes,scores,_ = cls.data
        cls.s = next(r for r in scores if r["quote_id"] is None)
        cls.e, = [e for e in events if nl.group(e)==nl.group(cls.s)]
        cls.pool = [q for q in quotes if nl.group(q)==nl.group(cls.s)]
        cls.q,_ = nl.resolve(cls.s,cls.e,cls.pool)

    def test_history_replay(self):
        for k,v in nl.audit(*self.data).items():
            self.assertEqual(v,(nl.HERE/("november_linkage_"+k+".csv")).read_text(encoding="utf8"))
        links = rows("linkage_links")
        self.assertTrue(all(r["enrollment"]=="BLOCKED" for r in links))
        candidates = [r for r in links if not r["original_quote_id"]]
        self.assertEqual(Counter(r["matched_quote_id"] for r in candidates).most_common()[-1][1],2)
        self.assertEqual((len(links),len(candidates),len({r["matched_quote_id"] for r in candidates})),(558,64,32))
        self.assertTrue(all(r["market"]=="Spread" and r["link"]=="UNIQUE_CANDIDATE" for r in candidates))

    def test_fail_closed(self):
        for changes in (dict(quote_cohort_id="other"),dict(quote_captured_utc="2000-01-01T00:00:00Z"),
                        dict(line=-self.q["line"]),dict(odds_american=999),dict(quote_status="LIVE"),
                        dict(period="First"),dict(event_id="other")):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                nl.resolve(self.s,self.e,[dict(self.q,**changes)])
        with self.assertRaises(ValueError):
            nl.resolve(self.s,self.e,self.pool+[dict(self.q,quote_id="second")])
        with self.assertRaises(AssertionError):
            nl.resolve(dict(self.s,quote_id="other",selection_side=self.q["side"]),self.e,self.pool)
        with self.assertRaises(AssertionError):
            nl.resolve(dict(self.s,selection_side=self.q["side"]),self.e,self.pool)

    def test_no_synthetic_score(self):
        events,quotes,scores,_ = self.data
        s = next(r for r in scores if r["model_version"]=="NHL V15 Conditional Count")
        e, = [e for e in events if nl.group(e)==nl.group(s)]
        with self.assertRaises(AssertionError):
            nl.resolve(dict(s,model_probability=0.5),e,quotes)
        with self.assertRaises(AssertionError):
            list(nr.raw_sides({"live":True},e,quotes))

    def test_physical_time(self):
        games = rows("receipts_games")
        self.assertEqual((len(games),len({r["nhl_id"] for r in games}),len({r["capture"] for r in games})),(59,37,24))
        self.assertTrue(all(nl.dt(r["capture"])<min(nl.dt(r["nhl_start"]),nl.dt(r["book_start"])) for r in games))
        self.assertEqual(sum(r["book_minus_nhl_seconds"]=="480" for r in games),10)

    def test_only_retry_receipts(self):
        sides = rows("receipts_sides")
        for k in ("outcome_id","price_id","quote_id"):
            self.assertEqual(len({r[k] for r in sides}),72)
        self.assertEqual({r["quote_id"] for r in sides},{q["quote_id"] for q in self.data[1] if q["batch_id"]==nl.RETRY})
        missing = [r for r in rows("receipts_files") if r["verified"]=="0"]
        self.assertEqual({r["batch"] for r in missing},{nl.FIRST})
        self.assertEqual(sum(r["member"].endswith(".json") and "MANIFEST" not in r["member"] for r in missing),12)

    def test_chat_is_not_issuance(self):
        games = {(r["batch"],r["event_id"]):r for r in rows("receipts_games")}
        checked = nr.compare(games,self.data[0],self.data[2])
        self.assertEqual(nr.table(checked),(nl.HERE/"november_receipts_chat.csv").read_text(encoding="utf8"))
        self.assertTrue(all(r["enrollment"]=="BLOCKED" for r in checked))
        for batch in (nl.FIRST,nl.RETRY):
            subset = [r for r in checked if r["batch"]==batch]
            self.assertEqual((len(subset),sum(r["ou_match"] for r in subset),sum(r["ml_match"] for r in subset)),(12,10,7))
        self.assertEqual([r["differing_fields"] for r in checked if r["batch"]==nl.START],["under_odds"]*3)


if __name__=="__main__":
    unittest.main()
