# Parlay validation — 2027-01-01 23:00 CT
Night starting 2027-01-01. Opening plan 6dd0efc12c0b653c92b1cb9a9e98e382090833c4 unchanged. Entry c87dfc857f203beaf37063697d66865ee7bd2668 verified by PR95 metadata and report readback; PR31 closed unmerged, PR95 open draft, 139 commits/140 files at entry. Both entry workflows completed successfully.

## E2 — availability and rescheduling
Daily scoring and Phase7 roots remain 42 and 45 items, respectively, latest review December 31 08:05 CT. No later sealed settlement or disjoint forecast cohort identified in these two roots. NCAA confirms Iowa 21 Notre Dame 34 and BYU 15 Georgia 31 (already counted). Official SEC release and CFP preview confirm Texas–Wake Forest postponed to Jan2 16:00 ET. Original lock-linked forward.csv (SHA256 checked) has six distinct rows for provider game 401874321, all PENDING, original start Jan2 01:00 UTC (Jan1 19:00 CT). New announced start Jan2 21:00 UTC (Jan2 15:00 CT), difference +20 hours. Preserve original schedule and forecast; retain pending schedule exception flag until provider identity and final result available, do not alter strict gate. Public sources: https://www.secsports.com/news/2027/01/update-texas-vs-wake-forest-rose-bowl-postponed-to-jan-2-at-4-pm-et ; https://collegefootballplayoff.com/sports/2026/12/20/QF-rose-preview ; https://www.ncaa.com/news/football/article/2027-01-01/college-football-playoff-bracket-schedule-scores-rankings .
22 strict, 6 provisional, 1 supplemental, 5 pending; 29/34 evidence, 28 evaluated (168 sides). No new games or score evaluation; P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1 vs P7 NCAAFB_P7_JOINT_TILT_20261219_V1; original cutoff Dec15 22:18:26Z, quote Dec20 03:41:49Z, commitment Dec20 04:48:29Z. Prior combined Brier P6/P7 ML .204475404/.202760272, spread .305172952/.307123908, totals .233545779/.234327247; no 28-game uncertainty estimates yet. No refit.

## E1 — new historical byte-integrity batch
Hypothesis: previously unverified source receipts and decompressed ESPN payloads match original manifest. Retrieved original research_receipt.json (19037 bytes), two receipt files (271 bytes each) and two gzip payloads from existing upstream archive. Manifest membership 160/160 (2015–19, 2021–25, weeks 1–15/post). Selected two previously unverified Week 15 snapshots; prior 16 keys excluded, purposive sample. Manifest SHA256 5d1f6df9ed21e282c7f95b28acfe560adb426ad3a2d1936c471e60a8e26fff03.
| snapshot | entries | compressed bytes | decompressed bytes | delay days |
|---|---:|---:|---:|---:|
|2019_15|10|16007|177329|2567.78794|
|2024_15|9|13856|140613|740.78837|
Total 19 event entries, 29863 compressed and 317942 decompressed bytes. Both receipt and decompressed SHA256 checks pass, gzip CRC/size integrity and JSON parsing pass, all event times precede receipt observation Dec18 2026. Cumulative 18/160 (11.25%) from 16/160 (10%); 142 remain. Historical point-in-time availability remains unestablished; these are retrospective source bytes, not new independent prospective games. One local Python implementation executed; no second implementation claimed.

## Executed reproduction (stdlib)
```python
import csv,datetime as dt,gzip,hashlib,json,sys
from pathlib import Path
p=Path(sys.argv[1])
sha=lambda b:hashlib.sha256(b).hexdigest()
when=lambda s:dt.datetime.fromisoformat(s.replace('Z','+00:00'))
assert sha(b'abc')=='ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'
assert gzip.decompress(gzip.compress(b'abc',mtime=0))==b'abc'
m=json.loads((p/'research_receipt.json').read_bytes())
expected={f'{y}_{w}.json.receipt' for y in [*range(2015,2020),*range(2021,2026)] for w in [*range(1,16),'post']}
assert set(m['sources'])==expected
prior={'2015_8','2023_8','2025_post','2015_1','2016_8','2019_post','2021_1','2024_8','2025_15','2015_15','2016_15','2017_15','2018_15','2021_15','2022_15','2023_15'}
sample={'2019_15','2024_15'}
assert len(prior)==16 and not prior&sample
for s in sorted(sample):
    rp=p/(s+'.json.receipt')
    if not rp.exists(): rp=p/(s+'.json.receipt.bin')
    b=rp.read_bytes(); z=(p/(s+'.json.gz')).read_bytes()
    r=json.loads(b); d=gzip.decompress(z); events=json.loads(d)['events']
    assert sha(b)==m['sources'][s+'.json.receipt'] and sha(d)==r['sha256']
    assert all(when(e['date'])<when(r['observed']) for e in events)
    print(s,len(events),len(z),len(d))
lock=json.loads((p/'lock.json').read_bytes())
assert sha((p/'forward.csv').read_bytes())==lock['hashes']['forward.csv']
rows=list(csv.DictReader((p/'forward.csv').open(encoding='utf-8-sig')))
q=[r for r in rows if r['espn_id']=='401874321']
assert len(q)==6 and len({(r['market'],r['side']) for r in q})==6
assert {r['start_utc'] for r in q}=={'2027-01-02T01:00:00+00:00'}
assert all(r['status']=='PENDING' for r in q)
print('Rose delay hours',(when('2027-01-02T21:00:00Z')-when(q[0]['start_utc'])).total_seconds()/3600)
```
Executed exit 0. Inputs stay private, no account records or private locators committed.

## E4/E5 and checkpoint
Fresh public checks https://www.bovada.lv/sports/specials/parlay-booster ; https://static.bovada.lv/sports/specials/parlay-booster ; https://static.bovada.lv/sports/specials ; https://www.bovada.lv/sports/specials/parlay-booster/friday-january-1st-202701012300 ; https://www.bovada.lv/sports/specials/parlay-booster/saturday-january-2nd-202701021605 . Three soccer promotions match across static/dated January1 pages, primary broader with Jan1 college/NBA/NHL and Jan2 listings; dated Jan2 page has six promotions each for KC-LAC and Washington-Jacksonville. Reference prices earlier than observed pages; January1 board still lists already completed games. No verified synchronized standard combined offers, no economic evidence or actual cash P&L. Direct git ls-remote exit128 DNS; consolidated core remains 41/260, prior source fingerprints 30/30, permanent inventory 287 incl 27 self-tests; new checks supplemental. E2 partial, E5.1 blocked, E5.3 outstanding, E1 advanced, E3 partial no qualified independent joint observations, E4 blocked. Formal 7/16 unchanged (V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d complete; V4.2b,V4.3,V4.5,V4.6,V4.7,V4.8 partial; V4.4,V4.9 blocked; V4.10 pending).
Next: later sealed settlement receipts and disjoint frozen cohorts; if unavailable verify further untested upstream pairs or pinned regression workspace. No production changes, promotion, wagers, sizing changes, account data or secrets.
