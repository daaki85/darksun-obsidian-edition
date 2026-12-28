"""Mislead (337, ravhigh.MISLEAD) in Wake of the Ravager: DSCLOG2's double (HS_SUMMON, HS_BLADE, RAINBOW_HURT and
BERSERK_END's parts) run in an emulated CPU (needs unicorn and nasm, else skipped), the spell's record, and who may
learn it. The caster is unseen by the record's own Improved Invisibility; the double is the summons' creature, 4."""

import os
import struct
import shutil
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import game, kits, ravager, ravhigh, ravlog, ravspells
from test_far_init import ASMS, STACK_SEG, TSR, Machine, Uc

DS = 0x8000
FIGHTERS, CREATURES, SHEETS = DS + 0x3F49 - 0x47E0, 0x5000, 0x5800
WOTR = os.environ.get("DSUN_WOTR", "")
STUB = DS + 0x4671 - 0x47E0  # (568h's stub: entry 5Ch takes hit points off)
CASTER, FIGURE, SWORD = 2, 7, 88
RULE_NEW_SPELLS, BERSERK = 32, 7
BERSERK_CASE, NO_CASE = 0x120D - 0x1069, 0x12E9 - 0x1069  # (an effect's end: where the game goes on)
IRET_FLAGS = 0x202
SWORD_CODE = (ravhigh.SUMMON_SPELL[0], 0x86887)


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class DoubleTests(unittest.TestCase):
    def setUp(self):
        self.m = Machine(ASMS["DSCLOG2"])
        self.sym = self.m.sym
        self.put(TSR, self.sym["rules"], bytes((RULE_NEW_SPELLS,)))
        self.put(DS, 0x19C9, struct.pack("<HH", 0, CREATURES))
        self.put(DS, 0x19C5, struct.pack("<HH", 0, SHEETS))
        self.put(FIGHTERS, 0xC33 + CASTER * 3, struct.pack("<BH", 2, CASTER))
        caster = bytearray(49)
        struct.pack_into("<H", caster, 0, 77)
        struct.pack_into("<H", caster, 0x10, FIGURE)
        caster[0x21:0x28] = b"Gerakis"
        self.put(CREATURES, CASTER * 49, bytes(caster))

    def put(self, seg, off, data):
        self.m.mu.mem_write(seg * 16 + off, data)

    def get(self, seg, off, n):
        return bytes(self.m.mu.mem_read(seg * 16 + off, n))

    def run_site(self, name, spell=0, on=0, **regs):
        """The site's routine from its INT, back at STACK_SEG:0400h + what it adds to the way back."""
        self.m.set(CS=TSR, SS=STACK_SEG, SP=0x100, BP=0x200, DS=DS, **regs)
        self.put(STACK_SEG, 0x100, struct.pack("<HHH", 0x400 + on, STACK_SEG, IRET_FLAGS))
        self.put(STACK_SEG, 0x206, struct.pack("<H", spell))
        self.put(STACK_SEG, 0x400, b"\x90" * 0x400)
        end = {"at": None}
        from unicorn import UC_HOOK_CODE

        def stop(mu, address, size, _):
            end["at"] = address
            mu.emu_stop()
        hook = self.m.mu.hook_add(UC_HOOK_CODE, stop, begin=STACK_SEG * 16 + 0x400, end=STACK_SEG * 16 + 0xFFF)
        self.m.mu.emu_start(TSR * 16 + self.sym[name], 0, count=4000)
        self.m.mu.hook_del(hook)
        self.assertIsNotNone(end["at"], name)
        self.assertEqual(self.m.reg("SP"), 0x106)
        return end["at"] - STACK_SEG * 16 - 0x400

    def summon(self):
        self.put(STACK_SEG, 0x200 - 0x0C, struct.pack("<H", CASTER))
        return self.run_site("hs_summon_s", spell=ravhigh.MISLEAD, SI=0, DI=0)

    def test_the_cast_calls_the_double(self):
        """The cast of a spell on the caster alone goes to the summons' test for Mislead, past it for any other."""
        back = ravhigh.SELF_CAST[0] + 3
        for spell, to in ((ravhigh.MISLEAD, 0x7E6AD), (37, 0x7E70B)):
            ip = 0x1A1
            self.m.set(CS=TSR, SS=STACK_SEG, SP=0x100, BP=0x200, DS=DS, DI=spell, AX=5)
            self.put(STACK_SEG, 0x100, struct.pack("<HHH", ip, 0x6000, IRET_FLAGS))
            end = 0x6000 * 16 + ip + to - back
            self.m.mu.emu_start(TSR * 16 + self.sym["hs_summon_s"], end, count=200)
            self.assertEqual((self.m.reg("IP"), self.m.reg("SP"), self.m.reg("AX")), (ip + to - back, 0x106, 5))

    def appear(self):
        """The game's own part between the two sites: the summons' creature, 4, on its side."""
        self.put(FIGHTERS, 0xC3F, struct.pack("<BH", 2, 4))
        creature = bytearray(b"\x11" * 49)
        creature[0x15] = 4
        self.put(CREATURES, 4 * 49, bytes(creature))
        self.put(SHEETS, 4 * ravager.SHEET_SIZE, b"\x22" * ravager.SHEET_SIZE)
        self.run_site("hs_blade_s", AX=20, DX=0)

    def on(self):
        return self.get(TSR, self.sym["mislead_on"], 1)[0]

    def test_the_casters_own_figure(self):
        """The summoning routine's creature is the caster's own figure's object, past the switch, on the level's path."""
        self.assertEqual(self.summon(), SWORD_CODE[1] - (SWORD_CODE[0] + 3))
        self.assertEqual((self.m.reg("SI"), self.m.reg("DI")), (300 + FIGURE, SWORD))

    def test_one_summons_at_a_time(self):
        """With a summons out the routine goes on to the game's own refusal."""
        self.put(FIGHTERS, 0xC3F, b"\x02")
        self.assertEqual(self.summon(), 0)
        self.assertEqual(self.m.reg("DI"), ravhigh.MISLEAD)

    def test_the_double(self):
        """The caster's name and hit points, no attack, no weapon, and nothing but it changed."""
        self.summon()
        self.appear()
        creature = self.get(CREATURES, 4 * 49, 49)
        self.assertEqual(struct.unpack_from("<H", creature)[0], 77)
        self.assertEqual(creature[8:14], struct.pack("<H", 0x270F) * 3)
        self.assertEqual(creature[0x21:0x28], b"Gerakis")
        self.assertEqual((creature[2:8], creature[14:0x15], creature[0x16:0x21]), (b"\x11" * 6, b"\x11" * 7, b"\x11" * 11))
        sheet = self.get(SHEETS, 4 * ravager.SHEET_SIZE, ravager.SHEET_SIZE)
        self.assertEqual(struct.unpack_from("<HH", sheet, 8), (77, 77))
        self.assertEqual(sheet[0x24:0x28], bytes(4))
        self.assertEqual((sheet[:8], sheet[12:0x24], sheet[0x28:]), (b"\x22" * 8, b"\x22" * 24, b"\x22" * 32))
        self.assertEqual(self.on(), 1)

    def hurt(self, who, points):
        self.put(STACK_SEG, 0x206, struct.pack("<HH", who, points))
        self.m.set(CS=TSR, SS=STACK_SEG, SP=0x100, BP=0x200, DS=DS)
        self.run_site("rainbow_hurt", spell=who)
        return self.m.reg("DI"), self.m.reg("DX")

    def test_nothing_hurts_it(self):
        """No hit points off the double; off anyone else, or another creature in its place, as before."""
        self.summon()
        self.appear()
        self.assertEqual(self.hurt(4, 30), (4, 0))
        self.assertEqual(self.hurt(CASTER, 30), (CASTER, 30))
        self.put(CREATURES, 4 * 49 + 0x15, b"\x07")  # (a foe, in a later fight)
        self.assertEqual(self.hurt(4, 30), (4, 30))

    def pick(self, picked, seen):
        """Whom a foe that picked PICKED of SEEN strikes: the word it takes from its list."""
        at = 0x600 - 0x106
        self.m.set(CS=TSR, SS=STACK_SEG, SP=0x100, BP=0x600, DS=STACK_SEG, CX=7, SI=9, BX=at + 4 * seen.index(picked))
        self.put(STACK_SEG, at, b"".join(struct.pack("<HH", who, 0xEE) for who in seen))
        self.put(STACK_SEG, 0x5FE, struct.pack("<H", len(seen)))
        self.put(STACK_SEG, 0x60A, struct.pack("<H", 0x5555))
        ip = ravhigh.FOES_PICK[0] + 3 - 0x5A920
        self.put(STACK_SEG, 0x100, struct.pack("<HHH", ip, 0x6000, IRET_FLAGS))
        self.put(STACK_SEG, 0x19C9, struct.pack("<HH", 0, CREATURES))  # (the game's stack is in its data segment)
        self.m.mu.emu_start(TSR * 16 + self.sym["hs_summon_s"], 0x6000 * 16 + ip, count=400)
        self.assertEqual([self.m.reg(r) for r in ("IP", "SP", "BP", "BX", "CX", "SI")], [ip, 0x106, 0x600, 0x5555, 7, 9])
        return self.m.reg("AX")

    def test_foes_fall_for_the_double(self):
        """A foe that picks the caster strikes the double, if it is one of those it could pick; nobody else's blow moves."""
        self.assertEqual(self.pick(CASTER, (1, CASTER, 4)), CASTER)  # (no double out: a summons of another's)
        self.summon()
        self.appear()
        self.assertEqual(self.pick(CASTER, (1, CASTER, 4)), 4)
        self.assertEqual(self.pick(CASTER, (4, CASTER)), 4)
        self.assertEqual(self.pick(CASTER, (1, CASTER)), CASTER)
        self.assertEqual(self.pick(1, (1, CASTER, 4)), 1)

    def end(self, effect, who):
        code = bytes.fromhex("55 89e5 8b4606 2ea37000 8b4608 2ea37200 5d cb")  # (its two arguments kept at 70h)
        self.put(STUB, 0x5C, code)
        self.put(STUB, 0x70, bytes(4))
        self.put(STACK_SEG, 0x208, struct.pack("<H", effect))
        self.assertEqual(self.run_site("berserk_end_s", spell=who, SI=who),
                         BERSERK_CASE if effect == BERSERK else NO_CASE)
        return struct.unpack("<HH", self.get(STUB, 0x70, 4))

    def test_it_ends_with_the_spell(self):
        """The caster's Improved Invisibility over: the double sent off the map (10,000 points), once; not with another's,
        nor with another effect."""
        self.summon()
        self.appear()
        self.assertEqual(self.end(53, 1), (0, 0))
        self.assertEqual(self.end(BERSERK, CASTER), (0, 0))
        self.assertEqual(self.on(), 1)
        self.assertEqual(self.end(53, CASTER), (4, 10000))
        self.assertEqual(self.on(), 0)
        self.assertEqual(self.end(53, CASTER), (0, 0))

    def cast_again(self, who):
        """The site past the summoning call for Mislead cast by WHO: whether it goes to the summons' test."""
        back = ravhigh.SELF_CAST[0] + 3
        ip = 0x1A1
        self.m.set(CS=TSR, SS=STACK_SEG, SP=0x100, BP=0x200, DS=DS, DI=ravhigh.MISLEAD, SI=who, AX=5, ES=0x1234)
        self.put(STACK_SEG, 0x100, struct.pack("<HHH", ip, 0x6000, IRET_FLAGS))
        self.put(0x6000, 0, b"\xF4" * 0x1000)
        self.m.mu.emu_start(TSR * 16 + self.sym["hs_summon_s"], 0x6000 * 16 + 0xFFF, count=4000)
        self.assertEqual([self.m.reg(r) for r in ("SP", "AX", "ES")], [0x106, 5, 0x1234])
        to = self.m.reg("IP") - 1 - ip + back
        self.assertIn(to, (0x7E6AD, 0x7E70B))
        return to == 0x7E6AD

    def test_cast_again_the_double_stays(self):
        """The spell cast again by its caster: no summons for the game to refuse, and the old spell's end, as the new one
        takes its place, leaves the double (it went, and no other came: playtest 2026-12-28). The new one's end takes it off.
        Another caster, or one whose double is gone, goes on to the summons' test."""
        self.assertTrue(self.cast_again(CASTER))
        self.summon()
        self.appear()
        self.assertTrue(self.cast_again(CASTER + 1))
        self.assertFalse(self.cast_again(CASTER))
        self.assertEqual(self.end(53, CASTER), (0, 0))
        self.assertEqual(self.on(), 1)
        self.assertEqual(self.end(53, CASTER), (4, 10000))
        self.assertTrue(self.cast_again(CASTER))
        self.assertEqual(self.get(TSR, self.sym["mislead_again"], 1), b"\0")

    def test_cast_again_after_its_fight(self):
        """The double gone with its fight: the next cast summons as the first did."""
        self.summon()
        self.appear()
        self.put(FIGHTERS, 0xC3F, b"\x00")
        self.assertTrue(self.cast_again(CASTER))

    ASK, REFUSED = 0x0B1B, 0x0B69  # (the effects' add check in its segment: its start's way back, its own "no")

    def may_have(self, who, effect):
        """The add check's start for EFFECT on WHO: whether it goes on (True) or to the game's own refusal."""
        self.m.set(CS=TSR, SS=STACK_SEG, SP=0x100, BP=0x200, DS=DS, SI=who, DI=3, BX=0x4444, CX=0x13)
        self.put(STACK_SEG, 0x206, struct.pack("<HHH", who, 3, effect))
        self.put(STACK_SEG, 0x100, struct.pack("<HHH", self.ASK, 0x6000, IRET_FLAGS))
        self.put(0x6000, 0, b"\xF4" * 0x1000)
        self.m.mu.emu_start(TSR * 16 + self.sym["berserk_add_s"], 0x6000 * 16 + 0xFFF, count=4000)
        self.assertEqual([self.m.reg(r) for r in ("SP", "BP", "SI", "DI", "BX", "CX")], [0x106, 0x200, who, 3, 0x4444, 0x13])
        self.assertEqual(self.m.reg("AX"), effect)  # (the instruction the site replaced)
        at = self.m.reg("IP") - 1
        self.assertIn(at, (self.ASK, self.REFUSED))
        return at == self.ASK

    def test_no_effect_takes_hold_of_it(self):
        """Neither a mind flayer's Control Body (Controlled, 20) and hold (Paralyzed, 69), nor Berserk, nor a friend's
        Haste and Blur: a turned double was a foe that could be hurt, killed and outlive its caster (playtest 2026-12-28).
        Everybody else has them as before, and so has a creature in the double's place that isn't one."""
        effects = (20, 69, BERSERK, 21, 24, 60, 9)
        for effect in effects:
            self.assertTrue(self.may_have(4, effect))  # (no double out)
        self.summon()
        self.appear()
        for effect in effects:
            self.assertFalse(self.may_have(4, effect), effect)
            for who in (0, CASTER, 5, 31):
                self.assertTrue(self.may_have(who, effect), (who, effect))
        self.put(CREATURES, 4 * 49 + 0x15, b"\x07")  # (a foe, in a later fight)
        self.assertTrue(self.may_have(4, 20))

    @unittest.skipUnless(os.path.isdir(WOTR), "needs the sequel's files (DSUN_WOTR)")
    def test_the_checks_own_no(self):
        """The game's bytes there: the check's start as the patch expects it, and AL 0 and its way out where it is sent."""
        with open(os.path.join(WOTR, "DSUN.EXE"), "rb") as f:
            exe = f.read()
        p = next(p for p in ravager.PATCHES if p.name == "mislead_no_effect")
        self.assertEqual(exe[p.offset:p.offset + 6], p.original + bytes.fromhex("8946f8"))
        start = p.offset + 3 - self.ASK
        self.assertEqual(exe[start + 0xAF9:start + 0xAFC], bytes.fromhex("558bec"))
        self.assertEqual(exe[start + self.REFUSED:start + self.REFUSED + 5], bytes.fromhex("b000e94204"))

    def test_a_later_summons_is_no_double(self):
        """The double gone with its fight: the next summons can be hurt."""
        self.summon()
        self.appear()
        self.put(FIGHTERS, 0xC3F, b"\x00")
        self.run_site("hs_summon_s", spell=SWORD, SI=0, DI=0)
        self.assertEqual(self.on(), 0)


