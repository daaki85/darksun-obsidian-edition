"""The Loader window's rows kept in step: the memory view's addresses near the start of RAM (#714) and the
party view's THAC0 row one cell a member when a save can't be read (#715). Needs tkinter (viewer's import)."""

import os
import struct
import sys
import tempfile
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import tkinter  # noqa: F401  (the only thing allowed to be missing: the viewer's own imports must not hide)
except ImportError:  # no tkinter in this Python
    viewer = None
else:
    from dsloader import viewer
from dsloader import game
from dsloader.guestmem import GuestMemory
from dsloader.process import FileMemory


@unittest.skipIf(viewer is None, "needs tkinter")
class ViewerRowTests(unittest.TestCase):
    def _hex(self, base):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "ram")
            with open(path, "wb") as f:
                f.write(bytes(range(128)))
            guest = GuestMemory(FileMemory(path), 0, 128)
            shown = []
            me = types.SimpleNamespace(guest=guest, layout=types.SimpleNamespace(hex_before=64, hex_after=16),
                                       prev_hex={}, changed_at={}, _hex_base=lambda: base,
                                       _set_hex_text=lambda text, marks: shown.append(text))
            viewer.Viewer._refresh_hex(me)
            guest.proc.close()
        return me, shown[0].splitlines()

    def test_a_record_near_the_start_of_ram_is_labelled_as_read(self):
        me, rows = self._hex(0x4)
        self.assertTrue(rows[0].startswith("-0004  00000000  00 01 02 03 04"), rows[0])
        self.assertEqual(me.hex_start, 0)
        self.assertEqual(len(me.hex_data), 4 + 16)  # (the end of the asked range kept)
        me, rows = self._hex(0x50)  # (a record far enough in: as before)
        self.assertTrue(rows[0].startswith("-0040  00000010  10 11"), rows[0])

    def test_a_failed_save_read_keeps_the_weapon_row_in_step(self):
        hit = lambda n: [types.SimpleNamespace(thac0=10 + n, name=f"weapon{n}")]

        def saves_now(index):
            if index == 1:
                raise struct.error("cut")
            return [types.SimpleNamespace(needs=9)]
        gd = types.SimpleNamespace(weapon_hits=hit, items_readable=lambda i: True, saves_now=saves_now)
        me = types.SimpleNamespace(ds=1, guest=None, _game_data=lambda: gd)
        slots = [(None, {"creature": 1000 + i * game.CREATURE_SIZE}) for i in range(4)]
        with mock.patch.object(game, "far_pointer", return_value=1000):
            (_, hits), (_, saves) = viewer.Viewer._now_rows(me, slots)
        self.assertEqual(hits, ["10 weapon0", "11 weapon1", "12 weapon2", "13 weapon3"])
        self.assertEqual(saves, ["9", "", "9", "9"])


if __name__ == "__main__":
    unittest.main()
