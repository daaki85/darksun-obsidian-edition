"""The area editor's lists of names: each number means what the games' own people and items say it does."""
import os
import struct
import sys
import unittest
from unittest.mock import MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from dsloader import areaeditsheet, areaeditstory, areanames, areas, areasheet, dataitems  # noqa: E402

GAMES = {"sl": os.environ.get("DSUN_SL"), "wotr": os.environ.get("DSUN_WOTR")}


class Kits(unittest.TestCase):
    def test_a_kit_goes_with_the_class(self):
        values = {"race": 1, "class 1": 9, "class 2": 0, "class 3": 0}
        self.assertEqual(areanames.kits(values, 0), {0: "None", 1: "Myrmidon", 2: "Sentinel", 3: "Ravager"})
        self.assertEqual(areanames.kits(values, 1), {0: "None"})
        self.assertEqual(areanames.kits({**values, "class 1": 18}, 0)[1], "Scholar")  # (a defiler has the preserver's)
        self.assertEqual(areanames.kits({**values, "class 1": 19}, 0)[2], "Healer")  # (a templar the cleric's)
        self.assertEqual(areanames.kits({**values, "class 1": 0}, 0), {0: "None"})

    def test_class_flags(self):
        self.assertEqual([areanames.class_flags([n]) for n in (4, 8, 10, 15, 18, 19, 0)], [8, 16, 64, 512, 2048, 4096, 0])
        self.assertEqual(areanames.class_flags((9, 17)), 0x420)


@unittest.skipUnless(all(GAMES.values()), "Needs both games")
class Numbers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stocks = {game: areas.Stock(folder, game, GAMES["wotr" if game == "sl" else "sl"]) for game, folder in GAMES.items()}

    def sheets(self, stock):
        for (kind, n), chunk in stock.objects.items():
            if kind == "RDFF":
                try:
                    yield areasheet.read(dataitems.records(chunk)[0], stock.game == "wotr")
                except (ValueError, struct.error):
                    continue

    def test_the_games_people_have_the_flags_of_their_classes(self):
        for game, stock in self.stocks.items():
            with self.subTest(game):
                classed = [v for v in self.sheets(stock) if any(areasheet.classes(v))]
                same = sum(v["class flags"] == areanames.class_flags(areasheet.classes(v)) for v in classed)
                self.assertGreater(same, 0.9 * len(classed))

    def test_everyone_of_the_games_has_a_race_with_a_name(self):
        for game, stock in self.stocks.items():
            self.assertEqual({v["race"] for v in self.sheets(stock)} - areanames.races(game).keys(), set())

    def test_an_items_power(self):
        known = {"sl": {"Drake Shield": "Resist Fire", "Wand of Missiles": "Magic Missile", "Animal Affinity": "Animal Affinity (psionic)",
                        "Ego Whip": "Ego Whip (psionic)", "El's Ring": "Adds its charges to DEX"},
                 "wotr": {"Arrow of harm": "Harm", "Helm of domination": "Dominate", "Life Stealer": "Disintegrate (psionic)"}}
        for game, wanted in known.items():
            stock = self.stocks[game]
            powers = areanames.powers(stock)
            found = {stock.names.get(n): powers.get(areanames.item_rules(stock, n)["power"]) for (kind, n), chunk in stock.objects.items()
                     if kind == "RDFF" and stock.names.get(n) in wanted and dataitems.records(chunk)[0][0].kind == dataitems.ITEM}
            self.assertEqual(found, wanted)

    def test_who_is_on_a_map(self):
        self.assertEqual(areanames.people(self.stocks["sl"], 4)[267], self.stocks["sl"].names[267])
        self.assertEqual(areanames.people(self.stocks["sl"], 98), {})

    def test_the_numbers_in_a_line(self):
        page = MagicMock(stock=self.stocks["sl"], heard={72: ["a door"]}, faces={7: "Kurzak"}, data={"area": 62, "name": "The Dry Well"})
        page.item = lambda n: areaeditstory.StoryDialog.item(page, n)
        for line, words in (("move 42 10 10", "42 is Arena"), ("move 62 1 1", "62 is The Dry Well"), ("  sound 72", "72 is a door"), ("voice 7 Halt!", "7 is Kurzak"),
                            ("send Guards to 41 5 5", "41 is Slave pens"), ("move", ""), ("sound x", ""), ("", ""),
                            ("message move 42", "")):
            self.assertEqual(areaeditstory.numbers_named(page, line), words, line)
        for line in "give 1183", "if has 1183", "when unless has 1183":
            self.assertEqual(areaeditstory.numbers_named(page, line), "1183 is Axe")


