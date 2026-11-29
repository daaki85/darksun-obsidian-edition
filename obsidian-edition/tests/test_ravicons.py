"""The sequel's item pictures made to match Shattered Lands' (ravicons): the swaps, their shine, the redraws; with
DSUN_WOTR (and DSUN_SL) the sequel's own OBJEX.GFF: each picture its one item's (the scroll's 39), the magic ones
those with a plus or a power, and the Loader's copy with every one changed."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import dataitems, gff, icons, ravager, ravicons, ravobjects, ravshine, sequelicons  # noqa: E402

WOTR = os.environ.get("DSUN_WOTR")
SL = os.environ.get("DSUN_SL")
GREY = [(i, i, i) for i in range(256)]  # (a palette: brighter the higher)


class Tests(unittest.TestCase):
    def test_table(self):
        self.assertEqual(len(ravicons.SWAPS), 65)  # (62, and three of the pictures ravobjects.PICTURELESS adds)
        self.assertEqual(len({s.picture for s in ravicons.SWAPS}), 65)
        runs = (ravshine.BLUE, ravshine.VIOLET, ravshine.GREEN, ravshine.FIRE, ravshine.WATER)
        self.assertTrue(all(s.run is None or s.run in runs for s in ravicons.SWAPS))
        names = {e[0] for e in icons.ICONS}
        for s in ravicons.SWAPS:
            if isinstance(s.source, str) and s.source != ravicons.LONGER:
                self.assertIn(s.source[4:], names, s)

    def test_redraws(self):
        drawn = ravicons.drawn()
        self.assertEqual(len(drawn), 12)
        self.assertFalse({s.picture for s in ravicons.SWAPS} & set(drawn))
        for n, rows in drawn.items():
            self.assertTrue(all(len(r) == len(rows[0]) for r in rows), n)
            self.assertLessEqual(max(len(rows), len(rows[0])), 21, n)  # (SL's size, not the old 34)
            used = {p for r in rows for p in r if p is not None}
            self.assertFalse({p for p in used if 32 <= p < 96}, n)  # (no colour a region sets)
        cycled = lambda n: sum(1 for r in drawn[n] for p in r if p in ravshine.CYCLED)  # noqa: E731
        self.assertGreaterEqual(cycled(2389), 3)  # (Life Stealer's glints, in the cycled greens)
        self.assertTrue(all(p in ravshine.GREEN for r in drawn[2389] for p in r if p in ravshine.CYCLED))
        self.assertGreaterEqual(cycled(812), 3)  # (the Stalker Cloak in the water's blues)

    def test_in_sequel(self):
        sl = [[None, 5, 200]]
        stable = [(150, (190, 190, 190)), (151, (10, 10, 10))]
        palette = [(0, 0, 0)] * 256
        palette[200] = (200, 200, 200)
        palette[5] = (0, 0, 0)
        self.assertEqual(ravicons.in_sequel(sl, palette, stable, ravshine.FIRE), [[None, 23, 150]])  # (along the run)
        self.assertEqual(ravicons.in_sequel(sl, palette, stable), [[None, 151, 150]])  # (a plain item: still)
        steel = [[20, 240]]  # (SL's still grey 20, which the sequel cycles, and SL's fire)
        palette[20], palette[240] = (190, 190, 190), (10, 10, 10)
        self.assertEqual(ravicons.in_sequel(steel, palette, stable, ravshine.WATER), [[150, 24]])

    def test_shine(self):
        rows = [[200, 201, 202, 203], [203, 202, 201, 200], [100, 100, 100, 100]]
        out = ravicons.shine(rows, ravshine.FIRE, GREY)
        lit = [(x, y) for y, r in enumerate(out) for x, p in enumerate(r) if p in ravshine.FIRE]
        self.assertGreaterEqual(len(lit), ravicons.SHINE_PIXELS)
        self.assertTrue(all((x + y) % 2 == 0 and rows[y][x] >= 200 for x, y in lit))
        few = [[220, 100, 100, 100], [100, 100, 100, 100]]  # (one bright pixel: more shades till four shine)
        self.assertGreaterEqual(sum(1 for r in ravicons.shine(few, ravshine.FIRE, GREY) for p in r
                                    if p in ravshine.FIRE), ravicons.SHINE_PIXELS)
        shone = [[1, 2, 3, 200]]  # (already shining: left)
        self.assertEqual(ravicons.shine(shone, ravshine.WATER, GREY), shone)

    def test_chunks_without_the_picture(self):
        """Another release's OBJEX.GFF without a picture: left out; without Shattered Lands, the redraws alone."""
        self.assertEqual(ravicons.chunks({}), {})
        objects = {("BMP ", 2389): icons.encode([[1]]), ("BMP ", 2031): icons.encode([[1]])}
        self.assertEqual(set(ravicons.chunks(objects)), {("BMP ", 2389)})


