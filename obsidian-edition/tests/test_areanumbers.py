"""The numbers a save knows the new maps' parts by stay the same from one start to the next (dsloader/areanumbers.py)."""
import json
import os
import shutil
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areanumbers, areas, gff, gpl, icons, kalzith, launch, ownsaves
from dsloader.areanumbers import ENTRY, FIND, ITEM, KINDS, LIST, OBJECT, WORD, Book

SL, WOTR = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")


class Numbers(unittest.TestCase):
    def test_a_number_stays_with_its_part(self):
        book = Book()
        numbers = book.of(5)
        self.assertEqual([numbers.take(OBJECT, part, range(10, 20)) for part in ("a", "b", "b")], [10, 11, 12])
        numbers.keep()
        again = book.of(5)
        self.assertEqual([again.take(OBJECT, part, range(10, 20)) for part in ("new", "b", "b")], [13, 11, 12])
        self.assertEqual(again.retired(OBJECT), [10])  # (never given out again)
        self.assertEqual(book.of(6).take(OBJECT, "a", range(10, 20)), 13)  # (what wasn't kept is free)
        again.keep()
        self.assertEqual(book.of(6).take(OBJECT, "a", range(10, 20)), 14)
        self.assertEqual(book.of(6).take(FIND, "a", range(9)), 0)  # (each map has finds of its own)

    def test_a_number_the_game_uses_now_is_given_up(self):
        book = Book({"5": {OBJECT: {"a": 10}}})
        self.assertEqual(book.of(5).take(OBJECT, "a", range(10, 20), lambda n: n != 10), 11)
        self.assertIsNone(book.of(5).take(OBJECT, "b", range(10, 11)))

    def test_someone_moved_keeps_their_number(self):
        book = Book({"5": {OBJECT: {"guard @1,1": 10, "guard @2,2": 11, "cook @3,3": 12}}})
        numbers = book.of(5)
        names = numbers.moved(OBJECT, [("cook", "9,9"), ("guard", "2,2"), ("guard", "4,4"), ("guard", "5,5")])
        self.assertEqual([numbers.take(OBJECT, name, range(10, 20)) for name in names], [12, 11, 10, 13])

    def test_the_players_items_are_clear_of_the_ones_that_ship(self):
        book = Book({"0": {ITEM: {"key": 0}}, "5": {ITEM: {"sword": 1}}})
        ours, theirs = book.of(5), book.of(6)
        self.assertEqual([ours.item("key", True), ours.item("sword"), ours.item("map", True), ours.item("hat")], [0, 1, 85, 86])
        ours.keep()
        self.assertEqual([theirs.item("mine"), theirs.item("both", True), theirs.item("key", True), theirs.item("last")],
                         [2, 3, 0, 4])
        theirs.keep()
        self.assertEqual(set(book.own()), {"6", "-1"})

    def test_a_map_left_out_keeps_no_shared_item(self):
        """It took a slot for good, the last one from a map that could be built (#1572)."""
        for shipped in ({}, {"5": {}}):  # (Wake has no shipped maps, Shattered Lands has)
            book = Book(shipped, {"7": {ITEM: {f"old-{i}": i for i in range(299)}}})
            trial = book.of(8)
            self.assertEqual([trial.item("key", True), trial.item("sword")], [299, None])
            self.assertEqual(set(book.own()), {"7"})
            good = book.of(9)
            self.assertEqual(good.item("other", True), 299)
            good.keep()
            self.assertEqual(book.own()["-1"][ITEM], {"other": 299})
            self.assertEqual(book.of(10).item("other", True), 299)
            self.assertIsNone(book.of(10).item("sword"))

    @unittest.skipUnless(SL, "needs the game")
    def test_every_maps_long_talks_share_one_pair_of_words(self):
        """Two maps with a talk too long for one script take the same two saved numbers, and no more."""
        from dsloader import areas, areastory
        stock, book, taken, pairs = areas.Stock(SL, "sl", WOTR), Book({"5": {}}), {}, []
        for area in (5, 6, 7):  # (5 ships, 6 and 7 are the player's)
            story = areastory.Story(stock, {"area": area}, dict(stock.scripts))
            story.numbers, story.taken = book.of(area), taken
            pairs.append([story.automatic(name) for name in areastory.TALK_WORDS])
            deaths = story.automatic("Deaths: Kin")
            self.assertNotIn(deaths, pairs[-1])
            claims = areastory.validate_flags(stock, {}, taken, story.counters)
            taken.update({word: areastory.owner(name, f"{area}.json") for (word, bit), name in claims.items()})
            story.numbers.keep()
        self.assertEqual(pairs, [pairs[0]] * 3)
        self.assertEqual(len(set(pairs[0])), 2)
        with self.assertRaisesRegex(ValueError, "already used"):  # (nobody else may have them)
            areastory.validate_flags(stock, {"Met": pairs[0][0]}, taken)

    def test_a_cut_short_file_is_no_numbers(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "x.json")
            for data in ("", "[]", '{"5": 3}', '{"5": {"object": {"a": "b"}}}'):
                path.write_text(data)
                self.assertEqual(areanumbers.read(path), {})
            path.write_text(areanumbers.text({"5": {OBJECT: {"a": 3}, WORD: {}}}))
            self.assertEqual(areanumbers.read(path)["5"][OBJECT], {"a": 3})


