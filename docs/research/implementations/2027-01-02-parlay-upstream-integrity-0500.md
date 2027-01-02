# Parlay validation — 2027-01-02 05:00 CT
Night starting Jan 1. Opening plan 6dd0efc12c0b653c92b1cb9a9e98e382090833c4 read and unchanged. Entry 4e65ddaaf4628015658af3de98fee740c19845c3 confirmed PR95 draft head, 145 commits/146 changed files; PR31 closed unmerged. Entry CI Research path guard and Verify repository contracts both completed successfully.

## E2/E5/E4
Fresh Drive inventories: daily 42, P7 45, upstream 352, validation 15; no newly dated Jan1/2 records in first two roots. No new sealed outcomes or disjoint cohort admitted; newest sealed review remains Dec31 08:05 CT per previous checkpoint. 22 strict, 6 provisional, 1 supplemental exception, 5 pending; 29/34 overall, 28 combined diagnostic. Direct git ls-remote retry failed DNS, no new consolidated execution (prior 41/260 core, 30 fingerprints, 287 inventory including 27 self-tests).
Fresh public Jan2 sources: generic booster now exposes 24 visible entries in four groups (12 NFL, 6 college football, 6 soccer); dated Jan2 page exposes the same 12 NFL entries, matching visible combination identity and promotional price. Generic group-specific original-price times differ: Chiefs/Chargers 6am Friday, Washington/Jacksonville 4am ET Friday, Texas/Wake Forest 5am ET Friday, soccer 8pm ET Friday; dated page gives 6am Friday reference note after first group. Static page still shows 3 prior-day soccer promotions. No synchronized constituent/combined executable standard quote or eligibility evidence; zero admitted. Two public sportsbook views also differ in posted totals for Texas/Wake Forest (49.5 vs 46.5), and listed start time; not treated as synchronized observations.
Sources https://www.bovada.lv/sports/specials/parlay-booster ; https://www.bovada.lv/sports/specials/parlay-booster/saturday-january-2nd-202701021605 ; https://static.bovada.lv/sports/specials/parlay-booster ; https://www.bovada.lv/sports ; https://www.bovada.lv/sports?overlay=join .
 
## E1 — regular-season verification
Hypothesis original receipt/payload reproduce pinned manifest. Five original files privately retrieved: research_receipt.json, 2025_2 and 2025_3 receipts/gzip files. Eligible seasons 2015–19 and 2021–25, weeks 1–15/post; purposive next two unverified identities, excludes all 28 previously verified. Python and independent system SHA-256/gzip agree; manifest membership, exact receipt/payload hashes, gzip integrity, JSON parsing, chronology, within-batch unique event identities passed.
|snapshot|events|compressed bytes|decompressed bytes|days after latest event|
|---|---:|---:|---:|---:|
|2025_2|83|99163|1302702|467.664090|
|2025_3|70|84281|1093456|460.664097|
153 unique identities within batch; 183444 compressed and 2396158 decompressed bytes. Observed 2026-12-18T19:55:17.344798+00:00 and 2026-12-18T19:55:17.984024+00:00 respectively. 30/160 total (18.75%), 20/150 regular season, 10/10 postseason; 130 regular-season pairs remain. Opening 16/160; tonight +14 pairs and 664 event entries (not deduplicated across batches). No historical point-in-time availability certified; no additional independent predictions.
Receipt/payload hashes:
2025_2 7b3dbeb157dabe765e7d06f214b5022f864a4ac47f03c0a9c51c42db28d23dea / 00f8bc4b1ee649e1f7011d0a65eedebe7093970e9d986a7338d8c8efde5ac4fa
2025_3 c18e1a1cb957b64fb1910657ce73a12b248309ca74f4da9dc085c4dcc4e6ec8b / e49ad36d52aa8fde3a07f10020385afbbc58b19c928d4bf6669a9c8f30b81d36

### Reproducible executed check (Python standard library + system utilities)
```python
import hashlib,gzip,json,datetime as dt,sys,subprocess
from pathlib import Path
p=Path(sys.argv[1]); sha=lambda b:hashlib.sha256(b).hexdigest(); when=lambda s:dt.datetime.fromisoformat(s.replace('Z','+00:00'))
assert sha(b'abc')=='ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'
assert gzip.decompress(gzip.compress(b'abc',mtime=0))==b'abc'
b=(p/'research_receipt.json').read_bytes();m=json.loads(b)
assert sha(b)=='5d1f6df9ed21e282c7f95b28acfe560adb426ad3a2d1936c471e60a8e26fff03'
expected={f'{y}_{w}.json.receipt' for y in [*range(2015,2020),*range(2021,2026)] for w in [*range(1,16),'post']}
assert set(m['sources'])==expected
prior={'2015_8','2023_8','2025_post','2015_1','2016_8','2019_post','2021_1','2024_8','2025_15','2015_15','2016_15','2017_15','2018_15','2021_15','2022_15','2023_15','2019_15','2024_15','2015_post','2016_post','2017_post','2018_post','2021_post','2022_post','2023_post','2024_post','2025_1','2025_8'}
sample={'2025_2','2025_3'}
assert len(prior)==28 and not prior&sample
allids=set()
for s in sorted(sample):
    rp=p/(s+'.json.receipt')
    if not rp.exists(): rp=p/(s+'.json.receipt.bin')
    zp=p/(s+'.json.gz'); b=rp.read_bytes();z=zp.read_bytes();r=json.loads(b);d=gzip.decompress(z);events=json.loads(d)['events'];ids={e['id'] for e in events}
    assert sha(b)==m['sources'][s+'.json.receipt'] and sha(d)==r['sha256']
    assert all(when(e['date'])<when(r['observed']) for e in events)
    assert len(ids)==len(events) and not allids&ids
    allids.update(ids)
    assert subprocess.check_output(['sha256sum',str(rp)]).decode().split()[0]==sha(b)
    subprocess.run(['gzip','-t',str(zp)],check=True)
    assert subprocess.check_output(['gzip','-dc',str(zp)])==d
    assert subprocess.run(['sha256sum'],input=d,capture_output=True,check=True).stdout.decode().split()[0]==sha(d)
    print(s,len(events),len(z),len(d),r['observed'],(when(r['observed'])-max(when(e['date']) for e in events)).total_seconds()/86400,sha(b),sha(d))
print('unique',len(allids),'total verified',len(prior|sample),'regular season',len([s for s in prior|sample if not s.endswith('_post')]))
```

## E3 and plan status
P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1 vs P7 NCAAFB_P7_JOINT_TILT_20261219_V1; cutoff Dec15 22:18:26Z, quote Dec20 03:41:49Z, commitment Dec20 04:48:29Z. Prior 28-game Brier P6/P7 ML .204475404/.202760272, spread .305172952/.307123908, total .233545779/.234327247. Prior 26-game nested/ML-total/spread-total Brier improvement P6 +21.82%/-0.09%/-0.60%, P7 +21.71%/-0.11%/-0.63%. No new scores/refits/intervals. E2 partial; E5.1 blocked; E5.3 outstanding; E1 advanced 30/160; E3 partial; E4 blocked. Formal 7/16 unchanged: V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d complete; V4.2b,V4.3,V4.5,V4.6,V4.7,V4.8 partial; V4.4,V4.9 blocked; V4.10 pending.
Next: recheck sealed settlement/cohort and regression workspace; otherwise verify 2025_4 and 2025_5 if present and unverified; reconcile entire night at close. No production changes, promotion, wagers, cash P&L inference, private raw records or secrets published.
