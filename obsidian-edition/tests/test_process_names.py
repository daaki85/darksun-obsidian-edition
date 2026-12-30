"""The Loader's process list on Linux reads every name, one outside the locale's encoding too: such a
name stopped the whole list, so neither game was found (Codex's #748)."""

import ctypes
import mmap
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import process  # noqa: E402


@unittest.skipUnless(sys.platform.startswith("linux") and os.path.isdir("/proc"), "Linux's /proc")
class ProcessNameTests(unittest.TestCase):
    def test_region_survives_a_mapped_filename_outside_utf8(self):
        # Enumerating maps needs only the PID. Leave /proc/self/mem unopened.
        proc = process.ProcessMemory.__new__(process.ProcessMemory)
        proc.pid = os.getpid()
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(os.fsencode(folder), b"map-\xff")
            with open(path, "w+b") as f:
                f.truncate(mmap.PAGESIZE)
                with mmap.mmap(f.fileno(), 0) as mapping:
                    address = ctypes.addressof(ctypes.c_char.from_buffer(mapping))
                    regions = list(proc.regions())
                    self.assertTrue(any(r.start <= address < r.end for r in regions))

    def test_a_name_outside_the_encoding_stops_nothing(self):
        sleep = shutil.which("sleep")
        if sleep is None:
            self.skipTest("no sleep program")
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, True)
        odd = os.path.join(os.fsencode(folder), b"odd\xffname")  # (not UTF-8)
        shutil.copy(sleep, odd)
        os.chmod(odd, 0o755)
        child = subprocess.Popen([odd, "30"])
        self.addCleanup(child.wait)
        self.addCleanup(child.kill)
        for _ in range(50):  # (its name set once it has started)
            with open(f"/proc/{child.pid}/comm", "rb") as f:
                if f.read().startswith(b"odd"):
                    break
            time.sleep(0.02)
        found = dict(process.list_processes())
        self.assertIn(child.pid, found)
        self.assertEqual(os.fsencode(found[child.pid]), b"odd\xffname")
        self.assertIn(os.getpid(), found)  # (the rest still listed)

    def test_an_ended_game_is_not_one_that_runs(self):
        """A dsun that has ended, but that its parent hasn't collected yet (<defunct>), counted as a running game."""
        sleep = shutil.which("sleep")
        if sleep is None:
            self.skipTest("no sleep program")
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, True)
        game = os.path.join(folder, "dsun")
        shutil.copy(sleep, game)
        os.chmod(game, 0o755)
        child = subprocess.Popen([game, "30"])
        self.addCleanup(child.wait)
        self.addCleanup(child.kill)

        def listed():
            return [name for pid, name in process.find_dosbox_processes() if pid == child.pid]

        def until(there):
            for _ in range(250):
                if there():
                    return True
                time.sleep(0.02)
            return False
        self.assertTrue(until(lambda: listed() == ["dsun"]))
        child.kill()
        stat = f"/proc/{child.pid}/stat"
        self.assertTrue(until(lambda: process.proc_state(stat) == b"Z"))  # (not collected: child.wait comes after)
        self.assertEqual(listed(), [])

    def test_ps_leaves_an_ended_one_out(self):
        """The same where there is no /proc (macOS), by the state ps gives."""
        said = b"  12 S    /Applications/DOSBox X.app/dosbox-x\n  13 Z+   dsun\n  14 R+   dsun\n"
        with mock.patch.object(subprocess, "run", return_value=mock.Mock(stdout=said)):
            self.assertEqual(process._ps_processes(), [(12, "dosbox-x"), (14, "dsun")])


if __name__ == "__main__":
    unittest.main()
