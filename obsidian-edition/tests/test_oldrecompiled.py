"""Too old a Dark Sun Recompiled is told before a game starts on it, and never stops a start (dsloader.oldrecompiled)."""
import contextlib
import io
import os
import tempfile
import unittest
from unittest import mock

from dsloader import launch, oldrecompiled


def release(folder: str, carry=None, builder: bool = True) -> str:
    """A program in FOLDER as a release unpacks it; CARRY: its entries_carry.py's text (None: it has none)."""
    program = os.path.join(folder, "dsun.exe")
    open(program, "w").close()
    if builder:
        tools = os.path.join(folder, "builder", "tools")
        os.makedirs(tools)
        open(os.path.join(tools, "build_game.py"), "w").close()
        if carry is not None:
            with open(os.path.join(tools, "entries_carry.py"), "w", encoding="utf-8") as f:
                f.write(carry)
    return program


class OldRecompiledTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name

    def ask(self, program, answer=None, error=None, wotr=False, settings=None):
        """go_on() with PROGRAM the one a start runs: what it gives, the questions asked, the pages opened."""
        with mock.patch.object(launch, "recompiled_now", return_value=program), \
                mock.patch.object(launch, "load_settings", return_value=settings or {}), \
                mock.patch.object(oldrecompiled.ravager, "is_wotr_dir", return_value=wotr), \
                mock.patch("tkinter.messagebox.askyesno", return_value=answer, side_effect=error) as asked, \
                mock.patch.object(oldrecompiled.webbrowser, "open") as opened, \
                contextlib.redirect_stdout(io.StringIO()):
            return oldrecompiled.go_on(self.folder, parent=mock.Mock()), asked.call_count, opened.call_count

    def test_which_program_is_too_old(self):
        for name, kwargs, old in (("0.2.7's", {"carry": '"@end+Xh"'}, True), ("the first releases'", {}, True),
                                  ("0.3.0's", {"carry": '"@mod<N>+Xh"'}, False),
                                  ("a developer's build", {"builder": False}, False)):
            with self.subTest(name), tempfile.TemporaryDirectory() as folder:
                self.assertEqual(oldrecompiled.too_old(release(folder, **kwargs)), old)

    def test_the_question(self):
        program = release(self.folder, carry="")
        self.assertEqual(self.ask(program, True), (True, 1, 0))
        self.assertEqual(self.ask(program, False), (False, 1, 1))  # (No: the download page)

    def test_no_question(self):
        self.assertEqual(self.ask(None), (True, 0, 0))  # (DOSBox)
        self.assertEqual(self.ask(release(self.folder, carry="@mod")), (True, 0, 0))

    def test_no_window_to_ask_in_starts_the_game(self):
        self.assertEqual(self.ask(release(self.folder, carry=""), error=RuntimeError("no display")), (True, 1, 0))

    def test_the_sequel_that_starts_in_dosbox_instead(self):
        with mock.patch.object(launch, "recompiled_has_sequel", return_value=False):
            self.assertEqual(self.ask(release(self.folder, carry=""), wotr=True), (True, 0, 0))


if __name__ == "__main__":
    unittest.main()
