"""Joint settlement diagnostics with fixed univariate probabilities."""
import math
import numpy as np


def joint_scores(table, observed):
    p = np.asarray(table, dtype=float)
    if p.shape != (3,3) or not np.isfinite(p).all() or (p<0).any() or abs(p.sum()-1)>1e-8:
        raise ValueError("INVALID_JOINT_TABLE")
    if len(observed)!=2 or any(v not in (-1,0,1) for v in observed):
        raise ValueError("INVALID_OBSERVED_SETTLEMENT")
    independent = np.outer(p.sum(axis=1),p.sum(axis=0))
    indices = [0 if v>0 else 1 if v==0 else 2 for v in observed]
    index=tuple(indices)
    outcome=np.zeros((3,3));outcome[index]=1
    floor=1e-9
    jloss=-math.log(max(float(p[index]),floor))
    iloss=-math.log(max(float(independent[index]),floor))
    return dict(joint_observed_probability=float(p[index]),
                independent_observed_probability=float(independent[index]),
                joint_logloss=jloss,independent_logloss=iloss,
                logloss_delta=jloss-iloss,
                brier9_delta=float(np.square(p-outcome).sum()-np.square(independent-outcome).sum()),
                total_variation=float(abs(p-independent).sum()/2),
                joint_observed_zero=bool(p[index]==0),
                independent_observed_zero=bool(independent[index]==0),
                floor_applied=bool(p[index]<floor or independent[index]<floor))


def impossible_spread_ml_mass(home_spread, independent_table):
    # Every integer margin is realizable by nonnegative physical scores.
    # This range includes both thresholds and all exterior sign regions.
    extent=int(math.ceil(abs(home_spread)))+2
    margins=np.arange(-extent,extent+1)
    signs=np.sign(np.column_stack((margins+home_spread,margins)))
    possible=np.zeros((3,3),dtype=bool)
    for spread,ml in signs:
        possible[0 if spread>0 else 1 if spread==0 else 2,
                 0 if ml>0 else 1 if ml==0 else 2]=True
    return float(np.asarray(independent_table)[~possible].sum()),possible
