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
                                       _set_hex_text=lambda text, marks: shown.append(text),
                                       hex_shown_base=base, _decode_picked=lambda: None)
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

    def test_a_byte_is_decoded_against_the_record_its_row_was_read_for(self):
        """Codex's #825: slot 1's record at 0x100, slot 2's at 0x200 (first bytes 0B and 16). A click
        after switching to slot 2 but before the next read decodes the row shown (slot 1's), and the
        read of slot 2 drops the pick rather than leave slot 1's value over slot 2's byte."""
        root = tkinter.Tk()
        self.addCleanup(root.destroy)
        root.withdraw()
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "ram")
            ram = bytearray(0x300)
            ram[0x100], ram[0x200] = 0x0B, 0x16
            with open(path, "wb") as f:
                f.write(ram)
            guest = GuestMemory(FileMemory(path), 0, 0x300)
            try:
                self._pick_follows_the_shown_row(root, guest)
            finally:
                guest.proc.close()  # (before the folder goes: Windows can't remove an open file)

    def _pick_follows_the_shown_row(self, root, guest):
        base = [0x100]
        me = types.SimpleNamespace(guest=guest, layout=types.SimpleNamespace(hex_before=0, hex_after=16),
                                   prev_hex={}, changed_at={}, _hex_base=lambda: base[0],
                                   hex_shown_base=None, hex_picked=None,
                                   hex=tkinter.Text(root), inspect=tkinter.StringVar(root))
        me.hex.tag_configure("selected")
        me.hex.index = lambda at: f"1.{viewer.HEX_PREFIX}"  # (the click lands on the row's first byte)
        for name in ("_set_hex_text", "_decode_picked", "_forget_pick"):
            setattr(me, name, types.MethodType(getattr(viewer.Viewer, name), me))
        refresh = lambda: viewer.Viewer._refresh_hex(me)
        click = lambda: viewer.Viewer.on_hex_click(me, types.SimpleNamespace(x=0, y=0))
        refresh()
        click()
        self.assertIn("offset +0x0: u8=11", me.inspect.get())
        base[0] = 0x200  # (slot 2 chosen: not read yet)
        click()
        self.assertIn("offset +0x0: u8=11", me.inspect.get())  # (the row shown is still slot 1's)
        refresh()
        self.assertEqual(me.inspect.get(), "Click a byte to decode it.")
        self.assertEqual(me.hex.tag_ranges("selected"), ())
        click()
        self.assertIn("offset +0x0: u8=22", me.inspect.get())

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
