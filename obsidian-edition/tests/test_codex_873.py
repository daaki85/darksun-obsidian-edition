"""Codex's #873: the freeze report's Dark Sun Recompiled log tail, read from the last 4,000,000 bytes of dsun.log,
starts at its first whole line, so a home folder's path cut at the front is not kept without the part private()
looks for."""

import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dsloader import gamereports  # noqa: E402

CUT = 4_000_000


class RecompiledLogCutTests(unittest.TestCase):
    def tail(self, total: int, first: bytes = b"/home/ExamplePlayer/game\n"):
        """The tail of a dsun.log of TOTAL bytes: FIRST, noise lines to fill it, then "end"."""
        with tempfile.TemporaryDirectory() as d:
            program = os.path.join(d, "dsun.exe")
            last = b"end\n"
            pad = total - len(first) - len(last)
            noise = b"[port] " + b"x" * 92 + b"\n"  # (100 bytes a line)
            body = noise * (pad // len(noise))
            body += b"[sb]" + b"y" * (pad - len(body) - 5) + b"\n" if pad - len(body) else b""
            data = first + body + last
            self.assertEqual(len(data), total)
            with open(os.path.join(d, gamereports.RECOMPILED_LOG), "wb") as f:
                f.write(data)
            return gamereports.recompiled_log_tail(program, time.time() - 10)

    def test_cut_inside_the_first_line_drops_it(self):
        """6 bytes past the cut: '/home/' is cut off, so the rest of that line goes, not kept as 'ExamplePlayer/game'."""
        out = self.tail(CUT + 6)
        self.assertNotIn("ExamplePlayer", out or "")
        self.assertEqual(out, "end")

    def test_cut_on_a_line_start_keeps_it(self):
        """Exactly the cut: the first line is whole and kept (the report's own redaction then sees all of it)."""
        out = self.tail(CUT)
        self.assertEqual(out.splitlines()[0], "/home/ExamplePlayer/game")

    def test_cut_right_after_a_newline_keeps_the_next_line(self):
        """The byte before the cut is a newline: the line at the cut is whole, and kept."""
        out = self.tail(CUT + 4, first=b"abc\n/home/ExamplePlayer/game\n")
        self.assertEqual(out.splitlines()[0], "/home/ExamplePlayer/game")



class TextEndTests(unittest.TestCase):
    """DOSBox's and DOSBox-X's output, the last 20,000 characters: from a whole line too."""

    def test_cut_inside_a_line(self):
        text = "/home/ExamplePlayer/game\n" + "x" * 19990 + "\nend\n"
        out = gamereports._text_end(text)
        self.assertNotIn("ExamplePlayer", out)
        self.assertTrue(out.endswith("end"))

    def test_cut_on_a_line_start(self):
        line = "/home/ExamplePlayer/game\n"
        text = "abc\n" + line + "x" * (20000 - len(line) - 4) + "\nend"
        self.assertTrue(gamereports._text_end(text).startswith(line.strip()))

    def test_short_text_whole(self):
        self.assertEqual(gamereports._text_end("a\nb\n"), "a\nb")


if __name__ == "__main__":
    unittest.main()
