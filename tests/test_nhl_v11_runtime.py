"""Synthetic, public-safe verification of the store-only NHL runtime."""
import io
import unittest
import zipfile
from unittest.mock import patch

from gambling.betsheets.nhl import v11_runtime as r
from gambling.betsheets.nhl import v11_bridge as b
from test_nhl_v11_bridge import FakeStore


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.p = {"source_archive_sha256": b.ZIP_SHA,
                  "source_nested_archive_sha256": "synthetic",
                  "runtime_files": {}, "nested_members": {}}
        self.assets = {"ledgers/actual.csv": b"header\n",
                       "ledgers/paper.csv": b"paper_header\n",
                       "models/synthetic.json": b"{}",
                       r.NESTED_PREFIX + "history.csv": b"id,feature\n1,2\n"}
        self.p["runtime_files"] = {k: b.sha(v) for k, v in self.assets.items()
                                   if not k.startswith(r.NESTED_PREFIX)}
        self.p["nested_members"] = {k[len(r.NESTED_PREFIX):]: b.sha(v) for k, v in self.assets.items()
                                     if k.startswith(r.NESTED_PREFIX)}

    def test_real_pins_have_expected_scope(self):
        p = r.pins()
        self.assertEqual(len(r.expected(p)), 33)
        self.assertEqual(len(p["nested_members"]), 4)
        self.assertFalse(any(k.startswith("state/") for k in r.expected(p)))
        self.assertNotIn(r.NESTED, r.expected(p))

    def test_collect_omits_account_rows_and_unneeded_nested_members(self):
        nested = io.BytesIO()
        with zipfile.ZipFile(nested, "w") as z:
            z.writestr("history.csv", self.assets[r.NESTED_PREFIX + "history.csv"])
            z.writestr("unneeded_wager_ledger.csv", b"synthetic personal evidence")
        self.p["source_nested_archive_sha256"] = b.sha(nested.getvalue())
        archive_members = {k: v for k, v in self.assets.items() if k in self.p["runtime_files"]}
        archive_members["ledgers/actual.csv"] += b"synthetic account row\n"
        archive_members["ledgers/paper.csv"] += b"synthetic historical paper row\n"
        archive_members["state/actual.sqlite"] = b"never registered"
        archive_members[r.NESTED] = nested.getvalue()
        with patch.object(b, "verified_members", return_value=archive_members):
            self.assertEqual(r.collect("synthetic.zip", self.p), self.assets)

    def test_store_only_and_derived_archive(self):
        s = FakeStore()
        first = r.register(s, self.assets, self.p, "test")
        second = r.register(s, self.assets, self.p, "test")
        self.assertEqual(len(first["new"]), len(self.assets))
        self.assertEqual(len(second["duplicates"]), len(self.assets))
        staged = r.stage_members(r.resolve(s, self.p), self.p)
        self.assertEqual(staged["ledgers/actual.csv"], b"header\n")
        with zipfile.ZipFile(io.BytesIO(staged[r.NESTED])) as z:
            self.assertEqual(z.namelist(), ["history.csv"])
        self.assertEqual(staged, r.stage_members(self.assets, self.p))
        self.assertFalse(first["model_promotion"])

    def test_corrupt_assets_fail_before_registration(self):
        s = FakeStore()
        bad = dict(self.assets, **{"models/synthetic.json": b"corrupt"})
        with self.assertRaisesRegex(ValueError, "checksum mismatch"):
            r.register(s, bad, self.p, "test")
        self.assertEqual(s.sources, {})

    def test_missing_asset_fails_closed(self):
        s = FakeStore()
        r.register(s, self.assets, self.p, "test")
        del s.sources[b.sha(self.assets["models/synthetic.json"])]
        with self.assertRaises(KeyError):
            r.resolve(s, self.p)


if __name__ == "__main__":
    unittest.main()
