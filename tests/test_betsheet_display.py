import unittest
from copy import deepcopy
from gambling.betsheets.display import display_view


def row(model="A", ev=.04, **kw):
    r = dict(sport="NHL", event_id="game1", market="Total", side="OVER",
             line=6, model_release_id=model, model_status="SCORED",
             start_time_utc="2026-11-29T19:00:00Z", ev=ev)
    r.update(kw)
    return r


class DisplayTests(unittest.TestCase):
    def test_positive_and_counts(self):
        rows = [row(), row("B", line="6.0"), row(ev=-.01),
                row(ev=.5, model_status="BLOCKED"), row(ev="NaN")]
        before = deepcopy(rows)
        v = display_view(rows)
        self.assertEqual(v["model_counts"], {"A": 1, "B": 1})
        self.assertEqual(v["unique_contracts"], 1)
        self.assertEqual(v["displayed_signals"], 2)
        self.assertEqual(rows, before)
        self.assertEqual(display_view(rows, model="B")["displayed_signals"], 1)

    def test_new_requires_confirmation(self):
        rows = [row(new_vs_previous="NEW"), row("B", confirmed_new=True),
                row("C", confirmed_new="true")]
        self.assertEqual(display_view(rows, only_new=True)["rows"], [rows[1]])

    def test_sort_and_nulls(self):
        rows = [row("A"), row("B", actual_segment_pnl=-3),
                row("C", actual_segment_pnl=0), row("D", actual_segment_pnl=4)]
        v = display_view(rows, sort="pnl")
        self.assertEqual([r["model_release_id"] for r in v["rows"]], list("DCBA"))
        self.assertIsNone(v["rows"][-1].get("actual_segment_pnl"))
        self.assertAlmostEqual(v["mean_ev"], .04)

    def test_empty(self):
        v = display_view([row(ev=0)])
        self.assertIsNone(v["mean_ev"])
        self.assertEqual(v["unique_contracts"], 0)

    def test_distinct_lines_and_games(self):
        v = display_view([row(), row(line=6.5), row(event_id="game2")])
        self.assertEqual(v["unique_contracts"], 3)

    def test_invalid_sort(self):
        with self.assertRaises(ValueError):
            display_view([row()], sort="invalid")
