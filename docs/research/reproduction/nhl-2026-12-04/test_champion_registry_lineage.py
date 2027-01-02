"""Archived research metadata controls. No price or model scoring."""
import unittest
from count_forward import HERE,local,records
from edition_24h import read
import champion_registry_lineage as audit


def output(name):
    return records((HERE/("champion_registry_lineage_"+name+".csv")).read_bytes())


class HistoricalRegistry(unittest.TestCase):
    def test_support_rollups(self):
        summary = records(local(HERE/"champion_registry_lineage_summary.csv",
            "70c07afade329e3f4f94cda9bbcb2ad62b3ab71fe20d2ffe51a88ebb1f37ab83"))
        levels = output("levels")
        self.assertEqual(sum(int(r["cells"]) for r in levels),156)
        self.assertEqual(sum(int(r["below50"]) for r in levels),52)
        self.assertEqual(sum(int(r["small"]) for r in summary),51)
        self.assertEqual(sum(int(r["historical_test"]) for r in summary),4302)
        self.assertEqual(len(summary),6)
        for r in summary:
            track = r["track"]
            part = [a for a in levels if a["track"]==track]
            self.assertEqual(len(part),len(r["fields"].split("+")))
            for f in ("cells","below50"):
                self.assertEqual(sum(int(a[f]) for a in part),int(r[f]))
            self.assertEqual({a["training_games"] for a in part},{r["training_games"]})
            self.assertEqual(int(r["training_games"]),sum(int(r["games_"+str(y)]) for y in range(2021,2025)))
            self.assertEqual(int(r["games_2024"]),0 if track.endswith("_price") else 1400)
            self.assertEqual(int(r["historical_test"]),sum(int(r[k]) for k in ("full","small","absent")))
            self.assertLess(float(r["max_balance_error"]),1e-8)

    def test_contract_intersections(self):
        raw = [r for r in read("edition_market_pairs") if r["season"]=="2024-25"]
        exceptions = output("exceptions")
        self.assertEqual({(r["track"],r["game_id"],r["full_count"],r["used_count"]) for r in exceptions},
            {("PL_outcome","2024020261","19","1654"),("OU_price","2024020016","7","591")})
        for r in exceptions:
            self.assertEqual((r["issuance"],r["replay"]),("UNVERIFIED","BLOCKED"))
            self.assertEqual(r["used_fields"],"phase")
            self.assertEqual(sum(all(r[f]==a[f] for f in ("game_id","date","away","home","capture_utc",
                "edition","response_sha256")) and a["market"]==r["track"][:2] for a in raw),1)
        for r in output("matches"):
            track = r["track"]
            key = "price_candidate" if track.endswith("_price") else "structural_candidate"
            part = [q for q in raw if q[key]=="1" and q["market"]==track[:2] and
                    (r["scope"]=="all_editions" or q["edition"]=="selected")]
            games = {q["game_id"] for q in part}
            self.assertEqual((len(part),len(games)),(int(r["observations"]),int(r["games"])))
            self.assertEqual(sum(a["game_id"] in games and a["track"]==track for a in exceptions),int(r["small"]))
            self.assertEqual(len(games),int(r["small"])+int(r["full"]))
            self.assertEqual((r["verified_issuance"],r["replay"]),("0","BLOCKED"))

    def test_hierarchical_balance(self):
        # Synthetic parent with offsetting child residual totals.
        def cell(name,n,a):
            depth = len(name.split(" | "))
            return dict(level=depth,segment=name,fields="phase" if depth==1 else "phase+group",
                backoff_if_n_below=50,production_status="Research champion; no Tier A/B promotion",
                oos_training_games=n,oos_training_seasons=1,probability_residual_shift=a)
        cells = [cell("B",120,0.),cell("B | L",40,1/140),cell("B | H",80,-1/180)]
        def run(c):
            return audit.hierarchy(c,["phase","group"],{("B",2023):120})
        nodes,error = run(cells)
        self.assertAlmostEqual(error,0)
        self.assertEqual(len(nodes),3)
        for change in (dict(probability_residual_shift=.1),dict(oos_training_games=39),
                       dict(backoff_if_n_below=10),dict(production_status="Production")):
            with self.assertRaises(AssertionError):
                run([cells[0],dict(cells[1],**change),cells[2]])

    def test_recorded_threshold(self):
        fields = ["phase","group"]
        row = dict(phase="A",group="B",champion_fields="phase+group",champion_schema_selected_in="2023",
                   prediction_fit_through_season="2024",season_end="2025",champion_backoff_level="phase",
                   champion_cell="phase=A",champion_evidence_n="101")
        nodes = {("A",):(101,2,0.)}
        self.assertEqual(audit.verify_path(row,fields,nodes),"absent")
        nodes["A","B"] = (49,1,0.)
        self.assertEqual(audit.verify_path(row,fields,nodes),"small")
        nodes["A","B"] = (50,1,0.)
        with self.assertRaises(AssertionError):
            audit.verify_path(row,fields,nodes)
        row.update(champion_cell="phase=A | group=B",champion_evidence_n="50",champion_backoff_level="phase+group")
        self.assertEqual(audit.verify_path(row,fields,nodes),"full")
