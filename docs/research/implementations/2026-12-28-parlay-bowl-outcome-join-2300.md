# Parlay research — 2026-12-28 23:00 CT (night starting Dec 28)

Entry PR95 open draft, head 07a3acd230fab970c1cbc8879048514c113b5677, 96 commits/98 paths. PR31 closed unmerged. Both entry workflows (Verify repository contracts, Research path guard) completed successfully; these are not proof of full research replay. Read exact entry opening plan and checkpoint, old replay_inventory_20261228.py, replay_child_status_20261228.py, unified_regression_20261220.py and night_regression_20261226.py. Direct git ls-remote failed exit 128, could not resolve github.com; previous workspace absent. E5.1 remains blocked locally. E5.2 integration is not completed: the old wrapper still discards partial results on nonzero child exit. The unified child has 14 pinned suite identities (158 cases) and nightly child has 6 (69 cases); enforce exact identity/count maps before passing valid structured JSON to the classifier, including when exit is nonzero. Do not count mocked integration as consolidated replay. No new permanent regression cases, inventory 278 carried, prior 268 separate replay + 10 classifier tests not rerun. Advance independent E1 evidence rather than add more synthetic cases.

## E1 — two outcome joins, provisional public corroboration only

Recovered original private Phase7 forward.csv (180847 bytes) and lock.json from the Dec 20 UTC commitment directory. Actual SHA256 of raw CSV equals manifest: 4b8bf279c2e85e02ceea1aa51446713b9fbc862c5d50c75f98c8eafdd9b8b9c9. 204 unique quote IDs, 34 distinct ESPN identities, 12 matched sides, 2 games, 6 market-game pairs, 1 Central Time date block. Each pair has identical market ID, complementary probabilities, complementary spread or identical total lines. Scheduled starts and public actual kickoffs reconcile. Public scores independently corroborated by team and Bowl Season records:
- Army 34, Virginia Tech 18, actual kickoff 19:02 UTC Dec 28. https://goarmywestpoint.com/news/2026/12/28/football-defeats-virginia-tech-34-18-in-military-bowl ; https://media.bowlseason.com/results/box-scores/military-bowl/2026-12-28/
- Duke 14, Arizona 24, actual kickoff 22:12 UTC Dec 28. https://arizonawildcats.com/news/2026/12/28/football-noah-fifita-caps-his-career-by-leading-no-14-arizona-past-duke-24-14-in-holiday-bowl ; https://media.bowlseason.com/bowls/holiday-bowl/?tab=records

Direct ESPN event pages unavailable to web fetch; matching by exact frozen matchup, date, scheduled kickoff and public actual kickoff, not an independently authenticated provider-ID receipt. Both new review directories remained empty on direct listing. Original later scoreboard receipt and independent historical feature availability are missing. No strict or supplemental-only admission; two additional **provisional publicly corroborated** games (12 sides) can be tracked in this checkpoint, subject to registry reconciliation. Prior 10 strict/1 supplemental/5 provisional/18 pending becomes 10/1/7/16 in this provisional overlay, not a modification to source files. Strict count 60, supplemental-only 6, provisional 42 (formerly 30). No qualified joint parlay observations.

Baseline NCAAFB_JOINT_ANALOG_P6_20261219_V1 raw probability vs NCAAFB_P7_JOINT_TILT_20261219_V1 calibrated probability. Declared feature cutoff Dec15 22:18:26 UTC; quote Dec20 03:41:49 UTC, received 03:43:08.110644, baseline scored 04:25:56.663356, candidate scored 04:48:28.347240, sealed 04:48:29.002828. Chronology passes stored timestamp check; independent availability and executability remain unverified. All 12 sides had 6 wins/6 losses/0 pushes; opposing sides are not independent. Multiclass Brier is sum over W/L/P (not divided by 2 or 3); natural log loss is -ln(p realized state). Equal side means within each market; two physical games per market.
 
| Market | P6 Brier | P7 Brier | Delta | P6 log loss | P7 log loss | Delta |
|---|---:|---:|---:|---:|---:|---:|
| ML | .4475556813 | .4436292034 | -.0039264779 | .6402845225 | .6362446314 | -.0040398911 |
| Spread | .5280276623 | .5261137902 | -.0019138721 | .7213896151 | .7194498435 | -.0019397716 |
| Total | .4388766986 | .4222367809 | -.0166399177 | .6483790444 | .6320590641 | -.0163199803 |

These provisional marginal diagnostics do not constitute independent prospective joint calibration, nor do they overturn the earlier eleven-game supplemental comparison. No interval with one date block. No new actual cash P&L. No pooling across differing score conventions.

## E2/E3/E4
Refreshed public https://www.bovada.lv/sports/specials/parlay-booster and https://static.bovada.lv/sports/specials/parlay-booster ; both promotional, different advertised historical comparison prices on overlapping combinations; no authenticated standard combined receipts. https://static.bovada.lv/help/sports-faq/parlay-betting reference only. Zero qualifying combined offers, no economic performance comparison.

