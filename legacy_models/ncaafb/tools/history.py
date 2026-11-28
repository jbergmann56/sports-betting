"""Attach only explicitly matched historical cohorts; never infer cash attribution."""
from collections import defaultdict
from datetime import date
from decimal import Decimal
from score_all import ROOT,read,number,CH,OU,ML
SH='NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119'

def paper_registry():
    p=ROOT/'data/recovered/20261126'
    settled=read(p/'NCAAFB_WEEK12_FORWARD_SETTLED_61_20261124.csv')
    freeze=read(p/'NCAAFB_WEEK12_COHERENT_SHADOW_V3_PREGAME.csv')
    f={r['game_id']:r for r in freeze}
    if len(f)!=len(freeze) or len({r['GameID'] for r in settled})!=len(settled):raise ValueError('Duplicate historical game')
    groups=defaultdict(list)
    for r in settled:
        q=f[r['GameID']]
        if r['ShadowSelection']!=q['shadow_positive_side']:raise ValueError('Shadow selection mismatch')
        for selection,pay,model,segment in [('ShadowSelection','ShadowFlatUnitPayoff',SH,'Positive EV (Week 12 prospective cohort)'),('ChallengerSelection','ChallengerFlatUnitPayoff',CH,r['ChallengerTier'])]:
            if r[selection] not in ('Away','Home'):continue
            v=Decimal(r[pay]); groups[(model,'Spread',segment)].append((r['KickoffCT'][:10],v))
    out=[]
    for (m,market,seg),rows in groups.items():
        n=len(rows); pnl=sum(v for _,v in rows); first=min(d for d,_ in rows);last=max(d for d,_ in rows)
        out.append(dict(model_version=m,market=market,paper_segment=seg,paper_bets=n,paper_pnl=float(pnl),paper_pnl_per_bet=float(pnl/n),paper_roi=float(pnl/n),paper_first=first,paper_last=last,paper_source='Week 12 forward settled 61; flat one-unit stakes; prospective research only'))
    return out

def attach(rows,registry=None):
    registry=paper_registry() if registry is None else registry
    out=[]
    for row in rows:
        r=dict(row);r.update(paper_segment=None,paper_roi=None,paper_source=None,cash_attribution_status='No verified exact segment match')
        for h in registry:
            if r['model_version']!=h['model_version'] or r['market']!=h['market'] or r['period'].lower() not in ('full game','full_game','game','fg'):continue
            # The settled archive is dated Nov 24; do not attach to earlier slates.
            if date.fromisoformat(r['date'])<=max(date.fromisoformat(h['paper_last']),date(2026,11,24)):continue
            if r['model_version']==SH:
                if (number(r.get('ev')) or 0)<=0:continue
            elif r.get('tier')!=h['paper_segment'] or not (number(r.get('ev')) or number(r.get('conditional_ev')) or 0)>0:continue
            for k in ('paper_segment','paper_bets','paper_pnl','paper_pnl_per_bet','paper_roi','paper_source'):r[k]=h[k]
            r['paper_coverage']=h['paper_first']+' to '+h['paper_last']
        out.append(r)
    return out
