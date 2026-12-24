import unittest
from datetime import date
import importlib.util

HAS_DEPS = all(importlib.util.find_spec(m) is not None for m in ("numpy", "pandas", "scipy"))
if HAS_DEPS:   # the contracts CI job installs only openpyxl; the ratings solve needs numpy, pandas, scipy
    import pandas as pd
    from gambling.features.ncaabb_current_srs import d1_final_games, solve_season, current_season_ratings


def _sched_df(rows):
    return pd.DataFrame(rows)


@unittest.skipUnless(HAS_DEPS, "numpy, pandas and scipy required")
class CurrentSeasonRatings(unittest.TestCase):
    def test_d1_filter_drops_missing_conference_id(self):
        df = _sched_df([
            dict(id=1, date="2026-11-10", status_type_name="STATUS_FINAL",
                 away_id=1, home_id=2, away_score=70, home_score=60,
                 away_conference_id=5, home_conference_id=6),
            dict(id=2, date="2026-11-10", status_type_name="STATUS_FINAL",
                 away_id=1, home_id=3, away_score=90, home_score=40,
                 away_conference_id=5, home_conference_id=None),  # exhibition opponent
        ])
        g = d1_final_games(df)
        assert len(g) == 1
        assert g.iloc[0]["home_id"] == 2


    def test_no_lookahead_cutoff(self):
        import gambling.features.ncaabb_current_srs as mod
        df = _sched_df([
            dict(id=1, date="2026-11-10", status_type_name="STATUS_FINAL",
                 away_id=1, home_id=2, away_score=70, home_score=60,
                 away_conference_id=5, home_conference_id=6),
            dict(id=2, date="2026-12-22", status_type_name="STATUS_FINAL",
                 away_id=1, home_id=2, away_score=100, home_score=50,
                 away_conference_id=5, home_conference_id=6),
        ])
        df["game_date"] = pd.to_datetime(df["date"], utc=True)
        from datetime import datetime, timezone
        g = d1_final_games(df, before=datetime(2026, 12, 22, tzinfo=timezone.utc))
        assert len(g) == 1, g


    def test_solve_season_matches_known_two_team_split(self):
        df = _sched_df([dict(id=1, away_id=1, home_id=2, away_score=80, home_score=70)])
        r = solve_season(df, prior={}, baseline=0.0)
        # with ridge weight 5 toward zero prior, the split is damped toward 0 vs. the
        # unregularized exact-5 split -- just check sign and symmetry, not the raw unregularized split
        assert r[1][0] > 0 > r[2][0]
        assert abs(r[1][0] + r[2][0]) < 1e-9  # still symmetric (one on one, no third team)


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
