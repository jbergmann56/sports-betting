# Paired forecast denominators during rolling settlement

December 20, 02:06 UTC scheduled run. Open PR #80 base 5f9b858bbe8bf5b3560cae95e252212471ced470. The prior run investigated historical winning margins. This audit verifies the December 19 external comparison as incomplete final results arrive. STL–WSH has both enrolled ML forecasts and only a MomentumNHL goals forecast. Its final must count in both ML scores and the standalone MomentumNHL totals score, while both publishers' paired total-goal means must omit that game. Failure to use the same denominator could reverse a comparison even with correct per-game scores.

Use the published pre-start PuckCast and MomentumNHL snapshots at 12d5c86 (exact model binaries unverified) and the pinned grader at 9aedb28. Each final physical game contributes one row per publisher, joined by game identity. Accumulate three distinct groups: all ML pairs, paired total-goal projections and all available total-goal projections by publisher. A deterministic fixture tested every subset of nine games finishing, including an empty set, all nine finished and the single missing projection finishing first. All 512 subsets gave the intended membership. These are membership tests; synthetic values do not enter model results.

At 02:06:56 UTC the [official results](https://api-web.nhle.com/v1/score/2026-12-19) still had three finals, five live games and one future game. Private snapshot NHL_MOMENTUM_20261219_1552/score_dec20_0206_check.json in Gambling outputs has SHA-256 c21657b119b83c17ea1e55b20db7c38247ceb053fdf0d090979eb36cf7ae8c96. The three-game comparison reproduces MomentumNHL / PuckCast Brier .145827 / .149148, log loss .480524 / .486591, paired goal MAE .986667 / 1.266667 and mean signed error +.746667 / +.333333. Neutral ML baseline .25 / .693147. No additional outcome, fitted parameter, multiplicity test or authority change. One calendar date cannot support week-level uncertainty. Next use matched denominators on the next official finals.

## Reproduction

Pass the saved score snapshot as the first argument to this Python snippet from the repository root. Original forecast hashes, capture cutoffs, and GitHub receipts are documented in the [first-final report](2026-12-19-nhl-external-first-final.md). All 30 scoped tests passed with `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q`. Previously recorded wider-suite exceptions remain open.

```python
import contextlib, io, itertools, statistics, subprocess, sys
from collections import defaultdict
from pathlib import Path
source = subprocess.check_output(["git","show","9aedb28:docs/research/decisions/2026-12-19-nhl-external-grading-check.md"]).decode()
snippet = source.split(chr(96)*3+"python\n")[1].split(chr(96)*3)[0]
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(snippet, {"__name__":"__main__"})
def summarize(records):
    groups = defaultdict(list)
    for game, pair in records.items():
        assert set(pair)=={"momentum","puckcast"}
        shared = all(v[2] is not None for v in pair.values())
        for model,(brier,logloss,err) in pair.items():
            groups[model,"ML"].append((brier,logloss))
            if err is not None:
                groups[model,"all totals"].append((err,abs(err)))
            if shared:
                groups[model,"paired totals"].append((err,abs(err)))
    return groups
records = defaultdict(dict)
for line in buf.getvalue().splitlines():
    cols = line.split()
    if len(cols)!=6: continue
    game,model,brier,logloss,err,_ = cols
    assert model not in records[game]
    records[game][model]=(float(brier),float(logloss),None if err=="None" else float(err))
for k,g in sorted(summarize(records).items()):
    print(k,len(g),[round(statistics.mean(v),6) for v in zip(*g)])
# Deterministic denominator regression fixture, independent of pending outcomes.
ids=list(range(9))
for mask in itertools.product((False,True),repeat=9):
    selected=[i for i in ids if mask[i]]
    mock={i:{"momentum":(.25,.69,float(i)), "puckcast":(.25,.69,None if i==4 else float(i))} for i in selected}
    groups=summarize(mock)
    common=[i for i in selected if i!=4]
    for model in ("momentum","puckcast"):
        assert len(groups[model,"ML"])==len(selected)
        assert groups[model,"paired totals"]==[(float(i),float(i)) for i in common]
    assert len(groups["momentum","all totals"])==len(selected)
print("512 completion subsets passed")
```
