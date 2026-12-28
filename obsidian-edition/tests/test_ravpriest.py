"""The high priest spells (338-341, ravpriest.py) in Wake of the Ravager: their records and places tied to DSCLOG2's
tables, the summoned elemental (HS_SUMMON's and HS_BLADE's parts) and a star's choice of foe run in an emulated CPU
(needs unicorn and nasm, else skipped), and the dice log's lines."""

import os
import re
import shutil
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import art, game, icons, priestart, prismatic, ravager, ravhigh, ravlog, ravpriest
from test_far_init import TSR, Uc
from test_mislead import CASTER, CREATURES, DS, FIGHTERS, SHEETS, STACK_SEG, SWORD_CODE, DoubleTests
from test_ravhigh import helper_source, table

SHEET, CREATURE, SUMMONED = ravager.SHEET_SIZE, 49, 4


def constant(src, name):
    return int(re.search(r"\n%s +equ +(0x[0-9A-Fa-f]+|\d+)" % name, src).group(1), 0)


class TableTests(unittest.TestCase):
    def setUp(self):
        self.src = helper_source()

    def test_numbers(self):
        """Four numbers past the wizards' last, each with its level, element, record and words."""
        self.assertEqual(list(ravpriest.SPELLS), list(ravhigh.PRIESTS))
        for name, spell in (("NP_STARS", ravpriest.STARS), ("NP_STORM", ravpriest.STORM), ("NP_BARRIER", ravpriest.BARRIER),
                            ("NP_SWARM", ravpriest.SWARM), ("NP_END", ravhigh.SPELLS_END)):
            self.assertEqual(constant(self.src, name), spell, name)
        for each in (ravpriest.LEVELS, ravpriest.SPHERES, ravpriest.TEXTS, ravpriest.ICONS, ravpriest.TEMPLATES,
                     ravpriest.PATCHES, ravpriest.SHORT_NAMES):
            self.assertEqual(set(each), set(ravpriest.SPELLS))
        self.assertLessEqual(set(ravpriest.SPELLS), set(ravager.RAV_NEW_PRIEST_SPELLS))
        for name in ravpriest.SPELLS.values():
            self.assertLess(len(name), ravhigh.NAME)

    def test_pictures(self):
        """Their pictures on the ground (priestart): the helper's numbers and frame count, a picture that decodes with no
        colour the game cycles, and the object's foot inside it."""
        for name, number in (("NP_STARS_PICTURE", priestart.STARS), ("NP_STORM_PICTURE", priestart.STORM),
                             ("NP_BARRIER_PICTURE", priestart.BARRIER), ("NP_FRAMES", priestart.FRAMES),
                             ("NP_BOLT_FRAME", priestart.BOLT_FRAME)):
            self.assertEqual(constant(self.src, name), number, name)
        self.assertEqual(constant(self.src, "NP_RISING"), priestart.RISING)
        for stage, name in zip(ravpriest.STAGES, priestart.DRAWN[priestart.STORM]):
            self.assertIn(name.split("-")[1], stage.name)
        self.assertEqual(len(ravpriest.STAGES), len(priestart.DRAWN[priestart.STORM]))
        like = {("OJFF", n): bytearray(16) for n in priestart.LIKE.values()}
        script = priestart.LIKE[priestart.STARS]
        struct.pack_into("<H", like["OJFF", script], icons.OJFF_ICON, 388)
        made = priestart.chunks({**like, ("SCMD", 388): b"script"})
        self.assertEqual(made["SCMD", priestart.STARS], b"script")
        counts = {priestart.STARS: priestart.FRAMES, priestart.STORM: 2 * priestart.FRAMES * len(ravpriest.STAGES),
                  priestart.BARRIER: priestart.FRAMES + priestart.RISING}
        for number, expected in counts.items():
            record, picture = made["OJFF", number], made["BMP ", number]
            self.assertEqual(struct.unpack_from("<H", record, icons.OJFF_ICON)[0], number)
            count = struct.unpack_from("<H", picture, 4)[0]
            self.assertEqual(count, expected)
            self.assertLess(len(picture), 37_600)  # (the most Wake draws: DEVELOPMENT-GRAPHICS.md)
            x, y = struct.unpack_from("<hh", record, 2)
            for i in range(count):
                rows = art.decode_frame(picture, i)[2]
                self.assertTrue(x < len(rows[0]) < 256 and y < len(rows) < 256)
                self.assertFalse({p for row in rows for p in row if p} & (set(range(16)) | set(range(240, 256))))

    def test_the_gaps_are_filled(self):
        """The air's own reach the 10th level; with these every element has a 9th- or 10th-level spell of its own."""
        nine = {ravpriest.SPHERES[s] for s, level in ravpriest.LEVELS.items() if level == 9}
        self.assertEqual(nine, {ravpriest.EARTH, ravpriest.FIRE, ravpriest.WATER})
        self.assertEqual([ravpriest.SPHERES[s] for s, level in ravpriest.LEVELS.items() if level == 10], [0x0F])

    def test_helper_table(self):
        """NP_TABLE: each spell, its sphere and its level."""
        body = re.search(r"\nnp_table:.*?\n(.*?)\nnp_table_end:", self.src, re.S).group(1)
        rows = [r for r in body.splitlines() if re.match(r"\s+d[bw] ", r)]
        words = " ".join(r.split(";")[0] for r in rows)
        for spell, sphere, level in ravpriest.table():
            name = {ravpriest.STARS: "NP_STARS", ravpriest.STORM: "NP_STORM", ravpriest.BARRIER: "NP_BARRIER",
                    ravpriest.SWARM: "NP_SWARM"}[spell]
            m = re.search(r"dw %s +db (\w+), (\w+)" % name, words)
            self.assertIsNotNone(m, name)
            self.assertEqual((int(m.group(1), 0), int(m.group(2), 0)), (sphere, level), name)

    def test_areas(self):
        """HS_AREAS copies each area from the place the template's record names to the spell's own."""
        for spell, (_, place) in ravpriest.AREAS.items():
            name = {ravpriest.STARS: "NP_STARS", ravpriest.STORM: "NP_STORM", ravpriest.BARRIER: "NP_BARRIER"}[spell]
            self.assertEqual(constant(self.src, name + "_AREA"), place)
            source = re.search(r"\n +dw (0x\w+) \* 18, %s_AREA \* 18, %s\b" % (name, name), self.src)
            self.assertEqual(int(source.group(1), 0), ravpriest.AREAS[spell][0])
        # (how far one strikes is its record's, not the area's: Flame Strike's own 1 square left most of the rain harmless)
        for spell, squares in ((ravpriest.STARS, 5), (ravpriest.STORM, 3)):
            self.assertEqual(dict(ravpriest.PATCHES[spell])[ravpriest.REACH], struct.pack("<H", squares * 16))

    def test_stages(self):
        """ST_ROWS and ST_AT are STAGES' bytes."""
        at = [int(v, 0) for v in re.search(r"\nst_at +db ([^;\n]+)", self.src).group(1).split(",")]
        self.assertEqual(tuple(at), ravpriest.STAGE_FIELDS)
        body = re.search(r"\nst_rows:.*?\n(.*?)\nst_in ", self.src, re.S).group(1)
        rows = [bytes(int(v, 0) for v in re.search(r"db ([^;]+)", line).group(1).split(",")) for line in body.splitlines()]
        self.assertEqual(rows, [stage.row() for stage in ravpriest.STAGES])

    def test_the_acids_one_point(self):
        """1d4 + 1, the same whatever level the game takes the caster for."""
        rec = ravpriest.staged(bytes(game.SPELL_SIZE), 0)
        dice = game.SpellDamage(rec[0x1D] >> 3, rec[0x1C] >> 5, rec[0x1C] & 0x1F, rec[0x1D] & 7, rec[0x1E] >> 4, rec[0x1E] & 15)
        self.assertEqual((dice.base_dice, dice.sides, dice.step_bonus), (1, 4, 1))
        self.assertTrue(dice.flat())

    def test_numbers_of_the_rules(self):
        for name, value in (("STARS_MOST", ravpriest.STARS_MOST), ("ST_BOLTS", ravpriest.STORM_BOLTS),
                            ("SWARM_HD", ravpriest.SWARM_DICE), ("SWARM_LEAST", ravpriest.SWARM_LEAST),
                            ("PR_STAR", ravpriest.STAR_ROW)):
            self.assertEqual(constant(self.src, name), value, name)
        self.assertEqual(ravpriest.STAGE_ROW, ravpriest.STAR_ROW + 1)
        self.assertGreater(ravpriest.STAR_ROW, len(prismatic.RAYS))


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class SwarmTests(DoubleTests):
    """The summoning routine's two sites for Elemental Swarm (DoubleTests' machine)."""

    def swarm(self, cls):
        self.put(SHEETS, CASTER * SHEET + 0x1B, bytes((cls, 0, 0)))
        self.put(CREATURES, CASTER * CREATURE + 4, struct.pack("<H", CASTER))
        self.put(STACK_SEG, 0x200 - 0x0C, struct.pack("<H", CASTER))
        on = self.run_site("hs_summon_s", spell=ravpriest.SWARM, SI=0, DI=0)
        self.assertEqual(on, SWORD_CODE[1] - (SWORD_CODE[0] + 3))
        return self.m.reg("SI")

    def test_the_casters_own_element(self):
        """Air, earth, fire and water; a creature with no cleric class calls the earth's."""
        self.assertEqual([self.swarm(cls) for cls in (1, 2, 3, 4, 9)], [426, 428, 427, 429, 428])

    def test_its_body(self):
        """20 hit dice of at least 5 points, level 20, THAC0 5, and past the game's own level and THAC0 for it."""
        self.swarm(3)
        self.put(CREATURES, SUMMONED * CREATURE, b"\x11" * CREATURE)
        self.put(SHEETS, SUMMONED * SHEET, b"\x22" * SHEET)
        on = self.run_site("hs_blade_s", AX=20, DX=0)
        self.assertEqual(ravhigh.SWORD_LEVEL[0] + 3 + on, 0x86713)
        creature = self.get(CREATURES, SUMMONED * CREATURE, CREATURE)
        points, = struct.unpack_from("<H", creature)
        self.assertTrue(100 <= points <= 160, points)
        self.assertEqual(creature[0x16], 5)
        sheet = self.get(SHEETS, SUMMONED * SHEET, SHEET)
        self.assertEqual((struct.unpack_from("<HH", sheet, 8), sheet[0x1E]), ((points, points), 20))

    def swing(self, d20, mode, attacker=1, target=6, fighting=1):
        """The natural 20's test at the attack routine, ZF as it goes back: whether the attack hits by it alone; the d20."""
        src = helper_source()
        self.put(DS - constant(src, "PP_DGROUP") + constant(src, "QS_FIGHT_SEG"), 0x19, struct.pack("<H", fighting))
        self.put(DS, constant(src, "TARGET"), struct.pack("<H", target))
        self.put(STACK_SEG, 0x200 + 0x16, struct.pack("<HH", mode, attacker))
        self.put(STACK_SEG, 0x200 - 6, struct.pack("<H", d20))
        self.run_site("held_hit_storm")
        return bool(self.m.reg("EFLAGS") & 0x40), struct.unpack("<H", self.get(STACK_SEG, 0x200 - 6, 2))[0]

    def test_no_missile_hits_in_the_winds(self):
        """A missile from or at a creature in the storm's winds misses on a 20; a blow in hand, a missile between others
        and the shot that starts a fight are the game's."""
        self.put(TSR, self.sym["st_in"], bytes((1 << 6,)))
        self.assertEqual(self.swing(20, 2), (False, 1))
        self.assertEqual(self.swing(15, 2, attacker=6, target=1), (False, 1))
        self.assertEqual(self.swing(20, 1), (True, 20))
        self.assertEqual(self.swing(20, 2, target=3), (True, 20))
        self.assertEqual(self.swing(20, 2, fighting=0), (True, 20))


for name in [n for n in dir(DoubleTests) if n.startswith("test_")]:  # (DoubleTests' own run in test_mislead)
    if name not in SwarmTests.__dict__:
        setattr(SwarmTests, name, None)
del DoubleTests


class LogTests(unittest.TestCase):
    def test_a_stage_in_the_record(self):
        """The storm's record as its stage has it; its own between storms."""
        own = bytes(range(0x40))
        self.assertEqual(ravpriest.staged(own, None), own)
        winds = ravpriest.staged(own, 3)
        self.assertEqual((winds[0x19], winds[0x1F]), (ravpriest.CANT_CAST, ravhigh.NO_SAVE))
        self.assertEqual(winds[:4], own[:4])

    def test_levels(self):
        self.assertEqual(ravlog.SPELLS_END, ravhigh.SPELLS_END)


if __name__ == "__main__":
    unittest.main()
