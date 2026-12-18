import csv
import json
import unittest
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from decimal import Decimal

DATA = Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"


def rows(name):
    with (DATA / name).open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


class GrandSalamiArchiveTests(unittest.TestCase):
    def test_board_dates_and_pregame_cutoffs_match_official_schedule(self):
        records = json.loads((DATA / "grand_salami_official_slate_members.json").read_text())
        schedules = {r["date"]: r for r in records}
        boards = rows("grand_salami_archived_slate_scope.csv")
        self.assertCountEqual([b["slate_date"] for b in boards], schedules.keys())
        for b in boards:
            games = schedules[b["slate_date"]]["games"]
            self.assertCountEqual(b["scheduled_game_ids"].split("|"), [str(g["game_id"]) for g in games])
            self.assertEqual(int(b["matched_same_coupon_games"]), len(games))
            self.assertEqual((b["missing_game_ids"], b["unmatched_same_day_events"]), ("", ""))
            first = min(datetime.fromisoformat(g["game_time"]) for g in games)
            capture = datetime.strptime(b["capture_utc"], "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
            self.assertEqual((first - capture).total_seconds(), int(b["seconds_before_first_league_start"]))
            self.assertGreater(first, capture)
            self.assertGreater(int(b["seconds_before_book_start"]), 0)

    def test_six_aggregate_sides_per_board(self):
        groups = defaultdict(list)
        for r in rows("grand_salami_archived_market_sides.csv"):
            groups[r["capture_utc"], r["book_event_id"]].append(r)
        boards = rows("grand_salami_archived_slate_scope.csv")
        self.assertCountEqual(groups.keys(), [(b["capture_utc"], b["book_event_id"]) for b in boards])
        for sides in groups.values():
            expected = [(m, s) for m in ("Moneyline", "Puck Line", "Total")
                        for s in ("OU" if m == "Total" else "AH")]
            self.assertEqual(Counter((r["market"], r["side"]) for r in sides), Counter(expected))
            self.assertEqual(len({r["outcome_id"] for r in sides}), 6)
            self.assertEqual(len({r["price_id"] for r in sides}), 6)
            for market in ("Moneyline", "Puck Line", "Total"):
                pair = [r for r in sides if r["market"] == market]
                self.assertEqual(len({r["market_id"] for r in pair}), 1)
                if market == "Puck Line":
                    self.assertEqual(float(pair[0]["handicap"]), -float(pair[1]["handicap"]))
                if market == "Total":
                    self.assertEqual(pair[0]["handicap"], pair[1]["handicap"])
                    self.assertGreater(float(pair[0]["handicap"]), 0)

    def test_constituent_pairs_reproduce_direct_line_comparison(self):
        members = rows("grand_salami_constituent_total_pairs.csv")
        comparisons = rows("grand_salami_archived_total_line_comparison.csv")
        boards = {r["slate_date"]: r for r in rows("grand_salami_archived_slate_scope.csv")}
        direct = {(r["book_event_id"], r["side"]): r for r in rows("grand_salami_archived_market_sides.csv")
                  if r["market"] == "Total"}
        self.assertCountEqual([r["slate_date"] for r in comparisons], boards.keys())
        self.assertEqual(len(members), 88)
        for summary in comparisons:
            board = boards[summary["slate_date"]]
            slate = [r for r in members if r["slate_date"] == board["slate_date"]]
            self.assertCountEqual([r["game_id"] for r in slate], board["scheduled_game_ids"].split("|"))
            self.assertEqual({r["response_sha256"] for r in slate}, {board["response_sha256"]})
            self.assertEqual({r["capture_utc"] for r in slate}, {board["capture_utc"]})
            self.assertEqual({r["season_phase"] for r in slate}, {summary["phase"]})
            self.assertEqual(len(slate), int(summary["member_count"]))
            for r in slate:
                self.assertNotEqual(r["over_price_id"], r["under_price_id"])
                self.assertNotEqual(r["over_outcome_id"], r["under_outcome_id"])
            benchmark = sum(Decimal(r["total_line"]) for r in slate)
            self.assertEqual(benchmark, Decimal(summary["constituent_line_sum"]))
            for side, field in (("O", "over_price"), ("U", "under_price")):
                price = direct[board["book_event_id"], side]
                self.assertEqual(price["american"], summary[field])
                self.assertEqual(Decimal(price["handicap"]), Decimal(summary["direct_total"]))
            self.assertEqual(Decimal(summary["direct_total"]) - benchmark, Decimal(summary["direct_minus_sum"]))