class BesideTheSaves(unittest.TestCase):
    """A new version of the Loader is a new folder: the numbers its saves know a player's maps by came anew (#1517)."""
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.game, self.old, self.new = (Path(folder.name, name) for name in ("game", "old", "new"))
        for path in (self.game, self.old, self.new):
            path.mkdir()

    def give(self, dos, *parts):
        """What a start in DOS gives each (area, part): its row and its item's slot."""
        areanumbers.fetch(str(self.game), dos, "sl")
        book = areanumbers.load(dos, "sl")
        given = {}
        for area, part in parts:
            numbers = book.of(area)
            given[part] = numbers.take(ENTRY, part, numbers.entries()), numbers.item(part)
            numbers.keep()
        areanumbers.save(book, dos, "sl")
        areanumbers.leave(str(self.game), dos, "sl")
        return given

    def test_a_new_folder_has_them(self):
        ruby = self.give(self.old, (98, "ruby"))
        both = self.give(self.old, (97, "amber"), (98, "ruby"))
        self.assertEqual(both["ruby"], ruby["ruby"])
        self.assertEqual(self.give(self.new, (97, "amber"), (98, "ruby")), both)

    def test_it_is_said_where_they_cannot_be_put_there(self):
        self.give(self.old, (98, "ruby"))
        areanumbers.beside(str(self.game), "sl").unlink()
        with patch.object(areanumbers.gff, "write_atomic", side_effect=OSError(28, "No space left on device")):
            self.assertIn("No space left", areanumbers.leave(str(self.game), self.old, "sl"))
        self.assertIsNone(areanumbers.leave(str(self.game), self.old, "sl"))

    def test_two_folders_on_one_game(self):
        """The saves' numbers stay. The other folder's map had the same: it gets others, and keeps them."""
        with patch.object(areanumbers, "leave"), patch.object(areanumbers, "fetch"):
            amber = self.give(self.new, (97, "amber"))
        ruby = self.give(self.old, (98, "ruby"))
        self.assertEqual(ruby["ruby"], amber["amber"])
        both = self.give(self.new, (97, "amber"), (98, "ruby"))
        self.assertEqual(both["ruby"], ruby["ruby"])
        self.assertFalse(set(both["amber"]) & set(ruby["ruby"]))
        self.assertEqual(self.give(self.old, (98, "ruby"), (97, "amber")), both)

    def test_numbers_that_cannot_be_read_are_not_given_anew(self):
        """The saves know the player's maps by them: the start is refused, and the file stays as it is."""
        from dsloader import launch
        self.give(self.old, (97, "amber"))
        ruby = self.give(self.old, (98, "ruby"))
        for kept in (areanumbers.beside(str(self.game), "sl"), areanumbers.own_file(self.old, "sl")):
            whole = kept.read_bytes()
            if kept.parent == self.old:
                areanumbers.beside(str(self.game), "sl").unlink()  # (else that one has them)
            for data in (whole[:-9], b"[]", b""):
                kept.write_bytes(data)
                with self.assertRaisesRegex(launch.LaunchError, "from a backup"):
                    self.give(self.new if kept.parent == self.game else self.old, (98, "ruby"))
                self.assertEqual(kept.read_bytes(), data)
            kept.write_bytes(whole)
            real, left = open, [1]

            def once(path, *args, **kw):
                if str(path) == str(kept) and left:
                    left.clear()
                    raise OSError(5, "Input/output error")
                return real(path, *args, **kw)
            with patch("builtins.open", once):
                try:
                    self.assertEqual(self.give(self.old, (98, "ruby")), ruby)
                except launch.LaunchError:
                    pass
            self.assertFalse(left)
            self.assertEqual(self.give(self.old, (98, "ruby")), ruby)

    def test_saves_that_get_a_folder_of_their_own(self):
        """RecompLauncher's: the game folder's saves are brought there, and their numbers with them, but for one that the
        saves there know another part by."""
        both = self.give(self.old, (97, "amber"), (98, "ruby"))
        saves = self.game / "data"
        with patch.dict(os.environ, {ownsaves.SAVES_ENV: str(saves)}):
            self.assertEqual(areanumbers.beside(str(self.game), "sl").parent, saves / ownsaves.NAMES[0])
            self.assertEqual(areanumbers.beside(str(self.game), "wotr").parent, saves / ownsaves.NAMES[1])
            (saves / ownsaves.NAMES[0]).mkdir(parents=True)
            self.assertEqual(self.give(self.new, (98, "ruby"), (97, "amber")), both)
            self.assertEqual(areanumbers.read(areanumbers.beside(str(self.game), "sl")),
                             areanumbers.read(areanumbers.own_file(self.new, "sl")))
            there = areanumbers.beside(str(self.game), "sl")
            there.write_text(areanumbers.text({"96": {ENTRY: {"opal": both["ruby"][0]}}}))
            areanumbers.own_file(self.new, "sl").unlink()
            opal = self.give(self.new, (96, "opal"), (97, "amber"), (98, "ruby"))
            self.assertEqual((opal["opal"][0], opal["amber"]), (both["ruby"][0], both["amber"]))
            self.assertNotIn(opal["ruby"][0], (opal["opal"][0], opal["amber"][0]))
            areanumbers.own_file(str(self.game), "sl").write_text("{")  # (the ones there will do)
            self.assertEqual(self.give(self.new, (96, "opal"), (97, "amber"), (98, "ruby")), opal)
            there.unlink()
            with self.assertRaisesRegex(launch.LaunchError, "from a backup"):
                self.give(self.new, (98, "ruby"))

    def test_a_map_the_game_ships_now_brings_none(self):
        """Its numbers came in and were left out again at every start, so each built all the maps."""
        area = next(area for area in areanumbers.read(areanumbers.shipped_file("sl")) if area != areanumbers.SHARED)
        areanumbers.beside(str(self.game), "sl").write_text(areanumbers.text({area: {ENTRY: {"door inside": 26001}}}))
        areanumbers.fetch(str(self.game), self.new, "sl")
        self.assertFalse(areanumbers.own_file(self.new, "sl").exists())

    def test_nothing_of_the_players_leaves_no_file(self):
        self.give(self.old)
        self.assertEqual(list(self.game.iterdir()), [])


