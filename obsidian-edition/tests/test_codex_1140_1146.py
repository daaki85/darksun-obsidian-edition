"""Regressions for Codex's issues #1140 (a spell and a hit in one HP sample), #1141 (a party member named
as a monster), #1142 (a sale's refused write), #1143 (the music device field), #1144 (a shared icon),
#1145 (an unreadable picture) and #1146 (a level-0 power at 18)."""
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import cahulaks, fighttally, immunity, midiout, ravglow, ravshine, ring, sell  # noqa: E402
from dsloader.guestmem import WriteRefused  # noqa: E402


class SpellAndHit(unittest.TestCase):
    def test_the_spells_name_without_the_hit(self):
        m = fighttally.TAKES.match("  Mountain Stalker takes 6 from Fireball and 12 from the hit, now 12 HP")
        self.assertEqual((m.group("what"), m.group("n")), ("Fireball", "6"))


class NamedShadow(unittest.TestCase):
    def test_a_human_named_shadow_is_tangled(self):
        self.assertEqual(cahulaks.why_not("Shadow", 1, party=True), "")
        self.assertEqual(cahulaks.why_not("Shadow", 0), "nothing to tangle")  # (the monster still not)
        self.assertEqual(cahulaks.why_not("Shadow", 5, party=True), "too big (a half-giant)")


class MusicField(unittest.TestCase):
    def test_typed_text_is_read_whole(self):
        self.assertIsNone(midiout.parse("128: 0"))
        self.assertIsNone(midiout.parse("2: nonsense"))
        self.assertEqual(midiout.parse("129:1"), "129:1")

    def test_a_huge_number_is_no_device(self):
        self.assertIsNone(midiout.parse("9" * 5000))
        self.assertEqual(midiout.parse("0007"), 7)


class SharedIcon(unittest.TestCase):
    def test_an_icon_another_object_shows_is_left(self):
        def ojff(icon):
            rec = bytearray(ravshine.OJFF_ICON + 2)
            struct.pack_into("<H", rec, ravshine.OJFF_ICON, icon)
            return bytes(rec)
        objects = {("OJFF", 675): ojff(2326), ("OJFF", 600): ojff(2326), ("BMP ", 2326): b"not read"}
        self.assertEqual(ravshine.chunks(objects), {})


class UnreadablePicture(unittest.TestCase):
    def test_none_for_a_picture_that_cant_be_read(self):
        self.assertIsNone(ravglow._decoded({("BMP ", 1038): b""}, 1038))


class LevelZeroAt18(unittest.TestCase):
    def test_named_at_18(self):
        from test_immunity import Gd
        immunity.RULES = immunity.SL
        gd = Gd([1, 1], scores=[[12, 12, 12, 12, 18, 12], [12, 12, 12, 18, 12, 12]])
        self.assertEqual(immunity.reason(gd, 155, 0), "has WIS 18: immune to spell 155")
        self.assertEqual(immunity.reason(gd, 139, 1), "has INT 18: immune to spell 139")


class RefusedSale(unittest.TestCase):
    def test_a_refused_free_list_write_puts_everything_back(self):
        from test_sell import SellTests
        t = SellTests()
        t.setUp()
        guest, gd = t.gd.guest, t.gd
        before = bytes(t.m)
        write, head = guest.write, gd.ds * 16 + ring.FREE_ITEMS

        def refusing(addr, data):
            if addr == head:
                raise WriteRefused("refused")
            write(addr, data)
        guest.write = refusing
        try:
            with self.assertRaises(WriteRefused):
                sell.sell(gd, 0)
        finally:
            guest.write = write
        self.assertEqual(bytes(t.m), before)
        _, paid = sell.sell(gd, 0)
        self.assertEqual(paid, 30)
        self.assertEqual(t.pack(), [91, 92, 93])


if __name__ == "__main__":
    unittest.main()
