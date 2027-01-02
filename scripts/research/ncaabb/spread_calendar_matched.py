"""M10h. Matched deletions on the M10g grid with a date-alignment control."""
import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_two_week_omissions as prior
from scripts.research.ncaabb.spread_calendar_cell_loss import cohort

WINDOWS = 'e95b803e3f94602abfedddd3e215935d6e88674e1c673d890309e2c7d921ede5'
SUMMARY = 'ba80a41467dc003efd41dbbe43ffcf736f8c02705379d0e6aefbe95aedc6fe3e'
TOTALS = ['brier_total', 'log_total']


def game_scores(z, start):
    """Recalculate weighted mean loss differences from games after deletion."""
    dates = pd.to_datetime(z.game_date)
    deleted = (dates >= start) & (dates < start + pd.Timedelta(days=14))
    keep = z.loc[~deleted]
    g = keep.groupby('week').reduced
    n, t = g.transform('size'), g.transform('sum')
    # Each game gets its direction's sign times the opposite fraction.
    w = keep.reduced.astype(float) - t/n
    norm = w[w > 0].sum()
    if not norm > 0:
        raise ValueError('lost both-direction support')
    p, q, y = keep.v4, keep.broader, keep.y
    delta = pd.DataFrame(dict(brier_total=(q-y)**2-(p-y)**2,
                              log_total=np.log(p.where(y == 1, 1-p)/q.where(y == 1, 1-q))))
    return int(deleted.sum()), int((w == 0).sum()), w @ delta / norm


def align(left, right, years):
    diff = pd.to_datetime(left.monday) - pd.to_datetime(right.monday)
    for frame in (left, right):
        d = pd.to_datetime(frame.monday)
        if (list(frame.index) != list(range(1, 21)) or d.dt.weekday.any()
                or not d.diff().iloc[1:].dt.days.eq(7).all()):
            raise ValueError('invalid grid')
    if not diff.dt.days.eq(364*years).all():
        raise ValueError('calendar offset')


def analyze(package):
    read = prior.attr.prior.read
    windows = read('2027-01-02-ncaabb-04-windows', WINDOWS)
    ref = read('2027-01-02-ncaabb-04-summary', SUMMARY)
    full = ref[ref.base == 'season'].pivot(index='year', columns='term', values='full')
    games = {year: z for year, z, *_ in cohort(package)}
    grids = {}
    for year, z in games.items():
        grid = grids[year] = windows[windows.year == year].set_index('position')
        for r in grid.itertuples():
            removed, lost, score = game_scores(z, pd.Timestamp(r.monday))
            if removed != r.removed or lost:
                raise ValueError('game coverage')
            np.testing.assert_allclose(score, [r.brier_total, r.log_total], atol=1e-12, rtol=0)
    rows = []
    for base in (2024, 2023):
        a, b = grids[2025], grids[base]
        align(a, b, 2025-base)
        for i in a.index:
            start = pd.Timestamp(a.at[i, 'monday'])
            same_date = start.replace(year=start.year-(2025-base))
            count, lost, scores = game_scores(games[base], same_date)
            for kind, earlier, removed, extra, old, terms in [
                ('week', pd.Timestamp(b.at[i, 'monday']), b.at[i, 'removed'], 0,
                 b.loc[i], prior.NAMES),
                ('date', same_date, count, lost, scores, TOTALS)
            ]:
                later = a.at[i, 'removed']
                for term in terms:
                    point = full.at[2025, term]-full.at[base, term]
                    late = a.at[i, term]-full.at[2025, term]
                    early = full.at[base, term]-old[term]
                    matched = a.at[i, term]-old[term]
                    rows.append(dict(kind=kind, base=base, position=i, term=term,
                                     start_2025=start.date(), start_base=earlier.date(),
                                     removed_2025=later, removed_base=removed, lost_support=extra,
                                     full=point, impact_2025=late, impact_base=early,
                                     matched=matched, change=matched-point))
    out = pd.DataFrame(rows)
    np.testing.assert_allclose(out.change, out.impact_2025+out.impact_base, atol=1e-12, rtol=0)
    return out, summarize(out)


def summarize(out):
    rows = []
    for (kind, base, term), g in out.groupby(['kind', 'base', 'term']):
        a, b = g.removed_2025.gt(0), g.removed_base.gt(0)
        both = g[a & b]
        active = g[a | b]
        if len(g) != 20 or both.empty:
            raise ValueError('insufficient calendar')
        full = g.full.iloc[0]
        rows.append(dict(kind=kind, base=base, term=term, full=full, active=len(active),
                         both=len(both), empty=len(g)-len(active),
                         same=int((active.matched*full > 0).sum()),
                         minimum=active.matched.min(), maximum=active.matched.max(),
                         min_position=active.loc[active.matched.idxmin(), 'position'],
                         max_position=active.loc[active.matched.idxmax(), 'position'],
                         both_min=both.matched.min(), both_max=both.matched.max()))
    return pd.DataFrame(rows)
