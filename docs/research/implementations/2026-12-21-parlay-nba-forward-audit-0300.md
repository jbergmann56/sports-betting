# Parlay validation — 2026-12-21 03:00 CT

Research night 2026-12-20. D1–D5 plan unchanged. Incoming PR #95 open draft/unmerged, branch research/parlay-validation-20261218, HEAD 1814eeb99928c419b6684389ea46eee80106d963, 45 commits/47 files. Read 02:00 checkpoint. Both incoming CI workflows completed successfully (Research path guard and Verify repository contracts).

## D2 / V4.2b / V4.3 — NBA forward evidence candidate audit

Hypothesis: the NBA native forward work may contain stronger chronology and receipt linkage than the earlier NCAABB archives. Baseline: Nov 25/26 498 candidate records, 496 exact quote joins, zero independently authenticated. Recovered private NBA_PLATFORM_AUTHORITY_V4_2026_27.xlsx (667444 bytes, SHA256 f4a08bef6ef617b40755530f4bbb4876fa43299bb22668c47195d11e553f1cb5). Library creation/modification Nov 24 14:19:21 UTC, after the games in this workbook. This is a selected-field export, not an immutable pregame timestamp receipt. Read separate Nov 22 first paired forward cohort report; it reports original native capture, hash-chained ledger, 5 games, 30 contracts, 60 broad forecasts, one tier forecast and 60 challenger forecasts with identical probabilities. That subset is not counted again. Native SQLite ledger, source receipts, frozen code/config and independent pregame anchor were not recovered by the current library searches.

Direct workbook audit: 443 unique prediction IDs, 216 quote rows, 443 settlement rows with matching prediction IDs, 17 distinct physical game IDs (7 Nov 22, 10 Nov 23); date counts 321/122 predictions and 156/60 quotes. All 443 scores join exactly one quote row using physical game ID, market, side, line, price and receipt time; all 443 satisfy receipt <= score < scheduled start and valid W/P/L probabilities summing to one within 1e-8. Receipt-to-score range 4.878–20.078 seconds; score-to-scheduled-tip 37.126–794.259 minutes. 216 quote rows reference 136 distinct contract IDs and four distinct receipt hashes; all have a hash reference but 0 have provider-created timestamp. Five distinct receipt timestamps. 72 quotes per market (spread, ML, total). R4 broad 216, R3 broad 216, R4 original tier 6, R3 original tier 5. Feature labels R4 NBA_LIVE_FEATURES_V1_R4_20261122 (222), R3 FROZEN_R3_FEATURE_ENGINE (221). Exact contributing feature cutoffs and original native source bytes not verified; no model rerun. 432 broad records collapse to 204 unique physical game/model/market/side keys (228 repeated records); canonical single-side home/over evaluation has at most 102 game/model/market keys across 17 games and 2 dates, not 443 independent samples. Quote rows collapse to 102 physical game/market/side keys, not necessarily identical line contracts. Dedup is an inventory diagnostic, not a final selection or outcome-dependent rule. All 443 settlement IDs matched but outcomes not evaluated. No new authenticated predictions, observed combined prices, empirical calibration/dependence/returns or actual cash P&L. Standard push/no-action rule rechecked Dec 21 at https://www.bovada.lv/help/sports-faq/parlay-betting ; this does not authenticate prices.

## Reproduction (private input; aggregate output only)

Run with Python and openpyxl on the named local workbook. No records or account data should be exported to this repository.

```python
import sys, hashlib
from collections import Counter, defaultdict
import openpyxl
p = sys.argv[1]
w = openpyxl.load_workbook(p, read_only=True, data_only=True)
def load(name):
    rows = list(w[name].values)
    return [dict(zip(rows[3], r)) for r in rows[4:] if r[0] is not None]
a, q, s = map(load, ('PROSPECTIVE LEDGER','MARKET QUOTES','SETTLEMENTS'))
keys = ('Physical Game ID','Market','Side','Line','Odds','Quote Received UTC')
idx = defaultdict(list)
for x in q:
    idx[tuple(x[k] for k in keys)].append(x)
counts, lags, leads = Counter(), [], []
for x in a:
    m = idx[tuple(x[k] for k in keys)]
    counts['matches_'+str(len(m))] += 1
    if len(m) == 1:
        t, r, g = x['Scored UTC'], x['Quote Received UTC'], m[0]['Start UTC']
        if all(isinstance(v,(int,float)) for v in (t,r,g)):
            counts['chronology_pass' if r <= t < g else 'chronology_fail'] += 1
            lags.append((t-r)*86400)
            leads.append((g-t)*1440)
        else:
            counts['missing_clock'] += 1
probs = ('P Win','P Push','P Loss')
valid = sum(all(isinstance(x[k],(int,float)) and 0<=x[k]<=1 for k in probs)
            and abs(sum(x[k] for k in probs)-1)<1e-8 for x in a)
b = [x for x in a if x['Basis']=='Broad']
print('sha256', hashlib.sha256(open(p,'rb').read()).hexdigest())
print('counts', len(a),len(q),len(s), counts, 'valid',valid)
print('lag seconds',min(lags),max(lags),'lead min',min(leads),max(leads))
print('models',Counter((x['Model'],x['Basis']) for x in a))
print('games',len({x['Physical Game ID'] for x in a}))
print('unique broad keys',len({tuple(x[k] for k in ('Physical Game ID','Model','Market','Side')) for x in b}))
print('settlement matches',len({x['Prediction ID'] for x in a}&{x['Prediction ID'] for x in s}))
print('quote keys',len({x['Contract ID'] for x in q}))
print('receipt references',len({x['Receipt SHA256'] for x in q}))
print('provider timestamps',sum(x['Provider Created UTC'] is not None for x in q))
```

Data audit executed locally; no new regression tests, no repeat of prior tests. D1 cumulative reported 158/158, single unified execution 15/158, nine orchestration tests previously passed; no rerun. D2 advanced to distinct NBA candidate; D3 blocked, D4 awaiting eligible evidence, D5 pending. Full plan unchanged 6/16 complete, 7 partial, 2 blocked, 1 pending. Next: find native NBA release package/ledger and original raw receipt bytes, verify hash-chain and earliest independent anchor; otherwise advance D1 staging. No production changes, model promotion, wagers or private records published.