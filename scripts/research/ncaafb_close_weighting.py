"""Close-only weighting comparison on the fixed archived-probability cohort."""
import json
import sys
from collections import defaultdict
from pathlib import Path
import numpy as np
import scripts.research.ncaafb_label_sensitivity as original


def weighting(rows, replicates=5000):
    grouped = defaultdict(list)
    for key, p, old, repaired in rows:
        grouped[key].append(((p-old)**2, (p-repaired)**2))
    sums = np.array([np.sum(v, axis=0) for v in grouped.values()])
    sizes = np.array([len(v) for v in grouped.values()])
    means = sums / sizes[:,None]
    record = sums.sum(axis=0) / sizes.sum()
    flat = np.array([x for v in grouped.values() for x in v]).mean(axis=0)
    if not np.allclose(record, flat, rtol=0, atol=1e-12):
        raise ValueError("record-weighted recomputation failed")
    rng = np.random.default_rng(20261229)
    boot = []
    delta_sums = sums[:,1] - sums[:,0]
    for _ in range(replicates):
        selected = rng.integers(0,len(sizes),len(sizes))
        boot.append(float(delta_sums[selected].sum()/sizes[selected].sum()))
    return {"records":int(sizes.sum()),"original_keys":len(sizes),
            "equal_key_old":float(means[:,0].mean()),"equal_key_repaired":float(means[:,1].mean()),
            "equal_key_delta":float(np.mean(means[:,1]-means[:,0])),
            "equal_forecast_old":float(record[0]),"equal_forecast_repaired":float(record[1]),
            "equal_forecast_delta":float(record[1]-record[0]),
            "equal_forecast_descriptive_cluster_bootstrap_95":np.quantile(boot,[.025,.975]).tolist(),
            "record_formula_check":True}


def main(root):
    saved = original.summarize
    try:
        original.summarize = weighting
        result = original.main(root)
    finally:
        original.summarize = saved
    result["close_method"] = "Same fixed cohort and archived probabilities; change only forecast versus original-key weighting"
    return result


if __name__=="__main__":
    print(json.dumps(main(Path(sys.argv[1])),indent=2,sort_keys=True))

