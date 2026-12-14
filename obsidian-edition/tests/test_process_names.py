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


if __name__ == "__main__":
    unittest.main()
