"""The shine of the magic items that lay still (dsloader/stillshine.py)."""

import os
import struct
import unittest

from dsloader import areaitems, dataitems, files, gff, icons, kalzith, ravshine, ravitems, sequelicons, shines, stillshine as still

PALETTE = [(i, i, i) for i in range(256)]


def lit(rows, sequel):
    return [sum(p in run for row in rows for p in row) for run in still.runs(sequel)]


class DotsTest(unittest.TestCase):
    ROWS = [[150 + x + y for x in range(8)] for y in range(8)]

    def test_a_still_icon_shines_in_one_color_and_no_more_than_glint_keeps(self):
        for sequel in (False, True):
            self.assertTrue(still.still(self.ROWS, sequel))
            for color in range(4):
                counts = lit(still.shone(self.ROWS, color, PALETTE, sequel), sequel)
                self.assertEqual([i for i, n in enumerate(counts) if n], [color])
                self.assertTrue(still.LEAST <= counts[color] <= icons.glint_budget(self.ROWS))

    def test_a_shining_icon_stays_as_it_is(self):
        picture = icons.encode(still.shone(self.ROWS, still.GREEN, PALETTE, False))
        self.assertIs(still.area_icon(picture, "braxat-shield", PALETTE, False), picture)

    def test_an_icon_in_the_grounds_ripple_gets_a_shine(self):
        """Every item a player makes magic in the area editor shines (Daaki's ask, 2027-01-01): one copied from the Living Cloak lay still."""
        rows = [[224 + (x + y) % 16 if x < 4 else 150 + y for x in range(8)] for y in range(8)]
        self.assertFalse(still.still(rows, False))
        made = icons.decode(still.area_icon(icons.encode(rows), None, PALETTE, False))
        self.assertGreaterEqual(sum(lit(made, False)), still.LEAST)

    def test_the_makers_choice_of_color_or_none(self):
        """A player chooses an item's shine in the map editor (Daaki's ask, 2027-01-01)."""
        palette = [(i, 255 - i, i // 2) for i in range(256)]
        shining = {sequel: still.shone(self.ROWS, still.GREEN, palette, sequel) for sequel in (False, True)}
        ripple = [[224 + (x + y) % 16 if x < 4 else 150 + y for x in range(8)] for y in range(8)]
        for sequel in (False, True):
            for rows in (self.ROWS, shining[sequel], ripple):
                for chosen, color in still.SHINES.items():
                    picture = still.area_icon(icons.encode(rows), None, palette, sequel, chosen)
                    made = (sequelicons if sequel else icons).decode(picture)
                    with self.subTest(sequel=sequel, chosen=chosen):
                        if chosen == "none":
                            self.assertFalse({p for row in made for p in row} & (ravshine.CYCLED if sequel else ravshine.SL_CYCLED))
                            continue
                        counts = lit(made, sequel)
                        self.assertEqual([i for i, n in enumerate(counts) if n], [color])
                        self.assertGreaterEqual(counts[color], still.LEAST)

    def test_every_named_color_is_an_areas_icon(self):
        self.assertLessEqual(set(still.AREA_COLORS), set(areaitems.ICONS))


def loaded(variable, name, sequel):
    folder = os.environ.get(variable)
    path = folder and files.find_file(folder, name)
    if not path:
        return None, None
    with files.opened(path) as f:
        return gff.read_gff(f.read()), shines._palette(folder, sequel)


class GameTest(unittest.TestCase):
    def objects(self, sequel):
        objects, palette = loaded(*(("DSUN_WOTR", "OBJEX.GFF") if sequel else ("DSUN_SL", "SEGOBJEX.GFF")), sequel)
        if objects is None:
            self.skipTest("needs the game's files")
        return objects, palette

    def test_no_magic_item_left_still_and_no_plain_one_changed(self):
        for sequel in (False, True):
            with self.subTest(sequel=sequel):
                objects, palette = self.objects(sequel)
                made = still.chunks(objects, palette, sequel)
                after = {**objects, **made}
                decode = sequelicons.decode if sequel else icons.decode
                magic = still.magic_objects(objects, sequel)
                for kind, obj in objects:
                    if kind != "OJFF":
                        continue
                    before, icon = ravshine.icon_of(objects, obj), ravshine.icon_of(after, obj)
                    if obj not in magic:
                        self.assertEqual((before, objects.get(("BMP ", before))), (icon, after.get(("BMP ", icon))), obj)
                    elif icon is not None and (sequel or magic[obj] in (60, 96, 99)):
                        self.assertFalse(still.still(decode(after["BMP ", icon]), sequel), obj)
                self.assertEqual(still.chunks(after, palette, sequel), {})  # (done once)

    def test_the_messages_that_look_like_scrolls_stay_still(self):
        objects, palette = self.objects(False)
        made = still.chunks(objects, palette, False)
        self.assertNotIn(("BMP ", 2256), made)
        self.assertEqual(ravshine.icon_of({**objects, **made}, 1400), still.OWN[2256])
        self.assertEqual(ravshine.icon_of({**objects, **made}, 1092), 2256)

    def test_celgors_scrolls_shine_as_the_games(self):
        """They have no record in the file, and lay still beside the game's scrolls (Daaki's film, 2026-12-31)."""
        objects, palette = self.objects(False)
        objects = {**objects, **kalzith.object_chunks(objects)}
        after = {**objects, **still.chunks(objects, palette, False)}
        self.assertTrue(still.CELGORS)
        for obj in still.CELGORS:
            self.assertEqual(ravshine.icon_of(after, obj), still.OWN[2256], obj)


if __name__ == "__main__":
    unittest.main()


def test_each_choice_has_a_picture_of_its_own():
    """Recompiled knows a picture by its numbers: two blades alike but for their shine blended (2027-01-01)."""
    from dsloader import icons, sequelicons
    palette = [(i, i, i) for i in range(256)]
    for sequel in (False, True):
        for run in still.runs(sequel):
            picture = icons.encode([[None] * 16] + [[None, *run[:5], *range(200, 206), *[None] * 4] for _ in range(6)] + [[None] * 16] * 9)
            made = [still.area_icon(picture, None, palette, sequel, shine, moves)
                    for shine in (None, *still.SHINES) if shine != "none" for moves in (None, *still.MOVES)]
            assert len(set(made)) == len(made) == 24
            rows = (sequelicons.decode if sequel else icons.decode)(made[-1])
            assert {p for row in rows for p in row if p is not None and p < 200} <= set(still.runs(sequel)[still.BLUE])
