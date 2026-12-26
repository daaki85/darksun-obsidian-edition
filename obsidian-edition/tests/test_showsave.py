"""Show Save.bat (python -m dsloader save FILE): a Shattered Lands save's party, and a Wake of the
Ravager save's (its layout, its sheets the game's 42h made the Loader's 48h first), from the play kit's
saves (playtest/saves, beside the mod; skipped where they aren't)."""

import argparse
import io
import os
import struct
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import __main__ as cli, ravlog  # noqa: E402
from dsloader.gff import index_places  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAVES = os.path.join(HERE, "..", "playtest", "saves")
LAYOUT = os.path.join(HERE, "layouts", "shattered_lands.json")


def shown(path):
    out = io.StringIO()
    with redirect_stdout(out):
        cli.cmd_save(argparse.Namespace(file=path, layout=LAYOUT))
    rows = {}
    for line in out.getvalue().splitlines():
        label = line.split("  ")[0]
        rows[label] = line[len(label):].split()
    return rows


class ShowSaveTests(unittest.TestCase):
    def save(self, name):
        path = os.path.join(SAVES, name, "SAVE01.SAV")
        if not os.path.isfile(path):
            self.skipTest(f"no {path}")
        return path

    def test_shattered_lands(self):
        rows = shown(self.save("pens-after-arena"))
        self.assertEqual(rows["Name"], ["Gerakis", "K'ratchek", "Cermak", "Cilla"])
        self.assertEqual(rows["Max HP"], ["54", "19", "45", "15"])

    def test_wake_of_the_ravager(self):
        self.addCleanup(ravlog.restore_layout)  # (the sequel's layout, which the command leaves on)
        rows = shown(self.save("ravager-after-ambush"))
        self.assertEqual(rows["Name"], ["Ar'Anda", "Terrannus", "Thy'rokh", "Gerakis"])
        self.assertEqual(rows["Max HP"], ["48", "64", "75", "165"])
        self.assertEqual(rows["HP"], ["48", "1", "75", "143"])
        self.assertIn("Half-giant", " ".join(rows["Race"]))


# Each game's creature record as its save stores it: (size, name, sheet number), Shattered Lands' and the
# sequel's (game.py's names, as ravlog.apply_layout sets them).
RECORD = {"pens-after-arena": (0x3A, 0x28, 0x04), "ravager-after-ambush": (0x31, 0x21, 0x04)}


class OddNamesTests(unittest.TestCase):
    """A party member named "?" or "-" (the Loader's own marks for an unknown and an unreadable value)
    is still a party member, shown with the sheet its record names (Codex's #1200)."""

    def copy(self, save, edit):
        """A copy of SAVE's SAVE01.SAV with EDIT(data, offset of its creature table) done to it."""
        path = os.path.join(SAVES, save, "SAVE01.SAV")
        if not os.path.isfile(path):
            self.skipTest(f"no {path}")
        with open(path, "rb") as f:
            data = bytearray(f.read())
        edit(data, index_places(bytes(data), "SAVE")[5][1])
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        if save.startswith("ravager"):
            self.addCleanup(ravlog.restore_layout)  # (the sequel's layout, which the command leaves on)
        out = os.path.join(folder.name, "SAVE01.SAV")
        with open(out, "wb") as f:
            f.write(data)
        return out

    def test_leader_named_a_mark_is_shown(self):
        for save, hp in (("pens-after-arena", ["21", "12", "20", "15"]),
                         ("ravager-after-ambush", ["48", "1", "75", "143"])):
            _, name_at, _ = RECORD[save]
            for name in ("?", "-", "A"):
                with self.subTest(save=save, name=name):
                    def edit(data, table, name=name):
                        data[table + name_at:table + name_at + 2] = name.encode() + b"\0"
                    rows = shown(self.copy(save, edit))
                    self.assertEqual(rows["Name"][0], name)
                    self.assertEqual(rows["HP"], hp)

    def test_later_member_named_a_mark_reads_its_own_sheet(self):
        """Slot two named "?" and pointed at slot three's sheet: its Max HP is that sheet's, not the
        sheet that slot one's place plus the stride would give."""
        for save in RECORD:
            size, name_at, sheet_at = RECORD[save]
            with self.subTest(save=save):
                plain = shown(self.copy(save, lambda data, table: None))

                def edit(data, table):
                    third, = struct.unpack_from("<H", data, table + 2 * size + sheet_at)
                    data[table + size + name_at:table + size + name_at + 2] = b"?\0"
                    struct.pack_into("<H", data, table + size + sheet_at, third)
                rows = shown(self.copy(save, edit))
                self.assertEqual(rows["Name"][1], "?")
                self.assertEqual(rows["Max HP"][1], plain["Max HP"][2])
                self.assertNotEqual(rows["Max HP"][1], plain["Max HP"][1])

if __name__ == "__main__":
    unittest.main()