class SavesOfAnotherFolder(unittest.TestCase):
    def test_a_save_brought_with_other_numbers_is_named(self):
        """Two folders of the mod gave one number to two people, and the save's was another now, unsaid (round 9, 9S4)."""
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {ownsaves.SAVES_ENV: str(Path(tmp, "own"))}):
            game, dos = Path(tmp, "game"), Path(tmp, "dos")
            game.mkdir(), dos.mkdir()
            theirs, ours = ({"98": {ENTRY: {"smith": 26000, who: 26001}}} for who in ("guard", "innkeeper"))
            areanumbers.own_file(game, "sl").write_text(areanumbers.text(whole(theirs)))
            for numbers, brought, told in ((ours, ["CHARSAVE.GFF", "SAVE02.SAV"], True), (ours, [], False), (theirs, ["SAVE02.SAV"], False)):
                areanumbers.own_file(dos, "sl").write_text(areanumbers.text(whole(numbers)))
                with patch.object(ownsaves, "BROUGHT", brought), patch.object(ownsaves, "folder", lambda *a: None):
                    said = areanumbers.mixed(str(game), str(dos), "sl")
                self.assertEqual("game's folder: SAVE02.SAV. " in (said or ""), told)


def whole(maps):
    return {area: {kind: kinds.get(kind, {}) for kind in KINDS} for area, kinds in maps.items()}


class FromAnOlderLoader(unittest.TestCase):
    """2.21.7 gave the items of a player's maps the slots 0, 1, 2 and on, and kept them in dos/sl-area-items.json."""
    def items(self, dos, area, *names):
        book = areanumbers.load(dos, "sl")
        numbers = book.of(area)
        slots = [numbers.item(name, typed=name.startswith("typed")) for name in names]
        numbers.keep()
        areanumbers.save(book, dos, "sl")
        return slots

    def test_they_keep_theirs(self):
        names = [f"item{n}" for n in range(60)]
        with tempfile.TemporaryDirectory() as dos:
            Path(dos, "sl-area-items.json").write_text(json.dumps({"reserved": {f"98/{name}": n for n, name in enumerate(names)}}))
            self.assertEqual(self.items(dos, 98, *names, "new"), list(range(61)))
            Path(dos, "sl-area-items.json").unlink()
            self.assertEqual(self.items(dos, 98, *names, "new"), list(range(61)))

    def test_on_an_area_that_ships_now(self):
        """The map is left out until the editor gives it another area. Its items keep their numbers all the same, and
        no other map's gets one of them meanwhile."""
        area = next(area for area in areanumbers.read(areanumbers.shipped_file("sl")) if int(area) > 0)
        with tempfile.TemporaryDirectory() as dos:
            Path(dos, "sl-area-items.json").write_text(json.dumps({"reserved": {
                f"{area}/blade": 0, f"{area}/ring": 1, "98/cap": 2}}))
            self.assertEqual(self.items(dos, 98, "cap", "blade2"), [2, 3])
            for _ in range(2):  # (the first start after it, and a later one)
                self.assertEqual(self.items(dos, 97, "ring", "blade", "more"), [1, 0, 4])
            Path(dos, "sl-area-items.json").unlink()
            self.assertEqual(self.items(dos, 97, "ring", "blade", "more"), [1, 0, 4])
            self.assertEqual(self.items(dos, 98, "blade"), [5])

    def test_two_maps_that_moved_and_have_items_of_one_name(self):
        ships = [int(area) for area in areanumbers.read(areanumbers.shipped_file("sl")) if int(area) > 0][:2]
        with tempfile.TemporaryDirectory() as dos:
            Path(dos, "sl-area-items.json").write_text(json.dumps({"reserved": {f"{ships[0]}/club": 0, f"{ships[1]}/club": 1}}))
            book = areanumbers.load(dos, "sl")
            for area, was, slot in (97, ships[1:], 1), (96, [95], 2), (98, [5, ships[0]], 0):
                numbers = book.of(area)
                self.assertEqual(numbers.item("club", was=was), slot)
                numbers.keep()

    def test_an_area_that_ships_in_a_later_version(self):
        """The player's map had its numbers in this version's own file by then, and the copy of it beside the saves."""
        with tempfile.TemporaryDirectory() as folder:
            dos, game = Path(folder, "dos"), Path(folder, "game")
            for path in (dos, game):
                path.mkdir()
            self.assertEqual(self.items(dos, 98, "cap", "club"), [0, 1])
            self.assertIsNone(areanumbers.leave(str(game), dos, "sl"))
            ships = {**areanumbers.whole(areanumbers.shipped_file("sl")), "98": {kind: {} for kind in KINDS}}
            whole = areanumbers.whole
            for again in False, True:  # (the same Loader folder, and a new one)
                if again:
                    areanumbers.own_file(dos, "sl").unlink()
                with patch.object(areanumbers, "whole", lambda path: ships if path == areanumbers.shipped_file("sl") else whole(path)):
                    areanumbers.fetch(str(game), dos, "sl")
                    self.assertEqual(self.items(dos, 97, "club", "new"), [1, 2])

    def test_back_to_the_older_loader_and_here_again(self):
        """2.21.7 gives a new item the slot after as many as its list has. Two items with one slot left the map out for good."""
        from collections import Counter as Count
        with tempfile.TemporaryDirectory() as dos:
            listed = Path(dos, "sl-area-items.json")
            listed.write_text(json.dumps({"reserved": {"98/a": 0, "shared/s": 1}}))
            self.items(dos, 98, "a", "b", "c")
            book = areanumbers.load(dos, "sl")
            book.maps["98"][ITEM]["c"] = 9  # (a gap, as one map's items moved with it leave)
            reserved = book.reserved()
            self.assertEqual(Count(reserved.values()), Count(range(10)))
            reserved["98/d"] = len(reserved)  # (2.21.7's own)
            listed.write_text(json.dumps({"reserved": reserved}))
            areanumbers.save(book, dos, "sl")
            self.assertEqual(self.items(dos, 98, "a", "b", "c", "d"), [0, 2, 9, 10])
            self.assertEqual(areanumbers.load(dos, "sl").odd, [])
            listed.write_text(json.dumps({"reserved": {"98/a": 0, "98/z": 2}}))  # (one from before that: b has the slot now)
            self.assertEqual(self.items(dos, 98, "b", "z"), [2, 3])

    def test_a_list_put_in_after_the_first_start(self):
        with tempfile.TemporaryDirectory() as folder:
            dos, game = Path(folder, "dos"), Path(folder, "game")
            for path in (dos, game):
                path.mkdir()
            self.items(dos, 98, "a", "b")
            Path(dos, "sl-area-items.json").write_text(json.dumps({"reserved": {"98/b": 0, "98/a": 1}}))
            self.assertEqual(self.items(dos, 98, "a", "b"), [0, 1])
            self.assertIn("gave 2 items on your own maps different numbers", areanumbers.leave(str(game), dos, "sl"))
            areanumbers.own_file(dos, "sl").unlink()
            areanumbers.beside(str(game), "sl").unlink()
            self.assertEqual(self.items(dos, 98, "a", "b"), [1, 0])
            self.assertIsNone(areanumbers.leave(str(game), dos, "sl"))

    def test_the_low_slots_are_the_players(self):
        """An item with a type of its own needs one up to 84 (the type's number is a byte)."""
        from dsloader import areaitems
        self.assertEqual(areaitems.TYPE_FIRST + areanumbers.TYPED_LAST, 254)
        slots = {n for kinds in areanumbers.read(areanumbers.shipped_file("sl")).values() for n in kinds[ITEM].values()}
        self.assertGreater(min(slots), 60)
        shipped = Book({"5": {}}).of(5)
        self.assertEqual([shipped.item("a", typed=True), shipped.item("b"), shipped.item("c", True, True)], [84, 85, 83])


