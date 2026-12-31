# December 31 04:00 CT — E2 refreshed pregame candidate audit
Night Dec30–31; opening plan d7b153cf783e181b9ca93dde99f6d57885460e84 unchanged. Entry PR95 head 996f0dc55166185ed05146bb0cc4c8829dfd360f (123 commits/125 files), open draft; PR31 closed unmerged. Entry report and plan read back. Both entry CI workflows completed success. Direct git ls-remote exit128 DNS; consolidated execution and independent certification receipt outstanding.

## E2 objective and evidence
Hypothesis: newer independently timestamped pregame export may extend the unique validation population. A targeted Drive search and direct inspection of the current NCAAFB daily archive folder found the current full CSV and publication manifest; the manifest explicitly labels these convenience copies, with sealed run folder as record and cloud sync NOT_VERIFIED. Exact run folder/attempt name search returned no matching objects. Recovered original 297286-byte CSV, 2507-byte manifest, 1494-byte original P7 lock, 180847-byte forward CSV. Current CSV SHA256 matches manifest, original lock matches previously pinned hash, original forward matches lock. Six visible revisions of current CSV dated Dec24–31, most recent 2026-12-31 05:14:51.554Z, matching current size; six workbook revisions also visible. No current revision marked retained forever. Provider metadata is evidence of current pregame storage timing, not independent feature availability or an immutable original run seal.

Full export 264 rows; 132 P6/P7 scored research rows, 66 per variant, 11 ESPN physical games, 66 quote IDs; all unique (quote,model), two models per quote, two sides per game-market-model, 22 sides per market per model. Excluded 132 rows from other versions. Both models nonproduction and adjusted allocation zero. All 132 source labels explicitly retrospective regular-season inputs through Dec15 22:18:26Z. Quote timestamp Dec31 05:06:51Z, score Dec31 05:14:39.217047Z, publication Dec31 05:14:42Z, Drive revision Dec31 05:14:51.554Z; all 132 pass quote <= received <= score <= published < scheduled start, and mirror revision < scheduled start. Starts Dec31 17:00Z–Jan3 00:30Z; minimum mirror lead 11.752346 h. Scheduled not independently verified actual starts. All 132 probability vectors normalized within 1e-12. 4/3/4 games across Dec31/Jan1/Jan2 CT.

## Deduplication and numerical stability
Join by (ESPN game, market, side), not quote or book event ID. All 11 physical games overlap original 34-game lock, all 66 market-side keys match, all scheduled starts agree; 0/66 exact quote IDs overlap, 10/11 book event IDs overlap (one changed). Thus 0 new independent games even though 66 new quote IDs. Same numeric line (including null ML): 42/66, comprising ML 22/22, spread 10/22, totals 10/22. Remaining 24 changed lines (12 spread,12 total). On unchanged lines 42/42 probability triples in each variant match exact floating values, max deviation 0.0, 252 scalar values in aggregate. This is a refreshed quote diagnostic, not additional independent predictions, outcome or joint observations. No new outcome scoring or refit. Retain original frozen evaluation population and do not substitute revised lines. No cash/account fields used or published.

## Reproduction (private authorized inputs, read-only)
```python
import csv,json,hashlib,collections as c
from pathlib import Path
from datetime import datetime
p=Path("PRIVATE_INPUTS")
sha=lambda f:hashlib.sha256((p/f).read_bytes()).hexdigest()
load=lambda f:list(csv.DictReader((p/f).open(encoding="utf-8-sig",newline="")))
m=json.loads((p/"NCAAFB_current.json").read_bytes())
f="NCAAFB_betsheet_all_current.csv"
assert sha(f)==m["files"][f]["sha256"]
l=json.loads((p/"lock.json").read_bytes())
assert sha("lock.json")=="c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b"
assert sha("forward.csv")==l["hashes"]["forward.csv"]
a,b=load("forward.csv"),load(f)
v={"NCAAFB_JOINT_ANALOG_P6_20261219_V1":"raw","NCAAFB_P7_JOINT_TILT_20261219_V1":"cal"}
s=[r for r in b if r["model_version"] in v]
key=lambda r:(r["espn_id"],r["market"],r["side"])
old={key(r):r for r in a}
dt=lambda x:datetime.fromisoformat(x.replace("Z","+00:00"))
num=lambda x:float(x) if x.strip() else None
pub=dt(m["published_utc"])
mirror=dt("2026-12-31T05:14:51.554Z")
assert (len(a),len(b),len(s),len(old))==(204,264,132,204)
assert len({r["espn_id"] for r in s})==11
assert len({(r["quote_id"],r["model_version"]) for r in s})==132
assert len({r["quote_id"] for r in s})==66
assert all(r["production"]=="NO" and float(r["adjusted_kelly"])==0 for r in s)
assert all(dt(r["quote_as_of_utc"])<=dt(r["received_utc"])<=dt(r["score_utc"])<=pub<dt(r["start_utc"]) and mirror<dt(r["start_utc"]) for r in s)
assert all(abs(sum(float(r["p_"+k]) for k in ("win","push","loss"))-1)<1e-12 for r in s)
assert all(key(r) in old and dt(r["start_utc"])==dt(old[key(r)]["start_utc"]) for r in s)
assert not ({r["quote_id"] for r in a}&{r["quote_id"] for r in s})
for model,prefix in v.items():
    rows=[r for r in s if r["model_version"]==model]
    same=[r for r in rows if num(r["line"])==num(old[key(r)]["line"])]
    assert len(rows)==66 and len(same)==42
    assert c.Counter(r["market"] for r in same)=={"Moneyline":22,"Spread":10,"Total":10}
    assert all(float(r["p_"+k])==float(old[key(r)][prefix+"_p_"+k]) for r in same for k in ("win","push","loss"))
```
Underlying calculations executed in isolated Python with exit zero; report wrapper not separately executed. No permanent regression cases added.

## Public source refresh and carry-forward
Fresh Dec31 specials, dated booster and static generic pages show 12 matching football promotional identities and identical displayed original/boosted prices; ten-hour timestamp disagreement persists (Jan1 04:05 vs Dec31 18:05). Specials overview shows an additional soccer listing. Primary vs static sportsbook pages differ in visible staleness and some single-market lines. https://static.bovada.lv/sports/specials ; https://static.bovada.lv/sports/specials/parlay-booster ; https://www.bovada.lv/sports/specials/parlay-booster/thursday-december-31st-202612312305 ; https://www.bovada.lv/sports ; https://static.bovada.lv/sports . No new authenticated standard combined receipts; no hypothetical prices admitted.

Formal 7/16 unchanged: complete V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d; partial V4.2b,V4.3,V4.5,V4.6,V4.7,V4.8; blocked V4.4,V4.9; pending V4.10. Existing 34 games (10 strict,1 supplemental,12 provisional,11 pending), 67.65% outcome evidence coverage, zero qualified empirical joint observations and standard offers. E2 advanced refreshed candidate custody/deduplication, no new qualified games. E1 retrospective reproduction complete for recovered artifacts but point-in-time gate unresolved; E3 pending; E4 blocked; E5.1 blocked; E5.3 outstanding. Previous consolidated core 41/260, 287 permanent inventory unchanged. Next: locate original dated run seal, raw quote capture and source-time receipts; seek disjoint genuinely prospective cohort, preferably another slate with frozen approved model inputs; if unavailable, verify additional upstream source pairs without claiming prospective certification. No production changes, model promotion, cash inference, wagers or private data published.
