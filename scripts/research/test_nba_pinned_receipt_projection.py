"""Query-contract tests use opaque files and mocked connections; no SQLite fixture is written."""
from copy import deepcopy
import hashlib,json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import nba_pinned_receipt_projection as r
import nba_prospective_admission as a
from test_nba_provider_contract_report import fixture

class Cursor:
    def __init__(self,rows):self.rows=rows
    def fetchall(self):return self.rows
class Fake:
    def __init__(self,catalog,after_query=None,fail=False):
        self.catalog=catalog;self.after_query=after_query;self.fail=fail;self.calls=[];self.closed=False
    def execute(self,sql,parameters=()):
        self.calls.append((sql,parameters))
        if sql=="pragma query_only=on":return Cursor([])
        assert sql==r.SQL and parameters[1]=="NBA"
        if self.fail:raise RuntimeError("simulated read error")
        if self.after_query:self.after_query()
        return Cursor(self.catalog.get(parameters,[]))
    def close(self):self.closed=True

def run_tests():
    count=0
    candidate,blobs,projection,versions,_=fixture()
    row=tuple(projection["fields"][k] for k in r.COLUMNS)
    attempt=candidate["provider_attempt_id"]
    with TemporaryDirectory(prefix="nba-research-receipt-") as temp:
        path=Path(temp)/"opaque-snapshot.bin"
        path.write_bytes(b"synthetic opaque byte source, not a SQLite fixture")
        expected=r.file_sha256(path)
        def invoke(rows=(row,),attempt_id=attempt,after=None,fail=False):
            fake=Fake({(attempt,"NBA"):list(rows)},after_query=after,fail=fail)
            with patch.object(r.sqlite3,"connect",return_value=fake) as connect:
                out=r.extract_receipt(path,expected,attempt_id)
                uri=connect.call_args.args[0]
                assert uri.endswith("?mode=ro&immutable=1") and connect.call_args.kwargs=={"uri":True}
            return out,fake
        out,db=invoke()
        assert out==dict(snapshot_sha256=expected,fields=projection["fields"])
        assert db.closed and db.calls[0]==("pragma query_only=on",()) and db.calls[1]==(r.SQL,(attempt,"NBA"));count+=1
        assert len(out["fields"])==10 and set(out["fields"])==set(r.COLUMNS);count+=1
        for rows in ([],[row,row],[row[:-1]]):
            fake=Fake({(attempt,"NBA"):rows})
            with patch.object(r.sqlite3,"connect",return_value=fake):
                try:r.extract_receipt(path,expected,attempt)
                except ValueError:pass
                else:raise AssertionError("bad row cardinality accepted")
            assert fake.closed;count+=1
        wrong=list(row);wrong[0]="other-attempt"
        try:invoke((tuple(wrong),))
        except ValueError:count+=1
        else:raise AssertionError("wrong receipt identity")
        fake=Fake({(attempt,"NFL"):[row]})
        with patch.object(r.sqlite3,"connect",return_value=fake):
            try:r.extract_receipt(path,expected,attempt)
            except ValueError:count+=1
            else:raise AssertionError("other sport accepted")
        injection="x' OR 1=1 --"
        fake=Fake({})
        with patch.object(r.sqlite3,"connect",return_value=fake):
            try:r.extract_receipt(path,expected,injection)
            except ValueError:pass
            else:raise AssertionError("unknown id accepted")
        assert injection not in r.SQL and fake.calls[1][1]==(injection,"NBA");count+=1
        for digest in ("BAD","d"*64):
            with patch.object(r.sqlite3,"connect") as connect:
                try:r.extract_receipt(path,digest,attempt)
                except ValueError:pass
                else:raise AssertionError("bad fingerprint")
                connect.assert_not_called()
            count+=1
        for identity in ("",None," "+attempt):
            with patch.object(r.sqlite3,"connect") as connect:
                try:r.extract_receipt(path,expected,identity)
                except ValueError:pass
                else:raise AssertionError("bad attempt")
                connect.assert_not_called()
            count+=1
        with patch.object(r.sqlite3,"connect") as connect:
            try:r.extract_receipt(Path(temp)/"missing.bin",expected,attempt)
            except ValueError:pass
            else:raise AssertionError("missing snapshot")
            connect.assert_not_called()
        count+=1
        fake=Fake({(attempt,"NBA"):[row]},fail=True)
        with patch.object(r.sqlite3,"connect",return_value=fake):
            try:r.extract_receipt(path,expected,attempt)
            except RuntimeError:pass
            else:raise AssertionError("query error hidden")
        assert fake.closed;count+=1
        fake=Fake({(attempt,"NBA"):[row]},after_query=lambda:path.write_bytes(b"changed opaque fixture"))
        with patch.object(r.sqlite3,"connect",return_value=fake):
            try:r.extract_receipt(path,expected,attempt)
            except ValueError:pass
            else:raise AssertionError("snapshot change accepted")
        assert fake.closed;count+=1
        path.write_bytes(b"synthetic opaque byte source, not a SQLite fixture")
        # Extraction preserves failed/NULL source fields; eligibility remains the provider's job.
        altered=list(row);altered[5]=500;altered[8]=None
        projected,_=invoke((tuple(altered),))
        assert projected["fields"]["http_status"]==500 and projected["fields"]["body_bytes"] is None;count+=1
        cc=deepcopy(candidate);cc["evidence"]["snapshot"]=expected
        fake=Fake({(attempt,"NBA"):[row]})
        before=deepcopy((cc,blobs))
        with patch.object(r.sqlite3,"connect",return_value=fake):
            produced=r.produce_from_snapshot(cc,blobs,path,versions["provider_contracts"])
        assert (cc,blobs)==before and produced["summary"]["contracts_verified"]==6
        assert produced["summary"]["receipt_origin"]=="READ_ONLY_HASH_PINNED_SNAPSHOT";count+=1
        proof=json.loads(produced["private_proof_bytes"]);report=json.loads(produced["private_report_bytes"])
        assert proof["snapshot_receipt_origin"]["fingerprint_before_after"]=="MATCH"
        assert proof["original_archival_provenance_and_clock_authenticity"]=="EXTERNAL_REQUIRED"
        assert hashlib.sha256(produced["private_proof_bytes"]).hexdigest()==report["verification_evidence_sha256"];count+=1
        cc["outcome"]="WIN"
        with patch.object(r.sqlite3,"connect") as connect:
            try:r.produce_from_snapshot(cc,blobs,path,versions["provider_contracts"])
            except ValueError:pass
            else:raise AssertionError("contamination accepted")
            connect.assert_not_called()
        count+=1
        # A wrong receipt row cannot be supplied to the production wrapper.
        fake=Fake({})
        cc=deepcopy(candidate);cc["evidence"]["snapshot"]=expected
        with patch.object(r.sqlite3,"connect",return_value=fake):
            try:r.produce_from_snapshot(cc,blobs,path,versions["provider_contracts"])
            except ValueError:count+=1
            else:raise AssertionError("missing source accepted")
    return dict(check_groups_passed=count,synthetic_snapshots=1,sqlite_fixtures_created=0,metadata_columns=10,
        query_scope="fetch_attempts/NBA/exact_attempt_id",read_only_and_immutable=True,
        snapshot_before_after_check="PASS",provider_wrapper_integration="PASS",real_games=0,target_game_results_read=0)
