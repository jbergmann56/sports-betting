"""N21-2f isolated fixed-feature/parameter replay. No fitting or output replacement."""
import argparse,csv,hashlib,json,math
from collections import Counter,defaultdict
from datetime import datetime,timedelta
from pathlib import Path
import numpy as np
def require(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def dt(s):return datetime.fromisoformat(s.replace('Z','+00:00'))
def csvrows(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def trend(points):
    require(len(points)>=4,'Missing fourth observation')
    return sum(v*w for v,w in zip(points[-4:],[-.3,-.1,.1,.3]))
def ratings(games,cutoff):
    ix={t:i for i,t in enumerate(sorted({r[k] for r in games for k in ['a','h']}))};counts=Counter();x=np.zeros((len(games)+1,len(ix)));y=np.zeros(len(x));x[-1]=1
    for i,r in enumerate(games):
        require(r['completed']=='True' and r['neutral_site'] in ['True','False'] and dt(r['start_date'])+timedelta(hours=24)<=cutoff,'Invalid prior timing/state')
        ap,hp=float(r['away_points']),float(r['home_points']);require(math.isfinite(ap) and math.isfinite(hp) and min(ap,hp)>=0 and ap!=hp and r['a']!=r['h'],'Invalid prior score')
        x[i,ix[r['a']]]=1;x[i,ix[r['h']]]=-1;y[i]=ap-hp+(2.5 if r['neutral_site']=='False' else 0);counts.update([r['a'],r['h']])
    beta,_,rank,_=np.linalg.lstsq(x,y,rcond=None);require(rank==len(ix),'Disconnected schedule')
    return {t:float(beta[i]) for t,i in ix.items() if counts[t]>=3}
def predict(srs,signal,coef):
    margin=coef['margin'][0]*srs+coef['margin'][1]*signal;z=coef['win'][0]*srs+coef['win'][1]*signal
    return margin,1/(1+math.exp(-z))
def analyze(panel,cache,forward,excluded,venues,params,cutoff):
    require(len({r['game_id'] for r in panel})==len(panel),'Duplicate panel ID')
    prior=[r for r in panel if int(r['week'])<16];targets={r['game_id']:r for r in panel if r['week']=='16'}
    require(len(prior)+len(targets)==len(panel),'Unknown week')
    require(all(r['completed']=='False' and not r['away_points'] and not r['home_points'] for r in targets.values()),'Unmasked target')
    require(len({r['event_id'] for r in forward+excluded})==len(forward)+len(excluded),'Duplicate forecast ID')
    require(all(r['status']=='BLOCKED_REPEAT_POSTSEASON' and not r.get('active_win') for r in excluded),'Excluded state changed')
    tables={};weeks=defaultdict(list)
    for w in range(4,16):
        tables[w]=ratings([g for g in prior if int(g['week'])<=w],cutoff)
        played={g[k] for g in prior if int(g['week'])==w for k in ['a','h']}
        for t in played:
            if t in tables[w]:weeks[t].append(w)
    feature_errors=defaultdict(list);margin_errors=defaultdict(list);win_errors=defaultdict(list);stored_errors=[];week_matches=0
    for r in forward:
        g=targets[r['event_id']];raw=cache[r['event_id']];v=venues[r['espn_id']];require(type(v) is bool,'Missing venue')
        require(dt(g['start_date'])==dt(r['start_utc']) and dt(r['start_utc'])>cutoff,'Target start/cutoff')
        a,h=g['a'],g['h'];require(raw['a']==a and raw['h']==h,'Feature participants')
        f={'srs':tables[15][a]-tables[15][h]-(0 if v else 2.5),
           'slope':trend([tables[w][a] for w in range(12,16)])-trend([tables[w][h] for w in range(12,16)]),
           'active':trend([tables[w][a] for w in weeks[a]])-trend([tables[w][h] for w in weeks[h]])}
        for side,t in [('away',a),('home',h)]:require('/'.join(map(str,weeks[t][-4:]))==r[side+'_weeks'],'Played week mismatch');week_matches+=1
        require(abs(f['slope']-float(raw['slope_diff']))<1e-8,'Feature cache slope mismatch')
        for k,v in f.items():
            error=abs(v-float(r[k]));require(error<1e-8,'Stored feature mismatch');feature_errors[k].append(error)
        for name,signal in [('r1',f['slope']),('strength',0.),('active',f['active'])]:
            m,p=predict(f['srs'],signal,params['models'][name]);me=abs(m-float(r[name+'_margin']));pe=abs(p-float(r[name+'_win']));require(me<1e-8 and pe<1e-10,'Reconstructed prediction mismatch');margin_errors[name].append(me);win_errors[name].append(pe)
            sm,sp=predict(float(r['srs']),float(r['slope']) if name=='r1' else float(r['active']) if name=='active' else 0.,params['models'][name]);stored_errors.append([abs(sm-float(r[name+'_margin'])),abs(sp-float(r[name+'_win']))])
    return {'panel_rows':len(panel),'prior_rows':len(prior),'masked_targets':len(targets),'forward_games':len(forward),'excluded_games':len(excluded),'team_week_matches':week_matches,'cached_slope_matches':len(forward),'feature_max_abs_errors':{k:max(v) for k,v in feature_errors.items()},'reconstructed_margin_max_abs_error':{k:max(v) for k,v in margin_errors.items()},'reconstructed_win_max_abs_error':{k:max(v) for k,v in win_errors.items()},'stored_input_margin_max_abs_error':max(x[0] for x in stored_errors),'stored_input_win_max_abs_error':max(x[1] for x in stored_errors),'prediction_cells_checked':len(stored_errors)*2,'prior_week_counts':dict(sorted(Counter(r['week'] for r in prior).items(),key=lambda x:int(x[0])))}
def audit():
    root=Path('forward_originals');b=(root/'receipt.json').read_bytes();require(sha(b)=='9965e0480e0686632fc46a49f397ba96372d6c58c06bea2f7dc610139bf4ab17','Active receipt pin');active=json.loads(b)
    b=(root/'input_receipt.json').read_bytes();require(sha(b)==active['source'],'Input receipt pin');receipt=json.loads(b)
    for name in ['model_input.csv','features.csv','postseason.json','espn_bowls.json']:require(sha((root/name).read_bytes())==receipt['files'][name],'Input payload pin')
    for name in ['forward.csv','excluded.csv','parameters.json']:require(sha((root/name).read_bytes())==active['files'][name],'Active payload pin')
    params=json.loads((root/'parameters.json').read_bytes());require(params['version']==active['version'] and params['production']=='NO','Model identity')
    cache={r['game_id']:r for r in csvrows(root/'features.csv')};events={e['id']:e for e in json.loads((root/'espn_bowls.json').read_bytes())['events']};venues={i:e['competitions'][0]['neutralSite'] for i,e in events.items()}
    panel=csvrows(root/'model_input.csv');target={r['game_id']:r for r in panel if r['week']=='16'};forward=csvrows(root/'forward.csv');post={e['espn_id']:e for e in json.loads((root/'postseason.json').read_bytes())}
    for r in forward:
        event=post[r['espn_id']];g=target[r['event_id']]
        require((g['a'],g['h'])==(event['away'],event['home']),'Schedule participants')
        competitors={t['homeAway']:t['team']['id'] for t in events[r['espn_id']]['competitions'][0]['competitors']}
        require(competitors['away']==r['away_id'] and competitors['home']==r['home_id'],'ESPN participant IDs')
    result=analyze(panel,cache,forward,csvrows(root/'excluded.csv'),venues,params,dt(receipt['feature_cutoff']))
    result['team_week_sequences']=dict(Counter(r[side+'_weeks'] for r in forward for side in ['away','home']))
    result['feature_rating_systems_recalculated']=12
    result.update(analysis='N21-2f forward feature and fixed-coefficient replay',release=active['version'],feature_cutoff=receipt['feature_cutoff'],observed=receipt['observed'],selection_utc=receipt['selection_utc'],score_utc=receipt['score_utc'],input_hashes={n:receipt['files'][n] for n in ['model_input.csv','features.csv','postseason.json','espn_bowls.json']},models_fit=0,new_outcome_games=0,prospective_admissions=0,limits=['Feature reconstruction and numerical parity only. No independent historical possession certification.','93 stored binary win scalars remain separate from eligibility and do not supply spread/total push probabilities.','No model source imported, refit, performance comparison or original output modification.'])
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args()
    with open(a.output,'x') as f:json.dump(audit(),f,indent=2,sort_keys=True);f.write('\n')
