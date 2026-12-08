"""Research-only integer-goal empirical totals challenger; no refit of frozen V14."""
from collections import defaultdict
from math import floor, isfinite


def bucket(n):
    return min((n-1)//3,4)


def distribution(history, games, sum_lines, method='split'):
    """History tuples (games, sum_lines, actual_goals, confidence_weight).

    Caller must select strictly earlier dates. Split half-integer projected
    goals equally between adjacent integers; parity method is a sensitivity.
    """
    if type(games)!=int or games<1 or not isfinite(sum_lines) or sum_lines<=0 or 2*sum_lines!=round(2*sum_lines):
        raise ValueError('invalid target slate')
    if method not in ('split','parity'):raise ValueError('unknown lattice method')
    pooled=defaultdict(float); local=defaultdict(float); n=0
    for size,line,actual,w in history:
        if type(size)!=int or size<1 or type(actual)!=int or actual<0 or not isfinite(line) or line<=0 or 2*line!=round(2*line) or not isfinite(w) or not 0<w<=1:
            raise ValueError('invalid training row')
        projected=sum_lines+actual-line
        if method=='parity' and projected%1:continue
        lower=floor(projected); frac=projected-lower
        weights=[(max(0,lower),1-frac),(max(0,lower+1),frac)]
        same=bucket(size)==bucket(games)
        if same:n+=1
        for g,p in weights:
            if p:
                pooled[g]+=w*p
                if same:local[g]+=w*p
    if not pooled:raise ValueError('no matching historical evidence')
    alpha=n/(n+50); total=sum(pooled.values()); subtotal=sum(local.values())
    return {g:(1-alpha)*pooled[g]/total+(alpha*local[g]/subtotal if subtotal else 0) for g in sorted(pooled)}


def probabilities(pmf,line):
    if not isfinite(line) or line<=0 or 2*line!=round(2*line):raise ValueError('invalid contract line')
    return tuple(sum(p for g,p in pmf.items() if test(g,line)) for test in (lambda g,l:g>l,lambda g,l:g<l,lambda g,l:g==l))