@unittest.skipUnless(all(GAMES.values()), "Needs both games")
class Lists(unittest.TestCase):
    def setUp(self):
        import tkinter as tk
        try:
            self.root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f"No Tk display: {error}")
        self.addCleanup(self.root.destroy)
        from dsloader.editormenu import Menu
        self.stock = areas.Stock(GAMES["sl"], "sl", GAMES["wotr"])
        self.menu = Menu(self.stock)

    def widgets(self, kind):
        found = [self.root]
        for widget in found:
            found += widget.winfo_children()
        return [w for w in found if type(w).__name__ == kind]

    def test_a_number_without_a_name_stays(self):
        from dsloader import areaeditnames
        box = areaeditnames.Pick(self.root, {1: "One", 2: "Two", 3: "Two"}, 64)
        self.assertEqual(box.get(), "64")
        box.offer({1: "One"})
        self.assertEqual(box.get(), "64")
        box.set("One")
        self.assertEqual(box.get(), "1")
        flags = areaeditnames.Flags(self.menu, self.root, "Flags", areanames.CLASS_BITS, 0x2011)
        self.assertEqual((flags.get(), flags.split(flags.get())), ("8209", ([0, 4], [13])))
        self.assertEqual(flags.join(*flags.split("8209")), "8209")

    def sheet(self, actor, creature):
        page = MagicMock(window=self.root, menu=self.menu, stock=self.stock, data={"area": 62, "items": {}})
        page.item = lambda n: areaeditstory.StoryDialog.item(page, n)
        self.opened = [areaeditsheet.Sheet(page, actor, self.stock.objects["RDFF", creature])]

    def keep(self):
        next(b for b in self.widgets("Button") if b["text"] == "Keep changes").invoke()

    def test_the_flags_and_kits_follow_the_class(self):
        fighter = next(n for (kind, n), chunk in self.stock.objects.items() if kind == "RDFF" and dataitems.records(chunk)[0][0].kind == 2
                       and len(dataitems.records(chunk)[0]) > 1
                       and (v := areasheet.read(dataitems.records(chunk)[0], False))["class flags"] == 32 and areasheet.classes(v) == (9, 0, 0))
        actor = {"at": [1, 1, fighter], "mood": "hostile", "gear": {"3": 1183}}
        self.sheet(actor, fighter)
        box = next(b for b in self.widgets("Pick") if "Defiler" in b.rows.values())
        box.set(17)
        box.event_generate("<<ComboboxSelected>>")
        self.root.update()
        self.assertTrue(any("Assassin" in b.rows.values() for b in self.widgets("Pick")))
        gear = self.widgets("Item")
        self.assertEqual(gear[3].shown.get(), "Axe  (1183)")
        gear[3].set("")
        self.keep()
        self.assertEqual(actor["sheet"], {"class 1": 17, "class flags": 1024})
        self.assertNotIn("gear", actor)

    def test_one_box_writes_all_the_game_keeps(self):
        actor = {"at": [1, 1, 258], "mood": "hostile"}
        self.sheet(actor, 258)
        sheet, = self.opened
        before = {key: int(sheet.boxes[key].get()) for key in ("ac", "base ac")}
        for key, value in {"STR": 18, "hp": 44, "ac": before["ac"] - 3, "class 1": 9, "class 2": 0, "class 3": 0, "level 1": 7}.items():
            sheet.put(key, value)
            sheet.refresh()
        sheet.fill()
        sheet.put("max hp", 50)
        sheet.save()
        made = actor["sheet"]
        self.assertEqual([made[key] for key in ("STR", "base STR", "hp", "rolled hp", "max hp", "level 1", "prior 1", "thac0")],
                         [18, 18, 44, 44, 50, 7, 7, 14])
        self.assertEqual(made["base ac"] - before["base ac"], -3)

    def test_a_number_out_of_range_is_named_in_plain_words(self):
        self.sheet({"at": [1, 1, 258], "mood": "hostile"}, 258)
        for words, said in ("99", "Strength goes from 1 to 25."), ("", "Strength: write a number from 1 to 25."):
            self.opened[0].put("STR", words)
            with self.assertRaisesRegex(ValueError, said):
                self.opened[0].numbers()

    def test_only_what_fits_a_slot_is_offered(self):
        self.sheet({"at": [1, 1, 258], "mood": "hostile"}, 258)
        self.widgets("Item")[7].find()
        shown, = self.widgets("Items")
        names = {shown.words(list.__getitem__(shown.shown, i))[0] for i in range(len(shown.shown))}
        self.assertIn("Helm", names)
        self.assertNotIn("Axe", names)


if __name__ == "__main__":
    unittest.main()
