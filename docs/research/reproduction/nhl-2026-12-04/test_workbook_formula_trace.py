"""Independent version joins, clock checks and deliberate broken contracts."""
from collections import Counter,defaultdict
from datetime import datetime,timedelta,timezone
import unittest

from count_forward import HERE, local, records
from nhl_club_clock import index
from workbook_formula_editions import TRACE, link
from workbook_formula_trace import verify_contract, EMPTY

PINS = {
    "workbook_formula_trace":TRACE,
    "workbook_formula_editions":"2a52bb645a5f14bb4ff0d45913a18234dcb9b21025a2a04433c421f8c50dc308",
    "ml_source_trace":"ac70cdd295f48cb95e47b55732f503c3779bffdfda848c95f35c6cbeb5ff5238",
    "historical_market_workbook_row_map":"9e292e01f7f9386207c429eb0204da9b9774e69f4d301fe05dcf5b059160e55a",
    "edition_market_pairs":"c01d044e0fd7a91fc0f2ea065faea65f1b85bf35bd840b3ddb80929848b227fb",
    "all_editions_previous_game_clock":"de6e23aab2c3bb9b5cb4e4cc0e2ac309586b6d4894c61e33f8aea95ae2f62198",
}


def load(k):
    return records(local(HERE/(k+".csv"),PINS[k]))


def key(r):
    return r["game_id"],r["capture_utc"],r["response_sha256"]


class FormulaHistory(unittest.TestCase):
    def test_separate_repairs(self):
        mapped = {r["game_id"]:r for r in load("historical_market_workbook_row_map")}
        repairs = {r["game_id"]:r for r in load("ml_source_trace")}
        games = load("workbook_formula_trace")
        self.assertEqual(len({r["game_id"] for r in games}),22)
        self.assertCountEqual([int(r["source_row"]) for r in games],range(2597,2619))
        for r in games:
            gid = r["game_id"]
            self.assertEqual(mapped[gid]["workbook_source_row"],r["source_row"])
            self.assertEqual(mapped[gid]["market_pairs"],"total")
            m = repairs[gid]
            for k,v in (("selected","book"),("observation_id","observation_id"),("page_sha256","page_hash_in_archive")):
                self.assertEqual(m[k],r[v])
            self.assertEqual(len(m["candidates"].split("|")),int(r["retained"]))
            self.assertEqual((r["pl_diagnostic"],r["ou_diagnostic"]),("-1.5","6.5"))
            for k in ("original_ml","original_pl","v3_pl"):
                self.assertEqual(r[k],"UNPRICED")
            self.assertEqual((r["ou_capture"],r["forecast_issuance"],r["replay"]),("UNKNOWN","UNVERIFIED","BLOCKED"))
        self.assertEqual(sum(int(r["retained"]) for r in games),131)

    def test_original_edition_and_prior_ends(self):
        rows = load("workbook_formula_editions")
        games = {g["game_id"]:g for g in load("workbook_formula_trace")}
        markets,teams = defaultdict(dict),defaultdict(dict)
        schedule = index()
        last = {}
        prior = {}
        for day,slate in sorted(schedule.items()):
            for gid,g in slate.items():
                if gid in games:
                    for side in ("away","home"):
                        prior[gid,side] = last.get((gid[:4],g[side+"_abbr"]),"")
            for gid,g in slate.items():
                for side in ("away","home"):
                    last[gid[:4],g[side+"_abbr"]]=gid
        for r in load("edition_market_pairs"):
            if r["game_id"] in games:
                markets[key(r)][r["market"]]=r
        for r in load("all_editions_previous_game_clock"):
            gid,side = r["game_id"],r["side"]
            if gid not in games:
                continue
            self.assertEqual(r["team"],games[gid][side])
            self.assertEqual(r["previous_game_id"],prior[gid,side])
            end = (r["previous_game_id"],r["end_minute_utc"],r["end_source_sha256"])
            self.assertEqual(teams[gid].setdefault(side,end),end)
        self.assertCountEqual([key(r) for r in rows],list(markets))
        self.assertEqual(len(rows),57)
        together = Counter()
        for r in rows:
            gid = r["game_id"]
            g = games[gid]
            board = markets[key(r)]
            op = int(r["O"]),int(r["P"])
            at = datetime.strptime(r["capture_utc"],"%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
            self.assertEqual(set(teams[gid]),{"away","home"})
            pending = [pid for pid,end,digest in teams[gid].values() if pid and
                       datetime.fromisoformat(end)+timedelta(minutes=1)>at]
            self.assertCountEqual(pending,r["missing_team"].split())
            self.assertFalse(r["pending_league"])
            def pair(name):
                m = board[name]
                return tuple(100 if m[k]=="EVEN" else int(m[k]) for k in ("american","other_american"))
            ml = pair("ML")[::-1]
            self.assertEqual(op==ml,"ML_reversed" in r["op_equal"])
            self.assertNotEqual(sorted(op),sorted(pair("PL")))
            self.assertNotEqual(ml,(int(float(g["v3_ml_away"])),int(float(g["v3_ml_home"]))))
            exact = (float(board["OU"]["handicap"])==float(g["workbook_total"]) and
                     pair("OU")== (int(g["over"]),int(g["under"])))
            self.assertEqual(exact,r["ou_exact"]=="1")
            self.assertEqual(exact and not pending,r["ou_exact_timed"]=="1")
            if exact and ml==op:
                together[gid]+=1
        self.assertEqual((len(together),sum(together.values())),(20,29))
        self.assertEqual(sum(int(r["ou_exact"]) for r in rows),34)
        self.assertEqual(sum(int(r["ou_exact_timed"]) for r in rows),20)
        broken = next(iter(markets.values()))
        broken["PL"]["game_id"]="wrong"
        gid = broken["ML"]["game_id"]
        with self.assertRaises(AssertionError):
            link(games,{gid:games[gid]},broken)

    def test_no_substituted_prices(self):
        ident = dict(date="2024-10-10",home_abbr="H",away_abbr="A")
        s = dict(date=ident["date"],home="H",away="A",source_total="6",source_over_price="-110",
                 source_under_price="-110",source_row="2600")
        old = dict(**dict.fromkeys(EMPTY,""),**ident,validation_role="holdout_2025",ml_eligible="0",pl_eligible="0",
                   total_source="Workbook",total_source_row="2600",total_snapshot="capture_time_unknown",
                   total_line="6",over_price="-110",under_price="-110")
        tracks = {k:dict(old,prediction_fit_through_season="2024",line=v,home_price="",away_price="")
                  for k,v in (("ML_outcome",""),("PL_outcome","-1.5"),("OU_outcome","6.5"),("OU_price","6"))}
        tracks["OU_price"].update(home_price="-110",away_price="-110")
        board = {k:dict(**ident,price_available="False",quoted_line="",home_or_over_odds="",away_or_under_odds="")
                 for k in ("ML","PL","OU")}
        board["PL"]["diagnostic_reference_line"]="-1.5"
        board["OU"].update(quoted_line="6",home_or_over_odds="-110",away_or_under_odds="-110",
                           price_available="True",probability_basis="timing unverified")
        args = s,old,dict(old),tracks,board,dict(old,ml_eligible="1")
        verify_contract(*args)
        for target,field,value in ((old,"pl_away","1.5"),(tracks["OU_price"],"line","6.5"),
                                   (board["ML"],"away_or_under_odds","-135"),(tracks["PL_outcome"],"home_price","135")):
            previous = target[field]
            target[field]=value
            with self.assertRaises(AssertionError):
                verify_contract(*args)
            target[field]=previous
