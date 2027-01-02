# Parlay validation — 2026-12-21 04:00 CT
Research night 2026-12-20; D1–D5 plan unchanged. Incoming PR #95 open draft/unmerged, HEAD 0196e0d673236fa1e4f194e6378021b86a7d4e63, 46 commits and 48 changed research paths, zero non-research paths; PR #31 closed/unmerged. Opening plan and 03:00 checkpoint fetched at incoming HEAD. Incoming CI workflows both succeeded: 50766299705, 50766299884.

## Attempts and scope
D2: library title/content search for NBA_LIVE_LEDGER.sqlite, native forward package and receipt manifests, Drive searches NBA_LIVE_LEDGER/NBA_FORWARD/NBA_RELEASE/NBA_PLATFORM_AUTHORITY, GitHub default-branch code search in sports-betting and gambling/modeldata: no native ledger or original receipts identified. Drive NBA_RELEASE returned one spreadsheet candidate, not the requested SQLite source. D1: direct git ls-remote failed DNS (Could not resolve host github.com). Complete local pinned tree not staged; no unified regression execution. Advance independent D2 canonical capture reconciliation, without re-counting the 03:00 population. Private workbook NBA_PLATFORM_AUTHORITY_V4_2026_27.xlsx materialized; SHA256 f4a08bef6ef617b40755530f4bbb4876fa43299bb22668c47195d11e553f1cb5 matches 03:00 checkpoint. Python 3.13.5, Node 22.16.0, OpenSSL 3.5.5 available.

## D2 / V4.2b / V4.3 — paired capture reconciliation
Hypothesis: exact paired quote identity and a fixed earliest-receipt, home/over selection can reduce repeated captures without using outcomes or selecting favorable forecasts. Baseline 432 broad model records, 204 unique game/model/market/side keys, 17 games, two dates Nov 22–23; exclude 11 tier records. Models R4 champion feature engine NBA_LIVE_FEATURES_V1_R4_20261122 and R3 challenger FROZEN_R3_FEATURE_ENGINE (platform labels, not betting-model promotions). No independent contributing feature cutoff or provider quote issuance time. Workbook stored Nov 24, after cohort; internal chronology only.

All 432 broad rows uniquely join a quote on physical game, market, side, line, odds and receipt time; receipt <= recorded score < scheduled start. All 216 exact quote-capture keys have one forecast from each model; zero unmatched pair keys. Group by physical game/market/side: 102 groups, 60 have one capture, 12 have three, 30 have four, 42 repeated groups. 114 excess paired capture keys = 56 repeated same-line-and-price captures plus 58 additional distinct line/price contracts. These are not all exact duplicates: 40/42 repeated groups have a line or price change, 26 line change, 26 price change, 42 repeat a previously seen line/price, only two have identical contracts throughout. Maximum first-to-last capture span 198.174 minutes. Spread 34 groups, 14 repeated, 12 line change, 10 price change, 12 any contract change; ML 34,14,0,14,14; totals 34,14,14,2,14. Categories overlap.

Earliest receipt across paired captures (no outcome-based selection) leaves 102 quote keys and 204 model rows; fixed home spread, home ML, over total leaves 51 paired quote keys and 102 model rows, 17 games, 17 per market and two dates. No ambiguous earliest receipt found. These are candidate structural counts, not an authorized empirical selection or independent sample; requires prospective protocol freeze, native receipts, exact prediction bytes and independent pregame anchor before qualified validation. No outcome columns used, no cash P&L, no empirical scoring or dependence estimate. V3 independence and matched-exposure singles remain baselines. Current public rules rechecked 2026-12-21: https://www.bovada.lv/help/sports-faq/parlay-betting ; standard push/no-action reduces legs, all removed refunds; current rules do not authenticate historical offers.

