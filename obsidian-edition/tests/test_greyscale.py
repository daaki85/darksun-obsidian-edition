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
        """A party's arm piece in Wake of the Ravager takes the Loader's type GREY_ARMS_OWN, a row of its own
        table: Shattered Lands' type 54 as mended (metal, AC 1), so it is AC 3 there too (the sequel's metal arm
        armour, chain's, is AC 2); the legs take ITEMS.BIN's metal leg armour (63, AC 1)."""
        from dsloader import ravager, ravitems
        self.assertEqual(ravitems.sequel_type(greyscale.ARMS_TYPE, {greyscale.ARMS_TYPE: 2}), ravager.GREY_ARMS_OWN)
        self.assertEqual(ravitems.sequel_type(greyscale.LEGS_TYPE, {greyscale.LEGS_TYPE: 63}), 63)
        row = ravager.wotr_type(ravager.SL_GREY_ARMS_RECORD)
        self.assertEqual((row[4] & 0x4F, row[5], row[14]), (4, 3, greyscale.AC))  # (metal, the arms, AC 1)
        table = ravager.mod_types_table(bytes(ravager.GAME_TYPES * ravager.TYPE_SIZE))
        self.assertEqual(len(table), ravager.RAV_TYPE_COUNT * ravager.TYPE_SIZE)
        at = ravager.GREY_ARMS_OWN * ravager.TYPE_SIZE
        self.assertEqual(table[at:at + ravager.TYPE_SIZE], row)
        folder = os.environ.get("DSUN_SL")
        path = folder and os.path.join(folder, "GPLDATA.GFF")
        if path and os.path.exists(path):  # (the record is the game's own type 54, mended)
            from dsloader import gff
            with open(path, "rb") as f:
                own = gff.read_gff(f.read())[itemtables.TYPES_CHUNK]
            mended = itemtables.types_chunk(own)
            self.assertEqual(mended[54 * 20:55 * 20], ravager.SL_GREY_ARMS_RECORD)

    def test_transfer_old_save(self):
        """A save from before 2.22.0 (its pieces no plus) taken across the Loader's way: each piece +2, as
        Shattered Lands has it now (#1254); CHARTRAN's way copies the save's plus, as the game's CHARTRAN does."""
        from dsloader import ravitems, ravtransfer as rt
        sys.path.insert(0, os.path.dirname(__file__))
        from test_ravtransfer import sl_item, wotr_record
        objects = {("RDFF", 700): wotr_record(700, 63, 0, 9), ("RDFF", rt.MONEY_BAG): wotr_record(900, 9, 0, 8)}
        chartran = rt.Sequel({greyscale.LEGS_OBJECT: 700}, objects)
        loader = chartran._replace(scrolls={}, spells={})
        for plus in (0, 2):
            rec = bytearray(sl_item(greyscale.LEGS_OBJECT, plus=plus))
            struct.pack_into("<H", rec, rt.SL_TYPE, greyscale.LEGS_TYPE)
            for sequel, want in ((loader, 2), (chartran, plus)):
                out, new = rt.item(bytes(rec), sequel)
                self.assertEqual((new, out[ravitems.ITEM_PLUS]), (700, want))
        for plus in (0, 1):  # (the Chitinward, +1 up to 2.21.7: plain now)
            rec = bytearray(sl_item(greyscale.LEGS_OBJECT, plus=plus))
            struct.pack_into("<H", rec, rt.SL_TYPE, game.KREEN_LEGS_TYPE)
            for sequel, want in ((loader, 0), (chartran, plus)):
                self.assertEqual(rt.item(bytes(rec), sequel)[0][ravitems.ITEM_PLUS], want)
        rec = bytearray(sl_item(greyscale.LEGS_OBJECT))  # (another type, chain's: as it was)
        struct.pack_into("<H", rec, rt.SL_TYPE, 25)
        self.assertEqual(rt.item(bytes(rec), loader)[0][ravitems.ITEM_PLUS], 0)

    @unittest.skipUnless(os.environ.get("DSUN_SL") and os.environ.get("DSUN_WOTR"),
                         "needs DSUN_SL and DSUN_WOTR (the games' folders)")
    def test_transfer_both_pieces(self):
        """Both pieces into Wake of the Ravager the Loader's way, with or without its object copy for Shattered
        Lands (made when the game first ran on the mod) and from an old save (no plus) or a new one (+2): the
        arms its own type (GREY_ARMS_OWN, AC 1), the legs the sequel's metal leg armour (63, AC 1), each +2, so
        AC 3 as in Shattered Lands (#1254: without the copy the arms were chain's, AC 2, AC 4 with the +2; an
        old save's pieces came +0)."""
        import tempfile
        from dsloader import gff, icons, ravager, ravitems, ravtransfer as rt
        sys.path.insert(0, os.path.dirname(__file__))
        from test_ravtransfer import made_save, sl_item
        from gamefolder import stand_in
        sl_dir, wotr = os.environ["DSUN_SL"], os.environ["DSUN_WOTR"]
        wake = stand_in(wotr, os.path.join(self.enterContext(tempfile.TemporaryDirectory()), "wake"))
        with open(rt.game_file(sl_dir, "SEGOBJEX.GFF"), "rb") as f:
            updated = greyscale.object_chunks(gff.read_gff(f.read()), {})
        for copy in (False, True):
            for plus in (0, 2):
                save = dict(made_save())
                items = bytearray(save[("SAVE", rt.ITEMS)])
                for at, (obj, kind) in ((2, (greyscale.ARMS_OBJECT, greyscale.ARMS_TYPE)),
                                        (3, (greyscale.LEGS_OBJECT, greyscale.LEGS_TYPE))):
                    rec = bytearray(sl_item(obj, nxt=3 if at == 2 else rt.NONE, slot=4, plus=plus))
                    struct.pack_into("<H", rec, rt.SL_TYPE, kind)
                    struct.pack_into("<H", rec, ravitems.SL_ITEM_NAME, 72)  # (the game's name for both)
                    items[at * rt.SL_ITEM:(at + 1) * rt.SL_ITEM] = rec
                save[("SAVE", rt.ITEMS)] = bytes(items)
                with tempfile.TemporaryDirectory() as dos:
                    if copy:
                        with open(os.path.join(dos, icons.OBJECTS_FILE), "wb") as f:
                            f.write(rt._gff_file(updated))
                    sequel, failed = rt.with_added(save, rt.load_sequel(wotr), sl_dir, wake, dos)
                    self.assertEqual(failed, [])
                    out, moved = rt.roster(save, sequel)
                got = {old: new for m in moved for old, new in m.items
                       if old in (greyscale.ARMS_OBJECT, greyscale.LEGS_OBJECT)}
                recs = [r.data for k, v in out.items() if k[0] == "CHAR" for r in dataitems.records(v)[0][2:]]
                pieces = {-struct.unpack_from("<h", r, 0)[0]: r for r in recs
                          if -struct.unpack_from("<h", r, 0)[0] in got.values()}
                self.assertEqual(len(pieces), 2, (copy, plus))
                arms, legs = (pieces[got[o]] for o in (greyscale.ARMS_OBJECT, greyscale.LEGS_OBJECT))
                self.assertEqual([struct.unpack_from("<H", r, ravitems.ITEM_TYPE)[0] for r in (arms, legs)],
                                 [ravager.GREY_ARMS_OWN, 63], (copy, plus))
                self.assertEqual([r[ravitems.ITEM_PLUS] for r in (arms, legs)], [2, 2], (copy, plus))


if __name__ == "__main__":
    unittest.main()
