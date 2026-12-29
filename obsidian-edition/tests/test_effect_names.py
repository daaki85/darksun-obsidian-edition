"""Wake of the Ravager's table of effects with the mod's own past its end (DSCLOG2's FX_SETUP). The game has another
table right after it, the monsters' special powers left to use, and wrote over the mod's names there: the whole table
is copied out before the game runs. Run in an emulated CPU (needs unicorn and nasm, else skipped)."""
import os
import re
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from test_far_init import ASMS, STACK_SEG, TSR, Machine, Uc, shutil  # noqa: E402

from dsloader import ravager, ravpriest, ravspells  # noqa: E402

WOTR = os.environ.get("DSUN_WOTR")
LOAD = 0x3000                    # the program's load segment
TABLE = LOAD * 16 + 0x3C870      # the game's table (selector 318h)
RECORD, GAME, COUNT = ravspells.EFFECT_RECORD, ravspells.GRACE_EFFECT, 120
AREAS, AREA = 0x41F1, 18         # (the areas' table, its row)
# the game's rows of Stinking Cloud and Insect Host, the templates of Storm of Vengeance's and Reverse Winds'
CLOUDS = {0x08: "160083e020540002025501113c0014001400", 0x61: "e900d3dd20f4000101559001580200001400"}
REFS = ((0x1C5F, 0x5A4), (0x45E8, 0x318))  # (what holds its segment: the resident reader's, the selector's)
SEGMENT = 0x3C87


def references():
    """FX_REFS, from the helper's source."""
    text = open(ASMS["DSCLOG2"]).read().split("fx_refs dw ", 1)[1].split("ww_refs_end:", 1)[0]
    words = [int(word, 16) for word in re.findall(r"0x[0-9A-F]+", text)]
    return tuple(zip(words[::2], words[1::2]))


class PlaceTests(unittest.TestCase):
    def test_references(self):
        """FX_REFS, between the labels WW_REFS and WW_REFS_END: Dark Sun Recompiled reads the words listed there as it
        runs, and with the list outside them its game kept the emptied table and showed no effect at all."""
        self.assertEqual(references(), REFS)
        text = open(ASMS["DSCLOG2"]).read()
        self.assertLess(text.index("\nww_refs dw "), text.index("\nfx_refs dw "))
        self.assertLess(text.index("\nfx_refs dw "), text.index("\nww_refs_end:"))

    def test_every_effect_has_room(self):
        """The mod's effects follow the game's with no gap, and none is past the copy's end."""
        self.assertEqual(sorted(ravspells.EFFECTS), list(range(GAME, COUNT)))

    @unittest.skipUnless(WOTR, "needs the sequel's files (DSUN_WOTR)")
    def test_the_programs_relocations(self):
        """FX_REFS are all the places the game's program keeps the table's segment."""
        exe = open(os.path.join(WOTR, "DSUN.EXE"), "rb").read()
        count, paragraphs = struct.unpack_from("<HH", exe, 6)
        start, = struct.unpack_from("<H", exe, 0x18)
        found = set()
        for index in range(count):
            off, seg = struct.unpack_from("<HH", exe, start + index * 4)
            if struct.unpack_from("<H", exe, (paragraphs + seg) * 16 + off)[0] == SEGMENT:
                found.add((seg, off))
        self.assertEqual(set(REFS), found)

    @unittest.skipUnless(WOTR, "needs the sequel's files (DSUN_WOTR)")
    def test_no_other_patch_runs_into_the_next_table(self):
        """No other patch writes on both sides of a segment's start in the program's data: the effects' names, which
        FX_SETUP takes away before the game runs, are the only ones. (fight_in_cloud_trace is code: its routine ends in
        the paragraph where the next segment of code starts, at 5 of it, and it writes nothing past its own end.)"""
        exe = open(os.path.join(WOTR, "DSUN.EXE"), "rb").read()
        count, paragraphs = struct.unpack_from("<HH", exe, 6)
        start, = struct.unpack_from("<H", exe, 0x18)
        resident = struct.unpack_from("<H", exe, 4)[0] * 512
        starts = set()
        for index in range(count):
            off, seg = struct.unpack_from("<HH", exe, start + index * 4)
            starts.add((struct.unpack_from("<H", exe, (paragraphs + seg) * 16 + off)[0] + paragraphs) * 16)
        across = {patch.name for patch in ravager.PATCHES if patch.offset < resident
                  and any(patch.offset < at < patch.offset + len(patch.replacement) for at in starts)}
        self.assertEqual(across, {"ns_effects", "fight_in_cloud_trace"})


