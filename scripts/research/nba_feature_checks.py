"""Read-only V27.1 research checks. No CLI, fitting, or file writes."""
def check_features(master_path, config_path, source_path):
    import csv, json, hashlib, collections
    from datetime import date
    from pathlib import Path
    import numpy as np
    paths = [Path(x) for x in (master_path, config_path, source_path)]
    hashes = ["f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485", "df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771", "bc69831825dd78840c734c18afded00fef96ade1c93604913f1cae9ad802d653"]
    for p, expected in zip(paths, hashes):
        if hashlib.sha256(p.read_bytes()).hexdigest() != expected:
            raise ValueError("Research input hash mismatch")
    with paths[0].open() as f:
        rows = list(csv.DictReader(f))
    config = json.loads(paths[1].read_text())
    source = paths[2].read_text()
    section = source[source.index("def fl(v):"):source.index("write('NBA_V27_1_POINT_IN_TIME_FEATURE_LEDGER.csv'")]
    if hashlib.sha256(section.encode()).hexdigest() != "6ba2c954019ad1e90ec5c4a95f002199442f6d36eca5bdb64ecfb9d2e948342d":
        raise ValueError("Feature section mismatch")
    def build(data):
        scope = dict(np=np, collections=collections, date=date, C=config, read=lambda _: data, P=None)
        exec(section, scope)
        return scope["allrows"]
    base = build(rows)
    features = sorted({e["Feature"] for model in config["models"].values() for e in model["features"]})
    results = []
    for target in ("2024-10-22", "2024-06-17"):
        changed = [dict(x) for x in rows]
        i = next(i for i, x in enumerate(changed) if x["Date"] == target)
        changed[i]["Resolved_Home_Score"] = str(float(changed[i]["Resolved_Home_Score"]) + 50)
        alternate = build(changed)
        prior = sum(any(x[k] != y[k] for k in features) for x, y in zip(base, alternate) if x["Date"] <= target)
        later = sum(any(x[k] != y[k] for k in features) for x, y in zip(base, alternate) if x["Date"] > target)
        if prior or not later:
            raise AssertionError("Isolation or sensitivity check failed")
        results.append(dict(date=target, prior_changed=prior, later_changed=later))
    missing = [dict(x) for x in rows]
    missing[0]["Resolved_Home_Score"] = ""
    try:
        build(missing)
    except AssertionError:
        rejected = True
    else:
        raise AssertionError("Missing score accepted")
    return dict(rows=len(base), features=len(features), perturbations=results, missing_score_rejected=rejected)
