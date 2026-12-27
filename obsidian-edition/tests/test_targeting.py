import struct
import unittest

from dsloader import rings, targeting

HDR, BASE = 0x9000, 0x8000
DS = 0x2000
FOES = {42: (600, 500), 44: (300, 500), 45: (900, 900)}
ME = (500, 500)


class Guest:
    def __init__(self):
        self.mem = bytearray(0x110000)

    def read(self, at, n):
        return bytes(self.mem[at:at + n])

    def write(self, at, data):
        self.mem[at:at + len(data)] = data


class Game:
    def __init__(self):
        self.guest, self.ds = Guest(), DS
        for thing, (x, y) in list(FOES.items()) + [(0, ME)]:
            self.guest.write(DS * 16 + targeting.MAP_THINGS + thing * 32 + targeting.MAP_FEET, struct.pack("<HH", x, y))
        self.guest.write(DS * 16 + targeting.CAMERA, struct.pack("<HH", 400, 400))
        self.turn = 0
        self.outside = set()  # (the things with no place in the round's order)

    def combatants(self):
        return {thing: thing for thing in (0, *FOES)}

    def initiative(self, count):
        return [(-1, -1 if n in self.outside else 100) for n in range(count)]  # (all have acted)

    def in_combat(self):
        return True

    def whose_turn(self):
        return self.turn

    def combatant_creature(self, c):
        return None

    def press(self, tabs=0, backs=0):
        t, b = struct.unpack("<HH", self.guest.read(HDR + targeting.TSR_TAB, 4))
        self.guest.write(HDR + targeting.TSR_TAB, struct.pack("<HH", t + tabs, b + backs))

    def target(self):
        return struct.unpack("<H", self.guest.read(HDR + targeting.TSR_TARGET, 2))[0]


