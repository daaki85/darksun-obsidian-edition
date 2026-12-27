"""Codex's #934: a Loader attached (Reconnect) to a running Shattered Lands with no game in its lock file chose
the freeze report's saves by the Options tab's engine for the next start, not the engine running: on Dark Sun
Recompiled (the game folder) with DOSBox chosen for next time, it bundled cloud_saves' copies, and the other way
round. The engine the game's memory shows decides now; Wake of the Ravager (no overlay) is the control."""
import json
import os
import sys
import tempfile
import time
import unittest
import zipfile
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from dsloader import freeze, gamereports, launch, ravager  # noqa: E402
import test_freeze as fixture  # noqa: E402


class RunningEngineTests(unittest.TestCase):
    def test_saves_by_the_running_engine(self):
        for sequel in (False, True):
            for native in (False, True):
                for next_native in (False, True):
                    with self.subTest(sequel=sequel, native=native, next_native=next_native), \
                            tempfile.TemporaryDirectory() as tmp:
                        game = os.path.join(tmp, "game")
                        cloud = os.path.join(game, "cloud_saves")
                        os.makedirs(cloud)
                        with open(os.path.join(game, "SAVE01.SAV"), "wb") as f:
                            f.write(b"local")
                        with open(os.path.join(cloud, "SAVE01.SAV"), "wb") as f:
                            f.write(b"overlay")
                        if sequel:
                            with open(os.path.join(game, "DSUN.EXE"), "wb") as f:
                                f.write(bytes(ravager.WOTR_SIZE))
                        program = os.path.join(tmp, "dsun")
                        with open(program, "wb") as f:
                            f.write(b"\x7fELF" + bytes(60))
                        settings = os.path.join(tmp, "settings.json")
                        with open(settings, "w") as f:
                            json.dump({"game_dir": game, "recompiled": program if next_native else False}, f)
                        mem, hdr = fixture.memory([])
                        mem[hdr:hdr + 8] = freeze.SEQUEL_SIG if sequel else freeze.HDR_SIG
                        if native:
                            fixture.recompiled(mem)

                        def read(a, n):
                            return bytes(mem[a:a + n])
                        self.assertEqual(freeze.is_recompiled(read), native)
                        with mock.patch.object(gamereports, "CRASH_DIR", tmp), \
                            mock.patch.multiple(launch, STARTED=None, STARTED_DIR=None, HERE=tmp,
                                                 SETTINGS=settings, GAME_LOCK=os.path.join(tmp, "game.lock"),
                                                 DBX_LOG=os.path.join(tmp, "no.log")), \
                                mock.patch.object(ravager, "find_dir", return_value=game), \
                                mock.patch.object(freeze, "WATCH_SECONDS", 0):
                            path = freeze.loader_report(read, None, "", "", time.time())
                        with zipfile.ZipFile(path) as z:
                            got = z.read("saves/SAVE01.SAV")
                        self.assertEqual(got, b"local" if native or sequel else b"overlay")

    def test_no_game_seen_keeps_saves_overlay(self):
        """No helper found in memory (SEQUEL None): the lock file's game or the Options tab's choice, as before."""
        seen = []
        with mock.patch.object(launch, "STARTED_DIR", None), mock.patch.object(launch, "STARTED", None), \
                mock.patch.object(launch, "saves_overlay", lambda settings=None: "chosen"), \
                mock.patch.object(freeze, "bundle_files", lambda d, w, overlay, logs: (seen.append(overlay), ([], []))[1]):
            freeze.loader_bundle({"game_dir": None}, None, True)
            freeze.loader_bundle({"game_dir": None}, False, True)
            freeze.loader_bundle({"game_dir": None}, False, False)
        self.assertEqual(seen, ["chosen", False, True])


if __name__ == "__main__":
    unittest.main()
