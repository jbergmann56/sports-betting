"""A7. Test scheduled-time boundaries separately from result availability."""
from collections import Counter
from io import StringIO

import numpy as np
import pandas as pd

from scripts.research.ncaabb.prior_anchor_comparison import check

CUT = pd.Timestamp("2026-12-25T00:00:00Z")


def row(i, time, a, h, x, y, **extra):
    item = dict(id=i, game_date=pd.Timestamp(time), away_id=a, home_id=h,
                away_score=x, home_score=y, away_conference_id=1, home_conference_id=2,
                status_type_name="STATUS_FINAL")
    item.update(extra)
    return item


def dense(frame, prior):
    """Independent ridge least squares using score and margin design matrices."""
    n = len(frame)
    away = np.eye(4)[frame.away_id.to_numpy()-1]
    home = np.eye(4)[frame.home_id.to_numpy()-1]
    x, y = frame.away_score.to_numpy(), frame.home_score.to_numpy()
    mean = (x.sum()+y.sum())/(2*n)

    def fit(mat, scores, anchor):
        aug = np.vstack([mat, np.sqrt(5)*np.eye(len(anchor))])
        return np.linalg.lstsq(aug, np.r_[scores, np.sqrt(5)*anchor], rcond=None)[0]

    margin = fit(away-home, x-y, prior[:, 0])
    parts = fit(np.block([[away, home], [home, away]]), np.r_[x, y]-mean, prior[:, 1:].T.ravel())
    return np.column_stack([margin, parts[:4], parts[4:]]), mean


def synthetic(m):
    previous = pd.DataFrame([row(101, "2026-02-01T19:00Z", 1, 2, 76, 68),
                             row(102, "2026-02-02T19:00Z", 3, 4, 69, 72)])
    anchor, _ = dense(previous, np.zeros((4, 3)))
    first = row(1, "2026-12-18T20:00Z", 1, 3, 82, 75)
    second = row(2, "2026-12-20T21:00Z", 2, 4, 73, 71)
    late = row(3, CUT-pd.Timedelta(seconds=1), 1, 2, 90, 70,
               published=CUT+pd.Timedelta(hours=2))
    earlier = "2026-12-22T20:00Z"
    frame = pd.DataFrame([first, second, late, row(4, CUT, 3, 4, 78, 77),
                          row(5, CUT+pd.Timedelta(seconds=1), 1, 4, 77, 65),
                          row(6, earlier, 2, 3, 30, 20, status_type_name="STATUS_IN_PROGRESS"),
                          row(7, earlier, 2, 3, 80, 70, away_conference_id=None),
                          row(8, earlier, 2, 3, 80, 70, home_conference_id=None), first.copy()])
    out = []

    def measure(case, data, expected, ref=None):
        chosen = m.d1_final_games(data, before=CUT)
        check(chosen.id.tolist() == expected.id.tolist(), case+" membership")
        counts = m.games_played_before(data, CUT.date())
        check(counts == Counter([*expected.away_id, *expected.home_id]), case+" counts")
        result = m.prior_and_current_ratings(previous, data, CUT.date())
        active = sorted(counts)
        ix = np.array(active)-1
        check(set(result.ratings) == set(active), case+" roster")
        values = np.array([[r.srs, r.osrs, r.def_allowance] for r in
                           (result.ratings[t] for t in active)])
        want, mean = dense(expected, anchor)
        error = max(abs(result.baseline_per_team-mean), np.max(abs(want[ix]-values)))
        check(error <= 1e-9, case+" solve")
        change = abs(values-ref[ix]) if ref is not None else np.zeros_like(values)
        out.append(dict(case=case, games=len(chosen), team_games=sum(counts.values()), teams=len(active),
                        baseline=mean, max_srs_change=change[:, 0].max(),
                        max_any_change=change.max(), max_solve_error=error))
        return values

    base = measure("scheduled", frame, frame.iloc[:3])
    for idx, name in enumerate(("at_cutoff", "after_cutoff", "nonfinal", "missing_away",
                                "missing_home", "later_duplicate"), start=3):
        changed = frame.copy()
        changed.loc[idx, "away_score"] += 20
        test = measure(name, changed, frame.iloc[:3], base)
        check(np.max(abs(test-base)) <= 1e-9, name)
    changed = frame.copy()
    changed.loc[0, "away_score"] += 20
    check(np.max(abs(measure("included", changed, changed.iloc[:3], base)-base)) > 1e-9, "control")
    later = frame.copy()
    later.loc[2, "published"] = CUT+pd.Timedelta(hours=5)
    measure("publication_only", later, frame.iloc[:3], base)
    asof = frame.copy()
    asof.loc[2, "status_type_name"] = "STATUS_IN_PROGRESS"
    measure("asof_snapshot", asof, frame.iloc[:2], base)
    first_future = pd.concat([pd.DataFrame([dict(first, game_date=CUT)]), frame], ignore_index=True)
    measure("future_duplicate_first", first_future, frame.iloc[1:3], base)
    measure("future_duplicate_last", first_future.iloc[::-1], frame.iloc[[0, 2, 1]], base)
    return pd.DataFrame(out)


def historical(m, schedule):
    """Compare main's UTC inclusion with the CSV calendar field on every target date."""
    loaded = m.load_schedule(StringIO(schedule.to_csv(index=False)))
    g = m.d1_final_games(loaded)
    raw = schedule.set_index("id", verify_integrity=True).loc[g.id]
    stamp = pd.to_datetime(raw.date, utc=True)
    day = pd.to_datetime(raw.game_date)
    shifted = stamp.dt.tz_localize(None).dt.normalize()-day
    check(len(raw) == 5752 and (stamp.to_numpy() == g.game_date.to_numpy()).all(), "schedule")
    check(shifted.isin(pd.to_timedelta([0, 1], unit="D")).all(), "date shift")
    rows = []
    for target in pd.date_range(day.min(), stamp.max().tz_localize(None).normalize()+pd.Timedelta(days=1)):
        cutoff = target.tz_localize("UTC")
        chosen = m.d1_final_games(loaded, before=cutoff)
        check(set(chosen.id) == set(raw.index[stamp < cutoff]), "archived IDs")
        check(m.games_played_before(loaded, target.date()) ==
              Counter([*chosen.away_id, *chosen.home_id]), "archived counts")
        source = set(raw.index[day < target])
        check(set(chosen.id) <= source, "direction")
        rows.append(dict(target=target.date(), utc_games=len(chosen), source_day_games=len(source),
                         delayed=len(source)-len(chosen), at_midnight=int((stamp == cutoff).sum())))
    check(sum(r["delayed"] for r in rows) == (shifted > pd.Timedelta(0)).sum(), "delays")
    return pd.DataFrame(rows)
