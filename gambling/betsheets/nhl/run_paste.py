"""One-command offline NHL V11 pasted-board replay; no modeldata migration."""
import argparse, collections, csv, hashlib, io, json, os, subprocess, sys, tempfile, zipfile
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree as ET

from . import pasted_board as pb, inline_export as ie

ARCHIVE_SHA='9a07e822a91341d8a4f48825e48bba278ca67a7af401f8a69953f88c35ef879a'
ROOT='NHL_BETSHEET_AUTHORITY_V11'
MANIFEST_SHA='877d0231c1ef35c18b01202c7e0e9117177a13e1603c5dcef00726ee910ecdb7'
MODELS={'Day-0 Champion','Week 8 Structural','V15 Conditional Count'}
NS={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}

def stage(archive, directory):
    raw=Path(archive).read_bytes()
    if pb.sha(raw)!=ARCHIVE_SHA: raise ValueError('V11 archive digest mismatch')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        members={}
        for item in z.infolist():
            name=PurePosixPath(item.filename)
            if name.is_absolute() or '..' in name.parts or '\\' in item.filename or len(name.parts)<2 or name.parts[0]!=ROOT or item.is_dir():
                raise ValueError('unexpected archive member')
            if ((item.external_attr>>16)&0o170000)==0o120000: raise ValueError('archive symlink')
            key='/'.join(name.parts[1:])
            if key in members: raise ValueError('duplicate archive member')
            members[key]=z.read(item)
    manifest=members['AUTHORITY_MANIFEST.json']
    if pb.sha(manifest)!=MANIFEST_SHA: raise ValueError('V11 manifest digest mismatch')
    hashes=json.loads(manifest)['sha256']
    if len(hashes)!=161 or set(members)!=set(hashes)|{'AUTHORITY_MANIFEST.json'}: raise ValueError('manifest coverage mismatch')
    for name,digest in hashes.items():
        if pb.sha(members[name])!=digest: raise ValueError('member digest mismatch: '+name)
    root=Path(directory)
    for name,data in members.items():
        # Explicit state files supplied to scorer; no embedded database fallback.
        if name.startswith('state/'): continue
        target=root/name
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(data)
    return len(hashes)

def contract(game, market, selection, line, odds):
    return (game,market,selection,None if line is None or line=='' else float(line),int(odds))

def verify_scores(board, spec, rows):
    expected=collections.Counter()
    for g in board:
        name=g['away']+' @ '+g['home']
        for side,ou in [('away','Over'),('home','Under')]:
            q=g['quote_'+side]; team=g[side]
            for market,selection,line,odds in [('ML',team,None,q['ml_price']),('PL',f"{team} {q['pl_line']:+g}",q['pl_line'],q['pl_price']),('OU',ou,q['total_line'],q['total_price'])]:
                expected[contract(name,market,selection,line,odds)]=3
    if spec:
        for r in spec['contracts']:
            expected[contract('Away Goals @ Home Goals',r['market'],r['selection'],r['line'],r['american_odds'])]=1
    observed=collections.Counter()
    modelkeys=set()
    for r in rows:
        k=contract(r['game'],r['market'],r['selection'],r['line'],r['american_odds'])
        mk=(k,r['model'])
        if mk in modelkeys or float(r['authorized_stake_usd'])!=0: raise ValueError('duplicate model row or nonzero authorization')
        if not r['market'].startswith('GS ') and r['model'] not in MODELS: raise ValueError('unexpected individual model')
        modelkeys.add(mk);observed[k]+=1
    if expected!=observed: raise ValueError('scored market coverage or quote mismatch')
    return {'quoted_sides':len(expected),'all_rows':len(rows),'positive_rows':sum(bool(r['internal_ev']) and float(r['internal_ev'])>0 for r in rows),'gs_rows':sum(r['market'].startswith('GS ') for r in rows)}

