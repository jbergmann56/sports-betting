"""M3i. Compare equally weighted weeks with the original pair-weighted attribution."""
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_tie_attribution as m3h
from scripts.research.ncaabb.spread_tie_attribution import (
    KEYS, STRATA, TERMS, WEIGHTS, m3g, ratio, require, verified,
)


def weekly_means(counts, draws):
    """A supported week counts once per occurrence, even if all its pairs tie."""
    n, wins, ties = counts[:, :3].T
    valid = n > 0
    rows = np.zeros((len(n), 3))
    rows[valid] = np.column_stack([np.ones(valid.sum()), 1-ties[valid]/n[valid],
                                   wins[valid]/n[valid]])
    total = rows.sum(axis=0)
    sums = np.vstack([total, rows[draws].sum(axis=1), total-rows])
    require((sums[:, 0] > 0).all(), "no supported week")
    return sums[:, 1:]/sums[:, :1]


def equal_weeks(g, weeks, rng, support):
    draws = rng.integers(len(weeks), size=(10000, len(weeks)))
    groups = []
    for mask, label in zip((g.equal, ~g.equal), STRATA[:2], strict=True):
        z = g[mask]
        series = []
        for key in KEYS:
            counts = np.array([m3g.counts(z[z.week == w], key) for w in weeks])
            n, wins, ties, _ = counts.T
            ok = n > 0
            support.append(dict(season=g.season.iloc[0], prices=label, forecast=key,
                                supported=ok.sum(), all_tied=(ok & (ties == n)).sum(),
                                pairs=n.sum(), smallest=n[ok].min(), largest=n.max(),
                                largest_share=n.max()/n.sum(), equal_weight=1/ok.sum()))
            series.append(weekly_means(counts, draws))
        groups.append(np.stack(series, axis=1))
    groups.append(WEIGHTS[0]*groups[0]+WEIGHTS[1]*groups[1])
    return np.stack(groups, axis=1)


def effects(samples):
    a, b = samples[2022], samples[2023]
    values = m3h.split(a[:10001], b[:10001])
    omissions = np.concatenate([m3h.split(a[10001:], b[:1]), m3h.split(a[:1], b[10001:])])
    for t, expected in zip((values, omissions), m3g.m3f.changes(
            a[..., 1]-.5*a[..., 0], b[..., 1]-.5*b[..., 0]), strict=True):
        require(np.allclose(t[..., :2].sum(axis=-1), expected, atol=1e-12, rtol=0),
                "component sum")
    return values, omissions


def analyze(x, base, repo=Path(".")):
    prior, old = m3h.analyze(x, base, repo)
    for label, frame, digest in (
        ("attribution", prior, "a8917df8f66fc63242295056955cf5a1f0091b208adadfa7b4ead9d414237c96"),
        ("omissions", old, "0cebbaf7417dc948ea556e93b30468d4e3f4e09bd73b209e6091bb45e53c18b4"),
    ):
        path = repo/f"docs/research/implementations/2026-12-21-ncaabb-22-{label}.csv"
        require(hashlib.sha256(path.read_bytes()).hexdigest() == digest and
                frame.to_csv(index=False).encode() == path.read_bytes(), "M3h "+label)
    rng, ref_rng = (np.random.default_rng(27052025) for _ in range(2))
    samples, reference, support, calendar = {}, {}, [], []
    for season, g in x.groupby("season"):
        weeks = sorted(g.week.unique())
        require(len(weeks) == 22, "calendar")
        samples[season] = equal_weeks(g, weeks, rng, support)
        reference[season] = m3h.masses(g, weeks, ref_rng)
        calendar.extend((season, w.date().isoformat()) for w in weeks)
    values, omitted = effects(samples)
    previous, prev_omit = effects(reference)
    deletions = pd.DataFrame(calendar, columns=["season", "week_start"])
    require(deletions.equals(old[["season", "week_start"]]), "M3h calendar")
    rows = []
    for i, label in enumerate(STRATA):
        for k, key in enumerate(KEYS):
            row = dict(prices=label, forecast=key)
            for year, vals in samples.items():
                u, w = vals[:10001, i, k].T
                p = ratio(w, u)
                row[f"untied_{year}"] = u[0]
                row[f"accuracy_{year}"] = p[0]
                row[f"accuracy_draws_{year}"] = np.isfinite(p[1:]).sum()
                auc = .5+w-.5*u
                row[f"auc_{year}"] = auc[0]
                row[f"auc_lo_{year}"], row[f"auc_hi_{year}"] = np.quantile(auc[1:], [.025, .975])
            for j, term in enumerate(TERMS):
                v, d = values[:, i, k, j], omitted[:, i, k, j]
                ref = previous[:, i, k, j]
                row["baseline_"+term] = ref[0]
                if label == "fixed":
                    require(np.array_equal(prev_omit[:, i, k, j], old[key+"_"+term]), "M3h omissions")
                for name, draws, drops in ((term, v, d),
                        ("diff_"+term, v-ref, d-prev_omit[:, i, k, j])):
                    row[name] = draws[0]
                    row[name+"_lo"], row[name+"_hi"] = np.quantile(draws[1:], [.025, .975])
                    row[name+"_negative"] = (drops < 0).sum()
                    row[name+"_min"], row[name+"_max"] = drops.min(), drops.max()
                    if label == "fixed":
                        deletions[key+"_"+name] = drops
            rows.append(row)
    return pd.DataFrame(rows), pd.DataFrame(support), deletions
