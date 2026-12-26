"""Codex's #946: a Loader attached to a running Dark Sun Recompiled game, with no game in its lock file and
DOSBox chosen for the next start, took Shattered Lands' saves from cloud_saves: F5 wrote over slot 1 while
slot 5 was empty in the game folder, and F9 chose the empty slot 5. The overlay now goes by the engine the
dice log is attached to. Wake of the Ravager (its own folder) is the control."""

import json
import os
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import dicelog, freeze, launch, quicksave, ravager, ravlog
from test_dicelog import FakeGuest
from test_quicksave import SAVE


class QuickSaveEngineTests(unittest.TestCase):
    def keys(self, sequel, next_native, short=False):
        """F5's file name and F9's slot, each from a fresh dice log on a Recompiled guest (SHORT: its first
        read of the Recompiled mark a byte short, as a read cut off)."""
        out = []
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cloud = root / "cloud_saves"
            cloud.mkdir()
            (root / "DOSBOX").mkdir()
            (root / "DOSBOX/DOSBox.exe").touch()
            (root / "DSUN.EXE").write_bytes(bytes(ravager.WOTR_SIZE if sequel else 611408))
            program = root / "dsun"
            program.write_bytes(b"\x7fELF" + bytes(60))
            settings = root / "settings.json"
            settings.write_text(json.dumps({"game_dir": tmp, "recompiled": str(program) if next_native else False}))
            for n in range(1, 6):  # (1-4 in the game folder, oldest first; a newer 5 in cloud_saves only)
                path = (cloud if n == 5 else root) / quicksave.slot_file(n)
                path.write_bytes(SAVE)
                os.utime(path, (1700000000 + n,) * 2)
            with patch.multiple(launch, SETTINGS=str(settings), GAME_LOCK=str(root / "none.lock")):
                for key in (0, 1):
                    g = FakeGuest()
                    g.write(freeze.RECOMPILED_MARK_AT, freeze.RECOMPILED_MARK)
                    if short:
                        read, cut = g.read, []

                        def short_read(addr, size, read=read, cut=cut):
                            if addr == freeze.RECOMPILED_MARK_AT and not cut:
                                cut.append(addr)
                                return read(addr, size)[:-1]
                            return read(addr, size)
                        g.read = short_read
                    log = (ravlog.RavDiceLog if sequel else dicelog.DiceLog)(g)
                    try:
                        log.game_dir, log.tsr_hdr = tmp, 0x20000
                        log.game = SimpleNamespace(guest=log.guest, ds=0x5000, fight_on=lambda: False,
                                                   creature=lambda n: bytes(64), game_time=lambda: 1234, _word=lambda at: quicksave.ON_MAP)
                        log.quicksave.auto = False
                        lay = log.quicksave.layout

                        def word(field, value):
                            g.write(log.tsr_hdr + field, struct.pack("<H", value))
                        word(lay.tail_seg, 0x2800)
                        word(lay.save_off, 0x100)
                        log._quick_pass(False, 1.0)
                        if short:
                            self.assertEqual(log._quick_pass(False, 1.5), [])  # (the mark read whole now)
                        word(lay.seq + 2 * key, 1)
                        log._quick_pass(False, 2.0)
                        if key == 0:
                            out.append(bytes(g.read(0x28100, 10)))
                        else:
                            out.append(int.from_bytes(g.read(0x28100, 2), "little") + 1)  # (the row, for DSCLOG)
                    finally:
                        if sequel:
                            ravlog.restore_layout()
        return out

    def test_recompiled_running(self):
        for sequel in (False, True):
            for next_native in (True, False):
                with self.subTest(sequel=sequel, next_native=next_native):
                    self.assertEqual(self.keys(sequel, next_native), [b"SAVQ05.SAV", 4])

    def test_short_mark_read(self):
        """A short read of the mark waits for the next pass instead of taking the next start's engine."""
        for sequel in (False, True):
            with self.subTest(sequel=sequel):
                self.assertEqual(self.keys(sequel, False, short=True), [b"SAVQ05.SAV", 4])


if __name__ == "__main__":
    unittest.main()
