"""The world map: the places a party has been to, the drawing's parts and the pages in both games."""
import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from dsloader import art as gameart, buttonlook, calendarboard, pagescreen, smallfont, worldmap, worldmapart as art, worldmapscreen

SHEETS = {"draj": worldmap.SL, "tablelands": {}, "wake": worldmap.RAVAGER}


class Type(smallfont.SmallFont):
    """The small type where the game's would be, read as art.Font's."""
    render = gameart.Font.render


SMALL = Type()


def meet(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


class Visited(unittest.TestCase):
    def test_an_area_has_one_place(self):
        for table in (worldmap.SL, worldmap.RAVAGER):
            areas = [n for numbers in table.values() for n in numbers]
            self.assertEqual(len(areas), len(set(areas)))

    def test_areas_of_a_save(self):
        data = {("RG29", 1): b"", ("RG0a", 1): b"", ("RGN1", 1): b"", ("SAVE", 0x29): b"", ("RG2B", 3): b"", ("RG2B", 4): b""}
        self.assertEqual(worldmap.visited_areas(data), {0x29, 0x0A, 0x2B})

    def test_a_new_party_and_one_on_the_road(self):
        self.assertEqual(worldmap.travels((), 41, False)[:3], ({"Draj"}, "Draj", "Draj"))
        self.assertEqual(worldmap.travels((), 50, True)[:3], ({"Tyr"}, "Tyr", "Tyr"))
        self.assertEqual(worldmap.travels((41, 10), 36, False)[:3], ({"Draj", "White Sands", "Merchants' Isle"},) + ("Merchants' Isle",) * 2)
        self.assertEqual(worldmap.travels((), 60, True)[:3], ({"Tyr"}, None, "Hall of the Mosaic"))

    def test_an_area_of_a_players_own_and_none(self):
        with patch.object(worldmap.areaquests, "place", return_value="Ward's Rest") as place:
            self.assertEqual(worldmap.travels((), 90, False)[:3], ({"Draj"}, None, "Ward's Rest"))
            place.assert_called_once_with(90, "sl")
            place.return_value = ""
            self.assertEqual(worldmap.travels((), None, True)[:3], ({"Tyr"}, None, ""))

    def test_a_running_file_half_written(self):
        with patch.object(worldmap.namedsaves, "visible_save", return_value=__file__):
            self.assertEqual(worldmap.of_game("", 10, False, True, None).visited, {"Draj", "White Sands"})
        with patch.object(worldmap.namedsaves, "visible_save", return_value=None):
            self.assertEqual(worldmap.of_game("", 41, False, True, None).visited, {"Draj"})


class Drawing(unittest.TestCase):
    def test_every_place_is_drawn(self):
        for name, table in SHEETS.items():
            for size in ("small", "wide"):
                drawn = {p["name"] for p in art.places()[f"{name}-{size}"]["places"]}
                self.assertLessEqual(set(table), drawn)
                self.assertLessEqual(drawn - set(table), set(art.CITIES))

    def test_layers_agree(self):
        for name in SHEETS:
            for wide, size in enumerate(("small", "wide")):
                w, h = art.SIZES[wide]
                layers = {part: art._layer(f"{name}-{size}-{part}") for part in ("land", "marks", "items", "owner")}
                self.assertEqual({(len(rows), len(rows[0])) for rows, _ in layers.values()}, {(h, w)})
                self.assertEqual(layers["land"][1], layers["marks"][1])
                for land, marks, items in zip(*(layers[p][0] for p in ("land", "marks", "items"))):
                    self.assertTrue(all(a == b or i for a, b, i in zip(land, marks, items)))

    def test_names_touch_nothing(self):
        """No name touches another, a place's picture or the picture's edge, whatever the party has seen."""
        fonts = [SMALL]
        for var in ("DSUN_SL", "DSUN_WOTR"):
            if os.environ.get(var):
                fonts.append(calendarboard.stone(os.environ[var], True)[1])
        for name in SHEETS:
            for wide, size in enumerate(("small", "wide")):
                w, h = art.SIZES[wide]
                sheet = art.places()[f"{name}-{size}"]
                for font in fonts:
                    if wide and font is SMALL:
                        continue  # (the wide map's names are in the game's own type)
                    names = {}
                    for p in sheet["places"]:
                        self.assertTrue(p["text"], p["name"])
                        _, tw, th = art.name_block(p["text"], wide, font)
                        x, y = p["text_at"]
                        names[p["name"]] = x - 1, y - 1, x + tw + 1, y + th + 1
                    for a, box in names.items():
                        self.assertTrue(0 <= box[0] and 0 <= box[1] and box[2] <= w and box[3] <= h, a)
                        for b, other in names.items():
                            self.assertFalse(a < b and meet(box, other), (size, a, b))
                        for p in sheet["places"]:
                            if p["box"] and p["name"] != a:  # (the volcano's glow reaches its own name)
                                l, t, r, b_ = p["box"]
                                self.assertFalse(meet(box, (l + 1, t + 1, r - 3, b_ - 2)), (size, a, p["name"]))  # (its shadow left out)

    def test_the_jann_camp_by_the_silt(self):
        for size in ("small", "wide"):  # (the clue book, p. 67: far closer to Ur Draxa than Tyr)
            across = {p["name"]: p["at"][0] for p in art.places()[f"wake-{size}"]["places"]}
            self.assertTrue(across["Tyr"] < across["Gulg"] < across["Nibenay"] < across["Draj"] < across["Jann Oasis"] < across["Giants' Isles"])

    def test_nothing_shown_of_places_not_seen(self):
        rows = art.picture("draj", False, {"Draj"}, "Draj", SMALL)
        self.assertLessEqual({c for row in rows[:90] for c in row}, set(art.DUST))
        rows = art.picture("wake", False, {"Tyr"}, "Tyr", SMALL)
        dust = {shade for colour in art._layer("wake-small-land")[1] for shade in art._relief(tuple(colour))}
        volcano = next(p for p in art.places()["wake-small"]["places"] if p["name"] == "Volcano")["box"]
        self.assertLessEqual({c for row in rows[volcano[1]:volcano[3]] for c in row[volcano[0]:volcano[2]]}, dust)

    def test_the_marker_and_its_name(self):
        for name, table in SHEETS.items():
            for wide in (False, True):
                for place in table:
                    rows = art.picture(name, wide, set(table), place, SMALL)
                    self.assertGreater(sum(row.count(art.HERE) for row in rows), 30, place)
        rows = art.picture("draj", False, {"Draj"}, None, SMALL)
        self.assertFalse(any(art.HERE in row for row in rows))


class Pages(unittest.TestCase):
    def test_pages_and_buttons(self):
        stone = {wide: ([[(0, 0, 0)] * w for _ in range(h)], SMALL) for wide, (w, h) in enumerate(pagescreen.SIZES)}
        with patch.object(calendarboard, "stone", side_effect=lambda folder, wide: stone[wide]):
            for sequel, area, count in ((False, 36, 2), (True, 59, 1)):
                for wide, (w, h) in enumerate(pagescreen.SIZES):
                    pages = worldmapscreen.WorldMap("", bool(wide), sequel, worldmap.travels((area,), area, sequel))
                    self.assertEqual(pages.count, count)
                    data = pagescreen.packet(pages)
                    start = 8 + sum(1 + 11 * len(pages.buttons(i)) for i in range(count))
                    self.assertEqual(data[start:start + count * w * h * 3], b"".join(pages.page(i) for i in range(count)))
                    self.assertEqual([b.target for b in pages.buttons(0)], [0, 1, pagescreen.CLOSE] if count == 2 else [pagescreen.CLOSE])

    def test_no_marker_where_the_party_is_at_no_place(self):
        """At sea and underground only the bar says where the party is, on both pages; elsewhere the marker stands."""
        with patch.object(calendarboard, "stone", side_effect=lambda folder, wide: ([[(0, 0, 0)] * 320 for _ in range(200)], SMALL)), \
                patch.object(art, "picture", wraps=art.picture) as picture:
            for area, here in ((49, [None, None]), (45, [None, None]), (41, ["Draj", "Draj"]), (36, ["Merchants' Isle", "isles"])):
                pages = worldmapscreen.WorldMap("", False, False, worldmap.travels((36,), area, False))
                picture.reset_mock()
                pages.page(0), pages.page(1)
                self.assertEqual([call.args[3] for call in picture.call_args_list], here, area)

    def test_show_reads_the_running_game(self):
        log = SimpleNamespace(game=SimpleNamespace(sequel=False, rules=0, fight_on=lambda: 0), start_trip=print, area=lambda: 10, quicksave=SimpleNamespace(overlay=True))
        with patch.object(pagescreen, "show") as show, patch.object(worldmap, "of_game") as of_game:
            worldmapscreen.show(log)
            self.assertEqual(show.call_args.args[:2], (log, "The World Map"))
            self.assertEqual(show.call_args.args[2]("folder", True).travels, of_game.return_value)
            of_game.assert_called_once_with("folder", 10, False, True, log.game)

    def test_a_place_lights_up(self):
        seen = worldmap.travels({7, 8, 10}, 10, False)
        pages = worldmapscreen.WorldMap("", True, False, seen, print)
        train = pages._names().index("Wagon Train")
        button = pagescreen.Button(0, 0, 1, 1, pagescreen.ASK + train, None)
        ink, chosen, lit = (bytes(c) for c in (art.INK, art.CHOSEN, buttonlook.YELLOW))
        self.assertEqual(pages.looks(button, ink + chosen), (lit + chosen,) * 2)
        self.assertEqual(pages.ask(train).looks(button, ink + chosen), (ink + lit,) * 2)

    def test_installed_boards(self):
        for sequel, var in enumerate(("DSUN_SL", "DSUN_WOTR")):
            if os.environ.get(var):
                for wide, (w, h) in enumerate(pagescreen.SIZES):
                    pages = worldmapscreen.WorldMap(os.environ[var], bool(wide), bool(sequel), worldmap.travels((), None, bool(sequel)))
                    self.assertEqual(len(pages.page(0)), w * h * 3)


if __name__ == "__main__":
    unittest.main()
