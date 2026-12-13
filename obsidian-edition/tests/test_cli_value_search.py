"""The CLI's value search: --near's window takes the bytes on both sides (#778), and `next` with a value
the search's type can't hold refuses it and keeps the candidates (#780)."""
import contextlib
import io
import os
import sys
import tempfile
import unittest
import unittest.mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import __main__ as cli  # noqa: E402
from dsloader.search import SearchSession  # noqa: E402


class Guest:
    def __init__(self, data):
        self.data = data

    def snapshot(self):
        return self.data


class ValueSearchTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.file = os.path.join(self.dir.name, "search.json")
        for patch in (unittest.mock.patch.object(cli, "SEARCH_FILE", self.file),
                      unittest.mock.patch.object(cli, "connect", lambda args: self.guest),
                      unittest.mock.patch("dsloader.unblock.unblock", lambda: None)):
            patch.start()
            self.addCleanup(patch.stop)

    def run_cli(self, data, *argv):
        self.guest = Guest(data)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as err:
            code = cli.main(list(argv))
        self.err = err.getvalue()
        return code

    def kept(self):
        return sorted(SearchSession.load(self.file).candidates)

    def test_near_takes_both_sides(self):
        self.assertEqual(self.run_cli(bytes([7] * 9), "search", "u8", "7", "--near", "4", "--range", "1"), 0)
        self.assertEqual(self.kept(), [3, 4, 5])

    def test_near_with_no_range_is_that_byte(self):
        self.run_cli(bytes([7] * 9), "search", "u8", "7", "--near", "4", "--range", "0")
        self.assertEqual(self.kept(), [4])

    def test_near_clipped_at_the_edges(self):
        self.run_cli(bytes([7] * 9), "search", "u8", "7", "--near", "8", "--range", "2")
        self.assertEqual(self.kept(), [6, 7, 8])
        self.run_cli(bytes([7] * 9), "search", "u8", "7", "--near", "0", "--range", "2")
        self.assertEqual(self.kept(), [0, 1, 2])

    def test_without_near_everything(self):
        self.run_cli(bytes([7] * 9), "search", "u8", "7")
        self.assertEqual(self.kept(), list(range(9)))

    def test_next_with_a_value_the_type_cannot_hold(self):
        for vtype, start, data, wrong, right in (("u8", "255", b"\xff\x00\xff", "256", "255"),
                                                 ("s8", "-1", b"\xff\x00\xff", "-129", "-1")):
            with self.subTest(vtype=vtype):
                self.run_cli(data, "search", vtype, start)
                self.assertEqual(self.kept(), [0, 2])
                self.assertEqual(self.run_cli(data, "next", wrong), 1)
                self.assertIn("does not fit", self.err)
                self.assertEqual(self.kept(), [0, 2])  # (kept: not wiped)
                self.assertEqual(self.run_cli(data, "next", right), 0)
                self.assertEqual(self.kept(), [0, 2])

    def test_next_with_a_value_found_nowhere_empties(self):
        self.run_cli(b"\xff\x00\xff", "search", "u8", "255")
        self.assertEqual(self.run_cli(b"\xff\x00\xff", "next", "3"), 0)  # (a real value with no match: a real empty result)
        self.assertEqual(self.kept(), [])


if __name__ == "__main__":
    unittest.main()
