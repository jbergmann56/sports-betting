import unittest
from datetime import date, datetime, timedelta, timezone
import importlib.util

HAS_DEPS = all(importlib.util.find_spec(m) is not None for m in ("numpy", "pandas", "scipy"))
if HAS_DEPS:   # the contracts CI job installs only openpyxl; the ratings solve needs numpy, pandas, scipy
    import pandas as pd
    from gambling.features.ncaabb_feature_row import (
        build_feature_rows, normalize_name, season_week_for, team_name_lookup,
    )

# The exact columns legacy_models/ncaabb_v4/score_ncaabb_v4.py requires, and the
# subset it additionally requires to be non-null (see its own ``required`` list).
REQUIRED_COLUMNS = [
    "game_date", "away_srs_pregame", "home_srs_pregame", "d1_vs_d1",
    "pregame_no_future_results", "rating_asof_date", "rating_max_result_date",
    "season_week", "away_prior_osrs", "home_prior_osrs", "away_prior_def_allowance",
    "home_prior_def_allowance", "away_prior_srs", "home_prior_srs",
    "away_games_before", "home_games_before", "neutral_site",
    "away_osrs_pregame", "home_osrs_pregame", "prior_scoring_baseline_per_team",
]
REQUIRED_NON_NULL = [
    "away_prior_osrs", "home_prior_osrs", "away_prior_def_allowance",
    "home_prior_def_allowance", "away_srs_pregame", "home_srs_pregame",
    "away_prior_srs", "home_prior_srs", "away_games_before", "home_games_before",
    "away_osrs_pregame", "home_osrs_pregame", "prior_scoring_baseline_per_team",
]


def _schedule(rows):
    df = pd.DataFrame(rows)
    df["game_date"] = pd.to_datetime(df["date"], utc=True, format="mixed")
    return df


def _prior_schedule():
    # A tiny completed prior season: two D1 teams play once.
    return _schedule([
        dict(id=1, date="2025-12-01", status_type_name="STATUS_FINAL",
             away_id=101, home_id=102, away_score=70, home_score=60,
             away_conference_id=5, home_conference_id=6,
             away_location="Alpha", home_location="Beta", season=2026),
    ])


def _current_schedule():
    # The current season: one completed game (so games_before=1 for both teams by
    # the as-of date below) plus today's scheduled game.
    return _schedule([
        dict(id=10, date="2026-11-05", status_type_name="STATUS_FINAL",
             away_id=101, home_id=102, away_score=75, home_score=65,
             away_conference_id=5, home_conference_id=6,
             away_location="Alpha", home_location="Beta",
             neutral_site=False, season=2027),
        dict(id=11, date="2026-12-23T20:00:00Z", status_type_name="STATUS_SCHEDULED",
             away_id=101, home_id=102, away_score=None, home_score=None,
             away_conference_id=5, home_conference_id=6,
             away_location="Alpha", home_location="Beta",
             neutral_site=False, season=2027),
    ])


@unittest.skipUnless(HAS_DEPS, "numpy, pandas and scipy required")
class FeatureRows(unittest.TestCase):
    def test_normalize_name_matches_fixture_rules(self):
        assert normalize_name("Miami (#12)") == "miami"
        assert normalize_name("St. John's") == "stjohns"


    def test_team_name_lookup_covers_both_sides(self):
        lookup = team_name_lookup(_current_schedule())
        assert lookup["alpha"] == 101
        assert lookup["beta"] == 102


    def test_season_week_for_known_start(self):
        current = _current_schedule()
        week, reason = season_week_for(current, date(2026, 12, 23))
        # season start = 2026-11-05; (2026-12-23 - 2026-11-05).days = 48 -> 48//7=6 -> week=7
        assert week == 7, week
        assert "disclosed" in reason.lower() or "convention" in reason.lower()

    def test_season_week_for_refuses_dates_before_first_scheduled_game(self):
        with self.assertRaisesRegex(ValueError, "precedes"):
            season_week_for(_current_schedule(), date(2026, 11, 4))

    def test_manual_and_capture_week_arithmetic_agree_for_56_days(self):
        from gambling.betsheets.ncaabb_operational import daily_features

        schedule = _schedule([
            dict(id=1, date="2026-11-01T18:00:00Z", status_type_name="STATUS_SCHEDULED",
                 away_id=101, home_id=102),
        ])
        for n in range(56):
            day = date(2026, 11, 1) + timedelta(days=n)
            manual = daily_features.season_week(day)
            capture, _ = season_week_for(schedule, day)
            self.assertEqual((day, capture), (day, manual))
            self.assertEqual(manual, 1 + n // 7)
        self.assertEqual(season_week_for(schedule, date(2026, 12, 19))[0], 7)
        self.assertEqual(season_week_for(schedule, date(2026, 12, 20))[0], 8)

    def test_build_feature_rows_ready_game_has_full_v4_schema(self):
        board = [dict(
            away_team="Alpha", home_team="Beta", tip_local="2026-12-23T14:00:00",
            away_spread=-3.0, home_spread=3.0, spread_away_odds=-110, spread_home_odds=-110,
            away_moneyline=-150, home_moneyline=130,
            total_line=140.5, over_odds=-110, under_odds=-110,
        )]
        result = build_feature_rows(
            board, _current_schedule(), _prior_schedule(),
            as_of_date=date(2026, 12, 23),
            captured_utc=datetime(2026, 12, 23, 12, 0, tzinfo=timezone.utc),
            current_season_label=2027, prior_season_label=2026,
        )
        assert len(result.exceptions) == 0, result.exceptions.to_dict("records")
        assert len(result.inputs) == 1
        row = result.inputs.iloc[0]
        for col in REQUIRED_COLUMNS:
            assert col in result.inputs.columns, f"missing required column {col}"
        for col in REQUIRED_NON_NULL:
            assert pd.notna(row[col]), f"required field is null: {col}"
        assert bool(row["d1_vs_d1"]) is True
        assert row["away_games_before"] == 1 and row["home_games_before"] == 1
        # timing safety score_ncaabb_v4.py itself enforces: asof<=game_date, results<game_date
        assert pd.to_datetime(row["rating_asof_date"]) <= pd.to_datetime(row["game_date"])
        assert pd.to_datetime(row["rating_max_result_date"]) < pd.to_datetime(row["game_date"])


    def test_build_feature_rows_blocks_unmatched_team(self):
        board = [dict(
            away_team="NotARealTeam", home_team="Beta", tip_local="2026-12-23T14:00:00",
            away_spread=-3.0, home_spread=3.0, spread_away_odds=-110, spread_home_odds=-110,
            away_moneyline=-150, home_moneyline=130,
            total_line=140.5, over_odds=-110, under_odds=-110,
        )]
        result = build_feature_rows(
            board, _current_schedule(), _prior_schedule(),
            as_of_date=date(2026, 12, 23),
            captured_utc=datetime(2026, 12, 23, 12, 0, tzinfo=timezone.utc),
            current_season_label=2027, prior_season_label=2026,
        )
        assert len(result.inputs) == 0
        assert len(result.exceptions) == 1
        assert "not matched" in result.exceptions.iloc[0]["input_status"]


    if __name__ == "__main__":
        import sys
        fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
        failed = 0
        for fn in fns:
            try:
                fn()
                print(f"PASS {fn.__name__}")
            except AssertionError as e:
                failed += 1
                print(f"FAIL {fn.__name__}: {e}")
        sys.exit(1 if failed else 0)


if __name__ == "__main__":
    unittest.main()
