"""The magic items' livelier shine for Dark Sun Recompiled (dsloader/shines.py): the ways, the dots, the file."""

import os
import struct
import tempfile
import unittest
import zlib

from dsloader import icons, owncolors, shines, spritegear as sg, spriteskin
from dsloader.shines import FIRE, GLINT, SPARKS, VIOLET, WATER, Lit

STEEL = 210


def blade(glints=(242, 245)):
    """A blade of ten dots from the lower left up to the right, two of them moved by the game."""
    rows = [[None] * 12 for _ in range(12)]
    for i in range(10):
        rows[10 - i][1 + i] = STEEL + i % 3
    for i, p in zip((3, 7), glints):
        rows[10 - i][1 + i] = p
    return rows


def cells(rows):
    return [(x, y) for y, row in enumerate(rows) for x, p in enumerate(row) if p is not None]


def records(data):
    """{frame's CRC: [(way, run, moment, length, dots)]} of a file's records."""
    out, at = {}, 0
    while at < len(data):
        crc, _, _, n, way, run, moment, length = shines.HEAD.unpack_from(data, at)
        at += shines.HEAD.size
        dots = [shines.DOT.unpack_from(data, at + i * shines.DOT.size) for i in range(n)]
        at += n * shines.DOT.size
        out.setdefault(crc, []).append((way, run, moment, length, dots))
    return out


class WayTests(unittest.TestCase):
    def test_the_three_ways(self):
        assert shines.way_of(1018, 2, 1, False) == GLINT  # a Great Axe +3
        assert shines.way_of(30001, 47, 0, False) == FIRE  # El's Drinker
        assert shines.way_of(30009, 75, 0, False) is None  # the Steadfast Ring: small
        assert [shines.OWN_WAYS[r] for r in range(4)] == [FIRE, SPARKS, VIOLET, WATER]

    def test_the_same_item_in_both_games(self):
        from dsloader import ravitems
        ours = shines.story(True)
        assert ravitems.own_object(30006) in ours and 675 in ours and 4692 in ours
        assert shines.way_of(4800, 2, 0, False, "color") == FIRE and shines.way_of(4800, 75, 0, False, "glint") == GLINT  # (a map's maker chose)
        assert shines.way_of(31201, 77, 3, True) == GLINT and shines.way_of(31300, 77, 0, True) is None  # a rod, a scroll

    def test_every_name_is_an_icon(self):
        assert shines.NAMED <= {name for name, *_ in icons.ICONS}

    def test_glows_know_their_run(self):
        for sequel in (False, True):
            assert len(shines.RUNS[sequel]) >= len(sg.GLOWS)
        assert [set(glow) for glow in sg.GLOWS] == [set(run) for run in shines.RUNS[False]]
        assert sg._glow((97, 4, sg.MAGIC, 6)).story and sg._glow((97, 4, sg.MAGIC, 6)) == sg.GLOWS[2]
        assert not sg._glow((97, 4, sg.MAGIC, 2)).story


    def test_a_map_makers_other_colors(self):
        """Gold, red and silver (Daaki's ask, 2027-01-01): runs of the file's own, with the nearest of the games' in the picture."""
        for sequel in (False, True):
            runs = shines.start(sequel)[len(shines.MAGIC):]
            for i, (near, numbers) in enumerate(shines.MORE.values()):
                at = 9 * (shines.MORE_FIRST + i)
                assert tuple(runs[at + 1:at + 1 + runs[at]]) == numbers[sequel] and near < len(sg.GLOWS)
                assert not set(numbers[sequel]) & {p for run in shines.RUNS[sequel] for p in run}
        rows = blade()
        palette = [(i, i, i) for i in range(256)]
        for moves, way in (None, GLINT), ("color", shines.SPARKS):
            data = shines.icon(rows, 4800, 75, palette, False, moves, "gold")  # (a ring too)
            assert (data[10], data[11]) == (way, shines.MORE_FIRST)

    def test_the_items_in_the_other_colors(self):
        """Daaki's pick (2027-01-01): the same color in both games, and in a hand the games' own numbers for DOSBox."""
        from dsloader import ravitems
        for obj, color in shines.COLORED.items():
            assert shines.color_of(obj, False) == color == shines.color_of(ravitems.own_object(obj), True)
        for sl, sequel in (30017, 836), (30001, 681), (30021, 31211), (30018, 31209):
            assert shines.color_of(sl, False) == shines.color_of(sequel, True)
        assert shines.color_of(1018, False) is None and shines.color_of(2558, False, "fire") == "fire"
        palette = [(120, 120, 130)] * 256
        assert shines.icon(blade(), 2558, 2, palette, False)[11] == shines.MORE_FIRST + 1
        assert shines.icon(blade(), 2558, 2, palette, False, None, "fire")[11] == 0
        for glow in range(len(sg.GLOWS)):
            for story in (False, True):
                assert sg.SHINES[sg.shine_of(glow, story)] is (sg.STORIES if story else sg.GLOWS)[glow]
                for i, color in enumerate(shines.MORE):
                    shine = sg.SHINES[sg.shine_of(glow, story, color)]
                    assert shine == sg.GLOWS[glow] and (shine.run, shine.story) == (shines.MORE_FIRST + i, story)

    def test_every_shine_on_a_figure_goes_in_the_file(self):
        """A weapon in a new color wasn't drawn in its hand: its record's moment was past 255 (Wake, 2027-01-01)."""
        for glow in sg.SHINES:
            rows = [[glow[0] if p in sg.GLOWS[sg.FIRE_GLOW] else p for p in row] for row in blade()]
            shines.mark(rows, cells(rows), glow, (0, 11))
            marks = [(x, y, *p.how, int(p.under), 0) for y, row in enumerate(rows) for x, p in enumerate(row) if type(p) is Lit]
            assert shines._records(struct.pack("<IHH", 1, 16, 16), 16, {next(p.item for row in rows for p in row if type(p) is Lit): marks})

    def test_armour_keeps_every_shine_beside_its_dye(self):
        for i, shine in enumerate(sg.SHINES):
            kind = 57 | sg.VEILED_DYE | sg.shining_armour(i)
            assert sg.armour_shine(kind) is shine and kind & (sg.MAGIC_ARMOUR - 1) == 57 and kind & sg.VEILED_DYE
            assert not sg.shining_armour(i) & sg.VEILED_DYE


