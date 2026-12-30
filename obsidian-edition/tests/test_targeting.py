import struct
import unittest
from types import SimpleNamespace
from unittest import mock

from dsloader import deathrules, dicelog, game, hover, rings, squares, stealth, targeting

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


class SilentGame(Game):
    """... with a pointer, creature records and effects."""
    held, barred, weak = (), (), False

    def __init__(self):
        super().__init__()
        self.records = {thing: bytes([thing]) * 0x3A for thing in (0, *FOES)}
        self.pointer()

    def pointer(self, mode=hover.WALK, under=targeting.NONE, on_map=1):
        self.guest.write(DS * 16 + hover.ON_MAP, struct.pack("<HH", on_map, under))
        self.guest.write(DS * 16 + hover.MODE, struct.pack("<H", mode))

    def combatant_creature(self, c):
        return c if c in self.records else None

    def creature(self, index):
        return self.records[index]

    def creature_name(self, index):
        return {0: "Jenna"}.get(index, f"Guard {index}")

    def effects(self):
        return [SimpleNamespace(owner=owner, id=next(n for n, name in game.EFFECT_NAMES.items() if name in names))
                for owners, names in ((self.held, targeting.HELD), (self.barred, targeting.BARRED)) for owner in owners]

    def enter(self):
        n, = struct.unpack("<H", self.guest.read(HDR + targeting.TSR_ATTACK, 2))
        self.guest.write(HDR + targeting.TSR_ATTACK, struct.pack("<H", n + 1))


