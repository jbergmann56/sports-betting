"""M10g. Contiguous two-week omissions, holding other seasons fixed."""
import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_pair_attribution as attr

M10F = 'ea58ab6e2fc84fdbc2b7a5ef8a4a3e31ec4a0abfe5d9b322e754425dd676c7e4'
NAMES = (['brier_'+key for key in attr.TERMS+attr.DIRECT] +
         ['brier_difference', 'log_linear', 'log_remaining', 'log_total', 'log_difference'])


def inputs():
    read = attr.prior.read
    b = read('2027-01-01-ncaabb-01-weeks', attr.WEEKS)
    name = '2026-12-31-ncaabb-23-weeks'
    l = read(name, attr.pairs.PINS[name])
    keys = ['year', 'week', 'n_t', 'n_a', 'mass']
    pd.testing.assert_frame_equal(b[keys], l[keys], check_exact=True)
    for y, w in b.groupby('year'):
        m, x = attr.contrasts(w)
        log = attr.prior.components(l.loc[w.index], 'remainder')
        np.testing.assert_allclose(log[:, 0]+log[:, 1], log[:, 2], atol=1e-12, rtol=0)
        values = np.column_stack((attr.paired(x), x[:, 4]-x[:, 5], log, log[:, 0]-log[:, 1]))
        yield y, w[keys].reset_index(drop=True), m, values


def omit(m, x):
    """Direct retained means, checked by subtracting deleted contributions."""
    if (m.shape != (21,) or x.ndim != 2 or len(x) != 21 or not np.isfinite(x).all()
            or not np.isfinite(m).all() or (m < 0).any()):
        raise ValueError('weekly inputs')
    removed = np.eye(21)[:-1]+np.eye(21)[1:]
    weights = (1-removed)*m
    den = weights.sum(axis=1)
    if (den <= 0).any():
        raise ValueError('no retained mass')
    full = np.average(x, weights=m, axis=0)
    after = (weights @ x)/den[:, None]
    share = removed @ m/m.sum()
    direct = -((removed*m) @ x)/m.sum()
    np.testing.assert_allclose(after, (full+direct)/(1-share[:, None]), atol=1e-12, rtol=0)
    return full, after, share


def verify(points):
    for file, pin in [('2027-01-02-ncaabb-03-attribution', M10F),
                             ('2027-01-02-ncaabb-02-components', attr.M10E)]:
        ref = attr.prior.read(file, pin)
        for row in ref.itertuples():
            key = row.score+'_'+row.term
            if key == 'brier_remaining':
                key = 'brier_squared'
            estimate = points[row.year][key]
            if row.base != 'season':
                estimate -= points[int(row.base)][key]
            np.testing.assert_allclose(estimate, row.estimate, atol=1e-12, rtol=0)


def analyze():
    points, rows = {}, []
    for year, w, mass, x in inputs():
        full, after, share = omit(mass, x)
        points[year] = pd.Series(full, index=NAMES)
        for i, values in enumerate(after):
            counts = w.iloc[i:i+2][['n_t', 'n_a']].sum()
            rows.append(dict(year=year, position=i+1, monday=w.week[i],
                             end=(pd.Timestamp(w.week[i])+pd.Timedelta(days=13)).date().isoformat(),
                             n_t=counts.n_t, n_a=counts.n_a, removed=counts.sum(),
                             share=share[i], **dict(zip(NAMES, values))))
    verify(points)
    windows = pd.DataFrame(rows)
    summary = []
    for y, base in [(2023, None), (2024, None), (2025, None), (2025, 2024), (2025, 2023)]:
        target = points[y] if base is None else points[y]-points[base]
        w = windows[windows.year.isin([y, base]) & windows.removed.gt(0)]
        estimates = w[NAMES].copy()
        if base is not None:
            later = w.year == y
            estimates.loc[later] = estimates.loc[later]-points[base]
            estimates.loc[~later] = points[y]-estimates.loc[~later]
        for term, v in estimates.items():
            full = target[term]
            change = v-full
            peak = change.abs().idxmax()
            summary.append(dict(year=y, base=base or 'season', term=term, full=full,
                                active=len(v), same=int((np.sign(v) == np.sign(full)).sum()),
                                minimum=v.min(), maximum=v.max(), peak=w.at[peak, 'monday'],
                                end=w.at[peak, 'end'], removed=w.at[peak, 'removed'],
                                impact=change[peak], after=v[peak]))
    return windows, pd.DataFrame(summary)
