"""New synthetic raw-source -> locked-admission -> final/metric interface controls."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import json
import math

import nba_prospective_admission as a
import nba_prospective_evaluation as e
import nba_verified_admission_flow as flow
from test_nba_mixed_reference_flow import fixture, invoke, replace_history
from test_nba_history_availability_report import encode

def run_tests(references):
    passed = []
    def check(name, condition):
        if not condition:
            raise AssertionError(name)
        passed.append(name)
    def rejects(name, action, fragment):
        try:
            action()
        except ValueError as error:
            check(name, fragment in str(error))
        else:
            raise AssertionError(name + " accepted")
    reference_before = {k: hashlib.sha256(v).hexdigest() for k, v in references.items()}
    with TemporaryDirectory(prefix="nba-evaluation-bridge-") as directory:
        raw = fixture(directory, references)
        out, connections = invoke(raw, references)
        candidate = out["private_admitted_candidates"][0]
        bundle, receipts = out["private_bundle"], out["private_receipts"]
        final = dict(slate_date=candidate["slate_date"], away=candidate["away"],
                     home=candidate["home"], physical_id=candidate["physical_id"],
                     status="FINAL", home_score=105, away_score=100,
                     source_sha256=hashlib.sha256(b"fictional official final 105-100").hexdigest(),
                     accessed_at="2026-12-30T06:00:00Z")
        before = deepcopy((raw, out, final, references))
        def evaluate(finals=None, source=None, locked=None, receipt=None, at="2026-12-30T06:01:00Z", final_window=False):
            return e.evaluate(bundle if locked is None else locked,
                              out["private_admitted_candidates"] if source is None else source,
                              [final] if finals is None else finals,
                              receipts if receipt is None else receipt, at, final_window=final_window)
        verification = next(iter(out["private_verifications"].values()))
        proof = json.loads(verification["private_proof_bytes"]["history_availability"])
        check("raw_three_route_six_report_flow", len(connections) == 5
              and len(verification["private_report_bytes"]) == 6
              and len(proof["checked_rows"]) == 21
              and len({r["route"] for r in proof["checked_rows"]}) == 3)
        check("untranslated_candidate_and_lock_wire",
              e.fingerprint(candidate) == bundle["private_decisions"][0]["source_record_sha256"]
              and receipts[0]["decision_sha256"] == e.fingerprint(bundle["private_decisions"][0]))
        check("normalized_predictions_from_raw_frozen_fixture",
              candidate["predictions"] == {
                  "R3": dict(margin=3.7011358534094523,total=212.5638627385207,p_home=0.5868395987348158),
                  "R4": dict(margin=7.4639245499078415,total=212.5638627385207,p_home=0.6822636050010682)})
        pending = evaluate(finals=[])
        check("pending_before_final", pending["summary"]["graded_games"] == 0
              and pending["summary"]["join_statuses"] == {"PENDING_FINAL": 1} and pending["metrics"] is None)
        result = evaluate()
        check("locked_unique_final_join", result["summary"]["locked_admitted"] == 1
              and result["summary"]["graded_games"] == 1 and result["summary"]["ungraded_games"] == 0)
        for label, margin, probability in (
                ("R3", 3.7011358534094523, 0.5868395987348158),
                ("R4", 7.4639245499078415, 0.6822636050010682)):
            expected = dict(margin_mae=abs(margin-5), total_mae=7.5638627385207,
                            total_rmse=7.5638627385207, brier=(1-probability)**2,
                            log_loss=-math.log(probability))
            check("independent_scalar_metric_oracle_" + label,
                  all(math.isclose(result["metrics"][label][k],v,rel_tol=0,abs_tol=1e-12)
                      for k,v in expected.items()))
        check("all_endpoint_deltas_retained", result["metrics"]["delta_R3_minus_R4"]["margin_mae"] < 0
              and result["metrics"]["delta_R3_minus_R4"]["brier"] > 0
              and result["metrics"]["delta_R3_minus_R4"]["log_loss"] > 0
              and result["metrics"]["delta_R3_minus_R4"]["total_mae"] == 0)
        check("fixed_segment_and_calibration_wire",
              result["segments"]["stage"]["BOTH_BELOW_20"]["R3"]["n"] == 1
              and result["segments"]["fatigue"]["UNEQUAL_B2B"]["R3"]["n"] == 1
              and all(sum(x["n"] for x in result["metrics"][label]["calibration"]) == 1 for label in ("R3","R4")))
        duplicate = evaluate(finals=[final,deepcopy(final)])
        check("exact_duplicate_final_counts_once", duplicate["summary"]["graded_games"] == 1
              and duplicate["summary"]["exact_duplicate_final_records"] == 1 and duplicate["metrics"] == result["metrics"])
        same_score = deepcopy(final);same_score["source_sha256"] = "e"*64
        check("independent_same_score_observations_count_once",
              evaluate(finals=[final,same_score])["metrics"] == result["metrics"])
        conflict = deepcopy(final);conflict["home_score"] = 106
        check("conflicting_finals_ungraded", evaluate(finals=[final,conflict])["summary"]["join_statuses"] == {"CONFLICTING_FINAL":1})
        physical = deepcopy(final);physical["physical_id"] = "other-fictional-game"
        check("wrong_physical_final_ungraded", evaluate(finals=[physical])["summary"]["join_statuses"] == {"CONFLICTING_PHYSICAL_ID":1})
        changed = deepcopy(candidate);changed["predictions"]["R3"]["margin"] += 1
        rejects("changed_locked_forecast_rejected",lambda:evaluate(source=[changed]),"selected source changed")
        changed = deepcopy(candidate);changed["audits"]["source_bytes"]["report_sha256"] = "e"*64
        rejects("changed_locked_report_rejected",lambda:evaluate(source=[changed]),"selected source changed")
        changed_receipt = deepcopy(receipts);changed_receipt[0]["decision_sha256"] = "e"*64
        rejects("changed_decision_receipt_rejected",lambda:evaluate(receipt=changed_receipt),"decision lock changed")
        early = deepcopy(final);early["accessed_at"] = receipts[0]["locked_at"]
        rejects("outcome_access_at_lock_rejected",lambda:evaluate(finals=[early]),"outcome access before admission lock")
        rejects("premature_fixed_window_conclusion_rejected",lambda:evaluate(final_window=True),"fixed window has not closed")
        closed = evaluate(at="2027-01-26T12:00:00Z",final_window=True)
        check("single_cluster_no_winner", closed["decision"] == "INSUFFICIENT_CLUSTERS")
        check("no_certification_or_promotion",
              result["decision"] == "DESCRIPTIVE_ONLY"
              and result["uncertainty"]["status"] == "DEFERRED_FIXED_WINDOW_CLOSE"
              and result["untouched_status"] == "NOT_CERTIFIED_BY_EVALUATOR"
              and result["authorization"] == "RESEARCH_ONLY_NO_PROMOTION"
              and result["source_authentication"] == "EXTERNAL_REQUIRED")
        check("inputs_unchanged", (raw,out,final,references) == before)
        # Changed raw input is a new failure case, not a rerun of an old cohort.
        failed = deepcopy(raw);rows=deepcopy(failed["rows"])
        rows[0]["home_score"] = str(int(rows[0]["home_score"])+1)
        replace_history(failed["candidate"],failed["blobs"],failed["copies"],failed["catalog"],encode(rows))
        rejected,_ = invoke(failed,references)
        r = e.evaluate(rejected["private_bundle"],rejected["private_admitted_candidates"],[],
                       rejected["private_receipts"],"2026-12-30T06:01:00Z")
        check("raw_source_failure_stays_rejected_in_evaluator",
              r["summary"]["locked_rejected"] == 1 and r["summary"]["graded_games"] == 0 and r["metrics"] is None)
        rejects("rejected_source_final_forbidden",
                lambda:e.evaluate(rejected["private_bundle"],rejected["private_admitted_candidates"],[final],
                                  rejected["private_receipts"],"2026-12-30T06:01:00Z"),
                "outcome supplied for unadmitted identity")
        check("frozen_reference_bytes_unchanged",
              reference_before == {k:hashlib.sha256(v).hexdigest() for k,v in references.items()})
        return dict(status="PASS",new_bridge_control_groups=len(passed),controls=passed,
                    evidence_class="SYNTHETIC_INTERFACE_VALIDATION_ONLY",
                    fictional_history_rows=21,fictional_source_routes=3,generated_reports=6,
                    fictional_locked_admitted=1,fictional_graded_games=1,
                    fictional_final_scores={"home":105,"away":100},
                    fictional_metrics=result["metrics"],fictional_decision=result["decision"],
                    fictional_closed_decision=closed["decision"],
                    frozen_reference_hashes=reference_before,
                    real_admissions=0,real_evaluations=0,real_target_finals_read=0,certified_untouched=0)
