"""The braxat's acid breath (acidbreath.py): the four patches' numbers, the green picture and the words for it;
with the game's files (DSUN_SL, its folder) the records it copies, that nothing else names the ones it takes,
and the colours it uses."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import acidbreath, art, bookpowers, game, gamepatch, gff, icons, monsters, wotrart  # noqa: E402

RECORDS, STYR_BREATH = 0x41F70, 185
PICTURES, FIRE_PICTURE = 0x5400 + 0x3C81 * 16, 0x28
SL = os.environ.get("DSUN_SL")


def patch(name):
    return next(p for p in gamepatch.PATCHES if p.name == name)


class PatchTests(unittest.TestCase):
    def test_kind(self):
        """Kind 18 keeps bit 10 (as the other kinds that only magical weapons hurt) and the breath's (26)."""
        p = patch("braxat_kind")
        self.assertEqual(p.offset, gamepatch.KINDS_FILE + acidbreath.KIND * 4)
        self.assertEqual(struct.unpack("<I", p.replacement)[0], 1 << 10 | 1 << acidbreath.SPECIAL_BIT)

    def test_special_action(self):
        """The kind's bit gives the breath's power (test_bookpowers.py runs the routine itself)."""
        self.assertEqual(bookpowers.BITS[0], acidbreath.SPECIAL_BIT)
        # (the routine's table runs from the last bit's power to the first's)
        self.assertIn(bytes(reversed((acidbreath.POWER,) + bookpowers.ACTIONS[1:])), patch("special_actions").replacement)

    def test_record(self):
        """The record: the dice, acid, its own picture; the save bits the game's breaths have (kind 4, half)."""
        p = patch("acid_breath")
        self.assertEqual(p.offset, RECORDS + 32 * acidbreath.POWER)
        rec = p.replacement
        self.assertEqual((len(p.original), len(rec)), (32, 32))
        self.assertEqual((rec[0x0C], rec[0x17], rec[0x1A]), (6, acidbreath.PICTURE_ENTRY, 0x40))
        self.assertEqual((rec[0x1D] >> 3, rec[0x1D] & 7, rec[0x1E]), (acidbreath.DICE, 1, acidbreath.SIDES))
        self.assertEqual((rec[0x1F] >> 5, rec[0x1F] & 1), (4, 1))

    def test_picture_entry(self):
        p = patch("acid_breath_picture")
        self.assertEqual(p.offset, PICTURES + 18 * acidbreath.PICTURE_ENTRY)
        self.assertEqual(struct.unpack_from("<H", p.original)[0], acidbreath.POWER)
        self.assertEqual(struct.unpack_from("<HBH", p.replacement), (acidbreath.POWER, 1, acidbreath.OBJECT))

    def test_always_on(self):
        """No switch turns them off, so a creature given the kind always has its breath."""
        for name in ("braxat_kind", "special_actions", "acid_breath", "acid_breath_picture"):
            self.assertNotIn(name, gamepatch.SPELLS_MANUAL)


class PictureTests(unittest.TestCase):
    def test_recoloured(self):
        """The fire's object and its picture in green, under numbers of their own; the game's left as they are."""
        rows = [[202, 46, None, 163], [240, 166, 7, None]]
        fire = icons.encode(rows)
        record = bytes(range(12)) + struct.pack("<H", 2179) + b"\xd0\x00"
        objects = {("OJFF", acidbreath.FIRE_OBJECT): record, ("BMP ", 2179): fire}
        new = acidbreath.chunks(objects)
        self.assertEqual(set(new), {("OJFF", acidbreath.OBJECT), ("BMP ", acidbreath.PICTURE)})
        self.assertEqual(new["OJFF", acidbreath.OBJECT],
                         record[:12] + struct.pack("<H", acidbreath.PICTURE) + record[14:])
        green = [list(row) for row in art.decode_frame(new["BMP ", acidbreath.PICTURE])[2]]
        self.assertEqual(green, [[acidbreath.GREENS.get(p, p) for p in row] for row in rows])
        self.assertEqual(objects, {("OJFF", acidbreath.FIRE_OBJECT): record, ("BMP ", 2179): fire})

    def test_words(self):
        """The Look box, the editor's list and the dice log say acid, with the dice of the record itself."""
        text = monsters.PROPERTY_TEXT[acidbreath.SPECIAL_BIT]
        self.assertIn(f"breathes acid for {acidbreath.DICE}d{acidbreath.SIDES}", text)
        running = game.GameData.__new__(game.GameData)
        running._power_dice = lambda spell: " (2d10 acid)" if spell == acidbreath.POWER else ""
        self.assertEqual(running.spell_name(acidbreath.POWER), "Acid Breath (2d10 acid)")