class TwoMapsOnOneArea(unittest.TestCase):
    """A friend's map put beside the player's own, both on area 98."""
    def book(self, *files):
        book = Book({"5": {}}, {"98": {ITEM: {"sword": 0, "well": 1}, OBJECT: {"guard": 26000}}}, dict(files))
        for kind in KINDS:
            book.maps["98"].setdefault(kind, {})
        return book

    def test_the_numbers_go_with_the_map(self):
        book = self.book(("98", "mine.json"))
        book.settle({"mine.json": 97, "friend.json": 98})
        self.assertEqual((book.owner(97), book.owner(98)), ("mine.json", None))
        friend, mine = book.of(98), book.of(97)
        self.assertEqual([friend.item("sword"), mine.item("sword"), mine.item("well")], [2, 0, 1])
        self.assertEqual(mine.take(OBJECT, "guard", range(20000, 30000)), 26000)

    def test_two_maps_that_change_places(self):
        book = self.book(("98", "mine.json"), ("97", "other.json"))
        book.maps["97"] = {kind: {"club": 7} if kind == ITEM else {} for kind in KINDS}
        book.settle({"mine.json": 97, "other.json": 98})
        self.assertEqual((book.maps["97"][ITEM], book.maps["98"][ITEM]), ({"sword": 0, "well": 1}, {"club": 7}))

    def test_a_map_renamed_keeps_its_numbers(self):
        book = self.book(("98", "mine.json"))
        book.settle({"well.json": 98})
        self.assertEqual(book.of(98).item("sword"), 0)

    def test_a_map_whose_file_was_not_noted(self):
        """The areas it had before tell (arearenumber.move), but for what the map there now has itself."""
        book = self.book()
        friend = book.of(98)
        self.assertEqual(friend.item("well"), 1)
        friend.keep()
        mine = book.of(97)
        self.assertEqual([mine.item("sword", was=[98]), mine.item("well", was=[98])], [0, 2])

    def test_a_friends_map_that_says_it_was_there_too(self):
        """The friend had given it another number for himself. Built first, it took the player's sword (round 9, 9M2)."""
        for files in (("98", "mine.json"),), ():
            book = self.book(*files)
            book.settle({"friend.json": 97, "mine.json": 98})
            self.assertLess(book.turn("mine.json", False), book.turn("friend.json", True))
            friend = book.of(97)  # (as where mine is left out for a fault of its own)
            self.assertEqual([friend.item("sword", was=[98]), friend.item("hat", was=[98])], [2, 3])
            friend.keep()
            self.assertEqual(book.of(98).item("sword"), 0)

    def map(self, area, what, **more):
        return {"area": area, "items": {key: {"base": 1033, "name": f"{what} {key}"} for key in ("sword", "well")},
                "triggers": [{"rect": [5, 5, 1, 1], "actions": [{"message": what}, {"give": {"item": "sword"}}]}], **more}

    def test_a_friends_map_under_the_old_name_of_the_players(self):
        """The player's is renamed and the friend's has the name noted for the area, or none is noted (2.21.7's list): the
        items' names tell (round 9, 9M2 d and e)."""
        names = {0: "my sword", 1: "my well"}
        made = dict(enumerate(self.map(98, "my")["items"].values()))
        for files in (("98", "area-98.json"),), ():
            for area, more in (98, {}), (97, {"was": [98]}):
                with self.subTest(files=files, area=area):
                    maps = {"area-98.json": self.map(98, "Wand"), "mine.json": self.map(area, "my", **more)}
                    book = self.book(*files)
                    book.recognise(maps, names, made)
                    book.settle({file: layout["area"] for file, layout in maps.items()})
                    self.assertEqual((book.owner(area), book.maps[str(area)][ITEM]["sword"]), ("mine.json", 0))
        # a copy put aside, and the player's own items given other names: the file noted stays the one
        for names_now in "my", "his":
            book = self.book(("98", "area-98.json"))
            maps["area-98.json"] = {**self.map(98, names_now), "triggers": maps["mine.json"]["triggers"]}
            book.recognise(maps, names, made)
            self.assertEqual(book.owner(98), "area-98.json")

    def test_the_players_item_given_another_name(self):
        """A second map, once on the same area, has an item of the old name: the numbers stay the first one's (#1829)."""
        maps = {"mine.json": self.map(97, "Better"), "friend.json": self.map(98, "my", was=[97])}
        maps["friend.json"]["items"]["sword"]["base"] = maps["friend.json"]["items"]["well"]["base"] = 1034
        for made in dict(enumerate(self.map(97, "my")["items"].values())), None:  # (None: 3.0.0's list, names alone)
            with self.subTest(made=made):
                book = Book({}, {"97": {ITEM: {"sword": 0, "well": 1}}}, {"97": "mine.json"})
                book.recognise(maps, {0: "my sword", 1: "my well"}, made)
                book.settle({file: layout["area"] for file, layout in maps.items()}, ["97"])
                self.assertEqual((book.owner(97), book.of(97).item("sword")), ("mine.json", 0))

    def test_two_maps_with_an_item_of_the_same_name(self):
        """Nothing tells whose the numbers are: the file noted stays the one, and none is noted where none was."""
        maps = {"area-98.json": self.map(98, "Wand"), "mine.json": self.map(98, "my")}
        maps["area-98.json"]["items"]["sword"]["name"] = "my sword"
        for files, owner in ((("98", "area-98.json"),), "area-98.json"), ((), None):
            for order in maps, dict(reversed(maps.items())):
                with self.subTest(files=files, order=list(order)):
                    book = self.book(*files)
                    book.recognise(order, {0: "my sword", 1: "my well"})
                    self.assertEqual(book.files.get("98"), owner)

    def test_two_maps_of_an_area_that_ships_now(self):
        """The same with 2.21.7's list alone: both had to move, and the friend's is built first."""
        maps = {"friend.json": self.map(96, "Wand", was=[5]), "mine.json": self.map(97, "my", was=[5])}
        for names, slots in ({0: "my sword"}, (1, 0)), ({}, (0, 1)):
            book = Book({"5": {}}, areanumbers.parted({"5": {ITEM: {"sword": 0}}}, {"5": {}}))
            book.recognise(maps, names)
            book.settle({file: layout["area"] for file, layout in maps.items()}, ["5"])
            friend = book.of(96)
            got = [friend.item("sword", was=[5])]
            friend.keep()
            self.assertEqual((*got, book.of(97).item("sword", was=[5])), slots)

    def test_what_a_map_waiting_for_a_number_had(self):
        """An area that ships now: the map still on it keeps its items from another with one of that name."""
        for stand, slot in (({"friend.json": 97, "mine.json": 5}, 1), ({"mine.json": 97}, 0)):
            book = Book({"5": {}}, areanumbers.parted({"5": {ITEM: {"sword": 0}}}, {"5": {}}))
            book.settle(stand)
            self.assertEqual(book.of(97).item("sword"), slot)

    def test_a_new_map_made_before_the_first_start(self):
        """The player's map has another area since the update, and a new one with an item of that name is built first: it
        took the item in the saves (round 11, 11M1)."""
        for was, slots in (["5"], (1, 0)), ((), (0, 1)):  # (no map says it was there: one moved by hand is found so)
            book = Book({"5": {}}, areanumbers.parted({"5": {ITEM: {"cure": 0}}}, {"5": {}}))
            book.settle({"cellar.json": 96, "well.json": 98}, was)
            cellar = book.of(96)
            got = [cellar.item("cure")]
            cellar.keep()
            self.assertEqual((*got, book.of(98).item("cure", was=was)), slots)


