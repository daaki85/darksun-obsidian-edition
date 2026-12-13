"""The CLI's saved search survives a failed write (#787), its display walks only the rows it prints
(#788), and `play` with a missing game folder ends with a failing status as `launch` does (#789)."""
import builtins
import io
import json
import os
import sys
import tempfile
import types
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from dsloader import __main__ as cli
from dsloader import launch
from dsloader.search import SearchSession


class SavedSearchWriteFails(unittest.TestCase):
    def test_a_write_that_fails_part_way_keeps_the_last_search(self):
        guest = mock.Mock()
        guest.snapshot.side_effect = [bytes([7, 0, 7]), bytes([6, 0, 7]), bytes([6, 0, 7])]
        real_open = builtins.open

        class Full(io.StringIO):  # (a disk that fills after the first few letters)
            def __init__(self, path):
                super().__init__()
                self.out = real_open(path, "w")

            def write(self, text):
                self.out.write(text[:8])
                self.out.flush()
                raise OSError(28, "No space left on device")

            def close(self):
                self.out.close()
                super().close()

        with tempfile.TemporaryDirectory() as folder:
            saved = Path(folder) / "search.json"
            with mock.patch.object(cli, "connect", return_value=guest), \
                    mock.patch.object(cli, "SEARCH_FILE", saved), \
                    redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                self.assertEqual(cli.main(["search", "u8", "7"]), 0)
                before = saved.read_text()

                def full_open(path, mode="r", *a, **k):
                    if "w" in mode:
                        return Full(path)
                    return real_open(path, mode, *a, **k)

                with mock.patch("builtins.open", full_open):
                    self.assertEqual(cli.main(["next", "decreased"]), 1)
                self.assertEqual(saved.read_text(), before)  # (the last search whole)
                self.assertEqual(os.listdir(folder), ["search.json"])  # (no half-written file left)
                self.assertEqual(cli.main(["next", "decreased"]), 0)  # (tried again: it works)
                self.assertEqual(SearchSession.load(saved).candidates, {0: 6})
                self.assertEqual(json.loads(saved.read_text())["type"], "u8")


class CandidatesShown(unittest.TestCase):
    def test_only_the_rows_shown_are_walked(self):
        for limit, rows in ((0, []), (1, ["0x00000010"]), (3, ["0x00000010", "0x00000020", "0x00000030"])):
            with self.subTest(limit=limit):
                walked = []

                class Counted(dict):
                    def items(self):
                        for pair in dict.items(self):
                            walked.append(pair)
                            yield pair

                session = SearchSession("u8", Counted({0x10: 1, 0x20: 2, 0x30: 3}))
                out = io.StringIO()
                with redirect_stdout(out):
                    cli._print_candidates(session, limit)
                lines = out.getvalue().splitlines()
                self.assertEqual(lines[0], "3 candidate(s)")
                self.assertEqual([line.split()[0] for line in lines[1:]], rows)
                self.assertEqual(len(walked), limit)


class PlayMissingFolder(unittest.TestCase):
    def test_play_fails_as_launch_does(self):
        stand_in = types.ModuleType("dsloader.viewer")
        stand_in.run = mock.Mock()
        for flag in ("--game-dir", "--ravager"):
            for command in ("play", "launch"):
                with self.subTest(command=command, flag=flag), tempfile.TemporaryDirectory() as folder:
                    missing = os.path.join(folder, "MISSING")
                    with mock.patch.object(launch, "SETTINGS", os.path.join(folder, "settings.json")), \
                            mock.patch.object(launch, "HERE", folder), \
                            mock.patch.object(launch, "launch") as engine, \
                            mock.patch.object(launch, "find_game_dir", return_value=None), \
                            mock.patch.dict(sys.modules, {"dsloader.viewer": stand_in, "tkinter": None}), \
                            redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()) as err:
                        result = cli.main([command, flag, missing])
                    self.assertEqual(result, 1)
                    engine.assert_not_called()
                    self.assertIn("MISSING", out.getvalue() + err.getvalue())  # (still told)


if __name__ == "__main__":
    unittest.main()