def verify_workbook(path, counts):
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None: raise ValueError('workbook CRC failure')
        root=ET.fromstring(z.read('xl/workbook.xml'))
        names=[n.attrib['name'] for n in root.findall('m:sheets/m:sheet',NS)]
        if names[:3]!=['Inline Betsheet','Inline All Scored','Grand Salami']: raise ValueError('workbook sheet order mismatch')
        for i,n in enumerate([counts['positive_rows'],counts['all_rows'],counts['gs_rows'] or 1],1):
            rows=ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml')).findall('m:sheetData/m:row',NS)
            populated=[r for r in rows if any(c.find('m:v',NS) is not None or c.find('m:is',NS) is not None for c in r.findall('m:c',NS))]
            if len(populated)-1!=n: raise ValueError('workbook row count mismatch')
        for f in z.namelist():
            if f.startswith('xl/worksheets/sheet') and f.endswith('.xml'):
                if any(c.attrib.get('t')=='e' for c in ET.fromstring(z.read(f)).iter('{'+NS['m']+'}c')): raise ValueError('workbook error cell')
    return len(names)

def main(argv=None, *, capture_context=None):
    p=argparse.ArgumentParser(description=__doc__)
    for k in ['archive','paste','schedule','nhl-db','accounts-db','output']:p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--date',required=True);p.add_argument('--tolerance',type=int,default=15)
    p.add_argument('--external-spec',type=Path,action='append',default=[])
    p.add_argument('--csv-only',action='store_true',help='Verify scores and prepare retryable delivery manifest without rendering')
    p.add_argument('--excel-timeout',type=int,default=180)
    p.add_argument('--allow-partial',action='store_true',help='Score complete games and validated independent market pairs; retain blocked slots; no partial Grand Salami')
    a=p.parse_args(argv)
    if not 1<=a.excel_timeout<=1800:p.error('Excel timeout must be 1–1800 seconds')
    out=a.output.resolve()
    if out.exists(): raise FileExistsError(out)
    if a.nhl_db.resolve()==a.accounts_db.resolve(): raise ValueError('state and accounts input paths must be distinct')
    if not all(x.is_file() for x in [a.archive,a.paste,a.schedule,a.nhl_db,a.accounts_db,*a.external_spec]): raise FileNotFoundError('explicit input missing')
    raw=a.paste.read_bytes(); sch=a.schedule.read_bytes()
    schedule=json.loads(sch)
    official_raw=None
    from .official_schedule import SCORE_SOURCE, SCHEDULE_SOURCE
    if schedule.get('source') in (SCORE_SOURCE, SCHEDULE_SOURCE):
        from .official_schedule import verify_saved
        official_raw=a.schedule.with_name('official_raw.json').read_bytes()
        verify_saved(official_raw,schedule)
    blocked,coverage,recovered=[],[],[]
    if a.allow_partial:
        from . import partial_board
        board,spec,blocked,coverage=partial_board.parse(raw,a.date,json.loads(sch),a.tolerance)
    else:
        board,spec=pb.parse(raw,a.date,json.loads(sch),a.tolerance)
    if official_raw is not None:
        # Preserve official IDs as metadata; frozen compatibility IDs stay stable.
        ids={(g['away'],g['home']):g['official_game_id'] for g in schedule['games']}
        for g in board:
            g['official_game_id']=ids[g['away'],g['home']]
    source=pb.SOURCE
    quote_status='USER_PASTED_UNAUTHENTICATED'
    if capture_context is not None:
        if capture_context['raw_sha256']!=pb.sha(raw) or capture_context['schedule_sha256']!=pb.sha(sch):
            raise ValueError('capture-derived intake checksum mismatch')
        source=capture_context['source']
        quote_status='SAVED_PUBLIC_FEED_RESEARCH'
        events={e['game']:e for e in capture_context['accepted']}
        for g in board:
            e=events[g['away']+' @ '+g['home']]
            g.update(source=source,event_id=e['event_id'],event_last_modified_utc=e['event_last_modified_utc'],
                     book_time_basis='CAPTURED_FEED_UTC',quote_last_modified_utc=None)
        if spec is not None:
            gs=capture_context.get('grand_salami',{})
            if gs.get('status')!='CAPTURED_COMPLETE_PAIRS_RESEARCH':raise ValueError('unverified captured aggregate spec')
            spec.update(source=source,quote_status=quote_status)
        for r in blocked:
            r['quote_source']=source
            if r['american_odds'] is not None:r['quote_status']=quote_status
    out.mkdir(parents=True); intake=out/'paste_intake';intake.mkdir()
    receipt={'date':a.date,'raw_sha256':pb.sha(raw),'schedule_sha256':pb.sha(sch),'quote_status':quote_status,'schedule_source':json.loads(sch)['source'],'live_certified':False,'model_promotion':False,'status':'STARTED'}
    def save(): (out/'paste_run_receipt.json').write_text(json.dumps(receipt,indent=2))
    try:
        (intake/'raw.txt').write_bytes(raw);(intake/'schedule.json').write_bytes(sch)
        if official_raw is not None:
            (intake/'official_raw.json').write_bytes(official_raw)
            receipt['official_schedule_raw_sha256']=pb.sha(official_raw)

        (intake/'board.json').write_text(json.dumps(board,indent=2))
        receipt['board_sha256']=pb.sha((intake/'board.json').read_bytes())
        if capture_context is not None:
            path=intake/'capture_evidence.json';path.write_text(json.dumps(capture_context,indent=2));receipt['capture_evidence_sha256']=pb.sha(path.read_bytes())
        if a.allow_partial:
            (intake/'coverage.json').write_text(json.dumps(coverage,indent=2))
            receipt['coverage_sha256']=pb.sha((intake/'coverage.json').read_bytes())
            receipt['scheduled_games']=len(coverage); receipt['complete_games']=len(board)
            receipt['partial_slate']=bool(blocked)
        if spec:
            (intake/'gs.json').write_text(json.dumps(spec,indent=2));receipt['gs_sha256']=pb.sha((intake/'gs.json').read_bytes())
        with tempfile.TemporaryDirectory(prefix='nhl-v11-pasted-') as d:
            receipt['verified_archive_members']=stage(a.archive,d)
            cmd=[sys.executable,str(Path(d)/'run_daily.py'),'--date',a.date,'--board',str(intake/'board.json'),'--source',source,'--db',str(a.nhl_db.resolve()),'--actual-db',str(a.accounts_db.resolve()),'--output',str(out/'native'),'--csv-only']
            if spec:cmd+=['--gs-spec',str(intake/'gs.json')]
            for path in a.external_spec:cmd+=['--external-spec',str(path.resolve())]
            env={k:v for k,v in os.environ.items() if not k.startswith('NHL_')}
            env.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
            subprocess.run(cmd,cwd=d,env=env,check=True)
            if blocked:
                from . import partial_day0
                frozen,params=partial_day0.load_frozen(d)
                recovered=partial_day0.recover_pairs(frozen,params,blocked)
                from . import partial_challengers
                challenger_output=out/'partial_challengers'
                recovered+=partial_challengers.recover(d,board,blocked,a.date,out/'native/run/asof/results.csv',challenger_output,env)
                if challenger_output.exists():
                    receipt['partial_challenger_hashes']={f.name:pb.sha(f.read_bytes()) for f in sorted(challenger_output.iterdir()) if f.is_file()}
                # Reuse the exact provider inputs saved by the frozen scorer, not a refreshed file.
                saved=out/'native/run/scored'
                ext_receipt=saved/'external_receipt.json'
                if a.external_spec:
                    ext=json.loads(ext_receipt.read_text())
                    sidecars=[]
                    for item in ext['inputs']:
                        name={'PuckCast':'puckcast','MomentumNHL':'momentum'}[item['provider']]
                        path=saved/f'external_{name}_input.json'
                        if pb.sha(path.read_bytes())!=item['sha256']:raise ValueError('saved external input hash mismatch')
                        sidecars.append(path)
                    partial_day0.baseline(d,recovered,a.date,sidecars)
        native=out/'native'; scored=native/'run/scored'; daily=json.loads((native/'daily_receipt.json').read_text())
        if daily['status']!='COMPLETE_OFFLINE_RESEARCH':raise ValueError('native scoring incomplete')
        for file,digest in daily['outputs'].items():
            if pb.sha((scored/file).read_bytes())!=digest:raise ValueError('native output hash mismatch')
        fields,rows=ie.read(scored/'all_scored_with_pnl.csv')
        counts=verify_scores(board,spec,rows);receipt.update(counts)
        if blocked:
            # Native hashed outputs remain untouched; this is an explicit derived all-row view.
            receipt['native_rows']=len(rows)
            if recovered:
                partial_day0.enrich(recovered,scored)
                replacements={id(before):after for before,after in recovered}
                blocked=[replacements.get(id(r),r) for r in blocked]
            receipt['partial_market_recovered_rows']=len(recovered)
            receipt['partial_market_recovered_by_model']=dict(collections.Counter(after['model'] for _,after in recovered))
            receipt['blocked_rows']=len(blocked)-len(recovered)
            combined=rows+blocked
            counts['positive_rows']=sum(bool(r.get('internal_ev')) and float(r['internal_ev'])>0 for r in combined)
            receipt['positive_rows']=counts['positive_rows']
            combined.sort(key=lambda r:(r['start_utc'],r['game'],r['market'],r['selection'],r['model']))
            with (out/'all_rows_with_blocked.csv').open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(combined)
            receipt['all_rows_with_blocked_sha256']=pb.sha((out/'all_rows_with_blocked.csv').read_bytes())
            receipt['all_rows']=counts['all_rows']=len(combined)
            receipt['gs_rows']=counts['gs_rows']=sum(r['market'].startswith('GS ') for r in combined)
        receipt['status']='COMPLETE_PARTIAL_OFFLINE_RESEARCH' if blocked else 'COMPLETE_OFFLINE_RESEARCH'
        save()
    except BaseException as exc:
        # Only scoring or its verification can invalidate scoring acceptance.
        receipt.update(status='FAILED',error=str(exc));save();raise
    from . import delivery
    try:
        delivery.create_manifest(out,receipt,daily)
    except Exception as exc:
        delivery.write_new(out/'delivery_preparation_failure.json',
                           {'status':'DELIVERY_FAILED','error':str(exc),'score_receipt_unchanged':True})
        return delivery.DELIVERY_FAILED
    return publish_products(out, csv_only=a.csv_only, excel_timeout=a.excel_timeout)