class DotTests(unittest.TestCase):
    def test_a_glint_runs_from_hand_to_tip(self):
        rows = blade()
        marks = shines.dots(rows, cells(rows), shines.RUNS[False][0], GLINT, hand=(0, 11))
        along = [marks[1 + i, 10 - i][0] for i in range(10)]
        assert along == sorted(along) and along[0] == 0 and len(set(along)) == 10
        assert marks[4, 7][1] == 1 and marks[3, 8][1] == 0
        assert marks[4, 7][3] in (STEEL, STEEL + 1, STEEL + 2)  # (the steel beside, under a dot the game moves)
        away = shines.dots(rows, cells(rows), shines.RUNS[False][0], GLINT, hand=(11, 0))
        assert away[1, 10][0] > away[10, 1][0]

    def test_far_dots_keep_still_in_a_flame(self):
        rows = [[STEEL] * 30, [245] + [STEEL] * 29]
        marks = shines.dots(rows, cells(rows), shines.RUNS[False][0], FIRE)
        assert (0, 1) in marks and (1, 0) in marks and (20, 0) not in marks

    def test_marked_and_carried_through_a_palette(self):
        rows = blade()
        shines.mark(rows, cells(rows), sg.STORIES[sg.FIRE_GLOW], (0, 11))
        lit = rows[7][4]
        assert type(lit) is Lit and lit in sg.GLOWS[sg.FIRE_GLOW] and lit.item.way == FIRE and lit.under // 10 == 21
        moved = lit.through(lambda p: owncolors.Own(p - 200, p))
        assert moved == lit - 200 and moved.own == lit and moved.under.own == lit.under and moved.how == lit.how

    def test_a_figures_own_dot_stays_its_color(self):
        saved = list(sg._RGB)
        self.addCleanup(sg.set_palette, saved)
        sg.set_palette([(i, i, i) for i in range(256)])
        own = min(sg.REGIONAL)
        item = shines.Item(GLINT, 3, 0, 4)
        rows = [[Lit(own, item, (0, 0, 0), own), Lit(own, item, (1, 0, 0), own)]]
        kept, drawn = sg.steadied(rows, [[own, None]], 0)[0]
        self.assertEqual((kept, kept.under), (own, own))
        self.assertNotIn(drawn, sg.REGIONAL)
        self.assertNotIn(drawn.under, sg.REGIONAL)

    def test_bare_skin_does_not_shine(self):
        rows = blade((12, 14))
        skin = spriteskin.Skin(133, 129)
        rows[5][6] = skin
        shines.mark(rows, cells(rows), sg.GLOWS[sg.BLUE_GLOW])
        self.assertIs(rows[5][6], skin)
        self.assertIsInstance(rows[7][4], Lit)

    def test_a_plain_run_marks_nothing(self):
        rows = blade()
        shines.mark(rows, cells(rows), tuple(sg.GLINT))
        assert not any(type(p) is Lit for row in rows for p in row)


