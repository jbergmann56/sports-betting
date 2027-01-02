"""Offline RFC 3161 research fixture; never certifies a real prediction."""
import datetime as dt
import pathlib
import subprocess
import tempfile
import unittest


def run(root, *args, check=True):
    return subprocess.run(['openssl', *args], cwd=root, check=check,
                          capture_output=True, text=True, timeout=30)


def verify(root, manifest, trust, start):
    """Local fixture only: verify exact bytes and strict signed-time cutoff."""
    try:
        if run(root, 'ts', '-verify', '-data', manifest, '-in', 'anchor.tsr',
               '-CAfile', trust, check=False).returncode:
            return False
        info = run(root, 'ts', '-reply', '-in', 'anchor.tsr', '-text').stdout
        stamp = [x.split(': ', 1)[1] for x in info.splitlines()
                 if x.startswith('Time stamp: ')]
        if len(stamp) != 1 or 'Hash Algorithm: sha256' not in info:
            return False
        instant = dt.datetime.strptime(stamp[0], '%b %d %H:%M:%S %Y GMT').replace(tzinfo=dt.UTC)
        # Fixture TSA declares one-second accuracy; conservative upper bound.
        if 'Accuracy: 0x01 seconds, unspecified millis, unspecified micros' not in info:
            return False
        return instant + dt.timedelta(seconds=1) < start
    except (ValueError, OSError, subprocess.SubprocessError):
        return False


class AnchorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = pathlib.Path(cls.tmp.name)
        for name in ('tsa', 'other'):
            run(cls.root, 'req', '-new', '-x509', '-newkey', 'rsa:2048', '-nodes',
                '-keyout', name+'.key', '-out', name+'.pem', '-days', '2',
                '-subj', '/CN=Synthetic '+name, '-addext',
                'extendedKeyUsage=critical,timeStamping', '-addext',
                'keyUsage=critical,digitalSignature')
        (cls.root/'manifest.json').write_bytes(b'{"cohort":"synthetic","version":1}\n')
        (cls.root/'changed.json').write_bytes(b'{"cohort":"synthetic","version":2}\n')
        (cls.root/'serial').write_text('01\n')
        (cls.root/'tsa.cnf').write_text('''[tsa]
default_tsa=local
[local]
serial=serial
signer_cert=tsa.pem
signer_key=tsa.key
signer_digest=sha256
default_policy=1.2.3.4.1
digests=sha256
accuracy=secs:1
ordering=no
tsa_name=yes
ess_cert_id_chain=no
''')
        run(cls.root, 'ts', '-query', '-data', 'manifest.json', '-sha256', '-cert', '-out', 'query.tsq')
        run(cls.root, 'ts', '-reply', '-config', 'tsa.cnf', '-queryfile', 'query.tsq', '-out', 'anchor.tsr')
        info = run(cls.root, 'ts', '-reply', '-in', 'anchor.tsr', '-text').stdout
        cls.stamp = dt.datetime.strptime(next(x.split(': ',1)[1] for x in info.splitlines() if x.startswith('Time stamp: ')), '%b %d %H:%M:%S %Y GMT').replace(tzinfo=dt.UTC)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_valid_local_anchor(self):
        self.assertTrue(verify(self.root, 'manifest.json', 'tsa.pem', self.stamp+dt.timedelta(seconds=2)))

    def test_changed_bytes(self):
        self.assertFalse(verify(self.root, 'changed.json', 'tsa.pem', self.stamp+dt.timedelta(seconds=2)))

    def test_untrusted_signer(self):
        self.assertFalse(verify(self.root, 'manifest.json', 'other.pem', self.stamp+dt.timedelta(seconds=2)))

    def test_at_game_start(self):
        self.assertFalse(verify(self.root, 'manifest.json', 'tsa.pem', self.stamp))

    def test_accuracy_boundary(self):
        self.assertFalse(verify(self.root, 'manifest.json', 'tsa.pem', self.stamp+dt.timedelta(seconds=1)))

    def test_post_start(self):
        self.assertFalse(verify(self.root, 'manifest.json', 'tsa.pem', self.stamp-dt.timedelta(seconds=1)))

    def test_missing_manifest(self):
        self.assertFalse(verify(self.root, 'missing.json', 'tsa.pem', self.stamp+dt.timedelta(seconds=2)))


if __name__ == '__main__':
    unittest.main(verbosity=2)
