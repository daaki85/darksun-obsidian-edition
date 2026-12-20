"""A lock a thief failed is out of reach until the thief gains a level (locks.py, DSCLOG's
LOCK_SITE), and a pocket the thief was caught at the same for that thief (pickpocket.caught_key), with Thieves as in
AD&D."""
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, gamepatch, locks, pickpocket  # noqa: E402
import test_dsclog as td  # noqa: E402
import test_dsclog_drawing as tdd  # noqa: E402


def load_tests(loader, tests, pattern):
    suite = loader.loadTestsFromTestCase(LoaderTests)
    suite.addTests(LockSiteTests(name) for name in sorted(vars(LockSiteTests)) if name.startswith("test_"))
    return suite


class FakeGame:
    def __init__(self, names, levels, region=0x29):
        self.names, self.levels, self._region = names, levels, region

    def creature_name(self, n):
        return self.names[n]

    def region(self):
        return self._region


class LoaderTests(unittest.TestCase):
    def setUp(self):
        self.level = pickpocket.thief_level
        pickpocket.thief_level = lambda gd, m: gd.levels[m]

    def tearDown(self):
        pickpocket.thief_level = self.level

    def test_patch(self):
        p = next(x for x in gamepatch.PATCHES if x.name == "lock_retry")
        self.assertEqual((p.offset, p.original.hex()), (0x803D3, "8946fe"))
        self.assertEqual(p.replacement, bytes((0xCD, 0x98, gamepatch.LOCK_SITE)))
        self.assertEqual(gamepatch.LOCK_SITE, gamepatch.NS_IMAGE + 112)

    def test_barred_at_the_level_failed_only(self):
        gd = FakeGame(["Cilla", "Gerakis", "K'ratchek", "Cermak"], [4, 1, 1, 1])
        tried = {locks.key("Cilla", 0x29, 200, "Cilla", 4), locks.key("Cilla", 0x29, 201, "Cilla", 3),
                 locks.key("Cilla", 0x1A, 202, "Cilla", 4), locks.key("Cilla", 0x29, 203, "Gerakis", 1),
                 locks.key("Ester", 0x29, 204, "Cilla", 4), "Cilla|0x29|30|Kurzak"}
        rows = locks.barred(gd, tried)
        self.assertEqual(rows, [[(0x29, 200)], [(0x29, 203)], [], []])
        gd.levels[0] = 5  # (a level gained: the lock can be tried again)
        self.assertEqual(locks.barred(gd, tried)[0], [])

    def test_the_latest_kept(self):
        """More than LOCK_MAX locks failed at one level in a region: the latest LOCK_MAX by the game time
        they were failed at (DiceLog.picked_at), not the highest thing numbers (2026-11-27's code audit:
        a lock failed last, on a low thing number, could be tried again)."""
        gd = FakeGame(["Cilla", "Gerakis", "K'ratchek", "Cermak"], [4, 1, 1, 1])
        things = (300, 100, 400, 200, 50)  # (in the order failed)
        when = {locks.key("Cilla", 0x29, t, "Cilla", 4): 1000 + i for i, t in enumerate(things)}
        rows = locks.barred(gd, set(when), when)
        self.assertEqual(rows[0], [(0x29, t) for t in things[-locks.LOCK_MAX:]])
        self.assertIn((0x29, 50), rows[0])

    def test_a_damaged_old_key_is_left_out(self):
        """Codex #1158: an older key's number past the game's things (65736, which packs to 200) or not
        plain ASCII digits ("²") bars nothing and takes none of the LOCK_MAX places; a real one still bars."""
        gd = FakeGame(["Cilla", "Gerakis", "K'ratchek", "Cermak"], [4, 1, 1, 1])
        for bad in ("65736", "520", "²", "0x10", "-1", ""):
            with self.subTest(bad=bad):
                self.assertEqual(locks.barred(gd, {f"Cilla|lock|41|{bad}|Cilla|L4"}), [[], [], [], []])
                self.assertIsNone(locks.legacy_thing(bad))
        good = [100, 101, 102, 103]
        when = {locks.key("Cilla", 0x29, t, "Cilla", 4): 1000 + i for i, t in enumerate(good)}
        when[locks.key("Cilla", 0x29, 65736, "Cilla", 4)] = 2000  # (the newest, but no thing)
        self.assertEqual(locks.barred(gd, set(when), when)[0], [(0x29, t) for t in good])
        self.assertEqual(locks.legacy_thing("519"), 519)

    def test_a_lock_by_what_it_is(self):
        """A lock remembered by its object and place is barred under whatever thing number it has
        now (the game hands the numbers out again), and nowhere else."""
        gd = FakeGame(["Cilla", "Gerakis", "K'ratchek", "Cermak"], [4, 1, 1, 1])
        tried = {locks.key("Cilla", 0x29, "o1234@736,1376", "Cilla", 4)}
        now = locks.things_now
        try:
            locks.things_now = lambda g, ident: [377] if ident == "o1234@736,1376" else []
            self.assertEqual(locks.barred(gd, tried)[0], [(0x29, 377)])
            locks.things_now = lambda g, ident: []  # (not made on this map now)
            self.assertEqual(locks.barred(gd, tried)[0], [])
        finally:
            locks.things_now = now

    def test_table(self):
        data = locks.table([[(0x29, 200)], [], [(1, 2), (3, 4), (5, 6), (7, 8)], []])
        self.assertEqual(len(data), 4 * locks.LOCK_MAX * 4)
        self.assertEqual(struct.unpack_from("<4H", data, 0), (0x29, 200, 0xFFFF, 0xFFFF))
        self.assertEqual(struct.unpack_from("<8H", data, 32), (1, 2, 3, 4, 5, 6, 7, 8))
        self.assertEqual(set(data[16:32]), {0xFF})

    def test_caught_key_has_the_level(self):
        self.assertNotEqual(pickpocket.caught_key("a|41|30|Kurzak", "Cilla", 4),
                            pickpocket.caught_key("a|41|30|Kurzak", "Cilla", 5))


