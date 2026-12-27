import unittest
from n26_serialization_audit import checked, compare, crlf_candidate, digest, target_keys


class SerializationAuditTests(unittest.TestCase):
    def test_exact_crlf_and_non_ascii_preserved(self):
        source = '{"x":"é"}\n'.encode()
        self.assertEqual(crlf_candidate(source), '{"x":"é"}\r\n'.encode())
        self.assertNotEqual(digest(source), digest(crlf_candidate(source)))

    def test_mixed_or_existing_crlf_rejected(self):
        for data in (b'a\r\nb\n', b'a\rb', b'a\r\n'):
            with self.assertRaises(ValueError):
                crlf_candidate(data)

    def test_changed_input_fails_hash_guard(self):
        self.assertEqual(checked(b'original\n', digest(b'original\n')), b'original\n')
        with self.assertRaises(ValueError):
            checked(b'original\r\n', digest(b'original\n'))

    def test_order_difference_is_not_membership_difference(self):
        result = compare([(2023, 8, 'a'), (2023, 8, 'b')], [(2023, 8, 'b'), (2023, 8, 'a')])
        self.assertTrue(result['membership_equal'])
        self.assertFalse(result['order_equal'])

    def test_missing_and_duplicate_targets_detected(self):
        self.assertFalse(compare([(2023, 8, 'a')], [])['membership_equal'])
        with self.assertRaises(ValueError):
            compare([], [(2023, 8, 'a'), (2023, 8, 'a')])

    def test_declared_year_week_then_physical_order(self):
        schedules = {2023: [dict(week='9', game_id='c'), dict(week='8', game_id='b'), dict(week='8', game_id='a'), dict(week='7', game_id='exclude')]}
        self.assertEqual(target_keys(schedules, (2023,)), [(2023, 8, 'b'), (2023, 8, 'a'), (2023, 9, 'c')])


if __name__ == '__main__':
    unittest.main()