@unittest.skipUnless(Uc and shutil.which("nasm"), "needs unicorn and nasm")
class SetupTests(unittest.TestCase):
    def setUp(self):
        self.machine = machine = Machine(ASMS["DSCLOG2"])
        mu = self.mu = machine.mu
        self.table = bytes((n * 7 + 1) & 0xFF for n in range(GAME * RECORD)) + ravspells.effect_patch().replacement
        self.after = bytes(range(1, 100))       # (the game's own data past the names)
        mu.mem_write(TABLE, self.table + self.after)
        for seg, off in REFS:
            mu.mem_write((LOAD + seg) * 16 + off, struct.pack("<H", LOAD + SEGMENT))
        for place, row in CLOUDS.items():
            mu.mem_write((LOAD + AREAS) * 16 + place * AREA, bytes.fromhex(row))
        # the interrupt's frame: the way back in the program's own segment
        mu.mem_write(STACK_SEG * 16 + 0x700, struct.pack("<HHH", 0x100, LOAD, 2))
        machine.set(CS=TSR, DS=LOAD, ES=LOAD, SS=STACK_SEG, SP=0x700, BP=0x900, DX=0x1234)
        mu.emu_start(TSR * 16 + machine.sym["ww_setup_s"], LOAD * 16 + 0x100, count=300000)

    def word(self, seg, off):
        return struct.unpack("<H", self.mu.mem_read((LOAD + seg) * 16 + off, 2))[0]

    def test_the_copy(self):
        """Both readers are given one copy, which has the game's records and the mod's."""
        self.assertEqual((self.machine.reg("CS"), self.machine.reg("SP"), self.machine.reg("DS")), (LOAD, 0x706, LOAD))
        self.assertEqual(self.word(0, 0x2C4), 0x1234)  # (the instruction WW_SETUP's INT is in place of)
        segments = {self.word(seg, off) for seg, off in REFS}
        self.assertEqual(len(segments), 1)
        copy = segments.pop()
        self.assertNotEqual(copy, LOAD + SEGMENT)
        self.assertEqual(bytes(self.mu.mem_read(copy * 16, len(self.table))), self.table)
        self.assertEqual(self.word(0x45E8, 0x31A), len(self.table))  # (the selector's size)

    def test_the_games_bytes_given_back(self):
        """Its own records stay where they were (the Loader reads their names there); past them are zeros, as in the
        game's file, and what follows is untouched."""
        end = GAME * RECORD
        self.assertEqual(bytes(self.mu.mem_read(TABLE, end)), self.table[:end])
        self.assertEqual(bytes(self.mu.mem_read(TABLE + end, len(self.table) - end)), bytes(len(self.table) - end))
        self.assertEqual(bytes(self.mu.mem_read(TABLE + len(self.table), len(self.after))), self.after)

    def test_how_long_clouds_stay(self):
        """A lasting area stays by its row, not by its spell's record (the game's 7EA16h): Storm of Vengeance's 9 rounds
        whatever the level (it acts a tenth time as it ends; it had Stinking Cloud's round a level), Reverse Winds' 10
        turns a level (it had Insect Host's 36 turns), Mountainous Barrier's day (it had Wall of Stone's for good)."""
        def seconds(place, level):
            row = bytes(self.mu.mem_read(self.word(0x45E8, 0x3D0) * 16 + place * AREA, AREA))
            dice, sides, levels, unit = row[10] >> 2, row[11] & 15, row[11] >> 4, struct.unpack_from("<H", row, 12)[0]
            self.assertLessEqual(sides, 1)
            return (level * levels + dice * sides) * unit
        for level in (23, 30):
            self.assertEqual(seconds(ravpriest.AREAS[ravpriest.STORM][1], level), 9 * ravpriest.ROUND)
            self.assertEqual(seconds(0x5F, level), level * 10 * ravpriest.TURN)
            self.assertEqual(seconds(ravpriest.AREAS[ravpriest.BARRIER][1], level), 24 * 3600)


if __name__ == "__main__":
    unittest.main()
