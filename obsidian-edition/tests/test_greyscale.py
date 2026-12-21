"""Grey's Scale, Arant's arm and leg armour, made +2 (dsloader/greyscale.py)."""
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import dataitems, game, greyscale, itemtables  # noqa: E402


def piece(kind: int, plus: int = 0) -> bytes:
    rec = bytearray(game.ITEM_SIZE)
    struct.pack_into("<H", rec, game.ITEM_TYPE, kind)
    rec[game.ITEM_PLUS] = plus
    return bytes(rec)


def own_object(item: bytes) -> bytes:
    """A piece's own object, as the game's 2518 and 2531: the item its first record."""
    recs = [dataitems.Record(1, 0, dataitems.ITEM, 1, 79, item),
            dataitems.Record(dataitems.ATTRIBUTE, 0, dataitems.TYPE, struct.unpack_from("<H", item, game.ITEM_TYPE)[0], 4, b""),
            dataitems.Record(dataitems.ATTRIBUTE, 0, dataitems.NAME, 72, 2, b"")]
    return dataitems.chunk(recs, bytes([0xFF]) + bytes(dataitems.HEADER.size - 1))


class GreyScaleTests(unittest.TestCase):
    def test_ac_three(self):
        """Each piece is AC 3: its type's AC (scale's 1, the Loader's fix) and its plus of 2, as the
        cluebook's "Scale, +2 to AC"."""
        fixed = {kind: value for kind, at, value, _ in itemtables.TYPE_FIXES if at == 0x12}
        for kind in greyscale.TYPES:
            self.assertEqual(fixed[kind] + greyscale.PLUS, 3)

    def test_plain_pieces(self):
        self.assertTrue(greyscale.is_plain(piece(greyscale.ARMS_TYPE)))
        self.assertTrue(greyscale.is_plain(piece(greyscale.LEGS_TYPE)))
        self.assertFalse(greyscale.is_plain(piece(greyscale.LEGS_TYPE, 2)))
        self.assertFalse(greyscale.is_plain(piece(25)))  # (chain arm armour: Tanelyv's, others)
        self.assertEqual(greyscale.plus2(piece(greyscale.ARMS_TYPE)), piece(greyscale.ARMS_TYPE, 2))

    def test_objects(self):
        """The pieces' own objects made +2 (once), anything else left as it was."""
        chunks = {("RDFF", greyscale.ARMS_OBJECT): own_object(piece(greyscale.ARMS_TYPE)),
                  ("RDFF", greyscale.LEGS_OBJECT): own_object(piece(greyscale.LEGS_TYPE, 2)),
                  ("RDFF", 9): own_object(piece(greyscale.ARMS_TYPE))}
        out = greyscale.object_chunks(chunks, {})
        self.assertEqual(set(out), {("RDFF", greyscale.ARMS_OBJECT)})
        recs, _ = dataitems.records(out[("RDFF", greyscale.ARMS_OBJECT)])
        self.assertEqual(recs[0].data, piece(greyscale.ARMS_TYPE, 2))

    def test_game_files(self):
        """In the game's own SEGOBJEX (DSUN_SL): Arant's two pieces and their own objects all +2."""
        folder = os.environ.get("DSUN_SL")
        path = folder and os.path.join(folder, "SEGOBJEX.GFF")
        if not path or not os.path.exists(path):
            self.skipTest("no Shattered Lands files (DSUN_SL)")
        from dsloader import gff
        with open(path, "rb") as f:
            chunks = gff.read_gff(f.read())
        out = greyscale.object_chunks(chunks, {})
        self.assertEqual(set(out), {("RDFF", n) for n in greyscale.OBJECTS})
        pieces = [r for k in out for r in dataitems.items_of(out[k]) if greyscale.is_plain(r)
                  or struct.unpack_from("<H", r, game.ITEM_TYPE)[0] in greyscale.TYPES]
        recs = [dataitems.records(out[("RDFF", n)])[0][0].data for n in (greyscale.ARMS_OBJECT, greyscale.LEGS_OBJECT)]
        for rec in pieces + recs:
            self.assertEqual(rec[game.ITEM_PLUS], 2)
        self.assertEqual(len(pieces), 2)  # (Arant's)

    def test_sequel_arms(self):
        """A party's arm piece in Wake of the Ravager takes the Loader's type GREY_ARMS_OWN, the last row of its
        table: Shattered Lands' type 54 as mended (metal, AC 1), so it is AC 3 there too (the sequel's metal arm
        armour, chain's, is AC 2); the legs take ITEMS.BIN's metal leg armour (63, AC 1)."""
        from dsloader import ravager, ravitems
        self.assertEqual(ravitems.sequel_type(greyscale.ARMS_TYPE, {greyscale.ARMS_TYPE: 2}), ravager.GREY_ARMS_OWN)
        self.assertEqual(ravitems.sequel_type(greyscale.LEGS_TYPE, {greyscale.LEGS_TYPE: 63}), 63)
        self.assertEqual(ravager.RAV_TYPE_COUNT, ravager.GREY_ARMS_OWN + 1)
        row = ravager.wotr_type(ravager.SL_GREY_ARMS_RECORD)
        self.assertEqual((row[4] & 0x4F, row[5], row[14]), (4, 3, greyscale.AC))  # (metal, the arms, AC 1)
        table = ravager.mod_types_table(bytes(ravager.GAME_TYPES * ravager.TYPE_SIZE))
        self.assertEqual(len(table), ravager.RAV_TYPE_COUNT * ravager.TYPE_SIZE)
        self.assertEqual(table[ravager.GREY_ARMS_OWN * ravager.TYPE_SIZE:], row)
        folder = os.environ.get("DSUN_SL")
        path = folder and os.path.join(folder, "GPLDATA.GFF")
        if path and os.path.exists(path):  # (the record is the game's own type 54, mended)
            from dsloader import gff
            with open(path, "rb") as f:
                own = gff.read_gff(f.read())[itemtables.TYPES_CHUNK]
            mended = itemtables.types_chunk(own)
            self.assertEqual(mended[54 * 20:55 * 20], ravager.SL_GREY_ARMS_RECORD)


if __name__ == "__main__":
    unittest.main()
