"""Reproducible season-forward comparison using the verified original daily ledger."""
import argparse
import csv
import math
from pathlib import Path

from scipy.stats import poisson
from . import gs_v14_replay as v14, gs_lattice as lattice


def run(package, output):
    rows,_=v14.load_verified(package)
    # NHL season end = calendar year for January-June, next year otherwise.
    def season(day):return day.year+int(day.month>=7)
    import io, zipfile
    from datetime import date
    source=Path(package).read_bytes()
    if v14.sha(source)!=v14.PACKAGE_SHA:raise ValueError('source digest mismatch')
    with zipfile.ZipFile(io.BytesIO(source)) as z:
        raw=v14.read_csv(z.read('NHL_GRAND_SALAMI_DAILY_HISTORY_V1.csv'))
    records={date.fromisoformat(r['date']):r for r in raw if r['phase']=='regular'}
    def goals(r):
        value=float(r['actual_goals'])
        if value<0 or not value.is_integer():raise ValueError('invalid historical final goals')
        return int(value)
    result=[]
    for year in range(2022,2026):
        train=[r for r in rows if season(r[0])<year]
        test=[r for r in rows if season(r[0])==year]
        assert max(r[0] for r in train)<min(r[0] for r in test)
        h=[(n,float(records[day]["sum_individual_totals"]),goals(records[day]),w)
           for day,n,w,_ in train]
        for day,n,_,_ in sorted(test):
            s=float(records[day]["sum_individual_totals"])
            y=goals(records[day])
            old=v14.evaluate(train,n,s,s)
            p0=(old["p_over"],old["p_under"],old["p_push"])
            predictions=[("V14 residual reference",p0),
                ("Integer split",lattice.probabilities(lattice.distribution(h,n,s),s)),
                ("Parity matched",lattice.probabilities(lattice.distribution(h,n,s,"parity"),s)),
                ("Market-sum Poisson proxy",(poisson.sf(math.floor(s),s),poisson.cdf(math.ceil(s)-1,s),poisson.pmf(int(s),s) if s%1==0 else 0.))]
            outcome=0 if y>s else 1 if y<s else 2
            for name,p in predictions:
                if abs(sum(p)-1)>1e-10:raise ValueError("invalid probability mass")
                result.append(dict(date=day.isoformat(),season=year,model=name,games=n,line=s,actual=y,
                    p_over=p[0],p_under=p[1],p_push=p[2],
                    brier=sum((p[i]-(i==outcome))**2 for i in range(3)),
                    logloss=-math.log(max(p[outcome],1e-12)),impossible_push=s%1!=0 and p[2]>0))
    if len(result)!=2912:raise ValueError("historical coverage mismatch")
    with Path(output).open("x",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(result[0]));w.writeheader();w.writerows(result)
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--package",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();run(a.package,a.output)


if __name__=="__main__":main()
