"""Verify raw original dataset bytes; no CSV decoding or row access."""
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

DATA='f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485'
ARCHIVE='41ba946be54fc4b6203df0f799b891ebd3a6164014bf070a713e187ce00193d6'
SIZE=5794202
MEMBER='nba_previous_production_r4/production/data/previous_historical_master.csv'

def sha(b):return hashlib.sha256(b).hexdigest()

def identical(a,b):return len(a)==len(b) and a==b

def audit(dataset,archive):
    original=Path(dataset).read_bytes();package=Path(archive).read_bytes()
    if sha(original)!=DATA or len(original)!=SIZE:raise ValueError('original source pin')
    if sha(package)!=ARCHIVE:raise ValueError('archive pin')
    with ZipFile(io.BytesIO(package)) as z:
        if z.namelist().count(MEMBER)!=1:raise ValueError('member identity')
        prior=z.read(MEMBER)
    if sha(prior)!=DATA:raise ValueError('packaged dataset pin')
    if not identical(original,prior):raise ValueError('byte mismatch')
    return dict(original_dataset_sha256=sha(original),original_dataset_bytes=len(original),
        authority_declared_dataset_sha256=DATA,package_sha256=ARCHIVE,
        packaged_member=MEMBER,packaged_member_sha256=sha(prior),packaged_member_bytes=len(prior),
        original_matches_authority=True,original_and_packaged_bytes_equal=True,
        csv_decoded=False,csv_header_read=False,rows_parsed=0,dates_or_seasons_inspected=False,
        training_membership_verified=False,fit_chronology_established=False,
        new_evaluation_games=0,new_fits=0,new_certified_oos_games=0,
        evidence_class='original dataset byte lineage only')

def validate(dataset,archive):
    a=audit(dataset,archive);assert a==audit(dataset,archive)
    assert identical(b'abc',b'abc')
    assert not identical(b'abc',b'abd')
    assert not identical(b'abc',b'abcd')
    assert sha(Path(dataset).read_bytes())==DATA and sha(Path(archive).read_bytes())==ARCHIVE
    a['tests']=dict(deterministic=True,original_unchanged=True,archive_unchanged=True,
        identical_byte_fixture=True,changed_byte_fixture=True,changed_size_fixture=True)
    return a

if __name__=='__main__':
    import sys
    print(json.dumps(validate(sys.argv[1],sys.argv[2]),sort_keys=True,indent=2))
