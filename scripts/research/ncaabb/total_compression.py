"""Trace saved Over probabilities through the unchanged V4 totals stages."""
from contextlib import closing
from pathlib import Path
import io
import hashlib
import json
import sqlite3
import zipfile

import joblib
import numpy as np
import pandas as pd
from scipy.special import expit, logit

from .paired_ml_projection import ARCHIVE_SHA, COHORTS, SQLITE_MEMBER, SQLITE_SHA, RESULT_MEMBER, RESULT_SHA, V4


def diagnose(root):
    """Include legacy_models/ncaabb_v4 on the import path for frozen modules."""
    def require(ok):
        if not ok:
            raise ValueError("Totals source, cohort or numerical check failed")

    pins = json.loads((root / "tests/golden/fixtures/NCAABB_V4_20261101/MANIFEST.json").read_text())
    for pin in pins["scorer_files"]:
        require(hashlib.sha256((root / pin["location"]).read_bytes()).hexdigest() == pin["sha256"])
    import ncaabb_models as models
    import ncaabb_matchup as matchup
    folder = (root / "legacy_models/ncaabb_v4").resolve()
    for module in (models, matchup):
        require(Path(module.__file__).resolve().parent == folder)
    bundle = joblib.load(folder / "NCAABB_V4_PRODUCTION_CANDIDATE.joblib")
    spec = bundle["markets"]["Total"]
    hgb = "HistGradientBoosting"
    base = spec["base_models"][hgb]
    cal = spec["calibrators"][hgb]
    archive = root / "data/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip"
    require(hashlib.sha256(archive.read_bytes()).hexdigest() == ARCHIVE_SHA)
    with zipfile.ZipFile(archive) as z:
        db = z.read(SQLITE_MEMBER)
        result_bytes = z.read(RESULT_MEMBER)
    require(hashlib.sha256(result_bytes).hexdigest() == RESULT_SHA)
    results = pd.read_csv(io.BytesIO(result_bytes))
    results = results.loc[results.sport.eq("NCAABB") & results.status.eq("Final")].set_index("espn_game_id")
    require(results.index.is_unique)
    seen = set()
    require(hashlib.sha256(db).hexdigest() == SQLITE_SHA)
    cohorts = (("2026-11-07", "NCAABB_20261107_060842Z_TOTALS_FWD_SEED", 34, None), *COHORTS)
    with closing(sqlite3.connect(":memory:")) as con:
        con.deserialize(db)
        con.execute("PRAGMA query_only=ON")
        for day, batch, size, _ in cohorts:
            events = con.execute("SELECT event_id, raw_board_json FROM events "
                                 "WHERE sport='NCAABB' AND batch_id=? ORDER BY event_id", (batch,)).fetchall()
            require(len(events) == len(dict(events)) == size)
            d = pd.DataFrame([json.loads(row) for _, row in events])
            require(d.game_date.eq(day).all() and d.season_week.lt(8).all())
            mask = models.market_mask(d, "Total")
            ids = [key for (key, _), keep in zip(events, mask) if keep]
            d = d[mask].reset_index(drop=True)
            saved = con.execute("SELECT event_id,selection_side,model_probability,source_file FROM model_scores "
                                "WHERE batch_id=? AND sport='NCAABB' AND market='Total' "
                                "AND model_version=?", (batch, V4)).fetchall()
            extras = [(k, side, p) for k, side, p, f in saved if f == "V5_opportunities.csv"]
            primary = [(k, side, p) for k, side, p, f in saved if f == "V4_scored_markets.csv"]
            require(len(extras) + len(primary) == len(saved))
            saved = primary
            reference = {k: p if side == "Over" else 1-p for k, side, p in saved}
            require(all(side in ("Over", "Under") for _, side, _ in saved))
            require(set(ids) == set(reference) and len(saved) == len(ids))
            selected = {k: side for k, side, _ in saved}
            require(len(extras) == (size if day >= "2026-11-09" else 0))
            require(len({k for k, _, _ in extras}) == len(extras))
            require(all({side, selected[k]} == {"Over", "Under"} and
                        abs((p if side == "Over" else 1-p) - reference[k]) <= 1e-9
                        for k, side, p in extras))
            x = models.feature_table(d, "Total")
            imputed = base["estimator"][0].transform(x)
            require(np.isfinite(imputed).all())
            raw = models.predict_base(base, d, "Total")
            calibrated = models.calibrate(cal, raw)
            expected = expit(cal.intercept_[0] + cal.coef_[0, 0] * logit(raw))
            require(np.max(abs(calibrated - expected)) <= 1e-12)
            q = matchup.prepare(d, "Total", bundle["home_court_points"])
            q["p_" + hgb] = calibrated
            final, chosen = matchup.route(q, spec["router"])
            error = np.max(abs(final - np.array([reference[k] for k in ids])))
            require((chosen == hgb).all() and error <= 1e-9)
            def stats(p):
                return tuple(float(v) for v in (min(p), max(p), np.ptp(p), np.std(p)))
            grade = {}
            if day != "2026-11-07":
                keys = d.espn_game_id.astype(int)
                require(keys.is_unique and not seen.intersection(keys))
                seen.update(keys)
                r = results.loc[keys].reset_index(drop=True)
                direct = r.away_id.eq(d.away_id.astype(int)) & r.home_id.eq(d.home_id.astype(int))
                reverse = r.away_id.eq(d.home_id.astype(int)) & r.home_id.eq(d.away_id.astype(int))
                require(r.game_date.eq(day).all() and (direct | reverse).all())
                tip = pd.to_datetime(d.start_time_utc, utc=True)
                require((pd.to_datetime(d.quote_captured_utc, utc=True) < tip).all()
                        and (tip < pd.to_datetime(r.observed_utc, utc=True)).all())
                diff = r.away_score + r.home_score - d.total_line
                require(diff.notna().all())
                keep = diff.ne(0).to_numpy()
                y = diff.gt(0).to_numpy(dtype=float)[keep]
                grade = dict(reversed=int(reverse.sum()), n=len(y), overs=int(y.sum()), pushes=int(sum(~keep)))
                for name, prob in (("raw", raw), ("final", final), ("flat", np.full(len(d), .5))):
                    prob = prob[keep]
                    grade[name] = (float(np.mean((prob-y)**2)),
                                   float(-np.mean(y*np.log(prob)+(1-y)*np.log1p(-prob))))
            yield dict(grade=grade, day=day, n=len(ids), raw=stats(raw), calibrated=stats(calibrated),
                       max_error=float(error), slope=float(cal.coef_[0, 0]),
                       intercept=float(cal.intercept_[0]), distinct=x.nunique().to_dict(),
                       missing=x.isna().sum().loc[lambda s: s > 0].to_dict(),
                       imputed=imputed.shape, varying=int((np.ptp(imputed, axis=0)>0).sum()),
                       below_half=int((raw < .5).sum()))