@unittest.skipUnless(WOTR, "DSUN_WOTR: the player's Wake of the Ravager")
class GameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = open(os.path.join(WOTR, ravager.OBJECTS_FILE), "rb").read()
        cls.chunks = gff.read_gff(cls.data)
        cls.chunks.update(ravobjects.pictureless_items(cls.chunks))  # (the pictures the Loader adds first)

    def users(self):
        out = {}
        for (kind, n), rec in self.chunks.items():
            if kind == "OJFF":
                out.setdefault(struct.unpack_from("<H", rec, icons.OJFF_ICON)[0], []).append(n)
        return out

    def magic(self):
        out = set()
        for (kind, n), data in self.chunks.items():
            if kind != "RDFF":
                continue
            try:
                recs, _ = dataitems.records(data)
            except ValueError:
                continue
            for r in recs:
                if len(r.data) >= 23 and (r.data[0x16] or struct.unpack_from("<H", r.data, 0x10)[0]):
                    out.add(-struct.unpack_from("<h", r.data, 0)[0])
        return out

    def test_each_picture_one_items(self):
        users = self.users()
        for n in [s.picture for s in ravicons.SWAPS] + list(ravicons.drawn()):
            self.assertIn(("BMP ", n), self.chunks, n)
            self.assertEqual(len(users.get(n, [])), 39 if n == 1596 else 1, n)  # (the One-use Scroll's 39)

    def test_magic_shine(self):
        """A swap has a run exactly where its item has a plus or a power (but the scroll and the hook: power 1,
        their spell or use)."""
        users, magic = self.users(), self.magic()
        for s in ravicons.SWAPS:
            if s.picture in (1596, 2041, 2244, 1037):  # (scrolls, the spells' weapons burning as SL's, the hook)
                continue
            if s.picture == 2241:  # (the plain Bracer: the Loader's Bracers of Defense AC 9, ravager.bracers_objects)
                self.assertIsNotNone(s.run)
                continue
            self.assertEqual(s.run is not None, users[s.picture][0] in magic, s)

    @unittest.skipUnless(SL, "DSUN_SL: the player's Shattered Lands")
    def test_the_copy(self):
        pictures = lambda c: ravicons.from_files(c, SL, WOTR)  # noqa: E731
        copy, done = ravager.objects_fixed(self.data, frozenset(), None, None, None, None, None, pictures)
        self.assertIn(ravicons.SKIP, done)
        out = gff.read_gff(copy)
        for s in ravicons.SWAPS:
            key = ("BMP ", s.picture)
            self.assertNotEqual(out[key], self.chunks[key], s)
            rows = sequelicons.decode(out[key])
            cycled = sum(1 for r in rows for p in r if p in ravshine.CYCLED)
            if s.run is None:
                self.assertEqual(cycled, 0, s)  # (a plain item lies still)
            else:
                self.assertGreaterEqual(cycled, ravicons.SHINE_LEAST, s)
        for n, rows in ravicons.drawn().items():
            self.assertEqual(sequelicons.decode(out[("BMP ", n)]), rows, n)
        for s in ravshine.SHINE:  # (ravshine's items among the swaps shine in its run)
            swap = next((w for w in ravicons.SWAPS if w.picture == ravshine.icon_of(out, s.obj)), None)
            if swap is not None:
                self.assertEqual(swap.run, s.run, s.name)
        _, done = ravager.objects_fixed(self.data, frozenset({ravicons.SKIP}), None, None, None, None, None, pictures)
        self.assertNotIn(ravicons.SKIP, done)


if __name__ == "__main__":
    unittest.main()
