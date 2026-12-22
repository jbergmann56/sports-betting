"""Audit the saved empty active review. This is not an outcome grader."""
import argparse,csv,hashlib,json
from collections import Counter
from datetime import datetime
from pathlib import Path
def require(x,msg):
    if not x:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def dt(s):return datetime.fromisoformat(s.replace('Z','+00:00'))
def rows(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def validate(report,games,forward,receipt):
    require(report['version']==receipt['version'] and report['production']==receipt['production']=='NO','Review release/authority')
    require(report['study']=='9965e0480e0686632fc46a49f397ba96372d6c58c06bea2f7dc610139bf4ab17','Study binding')
    require(len(games)==len({r['espn_id'] for r in games}),'Duplicate review ID')
    source={r['espn_id']:r for r in forward};require(set(source)=={r['espn_id'] for r in games},'Review identity population')
    require(all(r['matchup']==source[r['espn_id']]['matchup'] for r in games),'Review matchup')
    require(dict(Counter(r['state'] for r in games))==report['states'],'Review state aggregate')
    require(report['sources']==[],'Saved review requires separate source audit')
    require(all(r['state']=='AWAITING_NEW_SNAPSHOT' and not r['source'] for r in games),'Unsupported source-free grade')
    require(report['verified']==0 and report['metrics'] is None,'Unsupported metrics/verification')
    require(dt(receipt['sealed'])<dt(report['checked'])<min(dt(r['start_utc']) for r in forward),'Saved review clock')
    return {'review_games':len(games),'states':report['states'],'source_observations':0,'verified_games':0,'metrics':None,
      'checked_utc':report['checked'],'active_sealed_utc':receipt['sealed'],'first_target_start':min(r['start_utc'] for r in forward),
      'lead_before_first_start_seconds':(min(dt(r['start_utc']) for r in forward)-dt(report['checked'])).total_seconds(),
      'new_outcome_games':0,'prospective_admissions':0,'limit':'This archived prestart review supplies no outcome evidence and does not describe current game status.'}
def audit():
    p=Path('review_originals');b=(p/'review.json').read_bytes();require(sha(b)=='ed235c5a520af18d22401133cbd2edc39476012ef56f16ca28896a8057ca17bf','Review archive pin');report=json.loads(b)
    require(sha((p/'games.csv').read_bytes())==report['files']['games.csv'],'Games payload pin')
    q=Path('forward_originals');b=(q/'receipt.json').read_bytes();require(sha(b)==report['study'],'Study receipt pin');receipt=json.loads(b)
    require(sha((q/'forward.csv').read_bytes())==receipt['files']['forward.csv'],'Forward pin')
    result=validate(report,rows(p/'games.csv'),rows(q/'forward.csv'),receipt)
    result.update(analysis='N21-3b saved empty review source-admission audit',review_sha256=sha((p/'review.json').read_bytes()),games_sha256=sha((p/'games.csv').read_bytes()),release=receipt['version'])
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args()
    with open(a.output,'x') as f:json.dump(audit(),f,indent=2,sort_keys=True);f.write('\n')
