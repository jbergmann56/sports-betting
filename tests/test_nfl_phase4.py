import json
import tempfile
import unittest
from pathlib import Path

from gambling.models.nfl import nfelo
from gambling.pipeline.nfl import _previous_run
from gambling.pipeline.run_archive import seal
from gambling.pipeline.nfl_view import apply_links, render, review_rows, summarize_links
from gambling.pipeline.nfl_v1 import build_v1
from tests.test_nfl_phase3 import sheet


def board():
    return build_v1(sheet(), board={"source_kind": "PUBLIC_FEED_CAPTURE"}, run_id="R", week=15,
                    slate_boundary="2026-12-17", pairs={}, slate_releases=set())


class ViewTests(unittest.TestCase):
    def test_same_side_prior_and_change(self):
        rows = board()
        old = [dict(r, american_odds=190, quote_id="earlier") for r in rows]
        view = review_rows(rows, old)
        self.assertEqual([r["Signal"] for r in view if r["EV"]], ["CHANGED", "CHANGED"])
        self.assertEqual([r["Prior odds"] for r in view], [190]*4)
        self.assertEqual([r["Signal"] for r in review_rows(rows, rows) if r["EV"]], ["EXISTING"]*2)
        self.assertEqual([r["Signal"] for r in review_rows(rows, []) if r["EV"]], ["NEW"]*2)
        self.assertTrue(all(r["nfl_signal_status"] == "NO_PREVIOUS_SHEET" for r in rows))

    def test_html_preserves_all_rows_and_escapes_text(self):
        rows = board()
        rows[0]["selection"] = None
        rows[0]["status_reason"] = "</script><img>"
        html = render(rows, None)
        self.assertNotIn("</script><img>", html)
        payload, _ = json.JSONDecoder().raw_decode(html.split("const data=", 1)[1])
        self.assertEqual(len(payload["rows"]), 4)
        self.assertEqual(sum(bool(r["Model P"]) for r in payload["rows"]), 2)

    def test_link_identity_dedup_and_cutoff(self):
        r = next(x for x in board() if x["ev"])
        link = dict(run_key="NFL:2026-W15:R", quote_id=r["quote_id"], release_id=r["model_release_id"],
                    line_scored=None, price_scored=200, market="Moneyline", side=r["side"],
                    attribution_class="SHEET_SIGNAL_PRICE_DIFF", segment=r["original_tier"],
                    bovada_reference="1", ticket_status="SETTLED", settled_utc="2026-12-20T23:00:00Z",
                    net_pnl_cents=125, risk_cents=100)
        before = summarize_links([link], "2026-12-20T20:00:00Z")
        self.assertFalse(before["cash"])
        after = summarize_links([link, link], "2026-12-21T00:00:00Z")
        apply_links(r, after)
        self.assertEqual((r["cash_n_bets"], r["cash_pnl_per_bet"]), (1, 1.25))
        self.assertIn("price changed", r["nfl_bet_status"])
        for key in ("run_id", "quote_id", "model_release_id"):
            other = dict(r, **{key:"other"})
            apply_links(other, after)
            self.assertEqual(other["nfl_bet_status"], "UNKNOWN")

    def test_invalid_nfelo(self):
        for v in ("nan", "-0.1", "1.1"):
            with self.assertRaises(ValueError):
                nfelo.baseline({"nfelo_home_probability_close":v}, "Moneyline", "Away", None)

    def test_unverified_manual_predecessor_skipped(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for name, src in [("1", "PUBLIC_FEED_CAPTURE"), ("2", "USER_PASTED")]:
                p = root / "daily/NFL/W" / name
                p.mkdir(parents=True)
                for f in ("betsheet.csv", "betsheet_v1.csv"):
                    (p / f).write_text("id\n1\n")
                (p / "manifest.json").write_text(json.dumps({"inputs":{"board":{"source_kind":src}}}))
                seal(p)
            self.assertEqual(_previous_run(root,"W","3")["run_dir"].name, "1")
