import importlib.util
from pathlib import Path
import sqlite3
import unittest

MODULE = Path(__file__).resolve().parents[1] / "research/parlays/v4/cohort_inventory.py"
SPEC = importlib.util.spec_from_file_location("parlay_cohort_inventory", MODULE)
inventory = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(inventory)


class CohortInventoryTest(unittest.TestCase):
    def test_archive_filters_and_counts_games_once(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
        CREATE TABLE events (batch_id, sport, event_id, game_key, quote_cohort_id,
            start_utc, physical_game, pregame_quote);
        CREATE TABLE market_quotes (batch_id, sport, event_id, game_key, quote_cohort_id,
            quote_id, quote_captured_utc, market, period, quote_status, odds_american, side, line);
        CREATE TABLE quote_outcomes (quote_id, game_key, result);
        CREATE TABLE model_scores (score_id, quote_id, game_key, batch_id, sport, event_id,
            quote_cohort_id, market, selection_side, quoted_odds, quoted_line,
            quote_captured_utc, scored_at_utc, scored_time_provenance, model_probability, release_id);
        INSERT INTO events VALUES
            ('batch','NBA','event','game','cohort','2026-11-09T23:00Z',1,1),
            ('old','NBA','old-event','old-game','old-cohort','2026-11-10T23:00Z',1,1);
        INSERT INTO market_quotes VALUES
            ('batch','NBA','event','game','cohort','q1','2026-11-09T22:00Z',
                'Moneyline','Game','OPEN',-110,'home',NULL),
            ('batch','NBA','event','game','cohort','q2','2026-11-09T22:00Z',
                'Moneyline','Game','OPEN',100,'away',NULL),
            ('batch','NBA','event','game','cohort','late','2026-11-09T23:00Z',
                'Moneyline','Game','OPEN',100,'away',NULL),
            ('old','NBA','old-event','old-game','old-cohort','old-quote','2026-11-10T22:00Z',
                'Moneyline','Game','OPEN',100,'away',NULL);
        INSERT INTO quote_outcomes VALUES ('q1','game','WIN'), ('q2','game','LOSS');
        INSERT INTO model_scores VALUES
            ('valid','q1','game','batch','NBA','event','cohort','Moneyline','home',-110,
                NULL,'2026-11-09T22:00Z','2026-11-09T22:05Z','MODEL_EXPLICIT',0.55,NULL),
            ('after','q2','game','batch','NBA','event','cohort','Moneyline','away',100,
                NULL,'2026-11-09T22:00Z','2026-11-09T23:00Z','MODEL_EXPLICIT',0.45,'release'),
            ('mismatch','q1','game','batch','NBA','event','cohort','Moneyline','home',105,
                NULL,'2026-11-09T22:00Z','2026-11-09T22:05Z','MODEL_EXPLICIT',0.55,'release');
        """)
        self.assertEqual(inventory.inventory(db), [{
            "slate_utc": "2026-11-09", "sport": "NBA", "games": 1, "cohorts": 1,
            "quote_sides": 2, "graded_quote_sides": 2, "graded_games": 1,
            "pregame_score_links": 1, "pregame_scored_games": 1, "direct_release_links": 0,
        }])
