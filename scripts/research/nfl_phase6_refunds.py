"""Historical Phase 6 refund diagnostics. No training, release or account writes."""
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.nfl_phase6 import HISTORY, LAST, compare, digest, earlier, require
from scripts.research.nfl_phase6_support import predict


MARKETS = ("ML", "Spread", "Total")


def refund_mass(distribution):
    """Marginalize each refund digit without assuming independence."""
    cells = np.asarray(distribution, dtype=float)
    require(cells.shape == (27,) and np.isfinite(cells).all() and (cells >= 0).all()
            and abs(cells.sum() - 1) < 1e-12, "invalid score distribution")
    cube = cells.reshape(3, 3, 3)
    return [float(cube.take(1, axis=i).sum()) for i in range(3)]


def _rates(train):
    """Prior-season Jeffreys frequencies, excluding half points from both counts."""
    values = []
    for outcome, line in ((train.result, 0 * train.result),
                          (train.result, train.spread_line), (train.total, train.total_line)):
        eligible = line % 1 == 0
        values.append(float((((outcome == line) & eligible).sum() + .5) / (eligible.sum() + 1)))
    return values


def _report(rows):
    if not rows:
        return {"n": 0, "status": "NO_ELIGIBLE_LINES"}
    frame = pd.DataFrame(rows)
    result = dict(paired=compare(frame.y, frame.paired, frame.prior, frame.block),
                  mixed=compare(frame.y, frame.mixed, frame.prior, frame.block),
                  change=compare(frame.y, frame.mixed, frame.paired, frame.block))
    # Leave out test seasons only. Do not change the original training history.
    diff = (frame.mixed-frame.y)**2 - (frame.paired-frame.y)**2
    result["omit_test_season_delta_brier"] = {
        str(s): float(diff[frame.season != s].mean()) for s in sorted(frame.season.unique())
        if (frame.season != s).any()}
    return result


def review(data):
    """Fixed folds and historical lines only. Never join later trial or holdout receipts."""
    path = Path(data) / "daily/NFL/2026-W15" / LAST / "inputs/games_snapshot.csv"
    require(digest(path) == HISTORY, "historical snapshot changed")
    games = pd.read_csv(path, low_memory=False).query(
        "2016 <= season <= 2026 and game_type == 'REG' and week >= 8 and result == result")
    require(games.game_id.is_unique and (games.home_score-games.away_score == games.result).all()
            and (games.home_score+games.away_score == games.total).all()
            and (games.season.between(2020, 2025)).sum() == 974 and (games.season == 2026).sum() == 102,
            "unexpected game population")
    result = {"history": HISTORY, "scope": "HISTORICAL_RESEARCH_ONLY"}
    for name, seasons in (("2020-25", range(2020, 2026)), ("2026_known", [2026])):
        rows = {m: [] for m in MARKETS}
        for season in seasons:
            train = earlier(games, season)
            prior = _rates(train)
            for r in games[games.season == season].itertuples():
                paired, mixed = map(refund_mass, predict(train, r.spread_line, r.total_line))
                for i, (outcome, line) in enumerate(((r.result, 0), (r.result, r.spread_line),
                                                       (r.total, r.total_line))):
                    require(float(2 * line).is_integer(), "unexpected line")
                    if line % 1:
                        require(paired[i] == mixed[i] == 0, "half-point refund mass")
                        continue
                    rows[MARKETS[i]].append(dict(season=season, block=f"{season}-{r.week}",
                                                 y=int(outcome == line), paired=paired[i],
                                                 mixed=mixed[i], prior=prior[i]))
        result[name] = {m: _report(rows[m]) for m in MARKETS}
    return result
