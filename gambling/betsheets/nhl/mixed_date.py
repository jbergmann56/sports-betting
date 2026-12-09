"""Partition canonical manual NHL boards into independently dated scoring inputs."""
import datetime as dt
import re
from . import pasted_board as pb


def partition(raw):
    """Preserve quote tokens; reject missing dates and orphan/duplicate GS headers.

    The caller must first normalize copied formatting into the existing 15-line
    game blocks and supported 13/17-line Grand Salami headers. No date inference.
    """
    lines = [line.strip() for line in raw.decode('utf-8-sig').splitlines() if line.strip()]
    if lines and lines[-1] == 'American Odds':
        lines.pop()
    games, aggregates, seen = {}, {}, set()
    i = 0
    while i < len(lines):
        if lines[i] in ('Spread','iSpread'):
            candidates = []
            for n in (13,17):
                if i+n <= len(lines):
                    match = re.fullmatch(r'NHL Grand Salami - (\d{2}/\d{2}/\d{2}) - All games must go official time', lines[i+n-1])
                    if match:
                        candidates.append((n,dt.datetime.strptime(match[1],'%m/%d/%y').date()))
            if len(candidates) != 1:
                raise ValueError('invalid Grand Salami header')
            n, day = candidates[0]
            header = lines[i:i+n]
            pb.parse_gs_header(header,day)
            key = day.isoformat()
            if key in aggregates:
                raise ValueError('duplicate Grand Salami date')
            aggregates[key] = header
            i += n
            continue
        block = lines[i:i+15]
        if len(block) != 15:
            raise ValueError('incomplete dated game block')
        key = dt.datetime.strptime(block[0],'%m/%d/%Y').date().isoformat()
        dt.datetime.strptime(block[1],'%I:%M %p')
        if block[12] not in pb.TEAMS or block[13] not in pb.TEAMS or not re.fullmatch(r'\+\s*\d+',block[14]):
            raise ValueError('invalid team or market count in dated block')
        identity = (key,pb.TEAMS[block[12]],pb.TEAMS[block[13]])
        if identity in seen or identity[1] == identity[2]:
            raise ValueError('duplicate or invalid dated matchup')
        seen.add(identity)
        games.setdefault(key,[]).extend(block)
        i += 15
    if not games or set(aggregates)-set(games):
        raise ValueError('missing games for supplied slate date')
    return {day: ('\n'.join(aggregates.get(day,[])+games[day])+'\n').encode('utf-8') for day in sorted(games)}
