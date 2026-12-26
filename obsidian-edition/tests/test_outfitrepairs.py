"""The outfits' repairs by the pixel (outfitrepairs.py), and the half-elf woman's ears in her skin's colours."""
import os
import unittest
from pathlib import Path

from dsloader import art, classoutfits as co, figures, gff, halfelf, outfitrepairs as repairs, spritegear as sg
from dsloader import sprites, spriteskin

HUMAN = co.CLASSES[1:]
ROLES = {2095: HUMAN, 2099: HUMAN, 2053: co.DWARF_ROLES.values(), 2055: co.DWARF_ROLES.values(),
         2059: co.ELF_WOMAN_ROLES.values(), 2061: co.ELF_ROLES.values(),
         halfelf.MAN: co.HALF_ELF_ROLES.values(), halfelf.WOMAN: co.HALF_ELF_ROLES.values(),
         **{model: co.FITTED_ROLES[race].values() for model, race in co.FITTED_RACES.items()}}


def frame(rows, **parts):
    regions = {bit: [] for bit in (co.CHEST, co.ARMS, co.LEGS, co.LEFT_FOOT, co.RIGHT_FOOT, co.FOREARM, co.BOW)}
    return co.Frame(rows, regions, **parts)


class RepairTests(unittest.TestCase):
    def painted(self, model, role, combat, f, point):
        costume = co.frames(role, combat, model)[f]
        left, top = costume.corner
        return costume.image[point[1] + top][point[0] + left]

    def test_no_outfit_keeps_a_wrong_spot(self):
        for (model, combat, f), spots in repairs.SPOTS.items():
            for point, (wrong, paint) in spots.items():
                with self.subTest(model=model, combat=combat, frame=f, point=point):
                    held = [self.painted(model, role, combat, f, point) for role in ROLES[model]]
                    self.assertNotIn(wrong, held)
                    self.assertIn(paint, held)

    def test_patches_are_for_the_outfits_named(self):
        for (model, combat, f), patches in repairs.PATCHES.items():
            for roles, part, points, trim in patches:
                self.assertLessEqual(set(roles), set(ROLES[model]))
                for role in roles:
                    costume = co.frames(role, combat, model)[f]
                    folds = [fold[:2] for fold in costume.cloak]
                    for point, paint in points.items():
                        with self.subTest(model=model, role=role, combat=combat, frame=f, point=point):
                            self.assertEqual(self.painted(model, role, combat, f, point), paint)
                            # One part of the figure holds it, so no other piece worn is drawn there.
                            self.assertEqual([bit for bit, held in costume.regions.items() if point in held],
                                             [part] if part in costume.regions else [])
                            if part == repairs.CLOTH:  # (a worn cloak dyes it)
                                self.assertEqual(folds.count(point), 1)
                            if trim:
                                self.assertIn(point, costume.armor_trim)
                            if paint == repairs.CLEAR:
                                self.assertNotIn(point, costume.armor_trim.union(folds))
                            if part in (None, repairs.CLOTH):  # (nothing else worn is drawn on it)
                                self.assertNotIn(point, costume.belt or ())
                                for held in (costume.plate_regions or {}).values():
                                    self.assertNotIn(point, held)

    def test_every_druid_wears_one_whole_cape_in_every_pose(self):
        """The elf woman's Druids keep the long cape of her own stock figure, so they are not in this list."""
        for model in (2095, 2099, halfelf.MAN, halfelf.WOMAN, 2068, 2070, 2093):
            for role in (role for role in ROLES[model] if role.startswith("Druid")):
                for combat in (repairs.WALK, repairs.FIGHT):
                    for f, costume in enumerate(co.frames(role, combat, model)):
                        left, top = costume.corner
                        cape = {(x, y) for x, y, _ in costume.cloak}
                        with self.subTest(model=model, role=role, combat=combat, frame=f):
                            self.assertEqual(costume.equipped_cape, ())  # (a worn cloak dyes the cape itself)
                            self.assertEqual(len(cape), len(costume.cloak))
                            self.assertGreater(len(cape), 10)
                            self.assertFalse(cape & set().union(*costume.regions.values()))
                            self.assertFalse(cape.intersection(costume.belt or ()))  # (a worn belt lies under it)
                            for x, y in cape:
                                self.assertNotEqual(costume.image[y + top][x + left], repairs.CLEAR)
                            if not combat and f in (1, 7, 8, 9, 10):  # (from behind it reaches the legs, with no hole in it)
                                low = max(y for _, y in cape)
                                self.assertGreater(low - min(y for _, y in cape), 9)
                                self.assertGreaterEqual(len(cape), 105)

    def test_a_druids_cape_shows_its_dark_lining_from_the_front(self):
        for model in (2095, 2099, halfelf.MAN, halfelf.WOMAN, 2068, 2070, 2093):
            for f in (0, 3, 4, 5, 6):
                costume = co.frames("Druid", repairs.WALK, model)[f]
                left, top = costume.corner
                lining = sum(row.count(254) for row in costume.image[top + 9:top + 22])
                with self.subTest(model=model, frame=f):
                    self.assertGreaterEqual(lining, 5)

    def test_a_shoulder_guard_lies_on_the_body(self):
        """The elf man's side walks have a wider image than their masks: the guard is in the image's columns."""
        for f in (12, 13):
            costume = co.frames("Fighter", repairs.WALK, 2061)[f]
            left, top = costume.corner
            for patch in repairs.PATCHES[2061, repairs.WALK, f]:
                for x, y in patch.points:
                    beside = [costume.image[y + top + dy][x + left + dx] for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
                    self.assertGreaterEqual(sum(paint not in (None, repairs.CLEAR) for paint in beside), 4)

    def test_a_kit_over_a_spot_keeps_its_own_paint(self):
        key = (2070, repairs.WALK, 5)
        (x, y), (wrong, paint) = next(iter(repairs.SPOTS[key].items()))
        for held, expected in ((wrong, paint), (18, 18), (repairs.CLEAR, repairs.CLEAR)):
            rows = [[None] * (x + 5) for _ in range(y + 3)]
            rows[y + 2][x + 4] = held
            mended = repairs.mended(frame(rows, corner=(4, 2)), key[0], "Fighter", *key[1:])
            self.assertEqual(mended.image[y + 2][x + 4], expected)

    def test_another_outfit_gets_no_patch(self):
        rows = [[None] * 30 for _ in range(30)]
        same = repairs.mended(frame(rows, corner=(4, 4)), 2055, "Gladiator", repairs.WALK, 3)
        self.assertEqual(same.image, [[None] * 30 for _ in range(30)])
        self.assertEqual(same.regions[co.LEGS], [])


class EarTests(unittest.TestCase):
    @unittest.skipUnless(os.getenv("DSUN_OBJECTS") and os.getenv("DSUN_GPLDATA"),
                         "needs the player's SEGOBJEX.GFF and GPLDATA.GFF")
    def test_half_elf_womans_ears_are_skin(self):
        self.addCleanup(sg.set_palette, list(sg._RGB))
        palettes = gff.read_gff(Path(os.environ["DSUN_GPLDATA"]).read_bytes())
        sg.set_palette(art.palette_colours(palettes[("PAL ", art.PORTRAIT_PALETTE)]))
        pictures = sprites.Pictures(gff.read_gff(Path(os.environ["DSUN_OBJECTS"]).read_bytes()))
        for combat in (False, True):
            _, frames, owns = pictures.base(pictures.model(halfelf.WOMAN), halfelf.WOMAN, combat)
            costumes = co.frames("Fighter", combat, halfelf.WOMAN)
            for f, (rows, own) in enumerate(zip(frames, owns)):
                out = costumes[f].canvas(rows, 4)
                before = [row[:] for row in out]
                spriteskin.mark(out, rows, 2099, f, combat, own.parts, costumes[f], 4, own)
                for x, y in own.ears:
                    if not (0 <= y < len(rows) and 0 <= x < len(rows[y])):
                        continue
                    if before[y + 4][x + 4] == rows[y][x]:  # (where no hood or raised arm is over it)
                        with self.subTest(combat=combat, frame=f, point=(x, y)):
                            self.assertIn(spriteskin.shattered(out[y + 4][x + 4]), (figures.LIT, figures.RIM))


if __name__ == "__main__":
    unittest.main()
