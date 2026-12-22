"""M3m. Price composition sensitivity for the paired V4 minus broader spread AUC."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

PINS = {
    "weekly": "fa0b3623fa339c8c5d6e4eb8c0f87b1bcc35845e3e327a2f98cbe3138006b637",
    "effects": "f60ea68b01baeda7bf697e0d08525c05483eba0c3a9b27da310491f58d7a96df",
    "omissions": "4ad545b14bf005fbadd04ff7da3761c3346d52d5f3ff6bbf4e263872ea688253",
}
TERMS = ["broken", "introduced", "reversed", "net"]
LEVELS = ("loss", "tie", "win")
CELLS = [f"{a}_{b}" for a in LEVELS for b in LEVELS]


def check(ok, field):
    if not ok:
        raise ValueError(field)


def match(a, b):
    check(np.allclose(a, b, rtol=0, atol=1e-12), "reconciliation")


def draws_by_mix(weekly, draws):
    """Input dimensions are week, price group (equal first), games plus 9 counts."""
    check((weekly >= 0).all(), "negative count")
    full = weekly.sum(axis=0)
    sums = np.concatenate([full[None], weekly[draws].sum(axis=1), full-weekly])
    games = sums[:, :, 0]
    counts = sums[:, :, 1:]
    pairs = counts.sum(axis=2)
    check((pairs > 0).all() and (games > 0).all(), "unsupported stratum")
    fixed = np.broadcast_to(np.array([8000, 2233])/10233, games.shape)
    weights = {"fixed": fixed, "games": games/games.sum(axis=1, keepdims=True),
               "pooled": pairs/pairs.sum(axis=1, keepdims=True)}
    result = {}
    for label, w in weights.items():
        joint = (counts/pairs[..., None]*w[..., None]).sum(axis=1)
        if label == "pooled":
            match(joint, counts.sum(axis=1)/pairs.sum(axis=1, keepdims=True))
        v4 = joint @ np.tile([0., .5, 1.], 3)
        broader = joint @ np.repeat([0., .5, 1.], 3)
        broken = (joint[:, 5]-joint[:, 3])/2
        introduced = (joint[:, 1]-joint[:, 7])/2
        rev = joint[:, 2]-joint[:, 6]
        net = broken+introduced+rev
        match(net, v4-broader)
        result[label] = dict(unequal_weight=w[:, 1], v4=v4, broader=broader,
                             broken=broken, introduced=introduced, reversed=rev, net=net)
    return result


def analyze(repo=Path(".")):
    data = {}
    for name, digest in PINS.items():
        path = repo/f"docs/research/implementations/2026-12-22-ncaabb-02-{name}.csv"
        check(sha256(path.read_bytes()).hexdigest() == digest, name)
        data[name] = pd.read_csv(path, float_precision="round_trip")
    weekly = data["weekly"]
    check(len(weekly) == 88 and weekly.games.sum() == 10233 and weekly.pairs.sum() == 517807
          and weekly[CELLS].sum(axis=1).eq(weekly.pairs).all(), "coverage")
    rng = np.random.default_rng(27052025)
    summary, omissions = [], []
    for year, g in weekly.groupby("season"):
        dates = sorted(g.week_start.unique())
        check(len(dates) == 22, "calendar")
        groups = [g[g.prices == price].set_index("week_start").loc[dates, ["games"]+CELLS]
                  for price in ("equal", "unequal")]
        samples = draws_by_mix(np.stack(groups, axis=1), rng.integers(22, size=(10000, 22)))
        ref = samples["fixed"]
        anchor = "season == @year and method == 'pairs' and prices == 'fixed'"
        old = data["effects"].query(anchor).set_index("component")
        dropped = data["omissions"].query(anchor).set_index("week_start").loc[dates]
        for k in TERMS:
            v = ref[k]
            match([v[0], *np.quantile(v[1:10001], [.025, .975])], old.loc[k, ["change", "lo", "hi"]].to_numpy(float))
            match(v[10001:], dropped[k])
        for key in ("v4", "broader"):
            match(ref[key][0], old[key])
        for label, metrics in samples.items():
            values = dict(metrics)
            if label != "fixed":
                values.update({"diff_"+k: metrics[k]-ref[k] for k in TERMS})
            deletions = pd.DataFrame(dict(season=year, mix=label, week_start=dates))
            for name, v in values.items():
                lo, hi = np.quantile(v[1:10001], [.025, .975])
                d = v[10001:]
                summary.append(dict(season=year, mix=label, metric=name, value=v[0], lo=lo, hi=hi,
                                    negative_omissions=(d < 0).sum(), omit_min=d.min(), omit_max=d.max()))
                if name in metrics:
                    deletions[name] = d
            omissions.append(deletions)
    return pd.DataFrame(summary), pd.concat(omissions, ignore_index=True)
