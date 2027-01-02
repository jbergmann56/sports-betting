"""Read-only synthetic manifest contract. Structural validation is not authentication."""
import copy
import datetime as dt
import hashlib
import json
import re
import unittest


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=True,
                      allow_nan=False).encode('ascii')


def decode(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError('duplicate JSON key')
            result[key] = value
        return result
    obj = json.loads(raw, object_pairs_hook=unique)
    if encode(obj) != raw:
        raise ValueError('noncanonical JSON')
    return obj


def require(condition):
    if not condition:
        raise ValueError('manifest contract violation')


def time(s):
    require(isinstance(s, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z', s))
    return dt.datetime.strptime(s, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=dt.timezone.utc)


def keys(obj, names):
    require(isinstance(obj, dict) and set(obj) == set(names.split()))


def validate(raw, blobs):
    """Verify exact source bytes and claims, not their truth or independence."""
    try:
        m = decode(raw)
        keys(m, 'version kind policy predictions')
        require(m['version'] == 1 and type(m['version']) is int and m['kind'] == 'prospective_candidate')
        def bound(digest):
            require(isinstance(digest, str) and re.fullmatch('[0-9a-f]{64}', digest))
            data = blobs[digest]
            require(isinstance(data, bytes) and sha(data) == digest)
            return decode(data)
        policy = bound(m['policy'])
        keys(policy, 'kind frozen_at')
        require(policy['kind'] == 'standard_distinct_game_research')
        frozen = time(policy['frozen_at'])
        require(isinstance(m['predictions'], list) and len(m['predictions']) >= 2)
        games, ids = set(), set()
        for p in m['predictions']:
            keys(p, 'id game release features start prediction')
            require(all(isinstance(p[k], str) and p[k] for k in ('id', 'game')))
            require(p['id'] not in ids and p['game'] not in games)
            ids.add(p['id']); games.add(p['game'])
            r, f, s, pred = (bound(p[k]) for k in ('release', 'features', 'start', 'prediction'))
            keys(r, 'released_at model artifact_sha256')
            require(isinstance(r['model'], str) and r['model'])
            artifact = blobs[r['artifact_sha256']]
            require(isinstance(artifact, bytes) and sha(artifact) == r['artifact_sha256'])
            keys(f, 'game cutoff'); keys(s, 'game start_at observed_at')
            keys(pred, 'id game release features start asof scored_at wpl_ppm')
            require(all(pred[k] == p[k] for k in ('id', 'game', 'release', 'features', 'start')))
            require(f['game'] == s['game'] == p['game'])
            v = pred['wpl_ppm']
            require(isinstance(v, list) and len(v) == 3 and
                    all(type(x) is int and 0 <= x <= 1000000 for x in v) and sum(v) == 1000000)
            asof, score, start = (time(pred['asof']), time(pred['scored_at']), time(s['start_at']))
            require(frozen <= asof and time(r['released_at']) <= asof and time(f['cutoff']) <= asof)
            require(time(s['observed_at']) <= score and asof <= score < start)
        return 'structural_only'
    except (ValueError, TypeError, KeyError, UnicodeError, OverflowError):
        return 'rejected'


def fixture():
    blobs = {}
    def put(obj):
        raw = obj if isinstance(obj, bytes) else encode(obj)
        digest = sha(raw); blobs[digest] = raw
        return digest
    def t(sec):
        return '2020-01-01T00:00:%02dZ' % sec
    release = put(dict(released_at=t(1), model='synthetic', artifact_sha256=put(b'synthetic model')))
    manifest = dict(version=1, kind='prospective_candidate',
                    policy=put(dict(kind='standard_distinct_game_research', frozen_at=t(0))), predictions=[])
    for game in ('A', 'B'):
        p = dict(id='p'+game, game=game, release=release,
                 features=put(dict(game=game, cutoff=t(2))),
                 start=put(dict(game=game, start_at=t(20), observed_at=t(3))))
        p['prediction'] = put(dict(p, asof=t(4), scored_at=t(5), wpl_ppm=[500000,100000,400000]))
        manifest['predictions'].append(p)
    return manifest, blobs, put, t


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.m, self.b, self.put, self.t = fixture()
    def status(self):
        return validate(encode(self.m), self.b)
    def change_prediction(self, **changes):
        p = self.m['predictions'][0]
        pred = decode(self.b[p['prediction']]); pred.update(changes)
        p['prediction'] = self.put(pred)
    def test_valid_only_structural(self):
        self.assertEqual(self.status(), 'structural_only')
    def test_tampered_bytes(self):
        self.b[self.m['policy']] += b' '
        self.assertEqual(self.status(), 'rejected')
    def test_missing_source(self):
        del self.b[self.m['predictions'][0]['features']]
        self.assertEqual(self.status(), 'rejected')
    def test_cross_game(self):
        self.change_prediction(game='B')
        self.assertEqual(self.status(), 'rejected')
    def test_duplicate_game(self):
        self.m['predictions'][1] = copy.deepcopy(self.m['predictions'][0])
        self.assertEqual(self.status(), 'rejected')
    def test_at_start(self):
        self.change_prediction(scored_at=self.t(20))
        self.assertEqual(self.status(), 'rejected')
    def test_bad_probabilities(self):
        self.change_prediction(wpl_ppm=[500000,100000,399999])
        self.assertEqual(self.status(), 'rejected')
    def test_late_policy(self):
        self.m['policy'] = self.put(dict(kind='standard_distinct_game_research', frozen_at=self.t(5)))
        self.assertEqual(self.status(), 'rejected')
    def test_retrospective_label(self):
        self.m['kind'] = 'retrospective'
        self.assertEqual(self.status(), 'rejected')
    def test_duplicate_keys(self):
        raw = encode(self.m).replace(b'"version":1', b'"version":1,"version":1')
        self.assertEqual(validate(raw, self.b), 'rejected')
    def test_claimed_authentication(self):
        self.m['authenticated'] = True
        self.assertEqual(self.status(), 'rejected')
    def test_noncanonical(self):
        self.assertEqual(validate(encode(self.m)+b'\n', self.b), 'rejected')


if __name__ == '__main__':
    unittest.main(verbosity=2)
