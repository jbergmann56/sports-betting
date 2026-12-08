"""Optional hash-pinned replay of the later NHL base package.

Requires numpy, pandas, scipy and scikit-learn only for a verified archive.
Does not deserialize model binaries or authorize a model release.
"""
import pathlib, zipfile, json, io, ast, sys, hashlib, contextlib


def verify_archive(path, expected):
    if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != expected:
        raise ValueError("Frozen archive SHA-256 mismatch")


def run(archive_path):

    archive=pathlib.Path(archive_path)
    EXPECTED_ARCHIVE_SHA256='4e0861ff5003608f8373d7b1ae8f3c26dbea2ef587dfb3f0814733dca4735255'
    verify_archive(archive, EXPECTED_ARCHIVE_SHA256)
    import numpy as np,pandas as pd
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.linear_model import LogisticRegression,Ridge
    from scipy.special import logit
    from scipy.stats import norm
    with zipfile.ZipFile(archive) as z:
     raw=json.loads(z.read("nhl_validation/data/raw/modern_nhl_schedule.json"));d=pd.read_csv(io.BytesIO(z.read("outputs/nhl_rebuild_2025/NHL_DB_CLEAN_REBUILT_2025.csv")));saved=z.read("outputs/nhl_segments_2025/NHL_BASE_OOS_PSEUDO_HISTORY_2021_2025.csv");ledger=pd.read_csv(io.BytesIO(saved))
     sources=[(z.read("nhl_validation/model_nhl.py").decode(),{"prior_stats","features","prob_dist"}),(z.read("nhl_validation/segment_nhl.py").decode(),{"warmup_2020","base_history"})]
    ns={"np":np,"pd":pd,"norm":norm,"logit":logit,"make_pipeline":make_pipeline,"StandardScaler":StandardScaler,"LogisticRegression":LogisticRegression,"Ridge":Ridge}
    for source,names in sources:
     tree=ast.parse(source);defs=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names];assert {n.name for n in defs}==names
     exec(compile(ast.Module(body=defs,type_ignores=[]),"<reviewed archived base functions>","exec"),ns)
    d=pd.concat([ns["warmup_2020"](raw),d],ignore_index=True).sort_values(["date","game_id"]).reset_index(drop=True);x=ns["features"](d,ns["prior_stats"](raw))
    with contextlib.redirect_stdout(sys.stderr):base,objects=ns["base_history"](d,x)
    a=base.set_index("game_id");b=ledger.set_index("game_id");assert a.index.is_unique and b.index.is_unique and set(a.index)==set(b.index)
    a=a.loc[b.index];fields=["base_home_probability_raw","base_home_probability","raw_home_goal_margin_forecast","margin_forecast","raw_total_goals_forecast","total_forecast","base_home_minus1_5","base_over6_5","margin_sd","total_sd"]
    for col in fields:
     if not np.isfinite(a[col].to_numpy()).all() or not np.isfinite(b[col].to_numpy()).all():
      raise ValueError("Nonfinite replay or reference column: "+col)
    checks=[]
    for year in sorted(b.season_end.unique()):
     mask=b.season_end==year
     for col in fields:
      diff=abs(a.loc[mask,col]-b.loc[mask,col]);checks.append({"season":int(year),"field":col,"games":int(mask.sum()),"max_error":float(diff.max()),"failures_1e8":int((diff>1e-8).sum())})
    if sum(c["failures_1e8"] for c in checks):
     raise ValueError("Replay numerical parity failed")
    print(json.dumps({"source_sha256":hashlib.sha256(saved).hexdigest(),"checks":checks,"total_failed_values":sum(c["failures_1e8"] for c in checks),"scope":"Re-execution of reviewed archived base functions; no model binary; no authority change"},indent=2))

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: base_fold_replay.py VERIFIED_AUTHORITY_ARCHIVE.zip")
    run(sys.argv[1])