class SilentTests(unittest.TestCase):
    """Enter, or an attack click, that does nothing: the log says why (playtest 2026-12-27, find 85)."""
    def setUp(self):
        self.gd, self.t, self.now, self.shoots = SilentGame(), targeting.Targeting(), 100.0, False
        self.at, self.map, self.passes = (10, 10, 120), bytes(squares.MAP_W * squares.MAP_H), 0xFFF0
        self.foot = {0: (10, 10, 10, 10), 42: (13, 10, 13, 10)}
        for patch in (mock.patch.object(squares, "mover", lambda gd: self.at),
                      mock.patch.object(squares, "walk_map", lambda gd: self.map),
                      mock.patch.object(stealth, "footprint", lambda gd, thing, creature: self.foot.get(thing, (90, 90, 90, 90)))):
            patch.start()
            self.addCleanup(patch.stop)
        self.tick()
        self.gd.press(tabs=1)
        self.tick()  # (42 chosen)

    def tick(self, seconds=0.1, passes=20):
        self.now += seconds
        self.passes += passes  # (of the map's main loop)
        self.gd.guest.write(HDR + dicelog.TSR_MAIN_TICKS, struct.pack("<H", self.passes & 0xFFFF))
        out = self.t.update(self.gd, HDR, True, list(FOES), shoots=lambda me, foe: self.shoots, now=self.now)
        return [line for line in out if not line.startswith("Chosen")]

    def test_enter(self):
        self.gd.enter()
        self.assertEqual(self.tick(), [])
        self.assertEqual(self.tick(2), ["Jenna can't reach Guard 42 this turn"])
        self.assertEqual(self.tick(2), [])  # (once)

    def test_a_busy_computer_is_waited_for(self):
        """The blow was still to come, and the log had said that the foe couldn't be reached (#1946's play)."""
        self.gd.enter()
        self.assertEqual(self.tick(passes=0) + self.tick(5, passes=1) + self.tick(5, passes=1), [])
        self.assertEqual(self.tick(passes=targeting.PASSES), ["Jenna can't reach Guard 42 this turn"])

    def test_the_games_own_words_come_and_go(self):
        """NO PATH FROM HERE is up for a moment, and the map isn't the screen on show meanwhile: the reason still comes (#1946)."""
        for before, after in ((2, 1), (1, 2)):
            self.setUp()
            self.gd.enter()
            self.gd.pointer(on_map=before)
            self.assertEqual(self.tick(), [])
            self.gd.pointer(on_map=after)
            self.assertEqual(self.tick(), [])
            self.gd.pointer()
            self.assertEqual(self.tick(2), ["Jenna can't reach Guard 42 this turn"])

    def test_the_long_way_round(self):
        """A foe down a corridor, a friend before it: Enter tells of the way round, and once more goes (2026-12-28)."""
        def told():
            return struct.unpack("<H", self.gd.guest.read(HDR + targeting.TSR_TARGET_ON, 2))[0]
        self.assertEqual(told(), targeting.ON)
        walls = bytearray(self.map)
        for col in range(9, 40):  # (a corridor along row 10, the way out of it to the west, the friend at 12)
            walls[9 * squares.MAP_W + col] = walls[11 * squares.MAP_W + col] = squares.BARRED
        walls[10 * squares.MAP_W + 12] = squares.BARRED
        self.map = bytes(walls)
        self.tick()
        self.assertEqual(told(), targeting.ASK_FIRST)
        self.gd.enter()
        self.assertEqual(self.tick() + self.tick(2),
                         ["Jenna can only reach Guard 42 the long way round, and not this turn. Press Enter again to set out"])
        self.assertEqual(told(), targeting.ON)
        self.gd.enter()
        self.assertEqual(self.tick() + self.tick(2), ["Jenna can't reach Guard 42 this turn"])
        self.gd.turn = 1
        self.tick()
        self.assertIsNone(self.t._told)

    def test_no_long_way(self):
        """No question for a foe far off in the open, one beside the member, one with no way to it, and one reached this turn."""
        open_map = bytes(squares.MAP_W * squares.MAP_H)
        shut = bytearray(open_map)
        for row in range(squares.MAP_H):
            shut[row * squares.MAP_W + 12] = squares.BARRED
        for foe, walk_map, points in (((60, 10, 60, 10), open_map, 120), ((11, 10, 11, 10), open_map, 120),
                                      ((14, 10, 14, 10), bytes(shut), 120), ((13, 10, 13, 10), open_map, 0)):
            self.foot[42] = foe
            with self.subTest(foe=foe):
                self.assertFalse(targeting.long_way_round(self.gd, 0, 42, walk_map, (10, 10, points)))

    def test_held_with_a_shot(self):
        self.gd.held = (0,)
        self.shoots = True
        self.gd.enter()
        self.assertEqual(self.tick() + self.tick(2),
                         ["Jenna can't move. To shoot, right-click until you have the attack pointer"])

    def test_no_attack_left(self):
        """A raised companion was told to right-click for the attack pointer, then that the shot wasn't clear (issue 1966)."""
        self.shoots, self.gd.held, self.gd.barred = True, (0,), (0,)
        for pointer in (hover.WALK, hover.ATTACK):
            self.gd.pointer(pointer)
            for weak, till in ((True, " until a rest, Heal or Free Action"), (False, "")):
                with mock.patch.object(deathrules, "weak", lambda gd, member: weak):
                    self.gd.enter()
                    self.assertEqual(self.tick() + self.tick(2), ["Jenna can't attack" + till])

    def test_no_attack_left_and_tab(self):
        """... and Tab had Enter attack; the chance to hit is dicelog's to leave out."""
        for barred, said in (((), "Chosen with Tab: Guard 42 (10794 HP) - Enter attacks it"), ((0,), "Chosen with Tab: Guard 42 (10794 HP)")):
            self.gd.barred = barred
            t = targeting.Targeting()
            with mock.patch.object(targeting, "strikes", return_value=True):
                t.update(self.gd, HDR, True, [42])
                self.gd.press(tabs=1)
                self.assertEqual(t.update(self.gd, HDR, True, [42]), [said])
        log = object.__new__(dicelog.DiceLog)
        log.tsr_hdr, log.game, log.hit_chance = HDR, self.gd, True
        with mock.patch.object(dicelog.hitchance, "predict", side_effect=AssertionError):
            self.assertEqual(log._swings(0, 42), [])

    def test_a_shot_is_known_with_the_chance_to_hit_off(self):
        """The reason doesn't hang on the switch that only hides the odds (Codex's review of #1899)."""
        log = object.__new__(dicelog.DiceLog)
        swing = SimpleNamespace(missile=True)
        with mock.patch.object(log, "_predict", return_value=[swing]):
            for log.hit_chance in (True, False):
                self.assertTrue(log._shoots(0, 42))
            self.assertEqual(log._swings(0, 42), [])
            swing.missile = False
            self.assertFalse(log._shoots(0, 42))

    def test_why(self):
        self.shoots = True
        self.gd.enter()
        self.assertEqual(self.tick() + self.tick(2),
                         ["Jenna can't reach Guard 42 this turn. To shoot, right-click until you have the attack pointer"])
        self.gd.pointer(hover.ATTACK)
        self.tick()
        self.gd.enter()
        self.assertEqual(self.tick() + self.tick(2), ["Jenna has no clear shot at Guard 42"])
        self.gd.held = (0,)
        self.gd.enter()
        self.assertEqual(self.tick() + self.tick(2), ["Jenna has no clear shot at Guard 42"])
        self.shoots = False
        self.gd.enter()
        self.assertEqual(self.tick() + self.tick(2), ["Jenna can't move, and Guard 42 is out of reach"])

    def test_a_blow_a_step_or_a_window_is_an_answer(self):
        def blow():
            self.gd.records[42] = b"\1" * 0x3A

        def step():
            self.gd.guest.write(DS * 16 + targeting.MAP_THINGS + targeting.MAP_FEET, struct.pack("<HH", 516, 500))

        for what in (blow, step, lambda: self.gd.pointer(on_map=2), lambda: self.gd.pointer(hover.LOOK)):
            self.setUp()
            self.gd.enter()
            self.tick()
            what()
            self.assertEqual(self.tick() + self.tick(2), [])

    def test_attack_click(self):
        """The attack pointer turned to the walk arrow with nothing else changed: a click on an enemy with no way to it."""
        def clicked(settled):
            self.setUp()
            self.gd.pointer(hover.ATTACK, 44)
            with mock.patch.object(hover, "inside", return_value=True):
                self.tick(settled)
                self.tick()
                self.gd.pointer(hover.WALK, 44)
                return self.tick() + self.tick(2)
        self.assertEqual(clicked(5), ["Jenna can't reach Guard 44 this turn"])
        self.assertEqual(clicked(0.5), [])  # (just after a blow or a step the arrow comes back by itself)


if __name__ == "__main__":
    unittest.main()
