"""Magic items glowing alike in both games (ravglow): a sequel picture an SL magic item crosses into shines in its
colour, a weak glint is given a shine, a plain item's picture is left; the transfer's pairs (ravtransfer.loader_pairs)
leave out an SL magic item paired with a plain sequel object; with DSUN_WOTR and DSUN_SL, every SL magic item glows
in the same colour in the Loader's copy of the sequel."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import dataitems, gff, icons, ravglow, ravitems, ravshine, ravtransfer, sequelicons  # noqa: E402

WOTR = os.environ.get("DSUN_WOTR")
SL = os.environ.get("DSUN_SL")
GREY = [(i, i, i) for i in range(256)]


def sequel_item(plus=0, power=0, kind=37):
    rec = bytearray(ravitems.ITEM_RECORD)
    struct.pack_into("<H", rec, ravitems.ITEM_TYPE, kind)
    struct.pack_into("<H", rec, ravitems.ITEM_POWER, power)
    struct.pack_into("b", rec, ravitems.ITEM_PLUS, plus)
    return dataitems.chunk([dataitems.Record(1, 0, dataitems.ITEM, 1, 0, bytes(rec))],
                           dataitems.HEADER.pack(dataitems.END, 0, 0, 0, 0, 0))


def objects(pictures, items):
    """OBJECTS: each object (number: (its picture, its RDFF))."""
    out = {}
    for n, rows in pictures.items():
        out[("BMP ", n)] = icons.encode(rows)
    for obj, (icon, rdff) in items.items():
        rec = bytearray(16)
        struct.pack_into("<H", rec, icons.OJFF_ICON, icon)
        out[("OJFF", obj)], out[("RDFF", obj)] = bytes(rec), rdff
    return out


class GlowTests(unittest.TestCase):
    def test_matched_colour(self):
        """A fire picture an SL blue item crosses into: its pixels the water's at the same places."""
        rows = [[16, 200, 18], [200, 20, 200]]
        objs = objects({5: rows}, {600: (5, sequel_item(plus=2))})
        out = ravglow.chunks(objs, GREY, {600: [ravshine.WATER]})
        got = sequelicons.decode(out[("BMP ", 5)])
        self.assertEqual(got, [[24, 200, 26], [200, 28, 200]])

    def test_weak_glint(self):
        """One cycled pixel: a shine in its run; none (a plain-looking item) or enough: left."""
        objs = objects({5: [[16, 200, 201, 202], [202, 201, 200, 100]], 6: [[200, 201]], 7: [[1, 2, 3, 200]]},
                       {600: (5, sequel_item(plus=3)), 601: (6, sequel_item(plus=1)), 602: (7, sequel_item(power=9))})
        out = ravglow.chunks(objs, GREY)
        self.assertEqual(set(out), {("BMP ", 5)})
        self.assertGreaterEqual(ravshine.cycled(sequelicons.decode(out[("BMP ", 5)])), ravglow.SHINE_LEAST)
        self.assertEqual(ravshine.run_of(sequelicons.decode(out[("BMP ", 5)])), ravshine.FIRE)

    def test_plain_left(self):
        """A picture a plain item shows too, a potion's, and two SL items of other colours in one: left."""
        objs = objects({5: [[16, 200]], 6: [[16, 200]], 7: [[16, 17, 18, 200]]},
                       {600: (5, sequel_item(plus=1)), 601: (5, sequel_item()),
                        602: (6, sequel_item(power=4, kind=9)), 603: (7, sequel_item(plus=1))})
        self.assertEqual(ravglow.chunks(objs, GREY, {603: [ravshine.GREEN, ravshine.VIOLET]}), {})

    def test_loader_pairs(self):
        """An SL magic item paired with a plain sequel object is made (dropped from the pairs), kept for the types."""
        sl_rec = bytearray(0x17)
        struct.pack_into("b", sl_rec, 0x14, 2)  # (the Silk Armor +2)
        struct.pack_into("<H", sl_rec, 0x0A, 90)
        sl_objects = {("RDFF", 2008): dataitems.chunk([dataitems.Record(1, 0, 1, 1, 0, bytes(sl_rec))],
                                                      dataitems.HEADER.pack(dataitems.END, 0, 0, 0, 0, 0))}
        sequel = ravtransfer.Sequel({2008: 811, 1607: 635}, {("RDFF", 811): sequel_item(kind=30)})
        pairs, typed = ravtransfer.loader_pairs(sequel, sl_objects, b"", b"")
        self.assertEqual(pairs, {})  # (Soulcrusher: PAIR_DROPS)
        self.assertEqual(typed, {2008: 811, 1607: 635})


@unittest.skipUnless(WOTR and SL, "DSUN_WOTR and DSUN_SL: the player's two games")
class GameTests(unittest.TestCase):
    def test_same_colour(self):
        """Every SL magic item the transfer pairs shines in the Loader's copy in its Shattered Lands colour."""
        from dsloader import ravager
        out = os.path.join(os.environ.get("TMPDIR", "/tmp"), "ravglow-test")
        os.makedirs(out, exist_ok=True)
        dest = os.path.join(out, "OBJEX.GFF")
        if os.path.exists(dest):
            os.remove(dest)
        ravager.write_objects(WOTR, dest, sl_dir=SL)
        copy = gff.read_gff(open(dest, "rb").read())
        sl = gff.read_gff(open(os.path.join(SL, icons.OBJECTS_FILE), "rb").read())
        sl.update(icons.new_chunks(sl))
        with open(os.path.join(WOTR, "ITEMS.BIN"), "rb") as f:
            counterparts = ravtransfer.counterparts(f.read())
        from dsloader import itemtables
        gpl = gff.read_gff(open(os.path.join(SL, "GPLDATA.GFF"), "rb").read())
        table = ravager.mod_types_table(ravager.materialled_table(copy[ravager.TYPES_CHUNK]))
        pairs, _ = ravtransfer.loader_pairs(ravtransfer.Sequel(counterparts, copy), sl,
                                            itemtables.types_chunk(gpl[itemtables.TYPES_CHUNK]), table,
                                            ravtransfer.PICTURE_DROPS)  # (as ravglow has them)
        checked = 0
        for w, want in ravglow.sl_runs(sl, pairs).items():
            if ("OJFF", w) not in copy:
                continue
            icon = struct.unpack_from("<H", copy[("OJFF", w)], icons.OJFF_ICON)[0]
            rows = sequelicons.decode(copy[("BMP ", icon)])
            self.assertEqual(ravshine.COLOUR[ravshine.run_of(rows)], ravshine.COLOUR[want[0]], w)
            self.assertGreaterEqual(ravshine.cycled(rows), ravglow.SHINE_LEAST, w)
            checked += 1
        self.assertGreater(checked, 30)


if __name__ == "__main__":
    unittest.main()
