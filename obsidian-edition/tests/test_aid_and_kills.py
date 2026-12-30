"""Two of the book's rules in both games (the user's choices, 2026-12-29): Aid's hit points above the most go when the
spell ends (the helpers' AID_ENDS), and a foe's XP is shared by every living member (KILL_SHARE, with the program
patches kill_share, kill_paid, kill_rounds and kill_living). The game's own award, as patched, and the helpers' code run
in an emulated CPU (needs unicorn and nasm); the game's bytes come from DSUN_SL and DSUN_WOTR."""

import os
import shutil
import struct
import sys
import unittest
from typing import Dict, List, NamedTuple, Sequence, Tuple

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import gamepatch, ravager  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_HOOK_INTR, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:  # pragma: no cover
    Uc = None

DOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos")
TSR, CODE, AWARD, CREATURES, SHEETS, DS, SS = 0x1000, 0x3000, 0x4000, 0x4800, 0x4B00, 0x6000, 0x7000
BP, FRAME, HANDLE_FRAME = 0x600, 0x7F0, 0x680
NO_SIDE = 4  # (Shattered Lands' alone: the arena's script gives it to the party for the opening's show)
WATCHING = 9  # (a member on it, in the lists below)
OKAY, STUNNED, OUT_COLD, DYING, DEAD, ANIMATED, STONE, GONE = range(1, 9)


class Game(NamedTuple):
    folder: str
    asm: str
    patches: Sequence[gamepatch.Patch]
    site: str                       # the helper's label the site comes to
    kill: Tuple[int, int, int]      # the kill's award: its overlay's base, its start, its end
    award: Tuple[int, int, int]     # one member's: a base for the test, its start, where the drawing begins (left out)
    calls: Tuple[int, int, int]     # the far calls: the member's award, a member's creature and sheet, how many classes
    things: int                     # the things table, less DS's segment, x 16
    creatures: Tuple[int, int, int, int]  # pointer, size, status, side
    sheets: Tuple[int, int]         # pointer, size
    sides: Tuple[int, int, int]     # the party's, a charmed member's, a foe's
    effects: Tuple[int, int, int, int]  # the records' segment less DS's, start, count, the end's "no case" for the test
    aid: Tuple[int, int, int]       # Extra Hit Points' effect, Aid, Vampiric Touch


