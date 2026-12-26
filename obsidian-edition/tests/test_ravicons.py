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
            if isinstance(s.source, str) and s.source not in (ravicons.LONGER, ravicons.OWN):
                self.assertIn(s.source[4:], names, s)
        # (the one OWN: Darts +1, the sequel's own darts in the colour Shattered Lands' Darts +1 shines in)
        self.assertEqual([(s.picture, s.run) for s in ravicons.SWAPS if s.source == ravicons.OWN],
                         [(ravobjects.PICTURELESS[732][0], ravshine.GREEN)])
        self.assertEqual(sequelicons.SEQUEL["Darts +1"][2], (icons.RAVAGER_SHINE["Darts +1"], sequelicons.ALL))
        self.assertIn((icons.RAVAGER_SHINE["Darts +1"], ravshine.GREEN), ravshine.SL_RUNS)

    def test_the_pick_is_whole(self):  # (2396 is Shattered Lands' Broken Weapon, object 1210's: a head in two pieces)
        self.assertEqual({s.name: s.source for s in ravicons.SWAPS}["Pick"],
                         {e[0]: e[3] for e in icons.ICONS}["Stone Pick"])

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

    def test_own(self):
        """The sequel's own picture in one run: its gold and steel (a dart's points) and what it has cycling (its
        flights, in the fire's there), every pixel stepping along the run; wood, an outline and a hole left."""
        palette = {40: (255, 206, 0), 41: (105, 56, 28), 42: (0, 0, 0), 43: (200, 200, 215), 16: (226, 85, 20)}
        rows = [[40, 41, None], [42, 16, 43]]
        g = ravshine.GREEN
        self.assertEqual(ravicons.own(rows, g, palette), [[g[0], 41, None], [42, g[2], g[3]]])
        still = [[41, 42, None]]  # (nothing of a head, nothing cycling: as it stands)
        self.assertEqual(ravicons.own(still, g, palette), still)

    def test_chunks_without_the_picture(self):
        """Another release's OBJEX.GFF without a picture: left out; without Shattered Lands, the redraws and,
        with the sequel's colours, its own (OWN) alone."""
        self.assertEqual(ravicons.chunks({}), {})
        darts = ravobjects.PICTURELESS[732][0]
        objects = {("BMP ", 2389): icons.encode([[1]]), ("BMP ", 2031): icons.encode([[1]]),
                   ("BMP ", darts): icons.encode([[40, 41, 16]])}
        self.assertEqual(set(ravicons.chunks(objects)), {("BMP ", 2389)})
        palette = {40: (255, 206, 0), 41: (105, 56, 28), 16: (226, 85, 20)}
        out = ravicons.chunks(objects, palette=palette)
        self.assertEqual(set(out), {("BMP ", 2389), ("BMP ", darts)})
        g = ravshine.GREEN
        self.assertEqual(sequelicons.decode(out[("BMP ", darts)]), [[g[0], 41, g[2]]])
        self.assertEqual(set(ravicons.chunks({k: v for k, v in objects.items() if k[1] != darts}, palette=palette)),
                         {("BMP ", 2389)})

    def test_own_palette(self):
        """The sequel's colours for OWN, None from a folder without them (the copy then keeps the redraws alone)."""
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            self.assertIsNone(ravicons.own_palette(folder))
            with open(os.path.join(folder, ravager.RESOURCE_FILE), "wb") as f:
                f.write(b"not a GFF")
            self.assertIsNone(ravicons.own_palette(folder))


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
        for n in [s.picture for s in ravicons.SWAPS] + list(ravicons.drawn()):  # (each frame its script names is there)
            script, count = out.get(("SCMD", n), b""), struct.unpack_from("<H", out[("BMP ", n)], 4)[0]
            self.assertTrue(all(script[i] < count for i in range(72, len(script), 8)), n)
        for s in ravshine.SHINE:  # (ravshine's items among the swaps shine in its run)
            swap = next((w for w in ravicons.SWAPS if w.picture == ravshine.icon_of(out, s.obj)), None)
            if swap is not None:
                self.assertEqual(swap.run, s.run, s.name)
        _, done = ravager.objects_fixed(self.data, frozenset({ravicons.SKIP}), None, None, None, None, None, pictures)
        self.assertNotIn(ravicons.SKIP, done)

    @unittest.skipUnless(SL, "DSUN_SL: the player's Shattered Lands")
    def test_bags_shut_and_open(self):
        """The three bags keep both their pictures: shut first (the inventory's), and on the ground as the script
        asks, each on the line of ground the game's stood on."""
        out = ravicons.from_files(self.chunks, SL, WOTR)
        for n in ravicons.BAGS:
            old, new = self.chunks[("SCMD", n)], out[("SCMD", n)]
            self.assertEqual((old[:72], old[72], old[80]), (new[:72], 1, 0))
            self.assertEqual((new[72], new[80]), (0, 1))  # (it lies shut, and opens)
            shut, opened = (sequelicons.decode(out[("BMP ", n)], i) for i in range(2))
            self.assertNotEqual(shut, opened)
            for i in (72, 80):
                was = sequelicons.decode(self.chunks[("BMP ", n)], old[i])
                now = sequelicons.decode(out[("BMP ", n)], new[i])
                self.assertEqual(len(was) - old[i + 6], len(now) - new[i + 6])

    def darts(self, sl):
        """Darts +1's picture in the Loader's copy, made with the Shattered Lands in SL (None: without it)."""
        pictures = lambda c: ravicons.from_files(c, sl, WOTR)  # noqa: E731
        copy, _ = ravager.objects_fixed(self.data, frozenset(), None, None, None, None, None, pictures)
        out = gff.read_gff(copy)
        self.assertEqual(ravshine.icon_of(out, 732), ravobjects.PICTURELESS[732][0])
        return sequelicons.decode(out[("BMP ", ravshine.icon_of(out, 732))])

    def test_darts_plus_one_the_sequels_own(self):
        """Darts +1 (no picture in the game) is the sequel's own darts, the drawing its other darts have, in the
        green alone: its points, and the flights that flicker in the fire's on the game's picture. It needs no
        Shattered Lands."""
        rows, stock = self.darts(None), sequelicons.decode(self.chunks[("BMP ", sequelicons.PICTURES["darts"])])
        self.assertEqual((len(rows), len(rows[0])), (len(stock), len(stock[0])))
        cycled = [p for r in rows for p in r if p in ravshine.CYCLED]
        self.assertTrue(cycled and set(cycled) <= set(ravshine.GREEN), sorted(set(cycled)))
        for mine, theirs in zip(rows, stock):
            for a, b in zip(mine, theirs):
                self.assertEqual(a is None, b is None)
                if a not in ravshine.GREEN:
                    self.assertEqual(a, b)  # (the shafts and outline as the game drew them)
                self.assertNotIn(a, ravshine.FIRE)
        self.assertEqual(sum(1 for r in stock for p in r if p in ravshine.CYCLED), 4)  # (the flights)
        self.assertEqual(len(cycled), 4 + icons.glint_budget(rows))  # (and the points icons.glint keeps)

    @unittest.skipUnless(SL, "DSUN_SL: the player's Shattered Lands")
    def test_darts_plus_one_alike_in_both_games(self):
        """With Shattered Lands found the same picture as without, and the one Shattered Lands shows for its Darts
        +1 when it finds the sequel (sequelicons.look): the same pixels in the green, at the same step along it."""
        from dsloader import wotrart
        rows = self.darts(SL)
        self.assertEqual(rows, self.darts(None))
        resources = os.path.join(WOTR, ravager.RESOURCE_FILE)
        theirs, palette = sequelicons.read(resources)
        with open(os.path.join(SL, "GPLDATA.GFF"), "rb") as f:
            stable = wotrart.stable_colours(f.read())
        kind, material, glow = sequelicons.SEQUEL["Darts +1"]
        sl = sequelicons.look(theirs[kind], palette, material, glow, stable, kind)
        to = dict(zip(icons.GREEN, ravshine.GREEN))
        self.assertEqual([[to.get(p) for p in r] for r in sl],
                         [[p if p in ravshine.GREEN else None for p in r] for r in rows])


if __name__ == "__main__":
    unittest.main()
