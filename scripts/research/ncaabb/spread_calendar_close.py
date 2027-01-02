"""M10 close. Recompute block scores and exact distinct-week support."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

from scripts.research.ncaabb.spread_calendar_cell_loss import cohort

ROOT = Path('docs/research/implementations')
PIN = 'e02a0a4a128fd6879e549fff292f7f115da28194ae7c3ba0312a429d23a6924c'
DESIGNS = {'pairs': (2, 21, '22-pairs'), 'nonwrap': (2, 20, '00-intervals'),
           'triples': (3, 21, '01-triples')}
NAMES = ['brier_start', 'brier_outcome', 'brier_means', 'brier_covariance',
         'brier_linear', 'brier_squared', 'brier_total', 'brier_outcome_minus_start',
         'brier_means_minus_covariance', 'brier_difference', 'log_linear',
         'log_remaining', 'log_total', 'log_difference']
TOTALS = [6, 12]


def read(key):
    day = '01' if key.startswith('2') else '02'
    return pd.read_csv(ROOT/f'2027-01-{day}-ncaabb-{key}.csv', float_precision='round_trip')


def check(a, b):
    np.testing.assert_allclose(a, b, atol=1e-12, rtol=0, equal_nan=False)


def terms(g):
    p, q, y = (g[k].to_numpy() for k in ('v4', 'broader', 'y'))
    d = q-p
    start = ((2*p-1)*d).mean()
    outcome = ((1-2*y)*d).mean()
    # Express outcomes on the original predicted side before splitting the product.
    side = np.sign(p-.5)
    means = (side*d).mean()*(side*(1-2*y)).mean()
    cov = outcome-means
    linear, squared = 2*((p-y)*d).mean(), np.mean(d*d)
    brier = ((q-y)**2-(p-y)**2).mean()
    log = np.log(np.where(y == 1, p/q, (1-p)/(1-q))).mean()
    first = np.mean(np.where(y == 1, -d/p, d/(1-p)))
    check([linear, brier], [start+outcome, linear+squared])
    return np.array([start, outcome, means, cov, linear, squared, brier, outcome-start,
                     means-cov, linear-squared, first, log-first, log, 2*first-log])


def weekly(z, grid):
    mass = np.zeros(len(grid))
    values = np.zeros((len(grid), len(NAMES)))
    if not z.index.is_unique or not z.week.isin(grid).all():
        raise ValueError('invalid cohort')
    for week, g in z.groupby('week'):
        i = grid.get_loc(week)
        t, a = g[g.reduced], g[~g.reduced]
        if t.empty or a.empty:
            continue
        mass[i] = 1/(1/len(t)+1/len(a))
        values[i] = terms(t)-terms(a)
    if not mass.any():
        raise ValueError('empty calendar')
    return mass, values


def support(active, blocks, repeats, singleton):
    """Count ordered draws by the bit mask of distinct contributing weeks."""
    def masks(indices):
        return Counter(sum(1 << int(i) for i in row if active[i]) for row in indices)

    options = [masks(blocks)]*repeats
    if singleton:
        options.append(masks(np.arange(len(active))[:, None]))
    ways = Counter({0: 1})
    for mask_counts in options:
        nxt = Counter()
        for a, n in ways.items():
            for b, k in mask_counts.items():
                nxt[a | b] += n*k
        ways = nxt
    counts = Counter()
    for mask, n in ways.items():
        counts[mask.bit_count()] += n
    return counts


def simulate(rng, mass, values, width, starts):
    blocks = (np.arange(starts)[:, None]+np.arange(width)) % 21
    repeats, singleton = divmod(21, width)
    hist = support(mass > 0, blocks, repeats, singleton)
    total = starts**repeats*21**singleton
    if sum(hist.values()) != total:
        raise ValueError('ordered draws')
    moments = np.column_stack((mass, mass[:, None]*values[:, TOTALS]))
    sums = moments[blocks].sum(axis=1)
    samples = []
    for _ in range(20):
        shape = (25000, repeats+singleton)
        ix = rng.integers(21 if starts == 21 else [starts]*repeats+[21], size=shape)
        x = sums[ix[:, :repeats]].sum(axis=1)
        if singleton:
            x += moments[ix[:, -1]]
        with np.errstate(invalid='ignore'):
            samples.append(x[:, 1:]/x[:, :1])
    return np.vstack(samples), dict(active=int((mass > 0).sum()), ordered=total,
                                   empty=hist[0], p_empty=hist[0]/total,
                                   expected=sum(k*n for k, n in hist.items())/total,
                                   p_at_most_two=sum(hist[k] for k in range(3))/total)


def verify_terms(points, omitted, dated):
    for name in ['02-components', '03-attribution']:
        for r in read(name).itertuples():
            key = r.score+'_'+r.term
            j = NAMES.index('brier_squared' if key == 'brier_remaining' else key)
            base = 0 if r.base == 'season' else points[int(r.base)][j]
            check(points[r.year][j]-base, r.estimate)
    for r in read('04-windows').itertuples():
        check(omitted[r.year, r.position], [getattr(r, k) for k in NAMES])
    for r in read('05-matched').itertuples():
        if r.kind == 'week':
            j = NAMES.index(r.term)
            check(omitted[2025, r.position][j]-omitted[r.base, r.position][j], r.matched)
        elif r.kind == 'date':
            start, count, result = dated[r.base, r.position]
            if r.start_base != str(start.date()) or count != r.removed_base or r.lost_support:
                raise ValueError('date coverage')
            j = NAMES.index(r.term)
            check(omitted[2025, r.position][j]-result[j], r.matched)
        else:
            raise ValueError('unknown alignment')


def analyze(package):
    if sha256(package.read_bytes()).hexdigest() != PIN:
        raise ValueError('archive mismatch')
    points, omitted, calendars, dated = {}, {}, {}, {}
    for year, z, grid, *_ in cohort(package):
        m, x = calendars[year] = weekly(z, grid)
        points[year] = np.average(x, axis=0, weights=m)
        for i in range(20):
            keep = np.delete(np.arange(21), [i, i+1])
            omitted[year, i+1] = np.average(x[keep], weights=m[keep], axis=0)
            if year < 2025:
                later = grid[i]+pd.Timedelta(weeks=52*(2025-year))
                start = later-pd.DateOffset(years=2025-year)
                drop = pd.to_datetime(z.game_date).isin(pd.date_range(start, periods=14))
                retained = z.loc[~drop]
                if (retained.groupby('week').reduced.nunique() != 2).any():
                    raise ValueError('one-sided partial week')
                weights, terms_after = weekly(retained, grid)
                dated[year, i+1] = (start, drop.sum(), np.average(terms_after, weights=weights, axis=0))
    verify_terms(points, omitted, dated)
    bounds = read('23-counts').set_index(['base', 'score'])
    supports, decisions = [], []
    for design, (width, starts, name) in DESIGNS.items():
        rng = np.random.default_rng(20270101)
        sims, stats = {}, {}
        for y, (m, x) in sorted(calendars.items()):
            sims[y], stats[y] = simulate(rng, m, x, width, starts)
            supports.append(dict(design=design, year=y, **stats[y]))
        for r in read(name).itertuples():
            j = ['brier', 'log'].index(r.score)
            values = sims[r.year][:, j]
            point = points[r.year][TOTALS[j]]
            shift = r.base != 'season'
            if shift:
                base = int(r.base)
                values = values-sims[base][:, j]
                point -= points[base][TOTALS[j]]
            ok = values[np.isfinite(values)]
            lo, hi = np.quantile(ok, [.0125, .9875] if shift else [.025, .975])
            check([point, lo, hi], [r.estimate, r.low, r.high])
            n = len(values)
            if n-len(ok) != r.missing:
                raise ValueError('missing count')
            if not shift:
                continue
            bad = int((ok <= 0).sum())
            p = (bad+r.missing)/n
            z = NormalDist().inv_cdf(.99)
            upper = (n*p+z*z/2+z*np.sqrt(n*p*(1-p)+z*z/4))/(n+z*z)
            check([bad, p, upper], [r.nonpositive, r.adverse, r.upper99])
            empty = 1-(1-stats[2025]['p_empty'])*(1-stats[base]['p_empty'])
            if design == 'pairs':
                b = bounds.loc[base, r.score]
                check(empty, b.unsupported)
                lower, higher = b.adverse_low, b.worst_high
            else:
                check(empty, r.empty_rate)
                lower, higher = r.adverse_low, r.adverse_high
            passed = lo > 0 and upper < .0125
            if not lower <= higher or (higher < .0125) != passed or (
                    lower <= .0125 <= higher or str(passed) != str(r.passes)):
                raise ValueError('decision mismatch')
            decisions.append(dict(design=design, base=base, score=r.score, shift=point,
                                  low=lo, high=hi, unsupported=empty, adverse=p, upper99=upper,
                                  enum_low=lower, enum_high=higher, passes=passed))
    return pd.DataFrame(supports), pd.DataFrame(decisions)
