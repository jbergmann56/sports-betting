"""NFL Plan B historical check. Call review with three private pathlib.Path inputs."""
import hashlib
import io
import zipfile
import numpy as np
import pandas as pd


def review(master, corrected, archive):
    for p, sha in zip((master, corrected, archive), (
        'fc48c764f8bd6e1f2643b0cd3189c1de3ece5cce4653d9f4c3b58e08ffa6a4ee',
        '6e69cae46fe1e2cda51ed477d21b5297e0adaa5befe4c55a4534da0745419374',
        '6db100c8a33a88803edae171a3883ca082625770e418f1f10ef52d9cddd1cf88')):
        if hashlib.sha256(p.read_bytes()).hexdigest() != sha:
            raise ValueError('unexpected source')
    m = pd.read_csv(master, usecols=['Game Key', 'year'])
    d = pd.read_csv(corrected, usecols=['game_id','week','season','Home Model SRS',
        'Away Model SRS','Away Line','Home Score','Away Score','Frozen 5-7 Candidate',
        'Frozen 5-7 Result','SRS Source'])
    if d.game_id.nunique()!=272 or len(d)!=272 or not d.season.eq(2025).all():
        raise ValueError('unexpected season')
    diff = d['Home Model SRS'] - d['Away Model SRS'] + 1.5 - d['Away Line']
    edge = diff * (d['Home Score'] - d['Away Score'] - d['Away Line'])
    sel = (diff.abs() >= 5) & (diff.abs() < 7)
    result = np.select([edge>0, edge<0], ['W','L'], 'P')
    if (edge.isna().any() or not sel.equals(d['Frozen 5-7 Candidate'])
            or not (result[sel] == d.loc[sel,'Frozen 5-7 Result']).all()):
        raise ValueError('spread discrepancy')
    out = dict(master_rows=len(m), master_keys=m['Game Key'].nunique(),
               repeated_keys=int((m['Game Key'].value_counts()>1).sum()),
               spread={})
    for k, flag in [('early', d.week<=7),('late', d.week>=8)]:
        out['spread'][k] = [int((sel & flag & (result==v)).sum()) for v in 'WLP']
    with zipfile.ZipFile(archive) as z:
        pred = pd.read_csv(io.BytesIO(z.read('results/predictions.csv')), usecols=[
            'season','week','game_id','version','market','selection','line','train_max',
            'residual_train_max','actual_push','source_brier','coherent_brier'])
        folds = pd.read_csv(io.BytesIO(z.read('results/folds.csv')))
    sample = pred[pred.season.between(2023,2025)]
    if (sample.duplicated(['version','game_id','market','selection','line']).any()
            or not (sample.train_max<sample.season).all()
            or not (sample.residual_train_max<sample.season).all()
            or not (sample[['source_brier','coherent_brier']].isna()
                    .eq(sample.actual_push.eq(1),axis=0)).all().all()):
        raise ValueError('invalid pair or cutoff')
    for (version,yr), rows in sample.groupby(['version','season']):
        f = folds[(folds.version==version)&(folds.year==yr)&(folds.status=='HOLDOUT')]
        if len(f)!=1 or rows.game_id.nunique()!=f.evaluation_games.item():
            raise ValueError('fold mismatch')
    for v, g in sample.groupby('version'):
        # Matched within policy. Preserve multiple contracts per game together.
        x=g[g.actual_push==0].copy()
        x['lossdiff']=x.coherent_brier-x.source_brier
        weeks=x.groupby(['season','week']).lossdiff.agg(['sum','size']).to_numpy()
        rng=np.random.default_rng(2911)
        s=weeks[rng.integers(len(weeks),size=(10000,len(weeks)))].sum(axis=1)
        out[v]=dict(games=g.game_id.nunique(),contracts=len(g),decisive=len(x),
            weeks=len(weeks),source=x.source_brier.mean(),joint=x.coherent_brier.mean(),
            delta=x.lossdiff.mean(),interval=np.quantile(s[:,0]/s[:,1],[.025,.975]).tolist())
    return out
