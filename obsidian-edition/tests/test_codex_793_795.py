"""Two CLI search saves at once each put a whole file in place (#793), and a Linux process whose
thread name ends in half a UTF-8 letter is stopped and let go as any other (#795)."""
import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

from dsloader import process, search
from dsloader.search import SearchSession


class OverlappingSaves(unittest.TestCase):
    def test_two_saves_at_once_both_finish(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "search.json")
            first, second = SearchSession("u8", {1: 1}), SearchSession("u8", {2: 2})
            real_replace = os.replace
            calls = []

            def replace(src, dst):  # (the second save runs whole between the first's close and its replace)
                calls.append(src)
                if len(calls) == 1:
                    second.save(path)
                    self.assertEqual(SearchSession.load(path).candidates, {2: 2})
                real_replace(src, dst)

            with mock.patch.object(search.os, "replace", replace):
                first.save(path)  # (raised FileNotFoundError when both wrote search.json.part)
            self.assertEqual(SearchSession.load(path).candidates, {1: 1})
            self.assertNotEqual(calls[0], calls[1])
            self.assertEqual(os.listdir(folder), ["search.json"])


class StatRecords(unittest.TestCase):
    def test_state_read_past_a_cut_letter(self):
        cases = [(b"42 (worker-1234567\xc3) T 1 2 3\n", b"T"), (b"42 (a) b) S 1\n", b"S"),
                 (b"42 (dosbox) Z 1\n", b"Z"), (b"", None)]
        for record, state in cases:
            with self.subTest(record=record), tempfile.NamedTemporaryFile(delete=False) as f:
                f.write(record)
            try:
                self.assertEqual(process.proc_state(f.name), state)
            finally:
                os.remove(f.name)
        self.assertIsNone(process.proc_state("/nonexistent/stat"))

    @unittest.skipUnless(hasattr(signal, "SIGSTOP"), "stop_process is POSIX's: Windows suspends the threads instead")
    def test_a_failed_look_lets_the_process_go(self):
        with mock.patch.object(process.os, "kill") as kill, \
                mock.patch.object(process, "process_stopped", side_effect=RuntimeError("look failed")):
            with self.assertRaises(RuntimeError):
                process.stop_process(4242)
        self.assertEqual([c.args for c in kill.call_args_list], [(4242, signal.SIGSTOP), (4242, signal.SIGCONT)])


@unittest.skipUnless(sys.platform.startswith("linux") and os.path.isdir("/proc/self/task"), "Linux's /proc")
class RealChild(unittest.TestCase):
    CHILD = ("import os, threading, time\n"
             "def work():\n"
             "    with open(f'/proc/self/task/{threading.get_native_id()}/comm', 'wb') as f:\n"
             "        f.write(NAME)\n"
             "    time.sleep(60)\n"
             "threading.Thread(target=work, daemon=True).start()\n"
             "print('ready', flush=True)\n"
             "time.sleep(60)\n")

    def test_stopped_and_let_go(self):
        for name in (b"worker-123456\xc3\xa9", b"worker-1234567\xc3\xa9"):  # (the second cut after \xc3)
            with self.subTest(name=name):
                child = subprocess.Popen([sys.executable, "-c", f"NAME = {name!r}\n" + self.CHILD],
                                         stdout=subprocess.PIPE)
                try:
                    self.assertEqual(child.stdout.readline().strip(), b"ready")
                    time.sleep(0.1)
                    self.assertTrue(process.stop_process(child.pid))
                    os.kill(child.pid, signal.SIGCONT)
                    time.sleep(0.15)
                    self.assertFalse(process.process_stopped(child.pid))
                    self.assertTrue(process.process_running(child.pid))
                finally:
                    child.kill()
                    child.wait()


if __name__ == "__main__":
    unittest.main()
