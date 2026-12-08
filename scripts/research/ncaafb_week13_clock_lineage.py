"""Read-only raw OOXML and retained schedule clock audit; no model or outcomes."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta, timezone
import hashlib
import io
import json
from pathlib import Path
import posixpath
import xml.etree.ElementTree as ET
import zipfile
from zoneinfo import ZoneInfo

BOOK='NCAAFB_WEEK13_SHADOW_V3_REPLAY_COMPLETE_20261125.xlsx'
QUOTES='NCAAFB_20261125_EVENING_BOVADA_CURRENT_QUOTES_50G.csv'
FEATURES='NCAAFB_20261125_WEEK13_REBUILT_SLOPE_Z_PARITY.csv'
ARCHIVE='GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip'
MEMBER='NCAAFB_20261117_134423Z_WEEK12_RESEARCH/research_features/schedule_with_archived_finals.csv'
PINS={BOOK:'0e873d78adaa29db99759b6bb7419aaf9234fd69bb740df47c7b341ae085ddd4',
 QUOTES:'54820950c4680281e0ff34db20d3125b5b81503839b0a4e50a2cf3c1ea553d6c',
 FEATURES:'8a414740a10765fc44a6862bf9d7d2eb864d575b434ca7684569e993e74fefba',
 ARCHIVE:'d48390447e7450de5b90a76e8071ac668145dcdc6bd5acefbc771ae0bb5144bf'}
MEMBER_SHA='b2e2cb51870c897894c29ffe2cfe09b63d61a333b472cdf824c361f9228f068d'
ALIASES={'Boston College @ Miami (FL)':'Boston College @ Miami Florida',
 'New Mexico State @ Middle Tennessee':'New Mexico State @ Middle Tennessee State',
 'Marshall @ Louisiana-Monroe':'Marshall @ UL Monroe','UCF @ Colorado':'Central Florida @ Colorado',
 'Louisiana @ Georgia State':'UL Lafayette @ Georgia State','Sam Houston @ Florida International':'Sam Houston State @ Florida International'}
S={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
RID='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'


def digest(data): return hashlib.sha256(data).hexdigest()
def utc(v):
    t=datetime.fromisoformat(v.replace('Z','+00:00'))
    if t.tzinfo is None: raise ValueError('NAIVE_SOURCE_ISO')
    return t.astimezone(timezone.utc)


def serial_naive(value): return (datetime(1899,12,30)+timedelta(days=float(value))).replace(microsecond=0)


def classify_feature_clock(feature, schedule, quote):
    if feature!=schedule['start_date']: raise ValueError('FEATURE_SCHEDULE_LINEAGE_CONFLICT')
    if schedule['start_time_tbd'] not in ['True','False']: raise ValueError('INVALID_TBD_FLAG')
    if quote is None: return 'NO_QUOTE_COMPARISON'
    if utc(feature)==utc(quote): return 'AGREES_WITH_QUOTE'
    return 'TBD_SCHEDULE_VALUE_DIFFERS' if schedule['start_time_tbd']=='True' else 'NON_TBD_SCHEDULE_CONFLICT_UNRESOLVED'


def raw_book(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        wb=ET.fromstring(z.read('xl/workbook.xml'))
        pr=wb.find('s:workbookPr',S)
        if pr is not None and pr.get('date1904','false').lower() in ['1','true']: raise ValueError('UNEXPECTED_1904_DATE_SYSTEM')
        rels={r.get('Id'):r.get('Target') for r in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
        sheet=next(s for s in wb.find('s:sheets',S) if s.get('name')=='All Model Sides')
        target=rels[sheet.get(RID)]
        path=target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/'+target)
        strings=[]
        if 'xl/sharedStrings.xml' in z.namelist():
            strings=[''.join(n.itertext()) for n in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        styles=ET.fromstring(z.read('xl/styles.xml'))
        xfs=list(styles.find('s:cellXfs',S))
        selected={}; metadata={}
        for c in ET.fromstring(z.read(path)).findall('.//s:c',S):
            addr=c.get('r');col=addr.rstrip('0123456789');rn=int(addr[len(col):])
            if col not in ['A','B','C']: continue
            if c.find('s:f',S) is not None: raise ValueError('FORMULA_IN_IDENTITY_CLOCK_CELL')
            node=c.find('s:v',S);value=node.text if node is not None else None;typ=c.get('t','n')
            if typ=='s' and value is not None:value=strings[int(value)]
            if typ=='inlineStr':value=''.join(c.find('s:is',S).itertext())
            style=int(c.get('s','0'));fmt=int(xfs[style].get('numFmtId','0'))
            selected.setdefault(rn,{})[col]=value
            metadata[(rn,col)]={'cell':addr,'type':typ,'style_index':style,'number_format_id':fmt,'raw_value':value}
        if selected[1].get('A')!='Kickoff CT / ISO':raise ValueError('UNEXPECTED_HEADER')
        groups=defaultdict(list)
        for rn,values in sorted(selected.items()):
            if rn==1: continue
            groups[values['B']].append(dict(source_row=rn,event_id=values.get('C'),clock=metadata[(rn,'A')]))
        for matchup,rows in groups.items():
            if len(rows)!=10 or len({(r['event_id'],r['clock']['raw_value'],r['clock']['type']) for r in rows})!=1:
                raise ValueError('ROSTER_CLOCK_IDENTITY_CONFLICT')
        parts=['xl/workbook.xml','xl/styles.xml',path]
        return groups,dict(worksheet_part=path,workbook_date1904=False,workbookPr_present=pr is not None,
            member_sha256={n:digest(z.read(n)) for n in parts},
            clock_cell_types=dict(Counter(r['clock']['type'] for rs in groups.values() for r in rs)),
            clock_number_format_ids=dict(Counter(str(r['clock']['number_format_id']) for rs in groups.values() for r in rs)))


def audit(source_dir):
    root=Path(source_dir);raw={}
    for name,sha in PINS.items():
        b=(root/name).read_bytes()
        if digest(b)!=sha: raise ValueError('SOURCE_HASH_MISMATCH: '+name)
        raw[name]=b
    with zipfile.ZipFile(io.BytesIO(raw[ARCHIVE])) as z: b=z.read(MEMBER)
    if digest(b)!=MEMBER_SHA: raise ValueError('SCHEDULE_MEMBER_HASH_MISMATCH')
    schedule_rows=[r for r in csv.DictReader(io.StringIO(b.decode())) if r['week']=='13']
    schedules={r['game_id']:r for r in schedule_rows}
    fs=list(csv.DictReader(io.StringIO(raw[FEATURES].decode())));features={r['EventID']:r for r in fs}
    qs=list(csv.DictReader(io.StringIO(raw[QUOTES].decode())));quotes={q['away']+' @ '+q['home']:q for q in qs}
    if len(features)!=len(fs) or len(schedules)!=len(schedule_rows) or len(quotes)!=len(qs):raise ValueError('DUPLICATE_KEY')
    if len(fs)!=65 or set(features)!=set(schedules) or len(qs)!=50:raise ValueError('SOURCE_COVERAGE_CONFLICT')
    groups,xml=raw_book(raw[BOOK])
    if len(groups)!=69:raise ValueError('ROSTER_COVERAGE_CONFLICT')
    for gid,f in features.items():classify_feature_clock(f['KickoffUTC'],schedules[gid],None)
    records=[];seen_quotes=set()
    for matchup,rs in sorted(groups.items()):
        first=rs[0];gid=first['event_id'];cell=first['clock'];qkey=ALIASES.get(matchup,matchup);q=quotes.get(qkey)
        if q:seen_quotes.add(qkey)
        f=features.get(gid);s=schedules.get(gid)
        record=dict(matchup=matchup,event_id=gid,source_rows=[r['source_row'] for r in rs],
            workbook_clock_cell=cell,quote_board_start=q['kickoff'] if q else None,
            workbook_interpretation='NO_QUOTE_COMPARISON',serial_as_utc_candidate=None,serial_as_ct_candidate_utc=None,
            schedule_start_date=s['start_date'] if s else None,schedule_start_time_tbd=s['start_time_tbd'] if s else None,
            feature_KickoffUTC=f['KickoffUTC'] if f else None,feature_schedule_exact_string_match=f['KickoffUTC']==s['start_date'] if f else None,
            feature_quote_classification=classify_feature_clock(f['KickoffUTC'],s,q['kickoff'] if q else None) if f else 'NO_FEATURE_OR_ARCHIVED_PROVIDER_ID',
            quote_as_of_utc=None,feature_observation_cutoff_utc=None,independent_timing_ready=False,wager_authorized=False)
        if q:
            if cell['type']!='n' or cell['number_format_id']!=0:raise ValueError('UNEXPECTED_QUOTED_CLOCK_CELL_TYPE_STYLE')
            naive=serial_naive(cell['raw_value']);as_utc=naive.replace(tzinfo=timezone.utc);as_ct=naive.replace(tzinfo=ZoneInfo('America/Chicago')).astimezone(timezone.utc)
            record.update(serial_as_utc_candidate=as_utc.isoformat(),serial_as_ct_candidate_utc=as_ct.isoformat(),
                serial_utc_minus_board_seconds=(as_utc-utc(q['kickoff'])).total_seconds(),
                serial_ct_minus_board_seconds=(as_ct-utc(q['kickoff'])).total_seconds(),
                workbook_interpretation='SERIAL_MATCHES_BOARD_UTC_NUMERIC_VALUE_HEADER_CT_AMBIGUOUS')
            if as_utc!=utc(q['kickoff']):raise ValueError('SERIAL_UTC_BOARD_CONFLICT')
        records.append(record)
    if seen_quotes!=set(quotes):raise ValueError('UNMATCHED_QUOTE')
    return dict(research_state='DESCRIPTIVE_CLOCK_LINEAGE_NOT_OBSERVATION_TIMING',source_sha256=PINS,
        schedule_member=MEMBER,schedule_member_sha256=MEMBER_SHA,xml=xml,
        counts=dict(roster_games=len(records),roster_model_side_rows=sum(len(rs) for rs in groups.values()),
            features_exact_schedule_strings=65,feature_games=65,quoted_games=50,missing_quote_games=19,
            serial_as_utc_matches=50,serial_as_ct_six_hour_conflicts=sum(r.get('serial_ct_minus_board_seconds')==21600 for r in records),
            quoted_feature_classes=dict(Counter(r['feature_quote_classification'] for r in records if r['quote_board_start'])),
            all_feature_schedule_tbd=dict(Counter(r['start_time_tbd'] for r in schedule_rows)),independent_timing_ready_games=0),
        records=records,model_authority_changed=False,outcomes_joined=0,actual_cash_pnl=None,modeldata_import_receipt=None)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source-dir',required=True);p.add_argument('--out',required=True)
    args=p.parse_args();r=audit(args.source_dir)
    with Path(args.out).open('x') as f:f.write(json.dumps(r,indent=2,sort_keys=True,allow_nan=False)+'\n')
