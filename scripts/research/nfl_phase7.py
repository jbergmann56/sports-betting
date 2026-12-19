"""Offline Phase 7 study. No account or operational scoring interface."""
import ast
from contextlib import closing
from hashlib import sha256
import io
import json
from pathlib import Path
import sqlite3
import zipfile

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from research.nfl.keyed_kelly import optimize_keyed_scenarios
from research.nfl.physical_scenarios import build_physical_scenarios
from scripts.research.nfl_phase6 import ARCHIVE, LAST, delta, require

MODULE = "9bd4d4535de6af1c8da96ac240d68f12838e22801618fc9862a977e5e8c6b3e2"
CSV = "4c5d919a4f740d1340013073cdcd04e4984e19a35de5eb325bb2298a34a80361"
RULES = {"Spread": "relative_positive__underdog", "Moneyline": "relative_positive__dog_large"}


def read_blob(db, key):
    raw = b"".join(r[0] for r in db.execute(
        "SELECT data FROM md_source_file_chunks WHERE sha256=? ORDER BY chunk_no", (key,)))
    require(sha256(raw).hexdigest() == key, "source hash")
    return raw


def reproduce(source):
    # Execute only the three reviewed numerical functions from the pinned original.
    require(sha256(source).hexdigest() == MODULE, "optimizer hash")
    tree = ast.parse(source)
    tree.body = [f for f in tree.body if isinstance(f, ast.FunctionDef)
                 and f.name in ("portfolio_kelly", "settlement_values", "payout")]
    env = {"np": np, "minimize": minimize}
    exec(compile(tree, "frozen_optimizer", "exec"), env)
    n, seed = 100000, 20261122
    w = [.55, .05, .40]
    game = {"g": (np.array([7, 0, -7]), np.array([41, 40, 41]), w, None)}
    sample = np.random.default_rng(seed).choice(3, size=n, p=w)
    exposure = .04*np.array([10/11, 0, -1])[sample]
    contract = dict(game_id="g", contract_id="one", market="Moneyline", line=None, side="Home", odds=-110)

    def run(e, copies=1):
        return env["portfolio_kelly"](game, pd.DataFrame([contract]*copies), validated=True,
                                      exposure=e, seed=seed, nscenarios=n)

    aligned = run(exposure)["fractions"]["one"]
    reversed_value = run(exposure[::-1])["fractions"]["one"]
    duplicate = run(np.zeros(n), 2)
    reported = duplicate["fractions"]["one"]
    internal = 1-duplicate["minimum_bankroll_multiple"]
    require(abs(aligned-.07611609817534384) < 1e-6 and abs(reversed_value-.11645408587084927) < 1e-6
            and abs(internal-2*reported) < 1e-6 and internal > .1, "legacy reproduction")
    return dict(aligned=aligned, reversed=reversed_value, duplicate_reported=reported, internal=internal)


def synthetic():
    """Physical settlement, known artificial exposure and explicit dependence assumptions."""
    cases = {}
    for name in ["single", "same", "independent", "open"]:
        games = {"g": [(24, 17, .55), (20, 20, .05), (17, 24, .40)]}
        first = dict(contract_id="one", game_id="g", market="Moneyline", side="Home", odds=-110)
        contracts = [first]
        positions = []
        if name == "same":
            contracts.append(dict(first, contract_id="two", market="Spread", line=-3))
        if name == "independent":
            games["h"] = games["g"]
            contracts.append(dict(first, game_id="h", contract_id="two"))
        if name == "open":
            positions = [dict(position_id="old", contract_id="one", fraction=.04)]
        model = build_physical_scenarios(run_id="phase7-"+name, games=games, contracts=contracts,
                                         candidate_ids=[r["contract_id"] for r in contracts],
                                         existing_positions=positions, independent_games=len(games)>1)
        inputs = model["optimizer_inputs"]
        # True only for this fully specified synthetic distribution.
        fit = optimize_keyed_scenarios(**inputs, calibration_validated=True)
        f = fit["fractions"]
        cases[name] = dict(total=sum(f.values()), growth=fit["expected_log_growth"],
                           minimum=fit["minimum_bankroll_multiple"], signature=model["scenario_set_sha256"])
    # A known two-point uncertainty distribution. Collapse only after weighting.
    # Conditional win rates .45 and .75 with equal mass and 5% refund probability.
    mix = [(24,17,.45*.475), (24,17,.75*.475), (20,20,.05), (17,24,.40*.95)]
    bundle = build_physical_scenarios(run_id="phase7-mixture", games={"g":mix},
                                     contracts=[first], candidate_ids=["one"], existing_positions=[])
    fit = optimize_keyed_scenarios(**bundle["optimizer_inputs"], calibration_validated=True)
    analytic = .60-.40/(10/11)
    require(abs(fit["fractions"]["one"]-analytic) < 2e-6, "predictive mixture")
    cases["mixture"] = dict(total=fit["fractions"]["one"], analytic=analytic)
    return cases


def metrics(returns, draws):
    r = np.asarray(returns, float)
    require(len(r) and np.isfinite(r).all() and min(r) > -1, "invalid wealth path")
    path = np.r_[1., np.cumprod(1+r)]
    growth = np.log1p(r)
    boot = growth[draws].sum(axis=1)
    return dict(terminal=float(path[-1]), log_growth=float(growth.sum()),
                max_drawdown=float((1-path/np.maximum.accumulate(path)).max()),
                loss_weeks=int(sum(r < 0)), worst_week=float(min(r)),
                resampled_loss_rate=float((boot < 0).mean()),
                log_interval=np.quantile(boot, [.025, .975]).tolist())