class RangesOfTheirOwn(unittest.TestCase):
    def test_a_release_moves_nothing_for_who_has_a_map(self):
        """People on the maps that ship changed numbers from one release to the next for a player with a map of their own."""
        people, own, before = range(20000, 30000), {}, {}
        ships = {"5": {kind: {} for kind in KINDS}}
        for new in (["guard"], ["cook", "smith"], ["bard"]):
            made = Book(ships).of(5)  # (at the developers')
            for name in new:
                made.take(OBJECT, name, people)
                made.item(name)
            made.keep()
            ships = made.book.maps
            book = Book(ships, own)
            theirs, mine = book.of(5), book.of(98)
            got = {name: (theirs.take(OBJECT, name, people), theirs.item(name)) for name in ships["5"][OBJECT]}
            got.update({name: (mine.take(OBJECT, name, people), mine.item(name)) for name in ("innkeeper", "dog")})
            theirs.keep(), mine.keep()
            self.assertEqual({name: got[name] for name in before}, before)
            self.assertEqual({name: got[name][0] for name in ships["5"][OBJECT]}, ships["5"][OBJECT])
            own, before = book.own(), got

    def test_none_of_the_shipped_objects_is_in_a_players_range(self):
        for path in areas.LAYOUTS.glob("*-numbers.json"):
            for area, kinds in areanumbers.read(path).items():
                self.assertEqual([part for part, n in kinds[OBJECT].items() if any(n in own for own in areanumbers.OWN_OBJECTS)], [], area)

    @unittest.skipUnless(SL, "needs Shattered Lands")
    @unittest.skipUnless(SL and WOTR, "needs both games")
    def test_a_number_the_loader_has_a_use_for_by_now(self):
        """2.21.7's editor gave a map these. The editor only said "Invalid quest number" to it (round 9, 9M4)."""
        from dsloader import arearenumber, areastory
        for game, folder, words in (("sl", SL, (195, 196, 197)), ("wotr", WOTR, (188, 190, 197))):
            stock = areas.Stock(folder, game)
            for word in words:
                layout = {"game": game, "area": max(areas.PAST[game]), "flags": {"Told": {"number": word, "bit": 3}}, "counters": {"Deaths: Rats": word}}
                self.assertEqual(arearenumber.clashes(stock, layout, None)[1], ["Told", "Deaths: Rats"])
                made = arearenumber.renumbered(stock, layout, None)
                self.assertEqual(set(made["counters"]), set())
                areastory.validate_flags(stock, made["flags"], areastory.reservations(game), made["counters"])

    @unittest.skipUnless(WOTR, "needs Wake of the Ravager")
    def test_a_counter_of_3_0_0s_on_the_tomes_numbers(self):
        """Matthias's tome has 186 and 187 since: a map whose count of the dead or finds had one was left out."""
        from dsloader import areastory
        stock, area = areas.Stock(WOTR, "wotr"), str(max(areas.PAST["wotr"]))
        for name in ("Deaths: Kin", "Finds 1"):
            for was in (186, 187, 185):
                story = areastory.Story(stock, {"area": int(area)}, dict(stock.scripts))
                story.numbers = Book({}, {area: {WORD: {name: was}}}).of(area)
                word = story.automatic(name)
                self.assertEqual(word == was, was == 185, (name, was))
                areastory.validate_flags(stock, {}, {}, story.counters)

    @unittest.skipUnless(WOTR, "needs Wake of the Ravager")
    def test_the_talks_of_older_maps_leave_the_numbers_free(self):
        """2.21.7 gave each map with a long talk two numbers of its own: a few such maps had them all (round 9, 9M3)."""
        from dsloader import arearenumber, areastory
        stock = areas.Stock(WOTR, "wotr")
        whole = areastory.wholes(stock)
        pairs = [dict(zip(areastory.TALK_WORDS, pair)) for pair in zip(whole[::2], whole[1::2])]
        with tempfile.TemporaryDirectory() as tmp, patch.object(areas, "LAYOUTS", Path(tmp)):
            Path(tmp, "wotr").mkdir()
            for i, counters in enumerate(pairs[:6]):
                Path(tmp, "wotr", f"m{i}.json").write_text(json.dumps({"game": "wotr", "area": 190 + i, "counters": counters}))
            taken = areastory.reservations("wotr")
            self.assertEqual(taken, dict.fromkeys(pairs[0].values(), areastory.LONG_TALKS))  # (one pair for them all)
            layout = {"game": "wotr", "area": 40, "flags": {"Met": pairs[1][areastory.TALK_WORDS[0]]}, "counters": dict(pairs[1])}
            areastory.validate_flags(stock, layout["flags"], taken, layout["counters"])
            self.assertEqual(arearenumber.clashes(stock, layout, None)[1], [])
            self.assertEqual(arearenumber.renumbered(stock, layout, None)["counters"], {})
            story = areastory.Story(stock, {"area": 40, **layout}, dict(stock.scripts))
            story.taken = taken
            self.assertEqual([story.automatic(name) for name in areastory.TALK_WORDS], list(pairs[0].values()))

    @unittest.skipUnless(SL, "needs Shattered Lands")
    def test_the_first_numbers_2217_gave_flags_are_free(self):
        """2.21.7's editor gave a player's maps the numbers from 147: a save read as done what was theirs, on our maps."""
        from dsloader import areastory
        taken = areastory.reservations("sl")
        self.assertEqual([word for word in range(147, 164) if word in taken], [])
        self.assertGreaterEqual(len(areastory.free_counters(areas.Stock(SL, "sl"), taken, {})), 17)

    @unittest.skipUnless(SL, "needs Shattered Lands")
    def test_one_number_for_the_hour_on_every_map(self):
        from dsloader import areastory
        stock = areas.Stock(SL, "sl")
        for key, word in areastory.CLOCK_WORDS["sl"].items():
            self.assertNotIn(word, areastory.reservations("sl"))
            self.assertNotIn(word, areastory.places(stock))
            self.assertEqual(areastory.validate_flags(stock, {"Dark": word}, {word: "another map"}), {(word, 0): "Dark"})
            for flags, counters in ({"Dark": {"number": word, "bit": 1}}, {}), ({}, {"Dark": word}):
                with self.assertRaisesRegex(ValueError, "Invalid quest number"):
                    areastory.validate_flags(stock, flags, {}, counters)

    def test_only_the_hour_has_the_number_of_the_hour(self):
        """Every map's night would set another flag there. The area editor offers a free number."""
        from dsloader import arearenumber, areastory
        layout = {"game": "sl", "area": 60, "flags": {"Dark": 197, "Met": 195, "Told": 147}, "night flag": "Dark"}
        self.assertEqual(areastory.misplaced(layout), ["Met"])
        if SL:
            made = arearenumber.renumbered(areas.Stock(SL, "sl"), layout, None)
            self.assertEqual(made["flags"], {"Dark": 197, "Met": 148, "Told": 147})