@unittest.skipIf(td.Uc is None, "unicorn not installed")
class LockSiteTests(td.NewSpellTests):
    """LOCK_SITE (803D3h's "mov [bp-2],ax"): the chance stored, and LOCK_NEVER for open locks by a
    party member on a lock (the region, the thing the script was started on) in its LOCK_BARRED."""

    def setUp(self):
        super().setUp()
        _, self.sym = tdd.build()
        mu = self.mu
        mu.mem_write(td.GAME_DS * 16 + 0x117C, struct.pack("<H", 0x29))
        mu.mem_write((td.GAME_DS - (0x4356 - game.TALK_SEG)) * 16 + game.TALK_TARGET, struct.pack("<H", 200))
        rows = [[], [(0x29, 200)], [(0x1A, 200), (0x29, 201)], []]
        mu.mem_write(td.TSR * 16 + self.sym["lock_barred"], locks.table(rows))

    def check(self, who, skill, chance=40):
        mu = self.mu
        mu.mem_write(td.SS * 16 + td.BP - 2, struct.pack("<h", 7))
        mu.mem_write(td.SS * 16 + td.BP + 6, struct.pack("<HH", who, skill))
        self.site(gamepatch.LOCK_SITE, eax=chance)
        return struct.unpack("<h", mu.mem_read(td.SS * 16 + td.BP - 2, 2))[0]

    def test_header_offset(self):
        self.assertEqual(struct.unpack("<H", self.mu.mem_read(td.TSR * 16 + self.sym["hdr"] + locks.TSR_LOCK_OFF, 2))[0],
                         self.sym["lock_barred"])

    def test_barred(self):
        self.assertEqual(self.check(1, locks.OPEN_LOCKS), locks.NEVER)

    def test_others_as_rolled(self):
        self.assertEqual(self.check(0, locks.OPEN_LOCKS), 40)  # (another member)
        self.assertEqual(self.check(2, locks.OPEN_LOCKS), 40)  # (that thing in another region; another thing here)
        self.assertEqual(self.check(1, 2), 40)  # (find/remove traps)
        self.assertEqual(self.check(30, locks.OPEN_LOCKS), 40)  # (not a party member)


if __name__ == "__main__":
    unittest.main()
