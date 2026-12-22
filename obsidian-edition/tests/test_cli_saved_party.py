"""Read the archived parties through the public save command and check their stored HP."""
from pathlib import Path
import re
import struct
import subprocess
import sys
import unittest

EDITION = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EDITION))
from dsloader.gff import read_gff


class SavedPartyCommandTests(unittest.TestCase):
    def test_archived_parties(self):
        saves = EDITION.parent / "playtest" / "saves"
        for sample in ("pens-after-arena", "ravager-after-ambush"):
            self.assertTrue((saves / sample / "SAVE01.SAV").is_file())
        for path in sorted(saves.glob("*/*.SAV")):
            with self.subTest(save=path.parent.name):
                sequel = path.parent.name.startswith("ravager-")
                stride, name_offset = (0x31, 0x21) if sequel else (0x3A, 0x28)
                creatures = read_gff(path.read_bytes())["SAVE", 5]
                names, hp = [], []
                for slot in range(4):
                    base = slot * stride
                    field = creatures[base + name_offset:base + name_offset + 16]
                    name = field.split(b"\0", 1)[0].decode("cp437")
                    if name:
                        names.append(name)
                        hp.append(str(struct.unpack_from("<h", creatures, base)[0]))
                run = subprocess.run(
                    [sys.executable, "-m", "dsloader", "save", str(path)],
                    cwd=EDITION, capture_output=True, text=True, check=True,
                )
                rows = {}
                for line in run.stdout.splitlines():
                    label, *values = re.split(r" {2,}", line.rstrip())
                    rows[label] = values
                self.assertEqual(rows["Name"], names)
                self.assertEqual(rows["HP"], hp)
