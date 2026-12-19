"""Regression for migration 0006 and SQLite builds that require a terminated line comment."""
import sqlite3
import unittest
from unittest.mock import patch

from gambling.db.migrate import _statements, MigrationError


class MigrationComments(unittest.TestCase):
    def test_line_comments_and_trigger(self):
        sql = """CREATE TABLE t (x INTEGER); -- first
ALTER TABLE t ADD COLUMN y TEXT; -- second
CREATE TRIGGER fill AFTER INSERT ON t BEGIN
  UPDATE t SET y = 'a; -- b' WHERE x = NEW.x; -- inner
END; -- final"""
        complete = sqlite3.complete_statement
        with patch.object(sqlite3, "complete_statement",
                          side_effect=lambda s: s.endswith("\n") and complete(s)):
            statements = _statements(sql)
        self.assertEqual(len(statements), 3)
        con = sqlite3.connect(":memory:")
        try:
            for statement in statements:
                con.execute(statement)
            con.execute("INSERT INTO t(x) VALUES (1)")
            self.assertEqual(con.execute("SELECT y FROM t").fetchone(), ("a; -- b",))
        finally:
            con.close()

    def test_missing_semicolon_still_fails(self):
        with self.assertRaises(MigrationError):
            _statements("CREATE TABLE t (x INTEGER) -- incomplete")
