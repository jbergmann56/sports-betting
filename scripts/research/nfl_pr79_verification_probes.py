"""Independent read-only PR79 reproduction probes. Import run_checks from an isolated
checkout of the implementation head with this research script available.
No account data, database writes, scoring, or network operations.

The source-excerpt execution receipt is separate. This callable has not been
executed as a full-package test in the review environment.
"""
from __future__ import annotations
import csv
import json
from datetime import datetime, timezone
from pathlib import Path

def run_checks(repo_root: Path) -> dict:
    from gambling.pipeline.nfl_semantic import compare_semantic
    from gambling.accounts.sheet_links import _chronology, expectation
    from gambling.accounts.weekly_report import _segment_rows
    from gambling.modeldata.nfl_exchange import guard
    fixture = Path(repo_root) / "tests/fixtures/betsheets/NFL_20261110_072712CST_betsheet.csv"
    with fixture.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    i = next(i for i, r in enumerate(rows) if r["model_status"] == "CONDITIONAL_SCORED"
             and r["ev"] and float(r["ev"]) > 0)
    r = rows[i]
    changes = dict(p_win_given_decisive=str(float(r["p_win_given_decisive"]) + .01),
                   probability_basis="UNCONDITIONAL", push_probability_status="ZERO_BY_LINE",
                   release_wager_authorized="False", release_role="CHALLENGER",
                   action_class=r["action_class"] + "_X", status=r["status"] + "_X",
                   ev_basis=r["ev_basis"] + "_X", adjusted_kelly="0.01",
                   american_odds=str(float(r["american_odds"]) - 5),
                   line=str(float(r["line"]) + .5), p_push="0.01", ev=str(float(r["ev"]) + .01))
    mutations = {}
    for k, v in changes.items():
        fresh = list(rows)
        fresh[i] = dict(r, **{k: v})
        result = compare_semantic(rows, fresh)
        mutations[k] = result["mismatches"] == {k: 1} and result["status"] == "DIFFERENT"
    def sem(a, b):
        return compare_semantic(a, b)["status"]
    missing = dict(r)
    missing.pop("p_win")
    q = dict(quote_as_of_utc="2026-12-14T16:00:00Z", _started="2026-12-14T17:00:00Z",
             score_as_of_utc="", start_time_utc="2026-12-14T18:00:00Z")
    dt = lambda h, m: datetime(2026, 12, 14, h, m, tzinfo=timezone.utc)
    base = dict(sport="NFL", release_id="R", market="Spread", segment="A",
                attribution_class="SHEET_SIGNAL_EXACT", reason_code="SIGNAL_EXACT",
                ticket_status="SETTLED", settled_utc="2026-12-10T03:00:00+00:00",
                risk_cents=10000, p_push_scored=0.0)
    covered = dict(base, bovada_reference="SYNTHETIC_A", net_pnl_cents=9091,
                   result="WIN", p_win_scored=.55, ev_placed=.05)
    uncovered = dict(base, bovada_reference="SYNTHETIC_B", net_pnl_cents=-10000,
                     result="LOSS", p_win_scored=None, ev_placed=None,
                     p_win_decisive_scored=.55)
    from datetime import date
    [cohort] = _segment_rows([covered, uncovered, dict(covered)], (date(2026,12,7), date(2026,12,13)))
    return {
        "mutations": mutations, "fixture_rows": len(rows),
        "semantic": {
            "same_nan": sem([dict(r, ev="nan")], [dict(r, ev="nan")]),
            "same_inf": sem([dict(r, ev="inf")], [dict(r, ev="inf")]),
            "numeric_identity_change": sem([dict(r,event_id="001")],[dict(r,event_id="1")]),
            "blank_keys": sem([{}],[{}]), "empty": sem([],[]),
            "missing_blank_field": sem([r],[missing]),
            "model_signal_float_noise": sem([r],[dict(r,model_signal=str(float(r["model_signal"])+3.6e-14))]),
            "model_signal_material_difference": sem([r],[dict(r,model_signal=str(float(r["model_signal"])+1e-6))]),
        },
        "chronology": {"missing_score": _chronology(q, dt(17,30)),
                       "after_kickoff": _chronology(dict(q,score_as_of_utc="2026-12-14T18:15:00Z"),dt(18,30))},
        "expectation": {
            "conditional": expectation({"p_win_given_decisive":".55","probability_basis":"CONDITIONAL_DECISIVE"},"ORIGINAL_MODEL","NFL","Spread",-110),
            "unknown_push": expectation({"p_win":".55"},"ORIGINAL_MODEL","NFL","Spread",-110),
            "bad_simplex": expectation({"p_win":".9","p_push":".9"},"ORIGINAL_MODEL","NFL","Spread",-110),
            "wrong_basis": expectation({"p_win":".55","p_push":"0","probability_basis":"CONDITIONAL_DECISIVE"},"ORIGINAL_MODEL","NFL","Spread",-110),
            "moneyline": expectation({"p_win":".55","p_push":"0"},"ORIGINAL_MODEL","NFL","Moneyline",-110),
        },
        "g1": {k:cohort[k] for k in ("to_date_bets","to_date_pnl_usd","to_date_expected_pnl_usd","to_date_prob_pnl_usd","to_date_residual_pnl_usd","to_date_uncovered_pnl_usd")},
        "privacy_guard": {
            "positive_control":guard({"inputs/board.json":b'{"accounts":{"stake":123}}'}),
            "raw_text":guard({"inputs/board_raw.md":b"PRIVATE TEST: account balance 123; ticket SYNTHETIC"}),
            "nested_string":guard({"inputs/board.json":b'{"note":"account balance 123; ticket SYNTHETIC"}'}),
            "private_path":guard({"manifest_model_only.json":json.dumps({"run_dir":r"D:\Synthetic\private\work"}).encode()}),
            "authority_substring_bypass":guard({"inputs/board.json":b'{"wager_authorized_account_balance":123}'}),
        },
    }
