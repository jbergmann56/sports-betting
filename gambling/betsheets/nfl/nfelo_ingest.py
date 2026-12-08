"""CLI for optional native nfelo ingestion; independent of frozen model scoring."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from .nfelo_import import normalize
from .nfelo_schedule import transform

def ingest(a):
    schedule=transform(a.reference,a.reference_sha256,season=a.season)
    a.output.mkdir(parents=True,exist_ok=False)
    path=a.output/'schedule.csv'
    fields=['game_key','start_utc','home_score','away_score','kickoff_basis','schedule_source_url','reference_sha256']
    with path.open('x',newline='',encoding='utf-8') as stream:
        w=csv.DictWriter(stream,fieldnames=fields)
        w.writeheader()
        w.writerows(schedule)
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    rows,audit=normalize(a.source,path,source_sha256=a.source_sha256,schedule_sha256=digest,
                         commit=a.commit,published_utc=a.published_utc,retrieved_utc=a.retrieved_utc,season=a.season)
    cols=['game_key','away_team','home_team','start_utc','home_score','away_score','source_commit','cohort','forecast_observed_utc','source_published_utc','source_retrieved_utc','source_generated_utc','source_game_id','nfelo_version','home_line_close','nfelo_home_probability_close']
    cols += ['nfelo_'+side+'_'+outcome+'_prob_close' for side in ('home','away') for outcome in ('cover','push','loss')]
    dest=a.output/'normalized_forecasts.csv'
    with dest.open('x',newline='',encoding='utf-8') as stream:
        w=csv.DictWriter(stream,fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    audit.update(reference_sha256=a.reference_sha256,schedule_count=len(schedule),
                 normalized_sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),
                 status='FORECASTS_AVAILABLE' if rows else 'NO_ADMISSIBLE_FORECASTS',
                 receipt_authenticity='CALLER_SUPPLIED_PROVENANCE')
    with (a.output/'ingestion_report.json').open('x',encoding='utf-8') as stream:
        json.dump(audit,stream,indent=2)
        stream.write('\n')
    return audit

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('source','reference','output'):p.add_argument('--'+k,type=Path,required=True)
    for k in ('source-sha256','reference-sha256','commit','published-utc','retrieved-utc'):p.add_argument('--'+k,required=True)
    p.add_argument('--season',type=int,required=True)
    audit=ingest(p.parse_args())
    print(json.dumps(audit,indent=2))

if __name__=='__main__':main()