class ItemsBook(unittest.TestCase):
    def test_a_cut_short_one_is_made_again(self):
        """It stopped every map from being built (#1518). With no numbers file it can be an older Loader's, the only
        place that has the slots of the player's items: then it stays, and the start says so."""
        from dsloader import areaitems
        with tempfile.TemporaryDirectory() as dos:
            book, mine = Path(dos, "sl-area-items.json"), Path(dos, "aaa.json")
            areaitems.mend(dos, "sl", [mine])  # (no book: nothing to do)
            mine.write_text('{"items": {}}')
            kept = []
            for cut in ("{", "[]", '{"active": 3}'):
                book.write_text(cut)
                self.assertEqual(areaitems.read(dos, "sl"), {})
                with self.assertRaisesRegex(ValueError, "Put it back from a backup"):
                    areaitems.mend(dos, "sl", [mine])
                self.assertEqual(book.read_text(), cut)
                mine.write_text("{}")
                areaitems.mend(dos, "sl", [mine])  # (no items of the player's)
                kept.append(cut)
                self.assertFalse(book.exists())
                book.write_text(cut)
                mine.write_text('{"items": {}}')
                areanumbers.own_file(dos, "sl").write_text("{}")
                areaitems.mend(dos, "sl", [mine])
                self.assertFalse(book.exists())
                kept.append(cut)
                self.assertEqual(sorted(p.read_text() for p in Path(dos).glob("*.bad*")), sorted(kept))  # (no earlier one gone)
                areanumbers.own_file(dos, "sl").unlink()


class ShippedNumbers(unittest.TestCase):
    def test_no_number_is_given_twice(self):
        """Two branches can each give the next number to a map of theirs, and git merges the file without a word: take
        the base's file then and run python -m dsloader.areanumbers again."""
        for path in areas.LAYOUTS.glob("*-numbers.json"):
            maps = areanumbers.read(path)
            self.assertTrue(maps, path.name)
            for kind in KINDS:
                given = [(area, part, n) for area, kinds in maps.items() for part, n in kinds[kind].items()]
                for area in {area for area, _, _ in given} if kind == FIND else [None]:  # (a find is its own map's)
                    # (a map's creatures with the same spells share a number, and the spells are kept beside it)
                    counts = Counter(n for _, n in {(where, n) for where, _, n in given}) if kind == LIST else \
                        Counter(n for where, _, n in given if area in (None, where))
                    self.assertEqual([one for one in given if counts[one[2]] > 1 and area in (None, one[0])], [], kind)


