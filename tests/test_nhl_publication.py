"""Exercise real filesystem publication and no-clobber semantics."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from concurrent.futures import ThreadPoolExecutor
from gambling.betsheets.nhl.publication import publish_new


class PublicationTests(unittest.TestCase):
    def test_existing_destination_preserved(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, target = root / 'source', root / 'target'
            source.write_bytes(b'new')
            target.write_bytes(b'original')
            with self.assertRaises(FileExistsError):
                publish_new(source, target)
            self.assertEqual(target.read_bytes(), b'original')
            self.assertEqual(source.read_bytes(), b'new')

    def test_concurrent_publication_has_one_complete_winner(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            sources = [root / str(i) for i in range(8)]
            bodies = [bytes([i]) * 10000 for i in range(8)]
            for source, body in zip(sources, bodies):
                source.write_bytes(body)
            target = root / 'published'
            def publish(source):
                try:
                    publish_new(source, target)
                    return True
                except FileExistsError:
                    return False
            with ThreadPoolExecutor(max_workers=8) as pool:
                results = list(pool.map(publish, sources))
            self.assertEqual(sum(results), 1)
            self.assertEqual(target.read_bytes(), bodies[results.index(True)])
