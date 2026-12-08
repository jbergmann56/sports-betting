"""One-command research replay from a source-declared schedule and normalized board."""
import argparse,json,hashlib
from pathlib import Path
from datetime import date
from refresh_features import refresh,extend_schedule
from score_all import read,score,write,ROOT
from render_betsheet import daily_rows,consolidate,excel
from cash_attribution import attach as attach_cash
from spplus import attach as attach_spplus
from provider_finals import reconcile as reconcile_provider
from chronology import append_schedule

def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def run(day,week,board,schedule,cutoff,observed,out,*,receipts=None,aliases=None,retrospective=False,xlsx=False,cash_registry=None,spplus_forecasts=None,provider_capture=None,schedule_extension=None,extension_observed=None):
    date.fromisoformat(day);out=Path(out);out.mkdir(parents=True,exist_ok=False)
    meta={'date':day,'production':'NO','source_authentication':'NOT VERIFIED','board_sha256':digest(board),'schedule_sha256':digest(schedule),'retrospective':retrospective}
    try:
        if schedule_extension:
            if not extension_observed:raise ValueError('Schedule extension observation required')
            meta['schedule_extension']=append_schedule(schedule,schedule_extension,out/'schedule_extended.csv',cutoff,extension_observed)
            schedule=out/'schedule_extended.csv'
            from refresh_features import utc
            observed=max(utc(observed),utc(extension_observed)).isoformat()
        if receipts and provider_capture:raise ValueError('Choose one final input')
        if provider_capture:
            meta['provider_capture']=reconcile_provider(schedule,provider_capture,cutoff,out);schedule=out/'schedule_updated.csv'
        if receipts:
            updated=out/'schedule_updated.csv';meta['final_merge']=extend_schedule(schedule,receipts,updated,cutoff);schedule=updated
        feature_path=out/'features.csv';meta['features']=refresh(schedule,week,cutoff,observed,feature_path,retrospective)
        fs=read(feature_path)
        if aliases:
            rows=read(aliases);mapping={r['archive_matchup']:r['board_matchup'] for r in rows}
            if len(mapping)!=len(rows) or len(set(mapping.values()))!=len(mapping):raise ValueError('Ambiguous alias table')
            if not retrospective:raise ValueError('Retrospective aliases not certified for strict mode')
            for f in fs:f['matchup']=mapping.get(f['matchup'],f['matchup'])
            meta['aliases_sha256']=digest(aliases)
        board_rows=read(board);scores=daily_rows(score(board_rows,fs,day))
        scores,meta['cash_attribution']=attach_cash(scores,cash_registry,day)
        if cash_registry:meta['cash_registry_sha256']=digest(cash_registry)
        scores,meta['spplus']=attach_spplus(scores,board_rows,spplus_forecasts,week)
        if spplus_forecasts:meta['spplus_sha256']=digest(spplus_forecasts)
        write(out/'all.csv',scores);positive=consolidate(scores)
        if positive:write(out/'positive.csv',positive)
        else:(out/'positive.csv').write_text('status\nNo positive unconditional EV contracts\n')
        if xlsx:excel(out/'betsheet.xlsx',scores,positive)
        meta.update(status='COMPLETE_RESEARCH_ONLY',model_rows=len(scores),positive_contracts=len(positive),feature_matches=len({r['matchup'] for r in scores if r['feature_source']}),outputs={p.name:digest(p) for p in out.iterdir() if p.is_file()})
    except Exception as e:
        meta.update(status='FAILED',error=str(e));raise
    finally:(out/'run_receipt.json').write_text(json.dumps(meta,indent=2))
    return meta

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('date','board','schedule','cutoff','source-observed','output-dir'):p.add_argument('--'+k,required=True)
    p.add_argument('--week',type=int,required=True);p.add_argument('--final-receipts');p.add_argument('--aliases');p.add_argument('--retrospective',action='store_true');p.add_argument('--xlsx',action='store_true');p.add_argument('--cash-registry');p.add_argument('--spplus-forecasts');p.add_argument('--provider-capture');p.add_argument('--schedule-extension');p.add_argument('--extension-observed');a=p.parse_args()
    print(json.dumps(run(a.date,a.week,a.board,a.schedule,a.cutoff,a.source_observed,a.output_dir,receipts=a.final_receipts,aliases=a.aliases,retrospective=a.retrospective,xlsx=a.xlsx,cash_registry=a.cash_registry,spplus_forecasts=a.spplus_forecasts,provider_capture=a.provider_capture,schedule_extension=a.schedule_extension,extension_observed=a.extension_observed),indent=2))
