"""Explicit file-based NFL V1 application command; no database or live activation."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


def _positive_timeout(value):
    n = int(value)
    if n < 1:
        raise argparse.ArgumentTypeError('timeout must be positive')
    return n


def _run(*args, **kwargs):
    from gambling.betsheets.nfl.daily_v1 import run_daily_v1
    return run_daily_v1(*args, **kwargs)


def cmd_nfl_daily(args, paths=None):
    """Return 0 for completed replay, 2 for audit-only gate rejection, 1 for failure."""
    try:
        result = _run(args.archive, args.capture, args.history, args.reference,
                      args.season, args.week, args.cutoff, args.output,
                      previous=args.previous, final_observations=args.final_observations,
                      nfelo=args.nfelo, research_replay=args.research_replay,
                      timeout=args.timeout)
        scoring = result['scoring']
        presentation = result['presentation']
        status = scoring['status']
        expected = {'EXTERNAL_REPLAY_NOT_CERTIFIED': ('RESEARCH_REPLAY', 0),
                    'BLOCKED_NO_SCORING': ('AUDIT_ONLY', 2)}
        if status not in expected or presentation['mode'] != expected[status][0]:
            raise ValueError('Unexpected scoring/presentation status')
        if any(r.get('production_authority') is not False or
               r.get('wagering_authorized') is not False for r in (scoring, presentation)):
            raise ValueError('Unexpected authority in daily workflow result')
        print(json.dumps(result, indent=2, default=str))
        return expected[status][1]
    except (OSError, ValueError, RuntimeError, KeyError, ImportError, subprocess.SubprocessError) as exc:
        print(json.dumps({'status': 'FAILED', 'error': str(exc),
                          'output': str(args.output), 'production_authority': False,
                          'wagering_authorized': False}), file=sys.stderr)
        return 1


def register_nfl_daily(commands):
    p = commands.add_parser('nfl-daily', help='Run file-based NFL V1 research replay or strict audit (no live authorization)')
    for name in ('archive', 'capture', 'history', 'reference', 'output'):
        p.add_argument('--' + name, type=Path, required=True)
    p.add_argument('--season', type=int, required=True, choices=[2026])
    p.add_argument('--week', type=int, required=True, choices=range(8, 19))
    p.add_argument('--cutoff', required=True, help='Explicit offset-aware run cutoff')
    p.add_argument('--final-observations', type=Path)
    p.add_argument('--nfelo', type=Path)
    p.add_argument('--previous', type=Path, help='Earlier scoring run directory, not presentation directory')
    p.add_argument('--timeout', type=_positive_timeout, default=180)
    p.add_argument('--research-replay', action='store_true', help='Explicitly permit documented provenance gaps; no authorization')
    p.set_defaults(handler=cmd_nfl_daily)
    return p
