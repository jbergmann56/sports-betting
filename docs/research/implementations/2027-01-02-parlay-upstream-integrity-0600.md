# Parlay validation — 2027-01-02 06:00 CT close
Night starting 2027-01-01. Plan 6dd0efc12c0b653c92b1cb9a9e98e382090833c4 read and unchanged. Entry 222fca5fd81185f239f2304152d42bcd3067561f confirmed PR95 open draft, 146 commits/147 files; PR31 closed unmerged. Entry CI Research path guard and Verify repository contracts both successful.

## E2/E5/E4
Fresh Drive inventories daily 42, P7 45, upstream 352, validation 15; latest daily/phase7 records still Dec31 (review 14:05Z). No newer sealed outcomes or disjoint cohort found in these locations. 22 strict, 6 provisional, 1 supplemental exception, 5 pending; 29/34 overall, 28 combined diagnostic. Official CFP Jan1 announcement confirms Rose Bowl Jan2 15:00 CT: https://collegefootballplayoff.com/news/2027/1/1/QF-Rose-update . Preserve original frozen start Jan1 19:00 CT and six records; no outcome yet. Git ls-remote failed DNS exit 128; no consolidated execution (prior 41/260 core, 30 fingerprints, 287 inventory including 27 self-tests).
Fresh public pages: dated Jan2 booster 12 visible NFL promotional entries; generic page opened now exposes 18 visible previous-day entries (3 cross-sport, 6 NBA, 6 NHL, 3 soccer; Show More may hide additional items), not the 24 reported at 05:00. Static page exposes 3 previous-day soccer entries; two match generic identity and prices, third differs in reference and displayed price. No synchronized constituent and executable standard combined quote/eligibility/settlement evidence. Public sportsbook variants again disagree on Texas/Wake Forest total by 3 points and start time. Zero admitted; snapshot differences are not verified line movements. Sources https://www.bovada.lv/sports/specials/parlay-booster ; https://www.bovada.lv/sports/specials/parlay-booster/saturday-january-2nd-202701021605 ; https://static.bovada.lv/sports/specials/parlay-booster ; https://www.bovada.lv/sports ; https://www.bovada.lv/sports?overlay=join .

## E1 — final regular-season verification
Hypothesis original source receipt/payload reproduce pinned manifest. Five original files retrieved privately: research_receipt.json, 2025_4 and 2025_5 receipt/gzip pairs. Purposive next two unverified identities; seasons 2015–19, 2021–25, weeks 1–15/post; exclude all 30 prior verified. Python and system SHA-256/gzip agree, exact manifest/receipt/payload hashes, membership, JSON, chronology and within-batch unique events passed.
|snapshot|events|compressed bytes|decompressed bytes|days after latest event|
|---|---:|---:|---:|---:|
|2025_4|62|75539|1008786|453.664104|
|2025_5|53|65475|872616|446.736334|
115 unique event identities within batch; 141014 compressed and 1881402 decompressed bytes. Collection timestamps 2026-12-18T19:55:18.548635+00:00 and 2026-12-18T19:55:19.262547+00:00 respectively. Receipt/payload SHA-256:
2025_4 d7fb5b67e5d788df0d8e42d0fa14fc46cacc41f41576c83b0d7113e51d2995ce / 28036ad3e49c8f2fe6a02044249610c47f93d438fa9f1c41fbdd1f05600141d7
2025_5 43ac574d6bd8af57445a20d3eb253f1215f4297a0be6862164615c6ce6faa35b / 52d3ee7c2f4df524a665af343f94d16d8ae2618da6c0926a9eefedb00c3d7a88
32/160 total (20%), 22/150 regular, 10/10 post; 128 remain. No historical point-in-time certification or new independent forecast observations.

### Executed reproducible verification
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
prior={'2015_8','2023_8','2025_post','2015_1','2016_8','2019_post','2021_1','2024_8','2025_15','2015_15','2016_15','2017_15','2018_15','2021_15','2022_15','2023_15','2019_15','2024_15','2015_post','2016_post','2017_post','2018_post','2021_post','2022_post','2023_post','2024_post','2025_1','2025_8','2025_2','2025_3'}
sample={'2025_4','2025_5'}
assert len(prior)==30 and not prior&sample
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

## Overnight summary
Plan recorded 6dd0efc; subsequent seven hourly commits individually retrieved: b66c78b (23:00), 8572992 (00:00), 8827141 (01:00), d42e36b (02:00), fbba1d3 (03:00), 4e65dda (04:00), 222fca5 (05:00). Opening analysis evidence carried forward from the 05:00 committed report; separate opening analysis execution not independently replayed here. No extra run counted. E2 partial: opening 22 strict/4 provisional/1 exception/7 pending -> 22/6/1/5; overall 27/34 to 29/34 (79.41% to 85.29%); diagnostic 26 to 28; no new strict observations. E5.1 blocked DNS, E5.3 outstanding; entry CI 2/2, not consolidated certification. E1 16 to 32 pairs, +16, 10% to 20%; postseason 2/10 to 10/10, regular 14/150 to 22/150; 779 event entries examined across tonight's batches, not cross-batch deduplicated. Only new 115 events reexecuted in closing run. E3 partial: zero qualified independent joint observations. E4 blocked: zero authenticated standard combined offers.
P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1 vs P7 NCAAFB_P7_JOINT_TILT_20261219_V1; cutoff Dec15 22:18:26Z, quote Dec20 03:41:49Z, commitment Dec20 04:48:29Z. Prior 28-game Brier P6/P7 ML .204475404/.202760272, spread .305172952/.307123908, total .233545779/.234327247. Prior 26-game nested/ML-total/spread-total Brier improvement P6 +21.82%/-0.09%/-0.60%, P7 +21.71%/-0.11%/-0.63%. No new predictive scores/refits/intervals. No claim of prospective superiority or cash P&L. Historical integrity is not point-in-time availability. Formal 7/16 unchanged: V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d complete; V4.2b,V4.3,V4.5,V4.6,V4.7,V4.8 partial; V4.4,V4.9 blocked; V4.10 pending.
Next: recover later original sealed settlements including postponed game once eligible, disjoint frozen forecasts and pinned regression workspace; if blocked verify next unverified 2025_6 and 2025_7 against current manifest. For E4 require synchronized constituent/combined quote receipt with timestamp and eligibility/settlement terms; no account details. No production changes, promotion, wagers, cash P&L inference, raw private data or secrets published.
