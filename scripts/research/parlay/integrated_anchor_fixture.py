"""Offline composition experiment. Synthetic trust and times, never empirical certification."""
import datetime as dt
import pathlib
import subprocess
import tempfile
import unittest
from prospective_manifest_fixture import validate, decode, encode, sha, time


def interval(root, raw, token, trust):
    """Verify RFC3161 exact bytes under caller-selected local trust. Narrow fixture parser."""
    def run(*args):
        return subprocess.run(['openssl', *args], cwd=root, capture_output=True,
                              text=True, timeout=30, check=True)
    with tempfile.NamedTemporaryFile(dir=root) as f:
        f.write(raw); f.flush()
        run('ts', '-verify', '-data', f.name, '-in', token, '-CAfile', trust)
    info = run('ts', '-reply', '-in', token, '-text').stdout
    stamps = [s.split(': ', 1)[1] for s in info.splitlines() if s.startswith('Time stamp: ')]
    if (len(stamps) != 1 or 'Hash Algorithm: sha256' not in info or
            'Accuracy: 0x01 seconds, unspecified millis, unspecified micros' not in info):
        raise ValueError('unsupported timestamp profile')
    stamp = dt.datetime.strptime(stamps[0], '%b %d %H:%M:%S %Y GMT').replace(tzinfo=dt.UTC)
    return stamp-dt.timedelta(seconds=1), stamp+dt.timedelta(seconds=1)


def chronology(policy, cohort, earliest_asof, latest_score, earliest_start):
    """Closed uncertainty intervals; strict precommit and pregame margins."""
    return (policy[1] < earliest_asof <= latest_score <= cohort[0]
            and cohort[1] < earliest_start)


def assess(root, raw, blobs, policy_token, cohort_token, trust):
    if validate(raw, blobs) != 'structural_only':
        return 'rejected'
    try:
        m = decode(raw)
        p = interval(root, blobs[m['policy']], policy_token, trust)
        c = interval(root, raw, cohort_token, trust)
        rows = [decode(blobs[x['prediction']]) for x in m['predictions']]
        starts = [decode(blobs[x['start']]) for x in m['predictions']]
        if not chronology(p, c, min(time(x['asof']) for x in rows),
                          max(time(x['scored_at']) for x in rows),
                          min(time(x['start_at']) for x in starts)):
            return 'rejected'
        return 'synthetic_anchor_only'
    except (ValueError, TypeError, KeyError, OSError, subprocess.SubprocessError):
        return 'rejected'


class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import time as clock
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = pathlib.Path(cls.tmp.name)
        def run(*args):
            return subprocess.run(['openssl', *args], cwd=cls.root, check=True,
                                  capture_output=True, text=True, timeout=30)
        for name in ('tsa', 'other'):
            run('req','-new','-x509','-newkey','rsa:2048','-nodes','-keyout',name+'.key',
                '-out',name+'.pem','-days','2','-subj','/CN=Synthetic '+name,
                '-addext','extendedKeyUsage=critical,timeStamping',
                '-addext','keyUsage=critical,digitalSignature')
        (cls.root/'serial').write_text('01\n')
        (cls.root/'tsa.cnf').write_text('[tsa]\ndefault_tsa=local\n[local]\nserial=serial\nsigner_cert=tsa.pem\nsigner_key=tsa.key\nsigner_digest=sha256\ndefault_policy=1.2.3.4.1\ndigests=sha256\naccuracy=secs:1\nordering=no\ntsa_name=yes\ness_cert_id_chain=no\n')
        def token(raw, name):
            (cls.root/(name+'.json')).write_bytes(raw)
            run('ts','-query','-data',name+'.json','-sha256','-cert','-out',name+'.tsq')
            run('ts','-reply','-config','tsa.cnf','-queryfile',name+'.tsq','-out',name+'.tsr')
        cls.blobs = {}
        def put(x):
            raw = x if isinstance(x, bytes) else encode(x)
            cls.blobs[sha(raw)] = raw
            return sha(raw)
        def fmt(t): return t.strftime('%Y-%m-%dT%H:%M:%SZ')
        base = dt.datetime.now(dt.UTC).replace(microsecond=0)
        policy = put(dict(kind='standard_distinct_game_research', frozen_at=fmt(base)))
        token(cls.blobs[policy], 'policy')
        _, upper = interval(cls.root, cls.blobs[policy], 'policy.tsr', 'tsa.pem')
        asof = upper + dt.timedelta(seconds=1)
        start = asof + dt.timedelta(seconds=60)
        release = put(dict(model='synthetic', released_at=fmt(base), artifact_sha256=put(b'synthetic model')))
        m = dict(version=1, kind='prospective_candidate', policy=policy, predictions=[])
        for game in ('A','B'):
            p = dict(id='p'+game, game=game, release=release,
                     features=put(dict(game=game, cutoff=fmt(asof))),
                     start=put(dict(game=game, start_at=fmt(start), observed_at=fmt(asof))))
            p['prediction'] = put(dict(p, asof=fmt(asof), scored_at=fmt(asof), wpl_ppm=[500000,100000,400000]))
            m['predictions'].append(p)
        cls.raw = encode(m)
        clock.sleep(max(0, (asof+dt.timedelta(seconds=2)-dt.datetime.now(dt.UTC)).total_seconds()))
        token(cls.raw, 'cohort')
        token(cls.blobs[policy], 'late_policy')
        cls.asof, cls.start = asof, start
        cls.p = interval(cls.root, cls.blobs[policy], 'policy.tsr', 'tsa.pem')
        cls.c = interval(cls.root, cls.raw, 'cohort.tsr', 'tsa.pem')

    @classmethod
    def tearDownClass(cls): cls.tmp.cleanup()

    def assess(self, raw=None, blobs=None, policy='policy.tsr', cohort='cohort.tsr', trust='tsa.pem'):
        return assess(self.root, self.raw if raw is None else raw, self.blobs if blobs is None else blobs, policy, cohort, trust)

    def test_valid_local_only(self): self.assertEqual(self.assess(), 'synthetic_anchor_only')
    def test_wrong_trust(self): self.assertEqual(self.assess(trust='other.pem'), 'rejected')
    def test_late_policy(self): self.assertEqual(self.assess(policy='late_policy.tsr'), 'rejected')
    def test_wrong_cohort_token(self): self.assertEqual(self.assess(cohort='policy.tsr'), 'rejected')
    def test_missing_token(self): self.assertEqual(self.assess(cohort='missing.tsr'), 'rejected')
    def test_tampered_manifest(self): self.assertEqual(self.assess(raw=self.raw+b' '), 'rejected')
    def test_missing_bound_source(self): self.assertEqual(self.assess(blobs={}), 'rejected')
    def test_policy_boundary(self): self.assertFalse(chronology(self.p,self.c,self.p[1],self.asof,self.start))
    def test_score_after_anchor_lower(self): self.assertFalse(chronology(self.p,self.c,self.asof,self.c[0]+dt.timedelta(seconds=1),self.start))
    def test_game_start_boundary(self): self.assertFalse(chronology(self.p,self.c,self.asof,self.asof,self.c[1]))


if __name__ == '__main__': unittest.main(verbosity=2)