## Reproduction (local private workbook; aggregate output only)
```python
import sys,hashlib,collections,json
import openpyxl
p=sys.argv[1]
w=openpyxl.load_workbook(p,read_only=True,data_only=True)
def read(n):
 a=list(w[n].values);return [dict(zip(a[3],r)) for r in a[4:] if r[0] is not None]
a,q=map(read,['PROSPECTIVE LEDGER','MARKET QUOTES'])
b=[x for x in a if x['Basis']=='Broad']
keys=('Physical Game ID','Market','Side','Line','Odds','Quote Received UTC')
qidx=collections.defaultdict(list)
for r in q:qidx[tuple(r[k] for k in keys)].append(r)
by=collections.defaultdict(list)
for r in b:
 k=tuple(r[k] for k in keys); m=qidx[k]
 if len(m)!=1 or not (r['Quote Received UTC']<=r['Scored UTC']<m[0]['Start UTC']):raise ValueError('join or chronology')
 by[k].append(r)
models={'R4 champion','R3 challenger'}
paired={k:v for k,v in by.items() if len(v)==2 and {x['Model'] for x in v}==models}
assert len(paired)==len(by)
groups=collections.defaultdict(list)
for k,v in paired.items():groups[k[:3]].append((k,v))
metrics=collections.Counter(); permarket=collections.defaultdict(collections.Counter); patterns=collections.Counter(); first=[]; max_time_span=0
for key,rows in groups.items():
 rows.sort(key=lambda x:x[0][-1]); market=key[1]; c=permarket[market]
 metrics['groups']+=1;c['groups']+=1;patterns[len(rows)]+=1
 if len(rows)>1:
  metrics['repeated_groups']+=1;c['repeated_groups']+=1
  line_values={r[0][3] for r in rows}; price_values={r[0][4] for r in rows}; contracts={(r[0][3],r[0][4]) for r in rows}
  flags={'line_changed':len(line_values)>1,'price_changed':len(price_values)>1,'contract_changed':len(contracts)>1,'same_contract_repeat':len(contracts)<len(rows),'all_contracts_identical':len(contracts)==1}
  for f,v in flags.items():
   if v:metrics[f]+=1;c[f]+=1
  max_time_span=max(max_time_span,(rows[-1][0][-1]-rows[0][0][-1])*1440)
  metrics['excess_capture_rows']+=len(rows)-1
  metrics['excess_same_contract_rows']+=len(rows)-len(contracts)
  metrics['additional_distinct_contracts']+=len(contracts)-1
 if len(rows)>1 and rows[0][0][-1]==rows[1][0][-1]: raise ValueError('ambiguous first receipt')
 first.append(rows[0])
canon=[(k,v) for k,v in first if (k[1],k[2]) in {('Spread','home'),('Moneyline','home'),('Total','over')}]
assert len({(k[0],k[1]) for k,v in canon})==len(canon)
print(json.dumps({'sha256':hashlib.sha256(open(p,'rb').read()).hexdigest(),'broad':len(b),'quote_pairs':len(paired),'nonpaired_keys':len(by)-len(paired),'groups':dict(metrics),'permarket':{k:dict(v) for k,v in permarket.items()},'capture_count_histogram':dict(patterns),'max_capture_span_minutes':max_time_span,'earliest_matched_quotes':len(first),'earliest_model_rows':sum(len(v) for k,v in first),'canonical_single_side_quotes':len(canon),'canonical_model_rows':sum(len(v) for k,v in canon),'canonical_games':len({k[0] for k,v in canon}),'canonical_dates':sorted({str(r['Date']) for k,v in canon for r in v}),'canonical_markets':dict(collections.Counter(k[1] for k,v in canon))},indent=2))
```

Local audit executed successfully. New software regression tests 0, new candidate records 0, new fully authenticated predictions 0, new genuine combined quotes 0. D1 cumulative 158/158 previously reported, single unified execution 15/158, separate nine orchestration tests previously passed. D2 advances structural paired capture accounting, D3 blocked, D4 awaits eligible evidence, D5 pending. Formal plan unchanged 6/16 complete, 7 partial, 2 blocked, 1 pending. Next: D1 stage pinned sources via connector where feasible; D2 seek independent timestamp receipts and original NBA ledger via archive manifests, or alternative distinct forward cohort. No production changes, promotion, wagering, or private records published.