class TargetingTests(unittest.TestCase):
    def test_tab_steps_nearest_first(self):
        """Tab: the nearest enemy, then the next nearest...; Shift+Tab back; a new turn forgets."""
        gd, t = Game(), targeting.Targeting()
        foes = list(FOES)
        t.update(gd, HDR, True, foes)
        self.assertEqual(gd.target(), targeting.NONE)
        self.assertEqual(struct.unpack("<H", gd.guest.read(HDR + targeting.TSR_TARGET_ON, 2))[0], 1)
        gd.press(tabs=1)
        t.update(gd, HDR, True, foes)
        self.assertEqual(gd.target(), 42)  # (100 away)
        gd.press(tabs=1)
        t.update(gd, HDR, True, foes)
        self.assertEqual(gd.target(), 44)  # (200 away)
        gd.press(backs=1)
        t.update(gd, HDR, True, foes)
        self.assertEqual(gd.target(), 42)
        gd.turn = 1
        t.update(gd, HDR, True, foes)
        self.assertEqual(gd.target(), targeting.NONE)

    def test_presses_between_two_reads(self):
        """Tabs or Shift+Tabs pressed before the Loader reads them choose what as many single
        presses would, also before the first choice (#1219)."""
        foes = list(FOES)
        for tabs, backs in [(n, 0) for n in range(1, 9)] + [(0, n) for n in range(1, 9)]:
            with self.subTest(tabs=tabs, backs=backs):
                one, t1 = Game(), targeting.Targeting()
                t1.update(one, HDR, True, foes)
                for _ in range(tabs + backs):
                    one.press(tabs=int(tabs > 0), backs=int(backs > 0))
                    t1.update(one, HDR, True, foes)
                batch, t2 = Game(), targeting.Targeting()
                t2.update(batch, HDR, True, foes)
                batch.press(tabs=tabs, backs=backs)
                t2.update(batch, HDR, True, foes)
                self.assertEqual(batch.target(), one.target())
        gd, t = Game(), targeting.Targeting()
        t.update(gd, HDR, True, foes)
        gd.press(tabs=2)
        t.update(gd, HDR, True, foes)
        self.assertEqual(gd.target(), 44)
        gd, t = Game(), targeting.Targeting()
        t.update(gd, HDR, True, foes)
        gd.press(backs=2)
        t.update(gd, HDR, True, foes)
        self.assertEqual(gd.target(), 44)

    def test_only_those_in_the_fight(self):
        """A foe with no place in the round's order isn't chosen (a guard far off, one behind a locked door), but for one in view."""
        for outside, chosen in (({45}, [42, 44, 42]), ({44, 45}, [42, 42, 42]), ({42, 45}, [42, 44, 42]), (set(FOES), [42] * 3)):
            gd, t = Game(), targeting.Targeting()
            gd.outside = outside
            t.update(gd, HDR, True, list(FOES))
            for thing in chosen:
                gd.press(tabs=1)
                t.update(gd, HDR, True, list(FOES))
                with self.subTest(outside=outside):
                    self.assertEqual(gd.target(), thing)
        gd, t = Game(), targeting.Targeting()
        gd.outside = {45}
        t.update(gd, HDR, True, [45])
        gd.press(tabs=1)
        t.update(gd, HDR, True, [45])
        self.assertEqual(gd.target(), targeting.NONE)

    def test_far_one_scrolled_to(self):
        """Choosing one out of view has the view scrolled to it."""
        gd, t = Game(), targeting.Targeting()
        foes = [45]
        t.update(gd, HDR, True, foes)
        gd.press(tabs=1)
        t.update(gd, HDR, True, foes)
        self.assertEqual(struct.unpack("<hh", gd.guest.read(HDR + targeting.TSR_PAN, 4)), (500 - 160, 500 - 100))

    def test_only_the_chosen(self):
        """Rings switched to only the chosen one: the others unmarked."""
        gd = Game()
        gd.guest.write(HDR + rings.TSR_HDR_OFF, struct.pack("<H", HDR - BASE))
        gd.guest.write(HDR + rings.TSR_RING_TAB, struct.pack("<H", 0x100))
        gd.guest.write(HDR + rings.TSR_RED, struct.pack("<H", 0x400))
        gd.guest.write(HDR + 238, struct.pack("<H", 0x500))
        gd.guest.write(HDR + rings.TSR_FAR_SEG, struct.pack("<H", BASE // 16))  # (RING_TAB, RED, DAC: the far block)
        gd.creature = lambda i: b""
        r = rings.Rings()
        rings.enemies, saved = (lambda g: [42, 44]), rings.enemies
        try:
            r.update(gd, HDR, True, 1, chosen=44)
        finally:
            rings.enemies = saved
        table = gd.guest.read(BASE + 0x100, 520)
        self.assertEqual((table[42], table[44]), (0, rings.CHOSEN))

    def test_mode(self):
        """The Options tab's rings: none, or the chosen enemy's (the default, and for older
        settings, "all" among them)."""
        self.assertEqual(rings.mode({}), rings.ONLY_CHOSEN)
        self.assertEqual(rings.mode({"rings": True}), rings.ONLY_CHOSEN)
        self.assertEqual(rings.mode({"rings": "off"}), rings.OFF)
        self.assertEqual(rings.mode({"rings": "all"}), rings.ONLY_CHOSEN)

    def test_ring_table(self):
        table = rings.ring_table(44)
        self.assertEqual((table[42], table[44], table[45]), (0, rings.CHOSEN, 0))
        self.assertFalse(any(rings.ring_table(None)))

    def test_red_table(self):
        """A sand colour reddens to the palette's red one; a red one has none redder."""
        dac = bytearray(768)
        dac[20 * 3:20 * 3 + 3] = bytes((52, 40, 32))
        dac[21 * 3:21 * 3 + 3] = bytes((55, 20, 15))
        table = rings.red_table(bytes(dac))
        self.assertEqual(table[20], 21)
        self.assertEqual(table[21], 0)


if __name__ == "__main__":
    unittest.main()
