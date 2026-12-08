"""Audit-only manual NFL board preflight. Never invokes scoring or certifies receipts."""
import argparse
import hashlib
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
try:
    from .manual_v1 import normalize, read
except ImportError:
    from manual_v1 import normalize, read

CT = ZoneInfo('America/Chicago')
ET = ZoneInfo('America/New_York')


def timestamp(s):
    t = datetime.fromisoformat(s.replace('Z', '+00:00'))
    if t.tzinfo is None:
        raise ValueError('Offset-aware timestamp required')
    return t


def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def preflight(text, history, reference, inventory, *, slate_date, cutoff, paste_received):
    now, receipt = timestamp(cutoff), timestamp(paste_received)
    if receipt > now:
        raise ValueError('Paste receipt after audit cutoff')
    # Slate date identifies the first game when omitted, not the observation date.
    # Earlier receipts are valid; cutoff and each game's kickoff enforce chronology.
    # Only a known trailing UI footer may be stripped; never discard quote positions.
    lines = text.splitlines()
    while lines and not lines[-1].strip():
        lines.pop()
    footer = bool(lines and lines[-1].strip() == 'American Odds')
    if footer:
        lines.pop()
    clean = '\n'.join(lines)
    rows, norm = normalize(clean, history, reference, 2026, slate_date)
    def season_index(records):
        eligible = [r for r in records if r['season']=='2026' and r['game_type']=='REG']
        result = {r['game_id']:r for r in eligible}
        if len(result) != len(eligible):
            raise ValueError('Duplicate season identity')
        return result
    expected, actual = season_index(inventory), season_index(history)
    if not expected:
        raise ValueError('Empty schedule inventory')
    if set(expected) != set(actual):
        raise ValueError('Season inventory mismatch: missing=%s extra=%s' % (sorted(set(expected)-set(actual)),sorted(set(actual)-set(expected))))
    for k, r in actual.items():
        if any(r[f]!=expected[k][f] for f in ('week','away_team','home_team')):
            raise ValueError('Schedule identity changed: '+k)
    refs = {r['game_id']:r for r in reference}
    games = defaultdict(list)
    for q in rows:
        games[q['game_key']].append(q)
    out=[]
    for k, qs in games.items():
        flags=list(norm['blocked_games'].get(k, []))
        if k not in actual:
            if not flags:
                flags.append('UNRESOLVED_SCHEDULE_MATCH')
            out.append(dict(game_key=k,week=None,tip_ct=None,contracts=len(qs),status='BLOCKED',blockers=flags,missing_prior_finals=[],unreconciled_prior_finals=[],unverified_or_future_prior_kickoffs=[]))
            continue
        week = int(actual[k]['week'])
        tip = datetime.strptime(qs[0]['tip_ct'],'%Y-%m-%d %H:%M CT').replace(tzinfo=CT)
        if not 8 <= week <= 18:
            flags.append('UNSUPPORTED_WEEK')
        if now >= tip:
            flags.append('AT_OR_AFTER_SCHEDULED_KICKOFF')
        if actual[k]['away_score'] or actual[k]['home_score']:
            flags.append('TARGET_RESULT_ALREADY_PRESENT')
        missing, conflicts, future = [], [], []
        for gid,r in actual.items():
            if int(r['week']) >= week:
                continue
            ref = refs.get(gid,{})
            if not r['away_score'] or not r['home_score']:
                missing.append(gid)
            elif ref.get('final_value_independently_verified','').lower()!='true' or any(not ref.get(f) or float(ref[f])!=float(r[f]) for f in ('away_score','home_score')):
                conflicts.append(gid)
            elif ref.get('kickoff_independently_verified','').lower()!='true' or datetime.fromisoformat(ref['gameday']+'T'+ref['gametime_et']).replace(tzinfo=ET)>=now:
                future.append(gid)
        if missing:flags.append('MISSING_PRIOR_FINALS')
        if conflicts:flags.append('PRIOR_FINAL_NOT_RECONCILED')
        if future:flags.append('PRIOR_KICKOFF_NOT_VERIFIED_OR_AFTER_CUTOFF')
        out.append(dict(game_key=k,week=week,tip_ct=qs[0]['tip_ct'],contracts=len(qs),status='BLOCKED' if flags else 'RESEARCH_GATE_CANDIDATE_ONLY',blockers=flags,missing_prior_finals=missing,unreconciled_prior_finals=conflicts,unverified_or_future_prior_kickoffs=future))
    return dict(status='AUDIT_ONLY_NO_SCORING',cutoff=cutoff,paste_received=paste_received,paste_receipt_basis='CALLER_SUPPLIED_CONTEXT_NOT_BOOKMAKER_RECEIPT',paste_age_seconds=(now-receipt).total_seconds(),raw_paste_sha256=hashlib.sha256(text.encode()).hexdigest(),normalized_paste_sha256=norm['paste_sha256'],known_footer_removed=footer,inventory_games=len(expected),games=out,contracts=len(rows),candidate_games=sum(r['status']=='RESEARCH_GATE_CANDIDATE_ONLY' for r in out),blocked_games=sum(r['status']=='BLOCKED' for r in out),production_authority=False,wagering_authorized=False,availability_certified=False,odds_freshness_certified=False)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('history','reference','inventory','paste','output'):
        p.add_argument('--'+name,type=Path,required=True)
    for name in ('slate-date','cutoff','paste-received'):
        p.add_argument('--'+name,required=True)
    a=p.parse_args()
    report=preflight(a.paste.read_text(),read(a.history),read(a.reference),read(a.inventory),slate_date=a.slate_date,cutoff=a.cutoff,paste_received=a.paste_received)
    report['input_hashes']={k:digest(getattr(a,k)) for k in ('history','reference','inventory','paste')}
    with a.output.open('x') as f:
        json.dump(report,f,indent=2)
        f.write('\n')
    print(json.dumps({k:v for k,v in report.items() if k!='games'},indent=2))


if __name__=='__main__':
    main()