class FileTests(unittest.TestCase):
    def setUp(self):
        self.folder = self.enterContext(tempfile.TemporaryDirectory())
        self.path = os.path.join(self.folder, shines.FILES[False])
        self.addCleanup(setattr, shines, "_frames", None)

    def test_start_has_eight_runs(self):
        for sequel in (False, True):
            data = shines.start(sequel)
            assert len(data) == shines.START and data.startswith(shines.MAGIC)
            assert data[8] == 8 and set(data[9:17]) <= set(shines.RUNS[sequel][0])

    def test_two_weapons_of_a_figure(self):
        """A frame dressed while the game runs: a record for each thing that shines, added once."""
        with open(self.path, "wb") as f:
            f.write(shines.start(False))
        added = shines.Added(self.folder, False)
        added.add()
        rows = [a + b for a, b in zip(blade(), blade((3, 4)))]
        shines.mark(rows, [c for c in cells(rows) if c[0] < 12], sg.GLOWS[0], (0, 11))
        shines.mark(rows, [c for c in cells(rows) if c[0] >= 12], sg.STORIES[1], (12, 11))
        icons.encode(rows)
        icons.encode(rows)
        added.add()
        added.add()
        with open(self.path, "rb") as f:
            data = f.read()[shines.START:]
        numbers = b"".join(bytes(p or 0 for p in row) for row in rows)
        (crc, (glint, sparks)), = records(data).items()
        assert crc == zlib.crc32(struct.pack("<HH", 24, 12) + numbers)
        assert glint[:2] == (GLINT, 0) and sparks[:2] == (SPARKS, 1)
        assert len(glint[4]) == 10 and all(dot[0] % 24 < 12 for dot in glint[4]) and all(dot[0] % 24 >= 12 for dot in sparks[4])

    def test_no_file_no_frames(self):
        added = shines.Added(self.folder, False)
        rows = blade()
        shines.mark(rows, cells(rows), sg.GLOWS[0])
        icons.encode(rows)
        added.add()
        assert not os.listdir(self.folder)

    def test_an_icon(self):
        palette = [(120, 120, 130)] * 256
        data = shines.icon(blade(), 1018, 2, palette, False)
        (way, run, _, length, dots), = next(iter(records(data).values()))
        assert way == GLINT and run == 0 and len(dots) == 10 and length > 9
        assert shines.icon(blade(), 30009, 75, palette, False) == b""  # (a ring: as the game has it)
        assert shines.icon(blade((STEEL, STEEL)), 1018, 2, palette, False) == b""  # (nothing on it shines)


if __name__ == "__main__":
    unittest.main()