class SpellTests(unittest.TestCase):
    def test_who_learns_it(self):
        """6th level, for a preserver (test_ravshinobi's test_high_page), a thief past 20th and a Shinobi."""
        self.assertIn((ravhigh.MISLEAD, 6), kits.RAV_ROGUE_SPELLS)
        self.assertIn((ravhigh.MISLEAD, 6), kits.RAV_SHINOBI_SPELLS)
        self.assertEqual(ravhigh.LEVELS[ravhigh.MISLEAD], 6)

    def test_record(self):
        """Improved Invisibility's record, on the caster alone, 1 round a level, with the summons' bit."""
        chunks = {("DATA", t): bytes((t & 255,)) * ravhigh.SPELL_SIZE for t in ravhigh.TEMPLATES.values()}
        r = ravhigh.record(chunks, ravhigh.MISLEAD)
        self.assertEqual((r[0], r[1:3], r[4], r[0x0C], r[0x11:0x13]), (7, b"\xff\xff", 0x10, 7, b"\x09\x00"))
        self.assertEqual(r[0x19], ravhigh.IMPROVED_INVISIBILITY)  # (the template's own bytes elsewhere)
        self.assertEqual(ravhigh.SPELLS_END, ravspells.FIRST + 18)


class LogTests(unittest.TestCase):
    """The combat log on the double: its caster's, and why a blow took nothing."""

    def names(self, name=b"Gerakis", side=4):
        ravlog.apply_layout()
        try:
            people = {i: bytearray(game.CREATURE_SIZE) for i in range(6)}
            for i, who in enumerate((b"Ar'Anda", b"Terrannus", b"Thy'rokh", b"Gerakis", name, b"Draxan")):
                people[i][game.CREATURE_NAME:game.CREATURE_NAME + len(who)] = who
            people[4][game.CREATURE_SIDE] = side
            data = ravlog.RavGameData(object(), 0x4982)
            data.creature = lambda i: bytes(people.get(i, b""))
            log = mock.Mock(game=data)
            with mock.patch.object(ravlog.dicelog.DiceLog, "_weapon_reason", return_value=None):
                return [data.creature_name(i) for i in (3, 4, 5)], [
                    ravlog.RavDiceLog._weapon_reason(log, i) if i == 4 and data.mislead_caster(4) else None for i in (3, 4)]
        finally:
            ravlog.restore_layout()

    def test_double(self):
        self.assertEqual(self.names(), (["Gerakis", "Gerakis's double", "Draxan"], [None, "it's an illusion"]))

    def test_no_double(self):
        """Another summons, and a foe who has a member's name."""
        self.assertEqual(self.names(b"Bigby's Fist")[0][1], "Bigby's Fist")
        self.assertEqual(self.names(side=7), (["Gerakis", "Gerakis", "Draxan"], [None, None]))


if __name__ == "__main__":
    unittest.main()