def publish_products(out, *, csv_only, excel_timeout):
    from . import delivery, display_delivery, readiness
    # All products derive from the same accepted manifest. A failed diagnostic
    # must not prevent an independent display or Excel delivery attempt.
    failed = readiness.publish_for_delivery(out) != 0
    try:
        display_delivery.publish(out)
    except Exception as exc:
        delivery.write_new(out/'display_delivery_failure.json',
                           {'status':'DISPLAY_DELIVERY_FAILED','error':str(exc),'score_receipt_unchanged':True})
        failed = True
    try:
        # Standard short sheet (master_betsheet_pos_ev) from the same accepted ledger.
        import os
        from . import master_sheet
        master_sheet.publish(out, previous_dir=os.environ.get('NHL_PREVIOUS_RUN') or None,
                             pnl_current_to=os.environ.get('NHL_PNL_CURRENT_TO') or None,
                             accounts_db=os.environ.get('NHL_ACCOUNTS_DB') or None,
                             quote_time_utc=os.environ.get('NHL_QUOTE_TIME_UTC') or None)
    except Exception as exc:
        delivery.write_new(out/'master_sheet_failure.json',
                           {'status':'MASTER_SHEET_FAILED','error':str(exc),'score_receipt_unchanged':True})
        failed = True
    if not csv_only:
        excel_status = delivery.deliver(out,excel_timeout)
        if excel_status != 0:
            failed = True
    return delivery.DELIVERY_FAILED if failed else 0

if __name__=='__main__':sys.exit(main())