def moneyline_sensitivity(root):
    """Regrade the preserved projection by board-side team identity, without edits."""
    path = root / "docs/research/implementations/2026-12-14-ncaabb-ml94-projection.csv"
    a = pd.read_csv(path)
    archive = root / "data/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip"
    if hashlib.sha256(archive.read_bytes()).hexdigest() != ARCHIVE_SHA:
        raise ValueError("Archive drift")
    with zipfile.ZipFile(archive) as z:
        r = pd.read_csv(io.BytesIO(z.read(RESULT_MEMBER)))
        db = z.read(SQLITE_MEMBER)
    r = r[r.sport.eq("NCAABB")].set_index("espn_game_id")
    flipped = []
    with closing(sqlite3.connect(":memory:")) as con:
        con.deserialize(db)
        con.execute("PRAGMA query_only=ON")
        for row in a.itertuples():
            (raw,), = con.execute("SELECT raw_board_json FROM events WHERE sport='NCAABB' "
                                  "AND batch_id=? AND event_id=?", (row.batch_id, str(row.event_id)))
            board = json.loads(raw)
            result = r.loc[row.espn_game_id]
            pair = int(board["away_id"]), int(board["home_id"])
            if (int(board["espn_game_id"]) != row.espn_game_id or
                    set(pair) != {result.away_id, result.home_id} or
                    row.away_win != int(result.away_score > result.home_score)):
                raise ValueError("Unverified event or label")
            flipped.append(pair[0] == result.home_id)
    if len(a) != 94 or not a.espn_game_id.is_unique or sum(flipped) != 2:
        raise ValueError("Projection drift")
    y = a.away_win.to_numpy()
    corrected = np.where(flipped, 1-y, y)
    for name in ("v4_away_p", "v5_away_p", "market_no_vig_away_p"):
        p = a[name].to_numpy()
        yield name, np.mean((p-y)**2), np.mean((p-corrected)**2), np.mean((p[~np.array(flipped)]-y[~np.array(flipped)])**2)
