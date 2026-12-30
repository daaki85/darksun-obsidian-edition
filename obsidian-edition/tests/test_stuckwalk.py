import os
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dsloader import ring, stuckwalk  # noqa: E402

LOAD, DS = 0x100, 0x2000
BASE = (LOAD + stuckwalk.TABLE_SEG) * 16 + stuckwalk.TABLE_OFF
TRUSTEE = 43


class Guest:
    def __init__(self):
        self.mem = bytearray(0x100000)

    def read(self, at, n):
        return bytes(self.mem[at:at + n])

    def write(self, at, data):
        self.mem[at:at + len(data)] = data


class Game:
    def __init__(self):
        self.guest, self.load_seg, self.ds = Guest(), LOAD, DS
        self.clock, self.fight = 1000, False

    def game_time(self):
        return self.clock

    def in_combat(self):
        return self.fight

    def creature_name(self, who):
        return {20: "Trustee"}.get(who, "?")

    def entry(self, thing, order, script, address=3767):
        at = BASE + thing * stuckwalk.ENTRY
        self.guest.write(at, struct.pack("<H", order))
        self.guest.write(at + stuckwalk.ADDRESS, struct.pack("<I", address))
        self.guest.write(at + stuckwalk.FILE, struct.pack("<H", script))

    def order(self, thing):
        return struct.unpack("<H", self.guest.read(BASE + thing * stuckwalk.ENTRY, 2))[0]

    def place(self, thing, x, y):
        self.guest.write(DS * 16 + ring.POSITIONS + thing * ring.POSITION_SIZE, struct.pack("<HH", x, y))


class Items:
    def __init__(self, gd):
        pass

    def thing(self, t):
        return (2, 20) if t == TRUSTEE else (2, 5) if t == 10 else (0, 0)


class StuckWalkerTests(unittest.TestCase):
    def setUp(self):
        patch = mock.patch.object(ring, "Items", Items)
        patch.start()
        self.addCleanup(patch.stop)
        self.gd = Game()
        self.gd.entry(TRUSTEE, stuckwalk.WALK, 8)
        self.gd.place(TRUSTEE, 1464, 1400)
        self.w = stuckwalk.StuckWalkers()

    def later(self, seconds):
        """SECONDS of the game's clock with a look at each of them; who walked on."""
        out = []
        for _ in range(seconds):
            self.gd.clock += 1
            out += self.w.check(self.gd)
        return out

    def test_a_rest_is_no_standing_still(self):
        """The clock goes on by hours at one look: whoever was walking then has not stopped (2026-12-27)."""
        self.w.check(self.gd)
        self.assertEqual(self.later(5), [])
        self.gd.clock += 8 * 3600
        self.assertEqual(self.w.check(self.gd), [])
        self.assertEqual(self.later(stuckwalk.STILL_FOR - 1), [])
        self.assertEqual(self.later(1), ["Trustee"])

    def test_stuck_walk_taken_back(self):
        """A walk his script gave that hasn't moved him in STILL_FOR game seconds: no order."""
        self.assertEqual(self.w.check(self.gd), [])
        self.assertEqual(self.later(stuckwalk.STILL_FOR - 1), [])
        self.assertEqual(self.later(1), ["Trustee"])
        self.assertEqual(self.gd.order(TRUSTEE), 0)

    def test_the_party_in_the_way(self):
        """Shut in by the party (Mirlon leading them, 2026-12-30): sent on after WAY_SHUT, not STILL_FOR."""
        for member, square, wait in ((1, (1464 + 48, 1400 - 48), stuckwalk.WAY_SHUT), (1, (1464 + 49, 1400), stuckwalk.STILL_FOR),
                                     (2, (1464, 1400 + 16), stuckwalk.STILL_FOR)):  # (nobody in the third's place)
            with self.subTest(member=member, square=square):
                self.gd.entry(TRUSTEE, stuckwalk.WALK, 8)
                self.gd.place(1, 0, 0)
                self.gd.place(member, *square)
                self.w.forget()
                with mock.patch.object(Items, "thing", lambda it, t: (2, 20) if t in (1, TRUSTEE) else (0, 0)):
                    self.w.check(self.gd)
                    self.assertEqual(self.later(wait - 1), [])
                    self.assertEqual(self.later(1), ["Trustee"])

    def test_walking_left_alone(self):
        self.w.check(self.gd)
        for step in range(1, 6):
            self.gd.clock += 10
            self.gd.place(TRUSTEE, 1464, 1400 - 16 * step)
            self.assertEqual(self.w.check(self.gd), [])
        self.assertEqual(self.gd.order(TRUSTEE), stuckwalk.WALK)

    def test_not_in_fights_nor_without_a_script(self):
        self.gd.entry(10, stuckwalk.WALK, 0)  # (a walk of no script's: someone else's doing)
        self.w.check(self.gd)
        self.gd.fight = True
        self.gd.clock += 100
        self.assertEqual(self.w.check(self.gd), [])
        self.gd.fight = False
        self.assertEqual(self.w.check(self.gd), [])  # (the fight started the count again)
        self.assertEqual(self.later(100), ["Trustee"])
        self.assertEqual(self.gd.order(10), stuckwalk.WALK)

    def test_a_new_walk_at_the_same_place_has_its_own_time(self):
        """The object taken by another creature, or given another script, where the last one stood: its walk
        is counted from then (GitHub issue 1341)."""
        for who, script, address in ((21, 8, 3767), (20, 9, 3767), (20, 8, 4000)):
            with self.subTest(who=who, script=script, address=address):
                self.gd.entry(TRUSTEE, stuckwalk.WALK, 8)
                self.w.forget()
                self.assertEqual(self.w.check(self.gd), [])
                self.assertEqual(self.later(stuckwalk.STILL_FOR - 1), [])
                self.gd.entry(TRUSTEE, stuckwalk.WALK, script, address)
                with mock.patch.object(Items, "thing", lambda it, t: (2, who) if t == TRUSTEE else (0, 0)):
                    self.gd.clock += 1
                    self.assertEqual(self.w.check(self.gd), [])
                    self.assertEqual(self.later(stuckwalk.STILL_FOR - 1), [])
                    self.assertEqual(len(self.later(1)), 1)  # (it really stopped)
                self.assertEqual(self.gd.order(TRUSTEE), 0)

    def test_clock_back(self):
        """A save loaded (the clock gone back): counted again from then."""
        self.w.check(self.gd)
        self.gd.clock -= 500
        self.assertEqual(self.w.check(self.gd), [])
        self.assertEqual(self.later(stuckwalk.STILL_FOR), ["Trustee"])


class RavagerTests(unittest.TestCase):
    def test_the_sequels_table(self):
        """The sequel's dice log rebinds the table (3F49:08A7h, its walk order's store at 1E194h) and the map
        things' places; its pass list runs it."""
        from dsloader import ravlog
        names = ravlog.rav_items()[stuckwalk]
        self.assertEqual((names["TABLE_SEG"], names["TABLE_OFF"]), (0x3F49, 0x08A7))
        self.assertEqual((names["POSITIONS"], names["POSITION_SIZE"]), (ravlog.RAV_POSITIONS, ravlog.RAV_POSITION_SIZE))
        wotr = os.environ.get("DSUN_WOTR")
        if wotr:
            with open(os.path.join(wotr, "DSUN.EXE"), "rb") as f:
                exe = f.read()
            self.assertEqual(exe[0x1E18C:0x1E19B], bytes.fromhex("6bdb13b8493f8ec026c787a7080f00"))


if __name__ == "__main__":
    unittest.main()
