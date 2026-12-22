"""The Memory tab's search (Viewer.search_name): a name in any case, in the game's letters too; bytes given
after hex: those bytes only (Codex's #759), and none at all no search (#765)."""

import os
import sys
import unittest
import unittest.mock
from unittest.mock import Mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import guestmem  # noqa: E402

try:
    import tkinter  # noqa: F401  (the only thing allowed to be missing: the viewer's own imports must not hide)
except ImportError:  # no tkinter in this Python
    viewer = None
else:
    from dsloader import viewer


@unittest.skipIf(viewer is None, "needs tkinter")
class SearchTests(unittest.TestCase):
    DATA = "Élan\0élan\0ELAN\0elan\0".encode("cp437")  # (at 0, 5, 10 and 15)

    def search(self, text):
        view = viewer.Viewer.__new__(viewer.Viewer)
        view.search_text = Mock()
        view.search_text.get.return_value = text
        view.guest = Mock()
        view.guest.snapshot.return_value = self.DATA
        view.guest.find.side_effect = lambda pattern, ignore_case=False, data=None: \
            guestmem.GuestMemory.find(None, pattern, ignore_case, data)
        view.hit_list = Mock()
        view.hits = ["kept"]
        view.root = None
        with unittest.mock.patch.object(viewer.messagebox, "showerror") as error:
            view.search_name()
        self.errors = error.call_count
        return view.hits

    def test_hex_finds_those_bytes_only(self):
        self.assertEqual(self.search("hex:45 4C"), [10])  # (E L: not e l at 15)

    def test_hex_with_no_bytes_searches_nothing(self):
        for text in ("hex:", "HEX:   "):
            self.assertEqual(self.search(text), ["kept"])  # (the last result stays, as for hex:4)
            self.assertEqual(self.errors, 1)

    def test_empty_pattern_finds_nothing(self):
        self.assertEqual(guestmem.GuestMemory.find(None, b"", data=self.DATA), [])

    def test_letter_the_game_lacks_searches_nothing(self):
        """A letter CP437 has no code for can't be in the game's memory: no search, not one for "?" in its place
        (each '?' in memory was listed as a hit)."""
        self.DATA = b"What? Who?\0Lukasz\0"
        for text in ("\u20ac", "\u0141ukasz"):
            self.assertEqual(self.search(text), ["kept"], text)
            self.assertEqual(self.errors, 1)

    def test_name_in_any_case(self):
        self.assertEqual(self.search("élan"), [0, 5])
        self.assertEqual(self.search("elan"), [10, 15])

    def test_hex_finds_overlapping_matches(self):
        self.DATA = b"ABABA"
        self.assertEqual(self.search("hex:41 42 41"), [0, 2])  # (ABA at 0 and again at 2, #768)


class OverlapTests(unittest.TestCase):
    """Every address a pattern starts at, when the matches overlap too (#768): no tkinter needed."""

    def test_overlapping_bytes(self):
        self.assertEqual(guestmem.GuestMemory.find(None, b"ABA", data=b"ABABA"), [0, 2])
        self.assertEqual(guestmem.GuestMemory.find(None, b"AA", data=b"AAAA"), [0, 1, 2])

    def test_overlapping_names_in_any_case(self):
        data = "ÉéÉ".encode("cp437")
        self.assertEqual(guestmem.GuestMemory.find(None, "éé".encode("cp437"), ignore_case=True, data=data), [0, 1])

    def test_separate_matches_still_found(self):
        self.assertEqual(guestmem.GuestMemory.find(None, b"AB", data=b"AB-AB"), [0, 3])


class CommandLineTests(unittest.TestCase):
    """find-text (the command line's name search): the same letters as the Memory tab's, and no negative counts."""

    def run_cli(self, *argv):
        import contextlib
        import io
        from dsloader import __main__ as cli
        guest = Mock()
        guest.snapshot.return_value = b"What? Who?\0Lukasz\0Lex\0Lex\0"
        guest.find.side_effect = lambda pattern, ignore_case=False, data=None: \
            guestmem.GuestMemory.find(None, pattern, ignore_case, data)
        out, err = io.StringIO(), io.StringIO()
        with unittest.mock.patch.object(cli, "connect", return_value=guest), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = cli.main(list(argv))
            except SystemExit as e:
                code = e.code
        return code, out.getvalue(), err.getvalue()

    def test_letter_the_game_lacks(self):
        code, out, err = self.run_cli("find-text", "\u20ac")
        self.assertEqual(code, 1)
        self.assertNotIn("match", out)
        self.assertIn("\u20ac", err)

    def test_every_hit_up_to_the_limit(self):
        code, out, _ = self.run_cli("find-text", "Lex", "--context", "0")
        self.assertEqual((code, out.count("== ")), (0, 2))

    def test_negative_counts_refused(self):
        for option in ("--limit", "--context"):
            code, out, _ = self.run_cli("find-text", "Lex", option, "-1")
            self.assertEqual(code, 2, option)  # (argparse's usage error: -1 dropped the last hit, or showed none)
            self.assertNotIn("match", out)


if __name__ == "__main__":
    unittest.main()
