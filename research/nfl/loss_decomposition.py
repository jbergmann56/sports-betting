"""Decompose clipped three-way log loss into refund gate and decisive terms.

The explicit floor correction preserves the archived max(P(observed),1e-9)
convention, including impossible or extremely low-probability observations.
No probabilities, model parameters or forecasts are transformed.
"""
import numpy as np


def loss_components(probabilities, outcome, floor=1e-9):
    p=np.asarray(probabilities,dtype=float)
    if p.shape!=(3,) or not np.isfinite(p).all() or (p<0).any() or abs(p.sum()-1)>1e-8:
        raise ValueError('normalized win/push/loss probabilities required')
    if outcome not in {-1,0,1} or not 0<floor<1:
        raise ValueError('invalid outcome or probability floor')
    index=0 if outcome==1 else 1 if outcome==0 else 2
    observed=p[index]
    decisive=p[0]+p[2]
    gate_mass=p[1] if outcome==0 else decisive
    gate=-np.log(max(gate_mass,floor))
    conditional=0. if outcome==0 else -np.log(max(observed/decisive if decisive>0 else 0.,floor))
    full=-np.log(max(observed,floor))
    correction=full-gate-conditional
    return {'full_loss':float(full),'push_gate_loss':float(gate),
            'decisive_loss_contribution':float(conditional),'floor_correction':float(correction),
            'observed_probability':float(observed),'joint_floor_applied':bool(observed<floor)}
