"""Verify exact workbook terms without promoting price coincidences to a market label."""
import unittest

import edition_workbook_cells as book


class WorkbookCells(unittest.TestCase):
    def test_archive_terms(self):
        data = book.records(book.local(book.HERE/"edition_workbook_cells.csv",
            "98bfcfb667df9f7804937518c3f70588ba9efcb1616a888d44df1d8367d88c9d"))
        boards = {(b["OU"]["game_id"],b["OU"]["capture_utc"]):b for b in book.candidates()}
        self.assertEqual((len(data),len(boards),len({s["game_id"] for s in data})),(20,20,12))
        for s in data:
            markets = boards.pop((s["game_id"],s["capture_utc"]))
            q = markets["OU"]
            for k in ("response_sha256","event_id","price_source_row","date","edition","away","home"):
                self.assertEqual(s[k],q[k])
            self.assertEqual(s["U"].strip(),q["american"]+"/"+q["other_american"])
            self.assertEqual(float(s["T"]),float(q["handicap"]))
            self.assertEqual([s[k] for k in ("R","S","AL","AM")],[""]*4)
            self.assertEqual((s["q_anchor"],s["q_source"],s["q_cached"],s["q_status"]),
                ("Q2597","R"+s["price_source_row"],"1.5","FORMULA_BLANK_INPUT"))
            self.assertEqual((s["ambiguous"],s["forecast_issuance"],s["replay"]),("1","UNVERIFIED","BLOCKED"))
            o,p = int(s["O"]),int(s["P"])
            self.assertEqual(book.compare(o,p,markets),s["op_equal"])
            for k in ("ML","PL","OU"):
                r = markets[k]
                a,b = (100 if r[col]=="EVEN" else int(r[col]) for col in ("american","other_american"))
                self.assertEqual(sorted((o,p))==sorted((a,b)),k+"_" in s["op_equal"])
                if k=="ML":
                    self.assertEqual(r["side"],"H")
                    self.assertEqual((b,a)==(o,p),"ML_reversed" in s["op_equal"])
        self.assertEqual(sum("ML_" in r["op_equal"] for r in data),15)
        self.assertEqual(len({r["game_id"] for r in data if "ML_" in r["op_equal"]}),12)
        self.assertEqual(sum("PL_" in r["op_equal"] for r in data),0)
        self.assertEqual(sum("OU_" in r["op_equal"] for r in data),4)

    def test_multiple_matches_remain_visible(self):
        example = {"OU":dict(american="EVEN",other_american="-120"),
                   "ML":dict(american="-120",other_american="+100")}
        self.assertEqual(book.compare(100,-120,example),"ML_reversed OU_as_quoted")
        self.assertEqual(book.compare(105,-125,example),"")
