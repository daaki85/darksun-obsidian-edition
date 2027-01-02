"""Both helpers' SPREAD_TICK (the view, the walk arrow) and DSCLOG2's ROLL_MAX_HP, run in an emulated CPU. A fight over (or a game
loaded): the view goes to the leader when they are off the screen, and stays when they are on it. A
member the computer plays, with the eye or the sword on the pointer: the walk arrow put back; so too the eye after
a rest or a wait. A level gained in
Wake of the Ravager: the most hit points are worked out with the new level among the levels ever had, which are
then put back, as the game compares the two for the spell pick. Needs nasm and unicorn, else skipped."""

import os
import shutil
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:
    Uc = None

DOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos")
TSR, GAME_DS, SS, SP = 0x1000, 0x6800, 0xC000, 0x8000
BACK = 0xF000  # (the near way back: no code of the helpers' runs there)
SHEETS, CREATURES, CODE = 0x9000, 0xA000, 0xB000


class Helper:
    """The helper as loaded, the tail's segment set."""

    def __init__(self, asm):
        from test_dsclog_drawing import build
        exe, self.sym = build(os.path.join(DOS, asm))
        self.mu = Uc(UC_ARCH_X86, UC_MODE_16)
        self.mu.mem_map(0, 0x110000)
        self.mu.mem_write(TSR * 16, exe[struct.unpack_from("<H", exe, 8)[0] * 16:])
        self.mu.mem_write(TSR * 16 + self.sym["tail_seg"], struct.pack("<H", TSR + self.sym["TAIL_PARAS"]))

    def word(self, at, value):
        self.mu.mem_write(at, struct.pack("<h", value))

    def reg(self, name):
        return self.mu.reg_read(getattr(r, "UC_X86_REG_" + name.upper()))

    def run(self, name, stack, calls, back=None, **regs):
        """NAME run with the words STACK on its stack until it leaves for the first of them (or for BACK); each far call to a
        place of CALLS ({linear: what to do, given the call's words}) made there. The order of the calls."""
        mu, made = self.mu, []
        mu.mem_write(SS * 16 + SP, struct.pack(f"<{len(stack)}H", *stack))
        for reg, value in {**dict(ss=SS, sp=SP, cs=TSR, ds=GAME_DS, es=0, eflags=0x0202, bp=SP), **regs}.items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
        at = self.sym[name]
        for step in range(3000):
            cs = self.reg("cs")
            here = cs * 16 + (at if not step else self.reg("ip"))
            if here in calls:
                sp = SS * 16 + self.reg("sp")
                ip, back, *words = struct.unpack("<7h", mu.mem_read(sp, 14))
                made.append((here, words[:3]))
                calls[here]()
                mu.reg_write(r.UC_X86_REG_SP, self.reg("sp") + 4)
                mu.reg_write(r.UC_X86_REG_CS, back & 0xFFFF)
                mu.reg_write(r.UC_X86_REG_IP, ip & 0xFFFF)
                continue
            if step and self.reg("ip") in (stack[0], back):
                return made
            mu.emu_start(here, 0, count=1)
        raise AssertionError(f"{name} never came back")


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class ViewAfterAFight:
    def view(self, feet, camera, leader=0, fight=0):
        """The place the view is centred on once a fight is over, the leader's feet at FEET (None: not moved)."""
        h, ds = Helper(self.ASM), GAME_DS * 16
        h.word(ds + self.TURN, leader)
        h.mu.mem_write(ds + self.THINGS + self.STRIDE * leader + self.X, struct.pack("<2h", *feet))
        h.mu.mem_write(ds + self.CAMERA, struct.pack("<2h", *camera))
        h.word((GAME_DS - self.FIGHT) * 16 + 0x19, fight)
        h.mu.mem_write(TSR * 16 + h.sym["spread_due"], b"\1")
        h.word(TSR * 16 + h.sym["pointer_ds"], GAME_DS)
        h.word(ds + self.SCREEN, 1)  # (the map on the screen)
        centre, spread = ((GAME_DS - gap) * 16 + off for gap, off in (self.CENTRE, self.SPREAD))
        made = h.run("spread_tick", (BACK,), {centre: lambda: None, spread: lambda: None})
        self.assertEqual(h.reg("sp"), SP + 2)
        self.assertEqual([at for at, _ in made].count(spread), 0 if fight else 1)
        asked = [words for at, words in made if at == centre]
        return tuple(asked[0]) if asked else None

    def test_the_leader_off_the_screen(self):
        for camera in ((952, 1368), (1728, 1368), (400, 1368), (728, 1000), (728, 1600)):
            with self.subTest(camera):
                self.assertEqual(self.view((888, 1316), camera), (888, 1316, 1))

    def test_the_leader_at_the_top_edge(self):
        """Feet in the screen's first 24 lines: the figure above them can't be seen."""
        self.assertEqual(self.view((888, 1316), (728, 1296)), (888, 1316, 1))

    def test_the_leader_on_the_screen(self):
        for camera in ((728, 1212), (888, 1292), (569, 1117)):
            with self.subTest(camera):
                self.assertIsNone(self.view((888, 1316), camera))

    def test_a_fight_on(self):
        """The fight not over: nothing moves."""
        self.assertIsNone(self.view((888, 1316), (1728, 1368), fight=1))

    def test_no_member(self):
        """Whoever's turn it was is not of the party: the view left alone."""
        self.assertIsNone(self.view((888, 1316), (1728, 1368), leader=9))

    def arrow(self, mode, member=1, computer=True, fight=1, due=0, left=0):
        """The pointer's modes asked for in MEMBER's turn, the pointer's being MODE. DUE, LEFT: SPREAD_DUE before and after."""
        h, ds = Helper(self.ASM), GAME_DS * 16
        h.word(TSR * 16 + h.sym["pointer_ds"], GAME_DS)
        h.word(ds + self.SCREEN, 1)
        h.word(ds + self.TURN, member)
        h.word(ds + self.MODE, mode)
        h.mu.mem_write(TSR * 16 + h.sym["spread_due"], bytes((due,)))
        h.word((GAME_DS - self.FIGHT) * 16 + 0x19, fight)
        h.mu.mem_write(ds + self.CREATURES_AT, struct.pack("<2H", 0x10, CREATURES))
        size, flags = self.CREATURE
        for one in range(6):  # (every other creature with every other flag)
            on = 0x20 if computer else 0
            h.mu.mem_write(CREATURES * 16 + 0x10 + one * size + flags, bytes((on if one == member else 0x20 - on or 0xDF,)))
        gap, off = self.WALK
        made = h.run("spread_tick", (BACK,), {(GAME_DS - gap) * 16 + off: lambda: None})
        self.assertEqual(h.reg("sp"), SP + 2)
        self.assertEqual(h.mu.mem_read(TSR * 16 + h.sym["spread_due"], 1)[0], left)
        return [words[0] for _, words in made]

    def test_the_computers_turn_gets_the_walk_arrow(self):
        for mode in (2, 4):  # (the eye, the sword)
            for member in range(4):
                with self.subTest(mode=mode, member=member):
                    self.assertEqual(self.arrow(mode, member), [1])

    def test_an_item_held_or_an_aim_stays(self):
        for mode in (0, 1, 3, 5):
            with self.subTest(mode):
                self.assertEqual(self.arrow(mode), [])

    def test_the_players_turn_keeps_the_pointer(self):
        self.assertEqual(self.arrow(4, computer=False), [])
        self.assertEqual(self.arrow(2, computer=False), [])
        self.assertEqual(self.arrow(4, member=5), [])  # (an enemy's)
        self.assertEqual(self.arrow(4, fight=0), [])
        self.assertEqual(self.arrow(2, fight=0), [])

    def rest(self, mode=0, fight=0):
        """SPREAD_DUE after REST_PRE has begun a wait of an hour, of the game's MODE."""
        h, bp = Helper(self.ASM), SP + 0x40
        h.word((GAME_DS - self.FIGHT) * 16 + 0x19, fight)
        h.mu.mem_write(GAME_DS * 16 + self.CLOCK, struct.pack("<2H", 0, CREATURES))
        h.mu.mem_write(SS * 16 + bp + 6, struct.pack("<2H", mode, 0x101))
        h.run("rest_pre", (BACK, CODE, 0x0202), {}, back=BACK + self.OVER, bp=bp)  # (a wait goes past the rest)
        return h.mu.mem_read(TSR * 16 + h.sym["spread_due"], 1)[0]

    def test_a_rest_is_noted(self):
        self.assertEqual(self.rest(), 2)
        self.assertEqual(self.rest(mode=1), 0)  # (a healer's, not a night's)
        self.assertEqual(self.rest(fight=1), 0)  # (refused)

    def test_the_eye_after_a_rest_gets_the_walk_arrow(self):
        self.assertEqual(self.arrow(2, fight=0, due=2), [1])
        for mode in (0, 1, 3, 4, 5):  # (the sword, a thing held: the player's)
            with self.subTest(mode):
                self.assertEqual(self.arrow(mode, fight=0, due=2), [])