## Reproduction
Save the following code to a local Python file and invoke with the private directory containing lock.json and forward.csv. Executed locally with python -I -B, exit 0; raw source fingerprint checked. No private forecast rows, quote IDs, personal account data or secrets included in this report. Do not execute with assertions disabled.

```python
"""Research-only supplemental outcome audit; never strict admission or wagering."""
import csv, hashlib, json, math, sys
from collections import Counter
from datetime import datetime
from pathlib import Path

# Public final scores and actual kickoff times from team/bowl sources.
GAMES = {
    'Army @ Virginia Tech': (34, 18, '2026-12-28T19:02:00+00:00'),
    'Duke @ Arizona (#16)': (14, 24, '2026-12-28T22:12:00+00:00'),
}
def time(s):
    return datetime.fromisoformat(s)

def audit(root):
    lock = json.loads((root / 'lock.json').read_text())
    path = root / 'forward.csv'
    assert hashlib.sha256(path.read_bytes()).hexdigest() == lock['hashes']['forward.csv']
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == lock['sides'] == 204
    assert len({r['espn_id'] for r in rows}) == lock['events'] == 34
    assert len({r['quote_id'] for r in rows}) == len(rows)
    result = []
    for game, (away, home, kickoff) in GAMES.items():
        subset = [r for r in rows if r['matchup'] == game]
        assert len(subset) == 6 and len({r['espn_id'] for r in subset}) == 1
        assert Counter((r['market'], r['side']) for r in subset) == Counter([
            ('Moneyline','Away'), ('Moneyline','Home'), ('Spread','Away'), ('Spread','Home'), ('Total','Over'), ('Total','Under')])
        for market in ('Moneyline', 'Spread', 'Total'):
            pair = [r for r in subset if r['market'] == market]
            assert len({r['market_id'] for r in pair}) == 1
            if market == 'Spread': assert sum(float(r['line']) for r in pair) == 0
            if market == 'Total': assert len({r['line'] for r in pair}) == 1
            for prefix in ('raw','cal'):
                assert math.isclose(float(pair[0][prefix+'_p_win']), float(pair[1][prefix+'_p_loss']), abs_tol=1e-10)
                assert math.isclose(float(pair[1][prefix+'_p_win']), float(pair[0][prefix+'_p_loss']), abs_tol=1e-10)
                assert math.isclose(float(pair[0][prefix+'_p_push']), float(pair[1][prefix+'_p_push']), abs_tol=1e-10)
        for r in subset:
            assert r['status']=='PENDING' and r['production']=='NO' and r['quote_status']=='OFFERED_PREGAME'
            assert r['model_version']=='NCAAFB_JOINT_ANALOG_P6_20261219_V1' and r['candidate']==lock['version']
            assert time(r['feature_cutoff']) < time(r['quote_as_of_utc']) <= time(r['received_utc']) <= time(r['score_utc']) <= time(r['candidate_score_utc']) <= time(lock['sealed']) < time(r['start_utc']) <= time(kickoff)
            market, side = r['market'], r['side']
            if market == 'Total':
                margin = (away+home-float(r['line']))*(1 if side=='Over' else -1)
            else:
                margin = (away-home)*(1 if side=='Away' else -1)+(float(r['line']) if market=='Spread' else 0)
            y = 0 if margin>0 else 1 if margin<0 else 2
            scores=[]
            for prefix in ('raw','cal'):
                p = [float(r[prefix+'_p_'+x]) for x in ('win','loss','push')]
                assert all(0<=x<=1 for x in p) and math.isclose(sum(p),1,abs_tol=1e-10)
                scores.append((sum((v-(i==y))**2 for i,v in enumerate(p)), -math.log(p[y])))
            result.append((game,market,y,*scores))
    assert Counter(x[2] for x in result)=={0:6,1:6}
    out = {}
    for m in ('Moneyline','Spread','Total'):
        r = [x for x in result if x[1]==m]
        avg = [[sum(x[i][j] for x in r)/len(r) for j in range(2)] for i in (3,4)]
        out[m] = dict(games=2, sides=len(r), baseline=avg[0], challenger=avg[1], delta=[b-a for a,b in zip(*avg)])
    return dict(scope='supplemental_diagnostic_only', source_rows=len(rows), source_games=34, matched_games=2, matched_sides=len(result), date_blocks=1, results=out)

if __name__ == '__main__':
    print(json.dumps(audit(Path(sys.argv[1])),indent=2))
```

## Checkpoint
E1 advanced (two provisional joins); E2 partial/blocked; E5.1 local checkout blocked, E5.2 integration pending, E5.3 CI pending full replay; E3 pending sufficient eligible evidence; E4 blocked. Formal 7/16 complete unchanged: V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d; partial V4.2b,V4.3,V4.5,V4.6,V4.7,V4.8; blocked V4.4,V4.9; pending V4.10. Next: integrate classifier with independently pinned child identities/counts in research-only wrapper, reconstruct pinned workspace or verify full suite in research CI; seek original scoreboard receipts and historical feature revision evidence. No production changes, promotion, wagers or personal account information.
