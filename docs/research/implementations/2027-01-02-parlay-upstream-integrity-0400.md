# Parlay validation — 2027-01-02 04:00 CT
Research night starting Jan 1. Opening plan 6dd0efc12c0b653c92b1cb9a9e98e382090833c4 retrieved unchanged. Entry fbba1d3ac39bad3cfeef09aa5136d4d0de3f0dd9 confirmed PR95 head (144 commits, 145 changed paths); PR31 closed; entry CI Research path guard and Verify repository contracts both successful.

## E2/E5/E4
Fresh directory inventories: daily 42, P7 45, upstream 352, validation 15; no new Jan1/2 dated items in first two roots. Newest located sealed review remains Dec31 08:05 CT per prior checkpoint; no new independent cohort/settlement admitted. 22 strict, 6 provisional, 1 supplemental exception, 5 pending; coverage 29/34; 28 combined. Direct git ls-remote failed exit128 DNS, consolidated execution 41/260 prior, 30 fingerprints prior, 287 inventory including 27 self-tests. Ordinary CI not consolidated certification.
Fresh public Jan2 source checks: dated booster shows 12 promotional entries (2 NFL games); generic shows at least 6 matching visible entries but its reference time differs (4am ET Friday versus 6am Friday on dated page). Static shows 3 prior-day soccer promotions, matching dated Jan1 page. No synchronized constituent/combined quotes, standard offer eligibility or executability verified. Zero new admitted. Sources https://www.bovada.lv/sports/specials/parlay-booster/saturday-january-2nd-202701021605 ; https://www.bovada.lv/sports/specials/parlay-booster ; https://static.bovada.lv/sports/specials/parlay-booster ; https://www.bovada.lv/sports/specials/parlay-booster/friday-january-1st-202701012300 .
 
## E1 — resume regular-season verification
Hypothesis original receipt/payload reproduce pinned manifest. Retrieved five original files privately: research_receipt.json, 2025_1 and 2025_8 receipts and gzip files. Purposive next unverified sample, seasons 2015–19 and 2021–25, weeks 1–15/post; excluded all 26 verified identities. Python and independent system sha256sum/gzip agree; exact hashes, gzip integrity, JSON parsing, chronology, unique event identities in batch passed.
|snapshot|events|compressed bytes|decompressed bytes|days after latest event|
|---|---:|---:|---:|---:|
|2025_1|96|114484|1503791|472.830054|
|2025_8|60|76754|987914|425.725939|
Total 156 unique IDs within batch, 191238 compressed bytes, 2491705 decompressed bytes. Observed 2026-12-18T19:55:16.672475+00:00 and 2026-12-18T19:55:21.123507+00:00 respectively. 28/160 total (17.5%), 18/150 regular season, 10/10 postseason; 132 regular-season pairs remaining. Opening 16/160, tonight +12 pairs and 511 event entries (not deduplicated across batches). No historical point-in-time certification. No new independent predictive observations.

### Reproducible executed check (Python, stdlib and system tools)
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
prior={'2015_8','2023_8','2025_post','2015_1','2016_8','2019_post','2021_1','2024_8','2025_15','2015_15','2016_15','2017_15','2018_15','2021_15','2022_15','2023_15','2019_15','2024_15','2015_post','2016_post','2017_post','2018_post','2021_post','2022_post','2023_post','2024_post'}
sample={'2025_1','2025_8'}
assert len(prior)==26 and not prior&sample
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
Receipt/payload hashes:
2025_1 502d69d4ec3363231e47502010bf3b68590736c1e24e1e557ac8fabbb04b618d / fb68f118d1a9645a37f2cdf0f43daee0478d3483105615b787bb081e599cb55c
2025_8 c0caed5eeedcfae0488de82def8152798458ff4e0dfeab35100759bea7fb1dde / 8de92df087d36bf176a876c66e68d3362c54cbdeb88204b49a256d5116c708f5

## E3 and current plan
P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1 vs P7 NCAAFB_P7_JOINT_TILT_20261219_V1; cutoff Dec15 22:18:26Z, quote Dec20 03:41:49Z, commitment Dec20 04:48:29Z. Prior 28-game Brier P6/P7 ML .204475404/.202760272, spread .305172952/.307123908, total .233545779/.234327247. No new scores/refits or expanded-population intervals. Prior 26-game nested/ML-total/spread-total Brier improvement P6 +21.82%/-0.09%/-0.60%, P7 +21.71%/-0.11%/-0.63%; diagnostic only.
E2 partial; E5.1 blocked; E5.3 outstanding; E1 advanced 28/160; E3 partial; E4 blocked. Formal 7/16 unchanged: V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d complete; V4.2b,V4.3,V4.5,V4.6,V4.7,V4.8 partial; V4.4,V4.9 blocked; V4.10 pending.
Next: recheck sealed settlement/cohort and consolidated regression workspace; otherwise verify 2025_2 and 2025_3 if present and unverified. No production changes, promotion, wagers, cash P&L inference, private raw records or secrets published.
