"""Shattered Lands picture and editor catalogue contracts."""
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areas, art, isles, islesart

STAGE = Path(__file__).resolve().parents[1] / "grey-isles/areas/sl"


class OuterArt(unittest.TestCase):
    def test_giant_banks_fit_the_sl_mountain_stalker_reference(self):
        for name, height, sizes in (("giant", 56, (25105, 18200)), ("chief-giant", 60, (28200, 20300))):
            # (the swing is drawn on the same full body as the walk, so the combat bank tops the reference by a little;
            #  the one chief stands a head over his people)
            for part, size in zip(("base", "combat"), sizes):
                chunk = isles.picture(name, part, False)
                self.assertLessEqual(len(chunk), size)
                if part == "base":
                    self.assertEqual(art.decode_frame(chunk)[1], height)
                else:
                    width, tall, _ = art.decode_frame(chunk, 10)
                    self.assertGreaterEqual(width, 56)
                    x, y = isles.bank(name)["combat"][10]
                    self.assertAlmostEqual(x, width / 2, delta=5)
                    self.assertEqual(y, tall - 2)

    def test_hedge_connections_and_marker_tiles(self):
        for name, end in (("druid", 102), ("ruins", 102), ("giants", 102), ("maze", 32)):
            donor = islesart.DONORS[name]
            bank = islesart.tiles("sl", donor)
            for i in range(end):
                self.assertEqual(len(bytes.fromhex(bank["tiles"][i])), 256)
            self.assertEqual(len(islesart.tiles("wotr", donor)["tiles"]), 20)

    def test_clear_colours_are_the_banks_own(self):
        for name, grounds in (("druid", 2), ("giants", 2), ("ruins", 1)):
            with self.subTest(name=name):
                donor = islesart.DONORS[name]
                bank = islesart.tiles("sl", donor)
                clear = bank["clear"]
                last = len(bank["colours"])
                self.assertEqual(clear, list(range(last-grounds, last)))
                shown = {n for i in range(1, len(bank["tiles"])+1) for n in islesart.clear_colours("sl", donor, i)}
                self.assertEqual(shown, set(range(grounds)))
                self.assertTrue(all(islesart.clear_colours("sl", donor, i) for i in bank["still"]))

    def test_grey_limbs_including_death(self):
        for name in ("doppelganger", "ruler"):
            for part in ("base", "combat"):
                data = isles.picture(name, part, False)
                for i in range(len(isles.bank(name)[part])):
                    pixels = art.decode_frame(data, i)[2]
                    self.assertFalse(set(isles.GREY_SKIN).intersection(v for row in pixels for v in row))

    def test_switch_pictures_have_matching_feet_and_fixed_alternates(self):
        def frame(name, index):
            path = isles.ROOT / "scenery/sl" / (name + ".chunk")
            return art.decode_frame(path.read_bytes(), index)

        for name, alternate in (*islesart.OUTER_PAIRS.items(), ("tomb", "tomb-open")):
            with self.subTest(name=name):
                self.assertIn(name, islesart.TOGGLES)
                first, second = frame(name, 0), frame(name, 1)
                self.assertEqual(first[:2], second[:2])
                self.assertNotEqual(first, second)
                self.assertEqual(second, frame(alternate, 0))

    @unittest.skipUnless(os.environ.get("DSUN_SL"), "needs Shattered Lands")
    def test_grounds_show_through_in_step(self):
        stock = areas.Stock(os.environ["DSUN_SL"], "sl")
        bank = islesart.tiles("sl", islesart.DONORS["druid"])
        clear, blocks = bank["clear"], [[33, 166, 167, 175, 176], [33, 151, 152, 173, 159]]
        # one tile that shows plenty of ground, and one the bank calls still
        most = max((i for i in range(1, len(bank["tiles"])+1) if i not in bank["still"]),
                   key=lambda i: sum(map(bytes.fromhex(bank["tiles"][i-1]).count, clear)))
        still = bank["still"][0]
        spots = {(4, 4): (most, 0), (5, 4): (most, 1), (4, 5): (most, 2), (5, 5): (most, 3), (6, 6): (most, 0),
                 (8, 4): (still, 0), (9, 5): (still, 0)}
        layout = {"version": 1, "game": "sl", "source": 35, "area": 25, "fill": 1, "grid": [], "objects": [],
                  "tiles": [[x, y, {"art": "grey-isles/druid", "tile": t}] for (x, y), (t, _) in spots.items()]}
        region, _ = stock.build(dict(layout, grounds={"druid": blocks}))
        number = {at: region["RMAP", 25][at[1]*areas.COLS+at[0]] for at in spots}
        for at, (tile, corner) in spots.items():
            drawn = bytes.fromhex(bank["tiles"][tile-1])
            built = sum(art.decode_frame(region["TILE", number[at]])[2], [])
            self.assertTrue(set(clear).intersection(drawn))
            for colour, (area, *four) in zip(clear, blocks):
                ground = sum(art.decode_frame(stock.tile(area, four[corner], stock.scripts["PAL ", 35]))[2], [])
                self.assertEqual([b for b, d in zip(built, drawn) if d == colour],
                                 [g for g, d in zip(ground, drawn) if d == colour])
        self.assertEqual(len({number[at] for at in ((4, 4), (5, 4), (4, 5), (5, 5))}), 4)
        self.assertEqual(number[6, 6], number[4, 4])  # the same corner of the block again, the same number
        self.assertEqual(number[8, 4], number[9, 5])
        flat = [[33, 166, 166, 166, 166], [33, 151, 151, 151, 151]]  # one tile: one number wherever it stands
        region, _ = stock.build(dict(layout, grounds={"druid": flat}))
        self.assertEqual(len({region["RMAP", 25][y*areas.COLS+x] for x, y in ((4, 4), (5, 4), (4, 5), (5, 5))}), 1)
        for wrong in ({"druid": blocks[:1]}, {"druid": [r[:4] for r in blocks]}, {"moss": blocks}):
            with self.assertRaises(ValueError):
                stock.build(dict(layout, grounds=wrong))

    def test_staged_outer_isles_name_their_grounds(self):
        for name in ("druids-isle", "giants-isle", "curse-ruins", "fear-maze", "merchants-isle"):
            layout = json.loads((STAGE / (name + ".json")).read_bytes())
            banks = {t[2]["art"].split("/")[1] for t in layout["tiles"] if isinstance(t[2], dict)}
            with self.subTest(name=name):
                self.assertEqual(set(layout.get("grounds", {})),
                                 {b for b in banks if islesart.tiles("sl", islesart.DONORS[b]).get("clear")})

    @unittest.skipUnless(os.environ.get("DSUN_SL"), "needs Shattered Lands")
    def test_outer_isles_append_after_existing_pictures(self):
        ids = islesart.catalogue(areas.Stock(os.environ["DSUN_SL"], "sl")).ids
        self.assertEqual((ids["tent"], ids["relic-stall-timed"]), (31, 93))
        self.assertTrue(all(ids[name] > 93 for name in (*isles.OUTER_FIGURES, *islesart.OUTER)))