@unittest.skipUnless(SL and WOTR, "needs both games")
class ShippedMaps(unittest.TestCase):
    def test_every_number_of_the_maps_that_ship_is_recorded(self):
        """After a change to a shipped map: python -m dsloader.areanumbers GAMEFOLDER --other OTHERFOLDER"""
        for game, folder, other in (("sl", SL, WOTR), ("wotr", WOTR, SL)):
            path = areanumbers.shipped_file(game)
            if list((areas.LAYOUTS / game).glob("*.json")):
                self.assertEqual(areanumbers.record(game, folder, other), path.read_text(encoding="utf-8"))

    def test_the_number_of_a_new_part_is_recorded(self):
        """The command answered with a book no map was built with: a new item had another number in each release (9M1)."""
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copytree(areas.LAYOUTS / "sl", Path(tmp, "sl"))
            shutil.copy(areanumbers.shipped_file("sl"), tmp)
            path = Path(tmp, "sl", "far-sands.json")
            layout = json.loads(path.read_text(encoding="utf-8"))
            layout.setdefault("items", {})["new-cup"] = {"base": 1033, "name": "New Cup"}
            layout["triggers"].append({"rect": [3, 5, 1, 1], "actions": [{"give": {"item": "new-cup"}}]})
            path.write_text(json.dumps(layout), encoding="utf-8")
            with patch.object(areas, "LAYOUTS", Path(tmp)):
                made = json.loads(areanumbers.record("sl", SL, WOTR))
            self.assertIn("new-cup", made[str(layout["area"])][ITEM])

    def start(self, dos):
        with patch.object(launch, "DOS_DIR", str(dos)), patch.object(areanumbers, "leave"):
            problem = launch.prepare_patched_game(SL, {})
        self.assertFalse(problem or areas.LEFT_OUT, problem or areas.LEFT_OUT)
        scripts = gff.read_gff((dos / kalzith.SCRIPTS_FILE).read_bytes())
        objects = gff.read_gff((dos / icons.OBJECTS_FILE).read_bytes())
        entries = list(kalzith.ENTRY.iter_unpack(scripts[kalzith.ENTRIES]))
        named = {("n", script): ("entry", n) for n, _, script in entries if n >= areanumbers.SHIPPED_ENTRIES[0]}
        rows = {}
        for n, place, script in entries:
            data = scripts.get(("GPL ", script))
            if n >= areanumbers.SHIPPED_ENTRIES[0]:
                # (a routine calls another, 14h, or gives it to a figure, 6Fh, by its script's number, which
                # moves with the maps built before it: a save has the entry's)
                data = gpl.decode(data, b"")
                for op in gpl.walk(data):
                    if op.code in (0x14, 0x6f):
                        op.args[1] = named.get(op.args[1], op.args[1])
            rows[n] = place, data
        return rows, {key: data for key, data in objects.items() if key[0] in ("OJFF", "RDFF")}

    def test_one_more_map_and_one_more_script_move_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, dos = Path(tmp), Path(tmp, "dos")
            dos.mkdir()
            shutil.copytree(areas.LAYOUTS, root / "areas")
            with patch.object(areas, "LAYOUTS", root / "areas"):
                rows, objects = self.start(dos)
                taken = {json.loads(p.read_text())["area"] for p in (root / "areas" / "sl").glob("*.json")}
                mine = dict(version=1, game="sl", source=2, area=max(areas.FREE["sl"] - taken), objects=[[None, [800, 800, 0, 0, -1063]]],
                            actors=[{"at": [800, 800, 1063], "use": {"actions": [{"message": "Hello."}]}}])
                # (its name comes first, so it is built before the maps that ship)
                (root / "areas" / "sl" / "aaa.json").write_text(json.dumps(mine))
                more, others = self.start(dos)
                self.assertEqual({n: more[n] for n in rows}, rows)
                self.assertEqual({key: others[key] for key in objects}, objects)
                new = set(more) - set(rows)
                self.assertTrue(new and all(n in areanumbers.OWN_ENTRIES for n in new), new)
                # the chest is gone, and its row is left for a save that names it, doing nothing
                (root / "areas" / "sl" / "aaa.json").write_text(json.dumps(dict(mine, actors=[], objects=[])))
                after, _ = self.start(dos)
                self.assertEqual({n: after[n] for n in rows}, rows)
                nothing = kalzith.START, gpl.decode(b"\x19\x31", b"")
                self.assertEqual([after[n] for n in new], [nothing] * len(new))

    def test_a_players_map_gives_way_to_one_that_ships(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, dos = Path(tmp), Path(tmp, "dos")
            dos.mkdir()
            shutil.copytree(areas.LAYOUTS, root / "areas")
            ours = areanumbers.shipped_layouts("sl")
            self.assertEqual(ours, {path.name for path in (root / "areas" / "sl").glob("*.json")})
            (root / "areas" / "sl" / "area-12.json").write_text(json.dumps(dict(version=1, game="sl", source=2, area=12)))
            with patch.object(areas, "LAYOUTS", root / "areas"), patch.object(launch, "DOS_DIR", str(dos)):
                self.assertIsNone(launch.prepare_patched_game(SL, {}))
            left, = areas.LEFT_OUT
            self.assertIn("area-12.json", left)
            self.assertEqual(len(json.loads((dos / "sl-areas.json").read_text())), len(ours))

    def test_a_new_map_leaves_the_items_of_one_that_had_to_move(self):
        """2.21.7's list, its map given another area in the editor, and a new map made before the first start (11M1)."""
        with tempfile.TemporaryDirectory() as tmp:
            root, dos = Path(tmp), Path(tmp, "dos")
            dos.mkdir()
            shutil.copytree(areas.LAYOUTS, root / "areas")
            ships = {json.loads(p.read_text(encoding="utf-8"))["area"] for p in (root / "areas" / "sl").glob("*.json")}
            old, (new, well) = min(ships & areas.FREE["sl"]), sorted(areas.FREE["sl"] - ships)[-2:]
            (dos / "sl-area-items.json").write_text(json.dumps({"reserved": {f"{old}/cure": 0}}))
            for name, area, more in ("cellar", new, {}), ("well", well, {"was": [old]}):
                (root / "areas" / "sl" / f"{name}.json").write_text(json.dumps(dict(
                    version=1, game="sl", source=2, area=area, items={"cure": {"base": 1033, "name": f"{name} cure"}},
                    triggers=[{"rect": [5, 5, 1, 1], "actions": [{"give": {"item": "cure"}}]}], **more)))
            with patch.object(areas, "LAYOUTS", root / "areas"):
                self.start(dos)
            maps = areanumbers.whole(areanumbers.own_file(dos, "sl"))
            self.assertEqual((maps[str(well)][ITEM], maps[str(new)][ITEM]), ({"cure": 0}, {"cure": 1}))

    def test_a_name_changed_and_a_file_changed(self):
        """Two starts with the player's map on an area, then a friend's once on it: the player's item has another name by now
        (#1829), or his map another file and area, and the friend's its old name. It keeps its slot."""
        for renamed in False, True:
            with self.subTest(renamed=renamed), tempfile.TemporaryDirectory() as tmp:
                root, dos = Path(tmp), Path(tmp, "dos")
                dos.mkdir()
                shutil.copytree(areas.LAYOUTS, root / "areas")
                ships = {json.loads(p.read_text(encoding="utf-8"))["area"] for p in (root / "areas" / "sl").glob("*.json")}
                one, two = sorted(areas.FREE["sl"] - ships)[-2:]

                def put(file, area, base, name, said, **more):
                    (root / "areas" / "sl" / file).write_text(json.dumps(dict(
                        version=1, game="sl", source=2, area=area, items={"cure": {"base": base, "name": name}},
                        triggers=[{"rect": [5, 5, 1, 1], "actions": [{"message": said}, {"give": {"item": "cure"}}]}], **more)))
                put("mine.json", one, 1033, "Cure", "mine")
                with patch.object(areas, "LAYOUTS", root / "areas"):
                    self.start(dos)
                    if renamed:
                        put("cellar.json", two, 1033, "Cure", "mine", was=[one])
                        put("mine.json", one, 1034, "Wand", "friend")
                    else:
                        put("mine.json", one, 1033, "Better Cure", "mine")
                        put("friend.json", two, 1034, "Cure", "friend", was=[one])
                    for _ in range(2):
                        self.start(dos)
                active = json.loads((dos / "sl-area-items.json").read_text())["active"]
                self.assertEqual({row["name"]: row["slot"] for row in active.values() if row["slot"] < 2},
                                 {"Cure": 0, "Wand": 1} if renamed else {"Better Cure": 0, "Cure": 1})

    def test_two_maps_from_the_older_loader_on_one_area(self):
        """Both are left out at the first start, as their area ships now, and get others after it: the list's own names of
        the items, kept meanwhile, tell whose they were (9M2 e)."""
        with tempfile.TemporaryDirectory() as tmp:
            root, dos = Path(tmp), Path(tmp, "dos")
            dos.mkdir()
            shutil.copytree(areas.LAYOUTS, root / "areas")
            ships = {json.loads(p.read_text(encoding="utf-8"))["area"] for p in (root / "areas" / "sl").glob("*.json")}
            old, free = min(ships & areas.FREE["sl"]), sorted(areas.FREE["sl"] - ships)[-2:]
            (dos / "sl-area-items.json").write_text(json.dumps({"reserved": {f"{old}/cure": 0}, "active": {
                "4600": {"name": "well cure", "worn": None, "base": 1, "slot": 0}}}))

            def put(name, area, **more):
                (root / "areas" / "sl" / f"{name}.json").write_text(json.dumps(dict(
                    version=1, game="sl", source=2, area=area, items={"cure": {"base": 1033, "name": f"{name} cure"}},
                    triggers=[{"rect": [5, 5, 1, 1], "actions": [{"message": name}, {"give": {"item": "cure"}}]}], **more)))
            with patch.object(areas, "LAYOUTS", root / "areas"):
                for name in "cellar", "well":
                    put(name, old)
                with patch.object(launch, "DOS_DIR", str(dos)), patch.object(areanumbers, "leave"):
                    self.assertIsNone(launch.prepare_patched_game(SL, {}))
                self.assertEqual(len(areas.LEFT_OUT), 2)
                for name, area in zip(("cellar", "well"), free):
                    put(name, area, was=[old])
                for _ in range(2):
                    self.start(dos)
                    maps = areanumbers.whole(areanumbers.own_file(dos, "sl"))
                    self.assertEqual([maps[str(area)][ITEM] for area in free], [{"cure": 1}, {"cure": 0}])

    def test_a_trigger_taken_away_leaves_a_row_that_does_nothing(self):
        numbers = Book({"5": {ENTRY: {"6a 1 1 1 1": 20000, "6a 2 2 1 1": 20001}}}).of(5)
        from dsloader import areastory
        chunks = {kalzith.ENTRIES: kalzith.ENTRY.pack(0, 1, 7), ("GPL ", 7): b"\x19\x31"}
        self.assertEqual(areastory.entry_number(numbers, chunks, "6a 2 2 1 1"), 20001)
        areastory.retire_entries(numbers, chunks)
        self.assertEqual(list(kalzith.ENTRY.iter_unpack(chunks[kalzith.ENTRIES])), [(0, 1, 7), (20000, 1, 8)])
        self.assertEqual(chunks["GPL ", 8], b"\x19\x31")


if __name__ == "__main__":
    unittest.main()
