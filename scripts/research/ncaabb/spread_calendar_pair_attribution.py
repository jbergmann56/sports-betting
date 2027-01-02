"""M10f. Brier contribution shifts under M10a's paired calendar draws."""
import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_pair_terms as prior

pairs = prior.pairs
WEEKS = 'eeba8b4c4b32d2e1478d72be7281fcc6d3b0888eaa11820a3c7c6df85ac7122c'
M9F = '5587874d48c7a28f934073347cd7932548fa62d93b6aa99703243447af6fd944'
M10E = 'bde609208db74a13f1e4f25ed3a9b18dacaecfd19562479d0a6b6647d6190134'
TERMS = ('start', 'outcome', 'means', 'covariance', 'linear', 'squared', 'total')
DIRECT = ('outcome_minus_start', 'means_minus_covariance')


def paired(x):
    """Check each supported row and take differences before finding quantiles."""
    if np.isinf(x).any() or (np.isnan(x).any(axis=1) != np.isnan(x).all(axis=1)).any():
        raise ValueError('inconsistent support')
    start, outcome, means, cov, linear, squared, total = x.T
    for observed, expected in [(means+cov, outcome), (start+outcome, linear),
                               (linear+squared, total)]:
        np.testing.assert_allclose(observed, expected, atol=1e-12, rtol=0)
    return np.column_stack((x, outcome-start, means-cov))


def contrasts(w):
    dates = pd.to_datetime(w.week)
    if len(w) != 21 or dates.dt.weekday.any() or not dates.diff().iloc[1:].dt.days.eq(7).all():
        raise ValueError('calendar')
    mass = w.mass.to_numpy()
    np.testing.assert_allclose(mass, w.n_t*w.n_a/(w.n_t+w.n_a).clip(lower=1),
                               atol=1e-12, rtol=0)
    x = np.column_stack([w[t+'_t']-w[t+'_a'] for t in TERMS])
    if not np.isfinite(x).all() or mass[0] or mass[-1] or (mass < 0).any():
        raise ValueError('invalid weekly input')
    paired(x)
    return mass, x


def summarize(x, point, year, base=None):
    for j, name in enumerate(TERMS+DIRECT):
        # Brier is the first score in the opening summary function.
        row, = pairs.summarize(x[:, j:j+1], point[j:j+1], year, base)
        yield dict(term=name, **row)


def analyze(*, independent=False):
    """Independent weeks are an exploratory control at the same simulation size."""
    weekly = prior.read('2027-01-01-ncaabb-01-weeks', WEEKS)
    old = prior.read('2027-01-01-ncaabb-03-effects', M9F).set_index(['base', 'term'])
    ref = prior.read('2027-01-02-ncaabb-02-components', M10E)
    rng = np.random.Generator(np.random.PCG64(20270101))
    draws, points, rows = {}, {}, []
    for year, w in weekly.groupby('year', sort=True):
        mass, x = contrasts(w)
        points[year] = paired(np.average(x, axis=0, weights=mass)[None, :])[0]
        samples = []
        for _ in range(20):
            if independent:
                ix = rng.integers(21, size=(25000, 21))
            else:
                ix = pairs.expand(rng.integers(21, size=(25000, 11)))
            samples.append(pairs.resample(mass, x, ix))
        draws[year] = paired(np.vstack(samples))
        rows.extend(summarize(draws[year], points[year], year))
    for base in (2024, 2023):
        shift = points[2025]-points[base]
        expected = old.loc[base].loc[list(TERMS+DIRECT), ['later', 'earlier', 'shift']]
        np.testing.assert_allclose([points[2025], points[base], shift], expected.to_numpy().T,
                                   atol=1e-12, rtol=0)
        rows.extend(summarize(draws[2025]-draws[base], shift, 2025, base))
    result = pd.DataFrame(rows)
    if independent:
        return result
    common = ['linear', 'squared', 'total']
    prev = ref[ref.score == 'brier'].replace({'term': {'remaining': 'squared'}})
    now = result.assign(base=result.base.astype(str))
    pd.testing.assert_frame_equal(now[now.term.isin(common)].reset_index(drop=True),
                                  prev[prev.term.isin(common)].reset_index(drop=True),
                                  atol=1e-12, rtol=0)
    return result


def comparison():
    paired_weeks = analyze()
    single = analyze(independent=True)
    keys = ['term', 'year', 'base', 'score', 'estimate', 'coverage', 'draws']
    pd.testing.assert_frame_equal(paired_weeks[keys], single[keys], check_exact=True)
    return paired_weeks.join(single.drop(columns=keys).add_prefix('iid_'))