GAMES = {
    "sl": Game("DSUN_SL", "dsclog.asm", gamepatch.PATCHES, "ns_side", (0x56CC0, 0x592B2, 0x59319),
               (0x6B800, 0x6B817, 0x6B8EB), (0x0568005C, 0x00A032EF, 0x0628002F), (0x3972 - 0x4356) * 16 + 0xC36,
               (0x1665, 0x3A, 0x1C, 0x1D), (0x1661, 0x47), (1, 2, 2), (0x3BF6 - 0x4356, 0x106, 0x1E24, 0x788BB - 0x78788),
               (69, 80, 39)),
    "wotr": Game("DSUN_WOTR", "dsclog2.asm", ravager.PATCHES, "berserk_end_s", (0x5A920, 0x5D9E7, 0x5DA56),
                 (0x74490, 0x744A4, 0x7457C), (0x05E0005C, 0x00C83E64, 0x0690002F), (0x3F49 - 0x47E0) * 16 + 0xC33,
                 (0x19C9, 0x31, 0x14, 0x15), (0x19C5, 0x48), (0, 9, 9), (0x3E71 - 0x47E0, 0x24D, 0x2100, 0x12E9 - 0x1069),
                 (34, 127, 39)),
}


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class Rules(unittest.TestCase):
    def machine(self, game: Game):
        from test_dsclog_drawing import build
        exe, sym = build(os.path.join(DOS, game.asm))
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, exe[struct.unpack_from("<H", exe, 8)[0] * 16:])
        mu.mem_write(TSR * 16 + sym["tail_seg"], struct.pack("<H", TSR + sym["TAIL_PARAS"]))
        mu.mem_write(DS * 16 + game.creatures[0], struct.pack("<HH", 0, CREATURES))
        mu.mem_write(DS * 16 + game.sheets[0], struct.pack("<HH", 0, SHEETS))

        def site(uc, _number, _):  # (the helper's entry: past the site's number, which the dispatcher skips)
            sp, ip = uc.reg_read(r.UC_X86_REG_SP) - 6, uc.reg_read(r.UC_X86_REG_IP) + 1
            uc.mem_write(SS * 16 + sp, struct.pack("<HHH", ip, uc.reg_read(r.UC_X86_REG_CS), 2))
            uc.reg_write(r.UC_X86_REG_SP, sp)
            uc.reg_write(r.UC_X86_REG_CS, TSR)
            uc.reg_write(r.UC_X86_REG_IP, sym[game.site])
        mu.hook_add(UC_HOOK_INTR, site)
        return mu

    def creature(self, mu, game: Game, thing: int, status: int, side: int, hp: int = 0, most: int = 0) -> None:
        """THING's creature (THING + 3) and its sheet (THING + 1)."""
        _, size, at_status, at_side = game.creatures
        record = bytearray(size)
        struct.pack_into("<h2xH", record, 0, hp, thing + 1)
        record[at_status], record[at_side] = status, side
        mu.mem_write(CREATURES * 16 + (thing + 3) * size, bytes(record))
        mu.mem_write(DS * 16 + game.things + thing * 3, struct.pack("<BH", 2, thing + 3))
        mu.mem_write(SHEETS * 16 + (thing + 1) * game.sheets[1] + 8, struct.pack("<H", most))

    # --- a kill's XP

    def kill(self, name: str, worth: int, members: Sequence[Tuple[int, int]], classes: int = 1, script: int = 0,
             foe: int = 9) -> List[int]:
        """What each member gets for a foe of WORTH: (status, side: 0 the party's, 1 a charmed one's) for each; with SCRIPT
        the award is asked for that much each by a script instead. FOE's creature is number FOE + 3, a member's under 4."""
        game = GAMES[name]
        folder = os.environ.get(game.folder)
        if not folder:
            self.skipTest(game.folder + " names no game folder")
        with open(os.path.join(folder, "DSUN.EXE"), "rb") as f:
            exe = bytearray(f.read())
        for patch in game.patches:
            end = patch.offset + len(patch.original)
            if any(start <= patch.offset and end <= stop for _, start, stop in (game.kill, game.award)):
                self.assertEqual(bytes(exe[patch.offset:end]), patch.original, patch.name)
                exe[patch.offset:end] = patch.replacement
        mu = self.machine(game)
        award, find, count = game.calls
        base, start, stop = game.kill
        mu.mem_write(CODE * 16 + start - base, bytes(exe[start:stop]))
        award_base, award_start, award_stop = game.award
        mu.mem_write(AWARD * 16 + award_start - award_base, bytes(exe[award_start:award_stop]) + b"\x5e\xc9\xcb")
        linear = {value: (value >> 16) * 16 + (value & 0xFFFF) for value in game.calls}
        mu.mem_write(linear[award], b"\xea" + struct.pack("<HH", award_start - award_base, AWARD))
        for value in (find, count):
            mu.mem_write(linear[value], b"\xcb")
        for k, (status, side) in enumerate(members):
            self.creature(mu, game, k, status, NO_SIDE if side == WATCHING else game.sides[side])
        self.creature(mu, game, foe, DEAD, game.sides[2])
        mu.mem_write(SHEETS * 16 + (foe + 1) * game.sheets[1] + 4, struct.pack("<I", worth))

        def step(uc, address, _size, _):
            sp = SS * 16 + uc.reg_read(r.UC_X86_REG_SP)
            if address == linear[find]:  # (member, far word for the creature, far word for the sheet)
                k, creature, seg_c, sheet, seg_s = struct.unpack("<5H", uc.mem_read(sp + 4, 10))
                there = k < len(members)
                if there:
                    uc.mem_write(seg_c * 16 + creature, struct.pack("<H", k + 3))
                    uc.mem_write(seg_s * 16 + sheet, struct.pack("<H", k + 1))
                uc.reg_write(r.UC_X86_REG_AX, int(there))
            elif address == linear[count]:
                uc.reg_write(r.UC_X86_REG_AX, classes)
        mu.hook_add(UC_HOOK_CODE, step)
        halt = 0xFFF0
        mu.mem_write(CODE * 16 + halt, b"\xf4")
        args = struct.pack("<HHH", halt, CODE, foe + 3)
        mu.mem_write(SS * 16 + FRAME, args)
        for reg, value in dict(cs=CODE, ds=DS, es=0x1234, ss=SS, esp=FRAME, ebp=BP, esi=0x77, edi=0x88, eip=start - base,
                               eflags=2).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
        if script:
            for k in range(4):
                mu.mem_write(SS * 16 + FRAME, struct.pack("<HHHH", halt, CODE, k, script))
                mu.reg_write(r.UC_X86_REG_SP, FRAME)
                mu.reg_write(r.UC_X86_REG_CS, AWARD)
                mu.emu_start(AWARD * 16 + award_start - award_base, CODE * 16 + halt, count=100000)
        else:
            mu.emu_start(CODE * 16 + start - base, CODE * 16 + halt, count=100000)
        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_CS, r.UC_X86_REG_IP, r.UC_X86_REG_SP, r.UC_X86_REG_BP,
                                                   r.UC_X86_REG_SI, r.UC_X86_REG_DI)],
                         [CODE, halt, FRAME + 4, BP, 0x77, 0x88])
        return [struct.unpack("<i", mu.mem_read(SHEETS * 16 + (k + 1) * game.sheets[1], 4))[0] for k in range(len(members))]

    def test_every_living_member(self):
        for name in GAMES:
            with self.subTest(name):
                self.assertEqual(self.kill(name, 1000, [(OKAY, 0)] * 4), [250] * 4)
                self.assertEqual(self.kill(name, 1000, [(OKAY, 0), (STUNNED, 0), (OUT_COLD, 0), (DYING, 0)]), [250] * 4)
                self.assertEqual(self.kill(name, 1000, [(OKAY, 0), (OKAY, 1), (OUT_COLD, 1), (OKAY, 0)]), [250] * 4)

    def test_a_show_pays_nobody(self):
        """The arena's opening, which the party only watches, on no side: nothing for the rampager (issue 1970)."""
        self.assertEqual(self.kill("sl", 10000, [(OKAY, WATCHING)] * 4), [0] * 4)
        self.assertEqual(self.kill("sl", 270, [(OKAY, WATCHING), (DEAD, WATCHING)]), [0, 0])

    def test_the_deads_part_goes_to_the_others(self):
        for name in GAMES:
            for gone in (DEAD, ANIMATED, STONE, GONE):
                with self.subTest(name, gone=gone):
                    self.assertEqual(self.kill(name, 900, [(OKAY, 0), (gone, 0), (OUT_COLD, 0), (OKAY, 1)]), [300, 0, 300, 300])
            with self.subTest(name):
                self.assertEqual(self.kill(name, 900, [(OKAY, 0), (OKAY, 0)]), [450, 450])  # (a party of two)
                self.assertEqual(self.kill(name, 900, [(DEAD, 0), (DEAD, 0)]), [0, 0])

    def test_a_part_over_a_signed_word(self):
        """What two foes are worth in Shattered Lands (42,500) and one in the sequel (125,000), for one member alone."""
        for name in GAMES:
            for worth in (32767, 32768, 42500, 125000):
                with self.subTest(name, worth=worth):
                    paid = self.kill(name, worth, [(OKAY, 0), (DEAD, 0)])
                    self.assertEqual(paid[1], 0)
                    self.assertTrue(worth - 4 < paid[0] <= worth, paid)

    def test_a_charmed_member_pays_nothing(self):
        """A member killed on the foes' side: its sheet's +4 holds its species enemy (bit 30 set), or its experience."""
        for name in GAMES:
            for worth in (1 << 30 | 5 << 22, 40000):
                with self.subTest(name, worth=worth):
                    self.assertEqual(self.kill(name, worth, [(OKAY, 0)] * 3, foe=-1), [0, 0, 0])

    def test_a_script_pays_as_it_did(self):
        """The award's other callers, the scripts: whoever is up and on the party's side."""
        for name in GAMES:
            with self.subTest(name):
                self.assertEqual(self.kill(name, 0, [(OKAY, 0), (STUNNED, 0), (OUT_COLD, 0), (OKAY, 1)], script=500),
                                 [500, 500, 0, 0])
                self.assertEqual(self.kill(name, 0, [(OKAY, 0), (DEAD, 0)], classes=2, script=500), [250, 0])

    # --- Aid's end

    def aid_ends(self, name: str, hp: int, most: int, records: Sequence[Tuple[int, int, int, int, int]], handle: int,
                 effect: int = 0) -> Tuple[int, Dict[str, int]]:
        """Member 2's hit points after EFFECT (0: Extra Hit Points) with HANDLE ends; RECORDS (owner, spell, effect,
        handle, given)."""
        game = GAMES[name]
        mu = self.machine(game)
        self.creature(mu, game, 2, OKAY, game.sides[0], hp, most)
        gap, at, count, _ = game.effects
        rows = b"".join(struct.pack("<HHHBBBB", owner, 0, spell, eff, h, 9, given) for owner, spell, eff, h, given in records)
        mu.mem_write((DS + gap) * 16 + at, rows)
        mu.mem_write(DS * 16 + count, struct.pack("<H", len(records)))
        mu.mem_write(SS * 16 + BP, struct.pack("<HHHHH", HANDLE_FRAME, 0, 0, 2, effect or game.aid[0]))
        mu.mem_write(SS * 16 + HANDLE_FRAME + 8, struct.pack("<H", handle))
        mu.mem_write(CODE * 16, b"\xf4" * 0x2000)
        mu.mem_write(CODE * 16 + 0x800, b"\xcd\xf0\x00")
        for reg, value in dict(cs=CODE, ds=DS, es=0x1234, ss=SS, esp=FRAME, ebp=BP, esi=2, edi=0x88, edx=1, ebx=5,
                               ecx=6, eflags=2).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
        mu.emu_start(CODE * 16 + 0x800, CODE * 16 + 0x1FFF, count=100000)
        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_CS, r.UC_X86_REG_SP, r.UC_X86_REG_BP, r.UC_X86_REG_SI,
                                                   r.UC_X86_REG_DI, r.UC_X86_REG_DX, r.UC_X86_REG_BX, r.UC_X86_REG_CX,
                                                   r.UC_X86_REG_ES)],
                         [CODE, FRAME, BP, 2, 0x88, 1, 5, 6, 0x1234])
        self.assertEqual(mu.reg_read(r.UC_X86_REG_IP) - 1 - 0x803, game.effects[3])  # (on to the end's tail, as before)
        return struct.unpack("<h", mu.mem_read(CREATURES * 16 + 5 * game.creatures[1], 2))[0]

    def test_aid(self):
        for name, game in GAMES.items():
            extra, aid, touch = game.aid
            one = [(1, aid, extra, 9, 8), (2, 5, extra + 1, 3, 9), (2, aid, extra, 4, 8)]
            with self.subTest(name):
                self.assertEqual(self.aid_ends(name, 52, 48, one, 4), 48)
                self.assertEqual(self.aid_ends(name, 56, 48, one, 4), 48)
                self.assertEqual(self.aid_ends(name, 48, 48, one, 4), 48)
                self.assertEqual(self.aid_ends(name, 30, 48, one, 4), 30)
                self.assertEqual(self.aid_ends(name, -3, 48, one, 4), -3)
                self.assertEqual(self.aid_ends(name, 52, 48, one, 4, effect=extra + 1), 52)  # (another effect's end)
                self.assertEqual(self.aid_ends(name, 52, 48, one[:1], 9), 52)  # (someone else's)

    def test_life_draining(self):
        """Life Draining's hour over (The Complete Psionics Handbook, p. 52): what is over the most goes, Aid's stays."""
        for (name, game), drain in zip(GAMES.items(), (146, 243)):
            extra, aid, touch = game.aid
            with self.subTest(name):
                one = [(2, drain, extra, 3, 6)]
                self.assertEqual(self.aid_ends(name, 54, 48, one, 3), 48)
                self.assertEqual(self.aid_ends(name, 40, 48, one, 3), 40)
                self.assertEqual(self.aid_ends(name, 60, 48, one + [(2, aid, extra, 4, 8)], 3), 56)

    def test_aid_beside_another(self):
        """What a second Extra Hit Points gave stays until its own end; Vampiric Touch's end is as it was."""
        for name, game in GAMES.items():
            extra, aid, touch = game.aid
            both = [(2, touch, extra, 3, 10), (2, aid, extra, 4, 8)]
            with self.subTest(name):
                self.assertEqual(self.aid_ends(name, 66, 48, both, 4), 58)
                self.assertEqual(self.aid_ends(name, 55, 48, both, 4), 55)
                self.assertEqual(self.aid_ends(name, 66, 48, both, 3), 66)
                self.assertEqual(self.aid_ends(name, 52, 48, both[1:], 77), 48)  # (taken off by its number, no handle)


if __name__ == "__main__":
    unittest.main()