class ShatteredLands(ViewAfterAFight, unittest.TestCase):
    ASM, SCREEN, TURN, CAMERA = "dsclog.asm", 0x0BC9, 0x4979, 0x1178
    CLOCK, OVER = 0x9B72, 0x8099E - 0x80678
    THINGS, STRIDE, X, FIGHT = 0x6694, 0x20, 9, 0x4356 - 0x377E
    MODE, CREATURES_AT, CREATURE, WALK = 0x11B8, 0x1665, (0x3A, 0x21), (0x4356 - 0x0AC0, 0xD597)
    CENTRE, SPREAD = (0x4356 - 0x191F, 0x0281), (0x4356 - 0x1587, 0x3109)


class WakeOfTheRavager(ViewAfterAFight, unittest.TestCase):
    ASM, SCREEN, TURN, CAMERA = "dsclog2.asm", 0x0DAB, 0x426D, 0x1408
    CLOCK, OVER = 0x9C0C, 0x8D070 - 0x8CA85
    THINGS, STRIDE, X, FIGHT = 0x67BB, 0x25, 0x0A, 0x47E0 - 0x3C10
    MODE, CREATURES_AT, CREATURE, WALK = 0x1440, 0x19C9, (0x31, 0x18), (0x47E0 - 0x18C9, 0x2535)
    CENTRE, SPREAD = (0x47E0 - 0x1C5F, 0x01F3), (0x47E0 - 0x46BD, 0x002A)

    def test_the_most_hit_points_of_a_new_level(self):
        """The most hit points worked out with +39h as high as the new level, then +39h as it was; a level lost
        (+39h above +1Eh) stays counted as lost."""
        member, size = 2, 0x48
        for now, most, seen in (((9, 11, 0), (9, 10, 0), (9, 11, 0)), ((5, 0, 0), (7, 0, 0), (7, 0, 0))):
            with self.subTest(now=now, most=most):
                h, ds = Helper(self.ASM), GAME_DS * 16
                h.mu.mem_write(ds + 0x19C5, struct.pack("<4H", 0, SHEETS, 0, CREATURES))
                sheet, creature = SHEETS * 16 + member * size, CREATURES * 16 + member * 0x31
                h.word(sheet + 8, 78)
                h.word(sheet + 0x0A, 102)
                h.word(creature, 60)
                h.mu.mem_write(sheet + 0x1E, bytes(now))
                h.mu.mem_write(sheet + 0x39, bytes(most) + b"\x5A")
                got = []

                def worked_out():
                    got.append(tuple(h.mu.mem_read(sheet + 0x39, 3)))
                    for name in ("bx", "cx", "dx", "es"):  # (the game's routine changes them)
                        h.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), 0x1234)
                    h.mu.reg_write(r.UC_X86_REG_AX, 80)

                h.word(SS * 16 + SP + 0x20 + 6, member)
                h.run("roll_max_hp", (0x0100, CODE, 0x0202), {CODE * 16 + 0x100 + 0x95193 - 0x9506E: worked_out},
                      es=SHEETS, bx=member * size, cx=1, bp=SP + 0x20)
                self.assertEqual(got, [seen])
                self.assertEqual(bytes(h.mu.mem_read(sheet + 0x39, 4)), bytes(most) + b"\x5A")
                self.assertEqual(struct.unpack("<2h", h.mu.mem_read(sheet + 8, 4)), (80, 103))
                self.assertEqual(struct.unpack("<h", h.mu.mem_read(creature, 2))[0], 62)
                self.assertEqual(h.reg("sp"), SP + 6)


if __name__ == "__main__":
    unittest.main()