@unittest.skipUnless(SL and os.path.isfile(os.path.join(SL, "DSUN.EXE")), "needs the game's folder (DSUN_SL)")
class GameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(SL, "DSUN.EXE"), "rb") as f:
            cls.exe = f.read()
        with open(os.path.join(SL, "SEGOBJEX.GFF"), "rb") as f:
            cls.objects = gff.read_gff(f.read())

    def record(self, spell):
        return self.exe[RECORDS + 32 * spell:RECORDS + 32 * spell + 32]

    def test_originals(self):
        for name in ("braxat_kind", "special_actions", "acid_breath", "acid_breath_picture"):
            p = patch(name)
            self.assertEqual(self.exe[p.offset:p.offset + len(p.original)], p.original, name)

    def test_as_the_styrs(self):
        """The record is the Styr's breath but for its look, its sound, its damage kind and its dice, so the
        cone, the target it picks and the save are the game's own; the picture's entry is the fire's but its
        first five bytes."""
        ours, styr = patch("acid_breath").replacement, self.record(STYR_BREATH)
        changed = {k for k in range(32) if ours[k] != styr[k]}
        self.assertLessEqual(changed, {0x0D, 0x0E, 0x0F, 0x14, 0x15, 0x17, 0x1A, 0x1D, 0x1E})
        at = PICTURES + 18 * FIRE_PICTURE
        self.assertEqual(patch("acid_breath_picture").replacement[5:], self.exe[at + 5:at + 18])

    def test_free(self):
        """Only power 193's record names picture 2Bh, and only kind 18 has bit 26 (no creature of the game's is it)."""
        named = [n for n in range(200) if self.record(n)[0x17] == acidbreath.PICTURE_ENTRY]
        self.assertEqual(named, [acidbreath.POWER])
        kinds = struct.unpack_from(f"<{monsters.KIND_COUNT}I", self.exe, gamepatch.KINDS_FILE)
        self.assertEqual([k for k, bits in enumerate(kinds) if bits >> acidbreath.SPECIAL_BIT & 1], [acidbreath.KIND])
        at = monsters.RDFF_CREATURE + 0x16
        used = {struct.unpack_from("<H", c, at)[0] for (kind, _), c in self.objects.items()
                if kind == "RDFF" and len(c) >= monsters.RDFF_SHEET}
        self.assertNotIn(acidbreath.KIND, used)

    def test_defences(self):
        """Only a +1 weapon hurts it, and the editor's list of protections says so and names the breath."""
        with_patches = bytearray(self.exe)
        p = patch("braxat_kind")
        with_patches[p.offset:p.offset + 4] = p.replacement
        table = monsters.MonsterTables(lambda at, n: bytes(with_patches[0x5400 + at:0x5400 + at + n]), 0)
        said = monsters.describe(table.defences(acidbreath.KIND, False))
        self.assertEqual(said[0], "Only +1 or better weapons hurt it.")
        self.assertIn("Breathes acid", said[1])
        self.assertEqual(len(said), 2)

    def test_colours(self):
        """Every colour of the burst becomes one that no region changes, all of them greens or a yellow-green."""
        with open(os.path.join(SL, "GPLDATA.GFF"), "rb") as f:
            stable = dict(wotrart.stable_colours(f.read()))
        picture = acidbreath.chunks(self.objects)["BMP ", acidbreath.PICTURE]
        for frame in range(struct.unpack_from("<H", picture, 4)[0]):
            for colour in {p for row in art.decode_frame(picture, frame)[2] for p in row if p is not None}:
                red, green, blue = stable[colour]
                self.assertGreater(green, max(red, blue), colour)


if __name__ == "__main__":
    unittest.main()
