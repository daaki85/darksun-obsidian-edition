"""Saving a portrait name must respect another Loader's settings transaction."""

import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from dsloader import launch


# Hold a real settings lock until the portrait writer encounters it or finishes.
OTHER = """
import sys
from dsloader import launch
launch.SETTINGS = sys.argv[1]
with launch._settings_file_lock():
    settings = launch.load_settings(strict=True)
    print('ready', flush=True)
    sys.stdin.readline()
    settings['pickpocketed'] = ['x@1']
    launch.save_settings(settings)
"""


class SpeakerSettingsTests(unittest.TestCase):
    def check_writer(self, write, read):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(
                launch, "SETTINGS", os.path.join(folder, "settings.json")):
            launch.save_settings({"game_dir": "original"})
            with subprocess.Popen([sys.executable, "-c", OTHER, launch.SETTINGS], cwd=ROOT,
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as other:
                self.assertEqual(other.stdout.readline().strip(), "ready")
                lock = launch._lock_file

                def try_lock(fd):
                    acquired = lock(fd)
                    if acquired is False:
                        other.stdin.close()
                    return acquired

                try:
                    with mock.patch.object(launch, "_lock_file", try_lock):
                        write()
                finally:
                    other.stdin.close()
                self.assertEqual(other.wait(timeout=10), 0)
            self.assertEqual(launch.pickpocketed(), ["x@1"])
            self.assertEqual(read(), {5: "Tarkon"})

    def test_manual_name(self):
        self.check_writer(lambda: launch.set_speaker_name(5, "Tarkon"), launch.speaker_names)

    def test_learned_name(self):
        self.check_writer(lambda: launch.add_learned_speakers({5: "Tarkon"}), launch.learned_speakers)
