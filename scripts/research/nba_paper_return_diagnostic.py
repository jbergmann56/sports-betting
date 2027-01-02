"""Fixed-rule retrospective paper-return diagnostics. No account data or betting actions."""
import collections
import csv
import io
import json
import math
import numpy as np
import nba_december_pairs as paired
import nba_same_day_paired_audit as frozen


FIELDS = ('Game','Release ID','Probability Basis','Market','Side','Line','American Odds',
          'Event ID','Price ID','Quote As-Of UTC','Scored UTC','P(Win)','P(Push)','P(Loss)',
          'EV (per 1u risked)','Original Tier')


def sampled_returns(days, profits):
    groups=collections.defaultdict(list)
    for d,p in zip(days,profits,strict=True):
        groups[d].append(p)
    sizes=np.array([len(g) for g in groups.values()])
    sums=np.array([sum(g) for g in groups.values()])
    draw=np.random.default_rng(2911).integers(0,len(sizes),(3000,len(sizes)))
    estimates=sums[draw].sum(axis=1)/(100*sizes[draw].sum(axis=1))
    return np.quantile(estimates,[.025,.975]).tolist()


def settle(market,side,line,away,home,odds):
    if market=='Spread':
        difference=(home-away if side=='Home' else away-home)+float(line)
    elif market=='Total':
        difference=(home+away-float(line))*(1 if side=='Over' else -1)
    else:
        difference=(home-away)*(1 if side=='Home' else -1)
    win_payoff=odds/100 if odds>0 else -100/odds
    return ('win',100*win_payoff) if difference>0 else ('loss',-100.) if difference<0 else ('push',0.)


def controls():
    fixtures=[
        (('Spread','Home',-3,100,103,-110),('push',0.)),
        (('Spread','Away',3,100,103,-110),('push',0.)),
        (('Total','Over',203,100,103,-110),('push',0.)),
        (('Total','Under',203,100,103,-110),('push',0.)),
        (('Moneyline','Away',None,110,100,150),('win',150.)),
        (('Moneyline','Home',None,110,100,-200),('loss',-100.)),
        (('Moneyline','Home',None,100,110,-200),('win',50.)),
        (('Total','Under',204,100,103,100),('win',100.))]
    frozen.check(all(settle(*args)==expected for args,expected in fixtures))
    return len(fixtures)


def evaluate(path, config):
    db=paired.connect(path)
    cohort,inventory=paired.pool(db)
    valid,_,_=paired.inspect(cohort,json.loads(frozen.pinned(config.read_bytes(),frozen.CONFIG)))
    final=collections.defaultdict(list)
    for date,a,h,away,home in db.execute("""select game_date,away_team,home_team,away_score,home_score
        from official_game_results where sport='NBA' and status='Final' and game_date>'2026-12-14'"""):
        final[date,a,h].append((float(away),float(home)))
    selected={k for k in valid if len(final[k])==1}
    frozen.check(len(selected)==89)
    seen=set()
    groups=collections.defaultdict(list)
    counts=collections.Counter()
    opposite=collections.defaultdict(set)
    for rid,_ in db.execute("""select run_id,input_cutoff_utc from md_model_runs where sport='NBA'
        and run_kind='LIVE' and input_cutoff_utc>='2026-12-15' order by input_cutoff_utc,run_id"""):
        pins=dict(db.execute('select stage_path,source_sha256 from md_run_inputs where run_id=?',(rid,)))
        def rows(name):
            digest=pins[name]
            data=b''.join(x[0] for x in db.execute('select data from md_source_file_chunks where sha256=? order by chunk_no',(digest,)))
            frozen.pinned(data,digest)
            return list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))))
        identities=[(x['Date'],x['Away'],x['Home']) for x in rows('features_r3.csv')]
        current={k for k in identities if k not in seen and k in selected}
        seen.update(identities)
        if not current:
            continue
        named={a+' @ '+h:k for d,a,h in current for k in [(d,a,h)]}
        q=rows('inputs/capture_quotes.csv')
        unique=set()
        for raw in rows('fullmarket.csv'):
            if raw['Game'] not in named:
                continue
            g={k:raw[k] for k in FIELDS}
            key=named[g['Game']]
            contract=(g['Release ID'],g['Probability Basis'].split(':')[0],g['Market'],g['Side'],g['Line'],key)
            frozen.check(contract not in unique)
            unique.add(contract)
            def number(s):
                return None if not s else float(s)
            match=[r for r in q if r['sport']=='NBA' and r['live']=='0' and r['physical_game']=='1'
                   and r['event_id']==g['Event ID'] and r['price_id']==g['Price ID']
                   and r['description']==g['Game'] and r['market']==g['Market'] and r['side']==g['Side']
                   and number(r['line'])==number(g['Line']) and number(r['odds_american'])==number(g['American Odds'])
                   and paired.utc(r['snapshot_as_of_utc'])==paired.utc(g['Quote As-Of UTC'])]
            frozen.check(len(match)==1 and paired.utc(g['Quote As-Of UTC'])<=paired.utc(g['Scored UTC'])<paired.utc(match[0]['start_utc']))
            p,push,loss=[float(g[k]) for k in ('P(Win)','P(Push)','P(Loss)')]
            frozen.check(0<=min(p,push,loss) and abs(p+push+loss-1)<1e-8)
            odds=float(g['American Odds'])
            net=odds/100 if odds>0 else -100/odds
            ev=p*net-loss
            frozen.check(abs(ev-float(g['EV (per 1u risked)']))<1e-8)
            counts['matched_and_ev_checked']+=1
            if not float(g['EV (per 1u risked)'])>0:
                counts['nonpositive_EV']+=1
                continue
            away,home=final[key][0]
            market,side=g['Market'],g['Side']
            grade,profit=settle(market,side,g['Line'],away,home,odds)
            model={'NBA_R3_20261029':'R3','NBA_R4_V27_20261030':'R4'}[g['Release ID']]
            basis=g['Probability Basis'].split(':')[0]
            label=(model,basis,market,g['Original Tier'] if basis=='ORIGINAL_TIER' else 'Shadow')
            groups[label].append((key[0],grade,profit,100*ev,key))
            opposite[model,basis,market,key].add(side)
    db.close()
    out={}
    for label,rows_ in groups.items():
        n=len(rows_)
        realized=sum(x[2] for x in rows_)
        out['|'.join(label)]=dict(n=n,days=len({x[0] for x in rows_}),games=len({x[4] for x in rows_}),
            grades=dict(collections.Counter(x[1] for x in rows_)),hypothetical_risk=100*n,
            hypothetical_net=realized,model_expected_net=sum(x[3] for x in rows_),
            ROI=realized/(100*n),day_interval=sampled_returns([x[0] for x in rows_],[x[2] for x in rows_]))
    return dict(settlement_controls=controls(),games=len(selected),counts=dict(counts),opposing_positive_sides=sum(len(x)>1 for x in opposite.values()),
                per_contract_hypothetical_risk=100,groups=out)
