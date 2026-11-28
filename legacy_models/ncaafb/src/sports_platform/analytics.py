"""Generic reference math; never replaces native model probabilities or Kelly policies."""
import math

def profit_multiple(american):
    if isinstance(american,bool) or not math.isfinite(american) or int(american)!=american or abs(american)<100: raise ValueError('Invalid American odds')
    return american/100 if american>0 else 100/abs(american)

def expected_value(p_win,p_push,american):
    if not all(math.isfinite(x) and 0<=x<=1 for x in (p_win,p_push)) or p_win+p_push>1: raise ValueError('Invalid unconditional probabilities')
    return p_win*profit_multiple(american)-(1-p_win-p_push)

def full_kelly(p_win,p_push,american):
    expected_value(p_win,p_push,american)
    if p_push==1: return 0.0
    b=profit_multiple(american)
    return max(0.0,(p_win*b-(1-p_win-p_push))/(b*(1-p_push)))
