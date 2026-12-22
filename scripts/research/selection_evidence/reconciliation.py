"""Independent research checks on frozen rows, receipts and reconciled cash.
Pure functions. No wagering, mutable state, network or database writes.
"""
import csv
import hashlib
import io
import json
import math
from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from zoneinfo import ZoneInfo

NO_LINE = {'Moneyline', 'Grand Salami Side'}
PROOF = {'intact': 0, 'dated export': 1, 'late seal': 2, 'DB only': 3}
FIRST = {'Day-0 Champion', 'V4', 'NBA_R4_V27_20261030', 'NFL_REV2_CAL_SLATE_20261208'}
SECOND = {'V5', 'NBA_R3_20261029', 'NFL_CHAMPION_REPLAY_FIXED_INPUT_RESEARCH_V1'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(value):
    if not isinstance(value, bytes):
        value = json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    return hashlib.sha256(value).hexdigest()


def time_key(s):
    """Order offset-aware ISO values to nanoseconds, including Bovada's 9 digits."""
    dt = datetime.fromisoformat(s)
    require(dt.tzinfo is not None, 'Missing UTC offset')
    tail = s[19:].split('Z')[0].split('+')[0].split('-')[0]
    require(not tail or (tail.startswith('.') and tail[1:].isdigit() and len(tail) <= 10),
            'Invalid fractional timestamp')
    return dt.astimezone(timezone.utc).replace(microsecond=0), int(tail[1:].ljust(9, '0'))


def day(s):
    return time_key(s)[0].astimezone(ZoneInfo('America/Chicago')).date().isoformat()


def number(x):
    if x in ('', None, 'UNAVAILABLE'):
        return None
    y = float(x)
    require(math.isfinite(y), 'Nonfinite value')
    return y


def profit(o):
    require(o is not None and math.isfinite(o) and abs(o) >= 100, 'Invalid odds')
    return o / 100 if o > 0 else -100 / o


def contract(r):
    require(all(r.get(k) for k in ('sport', 'date', 'game', 'market', 'side')), 'Missing key')
    line = r['line']
    require((line is None) == (r['market'] in NO_LINE), 'Missing or unexpected line')
    return (r['sport'], r['date'], r['game'], r['market'], r['side'],
            None if line is None else Decimal(str(line)))


def freeze(row):
    r = dict(row)
    contract(r)
    time_key(r['known_by'])
    require(r['proof'] in {*PROOF, 'reconstructed'}, 'Unknown evidence type')
    require(r['model'] and r['source'] and r['role'], 'Missing identity')
    if r['proof'] == 'intact':
        require(all(r.get(k) for k in ('run_id', 'seal_sha256', 'quote_id', 'source_event',
                                        'quote', 'score', 'start')), 'Incomplete sealed row')
        require(r.get('seal_time') and r.get('ordered_seal') is
                (time_key(r['score']) <= time_key(r['seal_time'])) and
                time_key(r['known_by']) == max(time_key(r['score']), time_key(r['seal_time'])),
                'Inconsistent seal evidence')
        require(time_key(r['quote']) <= time_key(r['score']) <= time_key(r['known_by']),
                'Invalid quote, score or seal order')
    p, h = r['p_input'], r['p_push']
    w = loss = ev = None
    if p is not None and h is not None:
        require(0 <= p <= 1 and 0 <= h < 1, 'Invalid probabilities')
        require(r['basis'] in ('conditional', 'unconditional'), 'Unknown basis')
        w = p * (1 - h) if r['basis'] == 'conditional' else p
        loss = 1 - w - h
        require(loss >= -1e-10, 'Invalid mass')
        ev = w * profit(r['quoted_odds']) - loss
        for value, field in [(loss, 'reported_loss'), (ev, 'stored_ev')]:
            if r.get(field) is not None:
                require(abs(value - r[field]) < 1e-8, 'Inconsistent ' + field)
    r.update(p_win=w, p_loss=loss, quote_ev=ev)
    r['forecast_id'] = digest(r)
    return r


def native_rows(seal_bytes, sheet_bytes, *, pinned_hash, normalize=lambda x: x):
    """Verify a native sheet against an independently retained archive digest."""
    seal = json.loads(seal_bytes)
    require(digest(seal_bytes) == pinned_hash, 'Archive changed')
    match = [f for f in seal['files'] if f['path'] == 'betsheet_v1.csv']
    require(len(match) == 1 and match[0]['sha256'] == digest(sheet_bytes)
            and match[0]['bytes'] == len(sheet_bytes), 'Sheet changed')
    rows = []
    for i, x in enumerate(csv.DictReader(io.StringIO(sheet_bytes.decode('utf-8-sig'))), 1):
        require(x['bookmaker'].lower() == 'bovada', 'Unexpected bookmaker')
        for prefix in ('', 'research_'):
            if prefix and not x.get('research_p_win'):
                continue
            def val(key):
                return number(x.get(prefix + key))
            r = dict(sport=x['sport'], date=day(x['start_time_utc']), start=x['start_time_utc'],
                     game=normalize(x['away'] + ' @ ' + x['home']), market=x['market'],
                     side=x['side'], line=number(x['line']), quoted_odds=number(x['american_odds']),
                     model=x['model_release_id'] + (' broad V3' if prefix else ''),
                     release_id=x['research_release_id'] if prefix else x['model_release_id'],
                     role='Research' if prefix else x['release_role'],
                     tier=x.get('research_tier' if prefix else 'original_tier', ''),
                     p_input=val('p_win'), p_push=val('p_push'), reported_loss=val('p_loss'),
                     stored_ev=val('ev'), stored_full=val('full_kelly'),
                     stored_adjusted=None if prefix else val('adjusted_kelly'),
                     basis='unconditional', source=x['run_id'], run_id=x['run_id'], row=i,
                     known_by=max(seal['sealed_utc'], x['score_as_of_utc'], key=time_key),
                     seal_time=seal['sealed_utc'], proof='intact', seal_sha256=pinned_hash,
                     ordered_seal=time_key(x['score_as_of_utc']) <= time_key(seal['sealed_utc']),
                     version=x.get('research_release_id' if prefix else 'probability_basis'),
                     status='RESEARCH' if prefix else x['status'], source_event=x['event_id'],
                     quote=x['quote_as_of_utc'], quote_id=x['quote_id'], score=x['score_as_of_utc'],
                     authorized=False if prefix else x['release_wager_authorized'].lower() == 'true',
                     action='RESEARCH' if prefix else x['action_class'], quote_status=x['quote_status'],
                     method='' if prefix else x.get('adjusted_kelly_method',''),
                     adjusted_null='' if prefix else x.get('adjusted_kelly_null_reason',''),
                     certification='' if prefix else x['adjusted_kelly_certification'],
                     exposure_status='' if prefix else x.get('adjusted_kelly_exposure_status', ''))
            r['segment'] = r['tier'] or 'Unassigned'
            rows.append(freeze(r))
    return rows


def unique_cash(records):
    """Identical copies collapse. Conflicts require a reconciled replacement snapshot."""
    by_ticket, transactions = {}, {}
    for t in records:
        k = t['ticket']
        require(k and t['event_id'] and type(t['stake_cents']) is int and t['stake_cents'] > 0,
                'Missing receipt identity or risk')
        contract(t)
        profit(t['odds'])
        require(day(t['start']) == t['date'], 'Event date mismatch')
        result, net = t['result'], t['net_cents']
        if result == 'Open':
            require(net is None and not t.get('settled'), 'Open ticket with settlement')
        else:
            tx = t['transaction_id']
            require(tx and transactions.setdefault(tx, k) == k, 'Settlement reused')
            require(time_key(t['settled']) >= time_key(t['placed']), 'Settlement before placement')
            require(type(net) is int and ((result in ('Push', 'Void') and net == 0) or
                    (result == 'Win' and net > 0) or (result == 'Loss' and net < 0)), 'Invalid settlement')
        old = by_ticket.get(k)
        if old:
            keys = ('sport','event_id','game','market','side','line','start','placed','odds','stake_cents')
            require(all(old[f] == t[f] for f in keys), 'Ticket conflict')
            if result == 'Open':
                continue
            require(old['result'] == 'Open' or old == t, 'Conflicting settlements')
        by_ticket[k] = t
    return sorted(by_ticket.values(), key=lambda t: (time_key(t['placed']), t['ticket']))


def compare(t, r):
    changed = t['odds'] != r['quoted_odds']
    b = profit(t['odds'])
    ev = r['p_win'] * b - r['p_loss']
    adj = r['stored_adjusted']
    state = ('unavailable' if adj is None else 'zero' if adj == 0 else
             'shadow' if 'SHADOW' in (r.get('certification','') + r.get('method','')).upper() else 'recorded')
    fields = ('forecast_id','model','release_id','role','source','row','run_id','proof','tier','segment',
              'known_by','ordered_seal','seal_time','quote_id','quote','score','authorized','action','status','quoted_odds',
              'p_win','p_push','p_loss','quote_ev','stored_full','stored_adjusted','method','adjusted_null','certification','exposure_status')
    return dict({k:r.get(k) for k in fields}, ticket=t['ticket'], odds=t['odds'], line=t['line'],
                ticket_ev=ev, ticket_full_diagnostic=max(0, ev / (b * (1 - r['p_push']))),
                odds_changed=changed, sizing_state=state, sizing_stale=changed and adj is not None,
                crossing='lost' if r['quote_ev'] > 0 >= ev else 'gained' if ev > 0 >= r['quote_ev'] else '')


def eligible(r, t):
    placed = time_key(t['placed'])
    return (r['proof'] in PROOF and time_key(r['known_by']) <= placed < time_key(t['start'])
            and (not r.get('start') or placed < time_key(r['start']))
            and (not r.get('quote') or time_key(r['quote']) <= time_key(r['known_by']))
            and not t.get('is_live'))


def reference_rank(r):
    m = r['model']
    return PROOF[r['proof']], 0 if m in FIRST else 1 if m in SECOND else 2, m


def decision(r, *, mode, at, exposure_cents, exposure_asof, exposure_hash, nonce):
    """Content to freeze before placement. Its ID excludes subsequent ticket information."""
    require(mode in ('paper', 'selected') and nonce, 'Invalid decision identity')
    require(r['proof'] == 'intact' and r.get('release_id') and r['ordered_seal'] and r['p_win'] is not None
            and r['quote_status'] == 'OFFERED_PREGAME' and type(r.get('authorized')) is bool, 'No verified pregame forecast')
    require(time_key(r['known_by']) <= time_key(at) < time_key(r['start']), 'Decision time')
    if exposure_cents is None:
        require(not exposure_hash and not exposure_asof, 'Incomplete exposure')
    else:
        require(type(exposure_cents) is int and exposure_cents >= 0 and exposure_hash
                and len(exposure_hash) == 64 and all(c in '0123456789abcdef' for c in exposure_hash)
                and time_key(exposure_asof) <= time_key(at), 'Exposure snapshot')
    return dict(mode=mode, at=at, nonce=nonce, forecast_id=r['forecast_id'], role=r['role'],
                release=r['release_id'], authorized=r['authorized'], action=r['action'],
                exposure_cents=exposure_cents, exposure_asof=exposure_asof, exposure_hash=exposure_hash)


def reconcile(forecasts, receipts, decisions=(), anchors=None, bindings=()):
    """anchors maps decision digest to independent retention UTC. Bindings are explicit
    (ticket, decision digest) pairs from receipts. Never infer selection by ranking.
    """
    anchors = anchors or {}
    index, by_id, identities = defaultdict(list), {}, {}
    for r in forecasts:
        fid = r['forecast_id']
        require(digest({k:v for k,v in r.items() if k != 'forecast_id'}) == fid, 'Changed forecast')
        if fid in by_id:
            continue
        identity = (r['sport'], r['source'], r['model'], r['row'])
        require(identities.setdefault(identity, fid) == fid, 'Revised run row')
        by_id[fid] = r
        index[contract(r)[:-1]].append(r)
    tickets = {t['ticket']:t for t in unique_cash(receipts)}
    selections, assigned, log = {}, set(), {}
    for d in decisions:
        key = digest(d)
        require(key in anchors and d['forecast_id'] in by_id, 'Missing independent receipt or forecast')
        r = by_id[d['forecast_id']]
        args = {k:d[k] for k in ('mode','at','nonce','exposure_cents','exposure_asof','exposure_hash')}
        require(decision(r, **args) == d, 'Altered decision')
        require(time_key(d['at']) <= time_key(anchors[key]) < time_key(r['start']), 'Invalid anchor')
        log[key] = d
    for ticket, key in set(bindings):
        require(ticket in tickets and key in log and ticket not in selections and key not in assigned,
                'Ambiguous binding')
        t, d = tickets[ticket], log[key]
        r = by_id[d['forecast_id']]
        require(d['mode'] == 'selected' and time_key(anchors[key]) < time_key(t['placed']),
                'Paper or late decision')
        require(eligible(r,t) and contract(r) == contract(t) and r['source_event'] == t['event_id'],
                'Decision contract mismatch')
        selections[ticket] = (key,d,r)
        assigned.add(key)
    ledger, comparisons, selected = [], [], []
    for ticket,t in tickets.items():
        board = [r for r in index[contract(t)[:-1]]
                 if not r.get('source_event') or r['source_event'] == t['event_id']]
        exact = [r for r in board if contract(t) == contract(r)]
        valid = [r for r in exact if eligible(r,t)]
        groups = defaultdict(list)
        for r in valid:
            groups[r['model']].append(r)
        candidates, ambiguous = [], []
        for model, group in sorted(groups.items()):
            latest = max(time_key(r['known_by']) for r in group)
            last = [r for r in group if time_key(r['known_by']) == latest]
            if len(last) > 1:
                ambiguous.append(model)
            elif last[0]['p_win'] is not None:
                candidates.append(last[0])
        ref = min(candidates, key=reference_rank, default=None)
        if t.get('is_live') or time_key(t['placed']) >= time_key(t['start']):
            reason = 'At or after recorded start'
        elif ref:
            reason = ref['proof']
        elif ambiguous:
            reason = 'Ambiguous forecasts'
        elif any(r.get('version') == 'CONDITIONAL_DECISIVE' for r in valid):
            reason = 'Push probability unknown'
        elif valid:
            reason = 'No numeric probability'
        elif exact:
            reason = 'No prebet timestamp'
        elif board:
            reason = 'Different line'
        else:
            reason = 'Missing slate or market'
        comparisons.extend(dict(compare(t, r), reference=r is ref) for r in candidates)
        row = dict(t, attribution='NO_VERIFIED_DECISION', classification=reason, model_count=len(candidates), ambiguous='|'.join(ambiguous),
                   dollar_control=t['stake_cents'] == 100, selected_decision=None, chosen_forecast=None)
        if ref:
            info = compare(t, ref)
            row.update(info, expected_usd=t['stake_cents'] * info['ticket_ev'] / 100,
                       ordered_proof=ref['proof']=='intact' and ref['ordered_seal'])
        if ticket in selections:
            key,d,r = selections[ticket]
            row.update(attribution='EXPLICIT_SELECTION', selected_decision=key, chosen_forecast=r['forecast_id'])
            selected.append(dict(compare(t,r), **{'decision_id':key, 'decision_at':d['at'],
                                 'retained_at':anchors[key], 'exposure_cents':d['exposure_cents'],
                                 'exposure_hash':d['exposure_hash']}))
        ledger.append(row)
    return ledger, comparisons, selected


def account_row(x, normalize=lambda x:x):
    """Read a single reconciled sportsbook_wagers row. Exclude retrospective model fields."""
    require(x['bet_description']=='Single', 'Unsupported receipt type')
    require((x['status'], x['result']) in {('Void','Push'),('Void','Void'),('Settled','Win'),
            ('Settled','Loss'),('Settled','Push'),('Open','Open')}, 'Invalid account status')
    market = x['market']
    line = None if market in NO_LINE else number(x['selection'].split()[-1])
    return dict(ticket=x['wager_id'], transaction_id=x['source_transaction_id'], sport=x['sport'],
                event_id=x['event_id'], game=normalize(x['matchup']), date=day(x['game_start_utc']),
                market=market, side=x['direction'], line=line, selection=x['selection'],
                odds=number(x['odds_american']), placed=x['placed_at_utc'], start=x['game_start_utc'],
                stake_cents=x['stake_cents'], net_cents=x['net_pnl_cents'], result=x['result'],
                settled=x['settled_at_utc'], status=x['status'])


def audit_snapshot(sheets, accounts, decisions=(), anchors=None, bindings=(), normalize=lambda x:x):
    """Evaluate a snapshot. sheets contains (archive bytes, CSV bytes, retained digest).
    accounts contains reconciled sportsbook_wagers records. A rejected evidence batch
    cannot erase actual cash or silently establish a decision.
    """
    receipts = [account_row(x, normalize) for x in accounts]
    unique = unique_cash(receipts)
    forecasts, errors = [], []
    for manifest, csv_bytes, pin in sheets:
        try:
            forecasts.extend(native_rows(manifest, csv_bytes, pinned_hash=pin, normalize=normalize))
        except (ValueError, KeyError, TypeError, csv.Error) as exc:
            errors.append({'seal':digest(manifest), 'reason':str(exc)})
    if errors:
        forecasts = []
    try:
        cash, links, choices = reconcile(forecasts, unique, decisions, anchors, bindings)
    except (KeyError, ValueError, TypeError) as exc:
        errors.append({'reason':str(exc)})
        cash, links, choices = reconcile([], unique)
    if errors:
        for t in cash:
            t['classification'] = 'Evidence quarantined'
    return dict(tickets=cash, comparisons=links, selections=choices, errors=errors,
                input_rows=len(receipts), unique_tickets=len(unique),
                settled_net_cents=sum(t['net_cents'] for t in unique if t['result']!='Open'),
                open_risk_cents=sum(t['stake_cents'] for t in unique if t['result']=='Open'))
