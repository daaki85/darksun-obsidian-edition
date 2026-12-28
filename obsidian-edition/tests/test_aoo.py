"""The threatened squares (dsloader/aoo.py): the squares a walk to draws an attack of opportunity, by the
helpers' rule (DSCLOG's and DSCLOG2's ATTACKS OF OPPORTUNITY), the red bitmap given to them, and the count
over the member whose turn it is."""
import struct
import unittest

from dsloader import aoo, game, squares

from test_squares import DS, HDR, LOAD, Game as SquaresGame

TAIL_SEG = 0x9800
PAIRS_OFF, SQ_AOO_OFF, HDR_IN_SEG = 0x700, 0x40, 0x14  # (AOO_PAIRS in the segment, SQ_AOO in the tail)
MOVER = 1
FOE, FOE2 = 20, 21


class Game(SquaresGame):
    """test_squares' fight, with foes FOE and FOE2 on squares of their own, each a blow left, and the
    helper's AOO_PAIRS (all free) and SQ_AOO."""

    def __init__(self, **kw):
        super().__init__(turn=MOVER, **kw)
        self.status = {}
        self.effect_list = []
        mem = self.guest.mem
        struct.pack_into("<H", mem, HDR + aoo.TSR_HDR_OFF, HDR_IN_SEG)
        struct.pack_into("<HH", mem, HDR + aoo.TSR_AOO_PAIRS_OFF, PAIRS_OFF, 0)
        struct.pack_into("<H", mem, HDR + aoo.TSR_SQ_AOO_OFF, SQ_AOO_OFF)
        struct.pack_into("<H", mem, HDR + aoo.TSR_TAIL_SEG, TAIL_SEG)
        self.pairs_at = HDR - HDR_IN_SEG + PAIRS_OFF
        mem[self.pairs_at:self.pairs_at + 2 * aoo.PAIRS] = b"\xff" * 2 * aoo.PAIRS
        self.place(FOE, 50, 49)  # (north of the mover)
        self.place(FOE2, 60, 60)  # (far off)
        self.blows(FOE, 1)
        self.blows(FOE2, 1)

    def blows(self, creature, n):
        self.guest.mem[(LOAD + aoo.REACT_SEG) * 16 + aoo.REACT_OFF + creature] = n

    def effects(self):
        return self.effect_list

    def creature(self, index):
        rec = bytearray(game.CREATURE_SIZE)
        rec[game.CREATURE_STATUS] = self.status.get(index, 0)
        return bytes(rec)

    def red(self):
        """SQ_AOO as written: the squares it marks (SQ_MAP's origin)."""
        data = self.guest.read(TAIL_SEG * 16 + SQ_AOO_OFF, squares.MAP_BYTES - 2)
        left, top = self.guest.read(HDR - squares.PSP_BYTES + squares.SQ_MAP_PSP, 2)
        return {(left + bit % squares.SIDE, top + bit // squares.SIDE)
                for bit in range(squares.SIDE * squares.SIDE) if data[bit // 8] >> bit % 8 & 1}


class RouteTests(unittest.TestCase):
    def test_diagonal_steps_first(self):
        self.assertEqual(aoo.route((0, 0), (3, 1)), [(0, 0), (1, 1), (2, 1), (3, 1)])
        self.assertEqual(aoo.route((5, 5), (5, 3)), [(5, 5), (5, 4), (5, 3)])
        self.assertEqual(aoo.route((5, 5), (5, 5)), [(5, 5)])

    def test_blows(self):
        """A foe strikes as a step leaves the squares beside it (diagonals too), once whatever the way."""
        foes = {FOE: (50, 49)}
        self.assertEqual(aoo.blows(aoo.route((50, 50), (50, 52)), foes), {FOE})
        self.assertEqual(aoo.blows(aoo.route((50, 50), (51, 50)), foes), set())  # (still beside it)
        self.assertEqual(aoo.blows(aoo.route((50, 50), (52, 48)), foes), {FOE})  # (by 51,49: beside, then not)
        self.assertEqual(aoo.blows(aoo.route((52, 52), (52, 54)), foes), set())  # (never beside it)
        self.assertEqual(aoo.blows(aoo.route((47, 50), (53, 50)), foes), {FOE})  # (walking past it)

    def test_count_line(self):
        self.assertEqual(aoo.count_line(1), "1 attack of opportunity")
        self.assertEqual(aoo.count_line(2), "2 attacks of opportunity")


class ThreatTests(unittest.TestCase):
    def test_foes_with_a_blow(self):
        gd = Game()
        self.assertEqual(aoo.threats(gd, HDR, MOVER, [FOE, FOE2]), {FOE: (50, 49), FOE2: (60, 60)})
        gd.blows(FOE2, 0)  # (none left this round, or its first turn not come)
        self.assertEqual(aoo.threats(gd, HDR, MOVER, [FOE, FOE2]), {FOE: (50, 49)})

    def test_struck_already_helpless_or_afraid(self):
        gd = Game()
        struct.pack_into("<H", gd.guest.mem, gd.pairs_at + 6, FOE | MOVER << 8)  # (it struck the mover)
        self.assertEqual(aoo.threats(gd, HDR, MOVER, [FOE]), {})
        struct.pack_into("<H", gd.guest.mem, gd.pairs_at + 6, FOE | 3 << 8)  # (another member)
        self.assertEqual(set(aoo.threats(gd, HDR, MOVER, [FOE])), {FOE})
        gd.effect_list = [game.Effect(FOE, 0, game.AFRAID_EFFECT)]
        self.assertEqual(aoo.threats(gd, HDR, MOVER, [FOE]), {})
        gd.effect_list = [game.Effect(FOE, 0, game.PARALYZED_EFFECT)]
        self.assertEqual(aoo.threats(gd, HDR, MOVER, [FOE]), {})
        gd.effect_list = [game.Effect(FOE, 0, game.PETRIFIED_EFFECT)]
        self.assertEqual(aoo.threats(gd, HDR, MOVER, [FOE]), {})
        gd.effect_list, gd.status[FOE] = [], game.OUT_COLD
        self.assertEqual(aoo.threats(gd, HDR, MOVER, [FOE]), {})

    def test_a_helper_without_them(self):
        gd = Game()
        struct.pack_into("<H", gd.guest.mem, HDR + aoo.TSR_AOO_PAIRS_OFF, 0)
        self.assertEqual(aoo.threats(gd, HDR, MOVER, [FOE]), {})
        struct.pack_into("<H", gd.guest.mem, HDR + aoo.TSR_SQ_AOO_OFF, 0)
        self.assertIsNone(aoo.sq_aoo_at(gd.guest, HDR))

    def test_pairs_in_the_tail(self):
        """The sequel's AOO_PAIRS is in DSCLOG2's tail (ravlog sets PAIRS_IN_TAIL)."""
        gd = Game()
        at = TAIL_SEG * 16 + PAIRS_OFF
        gd.guest.mem[at:at + 2 * aoo.PAIRS] = b"\xff" * 2 * aoo.PAIRS
        struct.pack_into("<H", gd.guest.mem, at, FOE | MOVER << 8)
        before = aoo.PAIRS_IN_TAIL
        aoo.PAIRS_IN_TAIL = True
        try:
            self.assertEqual(aoo.threats(gd, HDR, MOVER, [FOE]), {})
        finally:
            aoo.PAIRS_IN_TAIL = before


class SquaresTests(unittest.TestCase):
    def test_red_squares(self):
        """Squares.update writes SQ_AOO with SQ_MAP: the squares in reach a walk to draws a blow."""
        gd = Game(points=30)
        enemies = [FOE, FOE2]
        from dsloader import rings
        real = rings.enemies
        rings.enemies = lambda _gd: enemies
        try:
            s = squares.Squares()
            s.update(gd, HDR, True, 1)
            near = gd.marked()
            want = {sq for sq in near if aoo.apart(sq, (50, 49)) > 1}
            self.assertEqual(gd.red(), want)
            self.assertIn((50, 52), gd.red())
            self.assertNotIn((51, 50), gd.red())
            gd.blows(FOE, 0)  # (its blow spent: the squares light again)
            s.update(gd, HDR, True, 1)
            self.assertEqual(gd.red(), set())
            self.assertEqual(gd.marked(), near)
        finally:
            rings.enemies = real


class Names:
    def __init__(self):
        self.shown = None

    def hover(self, guest, tsr_hdr, thing, text, colour, now):
        self.shown = (thing, text) if thing is not None else None


class CountTests(unittest.TestCase):
    def pointer(self, gd, col, row, mode=1, under=0xFFFF):
        from dsloader import hover, targeting, usable
        mem = gd.guest.mem
        struct.pack_into("<HH", mem, DS * 16 + hover.ON_MAP, 1, under)
        struct.pack_into("<H", mem, DS * 16 + hover.MODE, mode)
        struct.pack_into("<hh", mem, DS * 16 + targeting.CAMERA, 0, 0)
        struct.pack_into("<hh", mem, DS * 16 + targeting.POINTER, col * 16 + 8, row * 16 + 8)

    def test_new_mover_uses_its_own_strike_history(self):
        gd, count, names = Game(points=30), aoo.Count(), Names()
        struct.pack_into("<H", gd.guest.mem, gd.pairs_at, FOE | 2 << 8)
        self.pointer(gd, 50, 52)
        count.update(gd, HDR, True, 1.0, names, [FOE], False)
        self.assertEqual(names.shown, (MOVER, "1 attack of opportunity"))
        gd.turn = 2
        gd.place(2, 51, 50)
        gd.points(30)
        self.pointer(gd, 51, 52)  # leaves reach of the foe who already struck this member
        count.update(gd, HDR, True, 1.1, names, [FOE], False)
        self.assertIsNone(names.shown)

    def test_over_the_member(self):
        gd, c, names = Game(points=30), aoo.Count(), Names()
        self.pointer(gd, 50, 52)
        c.update(gd, HDR, True, 1.0, names, [FOE], False)
        self.assertEqual(names.shown, (MOVER, "1 attack of opportunity"))
        self.pointer(gd, 51, 50)  # (still beside the foe: none)
        c.update(gd, HDR, True, 1.1, names, [FOE], False)
        self.assertIsNone(names.shown)
        self.pointer(gd, 50, 52)
        c.update(gd, HDR, True, 1.2, names, [FOE], True)  # (the chance to hit's label up: not ours)
        self.assertIsNone(names.shown)
        c.update(gd, HDR, True, 1.3, names, [FOE], False)
        self.assertIsNotNone(names.shown)
        self.pointer(gd, 50, 52, mode=4)  # (the sword: an attack, not a walk)
        c.update(gd, HDR, True, 1.4, names, [FOE], False)
        self.assertIsNone(names.shown)
        self.pointer(gd, 50, 58)  # (out of reach: no count)
        c.update(gd, HDR, True, 1.5, names, [FOE], False)
        self.assertIsNone(names.shown)

    def test_not_over_a_change_of_shape(self):
        from dsloader import hover
        gd, count, names = Game(points=30), aoo.Count(), Names()

        def shown(now, changing=False):
            count.update(gd, HDR, True, now, names, [FOE], False, changing)
            return names.shown is not None

        self.pointer(gd, 50, 52)
        self.assertTrue(shown(1.0))
        struct.pack_into("<H", gd.guest.mem, DS * 16 + hover.ON_MAP, 2)  # (the USE screen)
        self.assertFalse(shown(2.0))
        self.pointer(gd, 50, 52)
        self.assertFalse(shown(2.1))  # (closed: the change has yet to start)
        self.assertFalse(shown(2.5, changing=True))
        self.assertFalse(shown(3.5, changing=True))
        self.assertFalse(shown(3.6))  # (its last picture, and the turn has yet to pass)
        self.assertTrue(shown(3.5 + aoo.Count.HELD))


if __name__ == "__main__":
    unittest.main()