def stress(train):
    """Prior-only downside shock, never a second shrinkage of a fitted probability."""
    d = train.dropna(subset=["y"])
    groups = d.season.astype(str)+"-"+d.week.astype(str)
    result = delta(d.y-d.p, groups)
    require("interval" in result, "insufficient weeks")
    return result


def paths(rows):
    d = rows[rows.market.map(RULES) == rows.rule].copy()
    require(len(d) == 430 and not d.duplicated(["game_id", "market"]).any(), "population")
    require(d.p.between(0, 1).all() and d.odds.abs().ge(100).all()
            and d.y.dropna().isin([0, 1]).all(), "invalid inputs")
    d["b"] = np.where(d.odds > 0, d.odds/100, -100/d.odds)
    expected = np.where(d.y.isna(), 0, np.where(d.y == 1, d.b, -1))
    full = np.maximum(0, d.p-(1-d.p)/d.b)
    require(np.allclose(d.raw_profit, expected, rtol=0, atol=1e-10)
            and np.allclose(d.full_kelly, full, rtol=0, atol=1e-10)
            and (d.bet == (full > 0)).all(), "archived return or fraction")
    # Calendar includes weeks without any selected contracts.
    weeks = pd.MultiIndex.from_frame(rows[["season","week"]].drop_duplicates().sort_values(["season","week"]))
    d["quarter"] = .25*d.full_kelly
    d = d.sort_values(["game_id", "full_kelly", "market"], ascending=[True, False, True])
    d["one_per_game"] = d.full_kelly.where(~d.game_id.duplicated(), 0)
    d["downside"] = 0.
    shocks = {}
    for year in range(2022, 2026):
        for market in RULES:
            interval = stress(d[(d.season < year) & (d.market == market)])
            lower, upper = interval["interval"]
            shift = min(0., lower)
            ix = (d.season == year) & (d.market == market)
            check = d[ix].dropna(subset=["y"])
            require(len(check), "no decisive observations")
            residual = float((check.y-check.p).mean())
            shocks[str(year)+"/"+market] = dict(prior=interval, shift=shift, n=len(check),
                                               next_residual=residual, inside=lower <= residual <= upper)
            p, b = (d.loc[ix, "p"]+shift).clip(0, 1), d.loc[ix, "b"]
            d.loc[ix, "downside"] = np.maximum(0, p-(1-p)/b)
    result = {}
    for start in (2021, 2022):
        calendar = weeks[weeks.get_level_values("season") >= start]
        subset = d[d.season >= start]
        active = subset[subset.bet]
        draws = np.random.default_rng(718).integers(len(calendar), size=(4000, len(calendar)))
        series, methods = {}, {}
        for name in ["full_kelly", "quarter", "one_per_game"] + (["downside"] if start == 2022 else []):
            block = subset.groupby(["season", "week"])
            risk = block[name].sum()
            require(risk.max() < 1, "unfunded weekly exposure")
            r = (subset[name]*subset.raw_profit).groupby([subset.season, subset.week]).sum().reindex(calendar, fill_value=0)
            series[name] = np.log1p(r.to_numpy())
            methods[name] = dict(metrics(r, draws), active=int((subset[name] > 0).sum()),
                                 peak_weekly_fraction=float(risk.max()))
        diffs = {name:delta(v-series["quarter"], np.arange(len(v))) for name,v in series.items()
                 if name != "quarter"}
        result[str(start)] = dict(weeks=len(calendar), available=len(subset), active=len(active),
                                  unique_games=active.game_id.nunique(), refunds=int(active.y.isna().sum()),
                                  methods=methods, mean_weekly_log_delta_vs_quarter=diffs)
    return dict(windows=result, prior_shocks=shocks)


def evaluate(data):
    with closing(sqlite3.connect((Path(data).resolve()/"gambling.sqlite").as_uri()+"?mode=ro", uri=True)) as db:
        db.execute("BEGIN")
        ledger = dict(db.execute("""SELECT json_extract(row_json,'$.adjusted_kelly_null_reason'), count(*)
            FROM pipeline_sheet_rows s JOIN pipeline_runs p USING(run_key)
            WHERE p.sport='NFL' AND p.slate_date IN ('2026-W14','2026-W15') AND p.run_id<=?
            AND nullif(json_extract(row_json,'$.adjusted_kelly'),'') IS NULL GROUP BY 1""", (LAST,)))
        require(sum(ledger.values()) == 5136 and all(ledger), "adjusted Kelly evidence drift")
        legacy = reproduce(read_blob(db, MODULE))
        with zipfile.ZipFile(io.BytesIO(read_blob(db, ARCHIVE))) as z:
            raw = z.read("nfl_week8_full_slope/results/primary2018__reconstructed__candidate_predictions.csv")
    require(sha256(raw).hexdigest() == CSV, "forecast hash")
    return dict(scope="RESEARCH_ONLY", missing_adjustments=ledger, through_run=LAST, module=MODULE, archive=ARCHIVE, csv=CSV, legacy=legacy,
                synthetic=synthetic(), historical=paths(pd.read_csv(io.BytesIO(raw))),
                adjusted_kelly=None, joint_supported=False, production_authority=False)


if __name__ == "__main__":
    import sys
    print(json.dumps(evaluate(sys.argv[1]), sort_keys=True, indent=2, allow_nan=False))
