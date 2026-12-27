"""Travel by the world map (travel.py): the roads and their hours, the way chosen, the fence at the fields, the trip's
own steps, and the scripts made from both games' files."""
import os
import re
import struct
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from dsloader import dicelog, game, gpl, npclights, quicksave, scriptfixes, travel, worldmap, worldmapscreen

DOS = Path(__file__).parents[1] / "dos"


class Roads(unittest.TestCase):
    def test_the_hours_are_the_helpers(self):
        """The hours the map says are those the clock is moved on by, both ways."""
        for sequel, name in enumerate(("dsclog.asm", "dsclog2.asm")):
            table = re.search(r"^roads:((?:\s+db [^\n]*\n)+)", (DOS / name).read_text(encoding="utf-8"), re.M)[1]
            numbers = [int(n) for line in table.splitlines() for n in line.split(";")[0].replace("db", "").split(",") if n.strip()]
            hours = {frozenset(numbers[i:i + 2]): numbers[i + 2] for i in range(0, len(numbers) - 2, 3)}
            for road, (_, taken) in travel.ROADS[bool(sequel)].items():
                self.assertEqual(taken, hours.get(frozenset(road), 0), road)

    def test_every_road_goes_back(self):
        self.assertEqual({road[::-1] for road in travel.SL_ROADS}, set(travel.SL_ROADS))

    def test_every_goal_is_on_the_map_and_on_a_road(self):
        for sequel, goals in travel.GOALS.items():
            table = worldmap.RAVAGER if sequel else worldmap.SL
            ends = {end for _, end in travel.ROADS[sequel]}
            for place, areas in goals.items():
                self.assertLessEqual(set(areas), set(table[place]), place)
                self.assertLessEqual(set(areas), ends, place)
            self.assertLessEqual(set(travel.TAPESTRY[sequel]), set(table) - set(goals))
        self.assertFalse(set(worldmap.ISLES) & set(travel.GOALS[False]))

    def test_each_road_has_a_script_of_its_own(self):
        for sequel, roads in travel.ROADS.items():
            self.assertEqual([travel.number(road, sequel) for road in roads], list(range(travel.FIRST[sequel], travel.FIRST[sequel] + len(roads))))
            self.assertGreater(travel.FIRST[sequel], quicksave.IN_FIGHT)  # (SAVE_REQ's answers)


class Way(unittest.TestCase):
    def test_only_through_places_visited(self):
        self.assertEqual(travel.route(8, (10,), {7, 8, 10}), ([8, 7, 10], 12))
        self.assertIsNone(travel.route(8, (10,), {8, 10}))
        self.assertIsNone(travel.route(40, (10,), {40, 38, 10}))  # (no road starts in Draj)

    def test_the_shortest_in_hours(self):
        self.assertEqual(travel.route(8, (10,), {7, 8, 10, 38}), ([8, 38, 10], 4))

    def test_the_first_goal_with_a_way(self):
        self.assertEqual(travel.route(20, (27, 6), {20, 6}), None)
        self.assertEqual(travel.route(34, (27, 6), {34, 27, 6}), ([34, 27], 6))
        self.assertEqual(travel.route(1, (55, 54), {1, 54}, True), ([1, 54], 0))

    def test_the_sequels_long_way(self):
        self.assertEqual(travel.route(1, (59,), {1, 50, 59}, True), ([1, 50, 59], 242))


class Fence(unittest.TestCase):
    """The bones at the fields' east end (38), at a square the party opens."""
    COL, ROW = travel.FENCE.square
    BIT = COL * 98 + ROW

    def left(self, standing):
        squares = bytearray(b"\xff" * 3136)
        if not standing:
            squares[self.BIT // 8] &= ~(1 << self.BIT % 8)
        return {("SAVE", travel.SQUARES): bytes(squares)}

    def test_from_the_running_file(self):
        both = {(38, 8), (38, 10)}
        self.assertEqual(travel.shut_roads(self.left(True)), both)
        self.assertEqual(travel.shut_roads({}), both)  # (never left: nothing kept)
        self.assertEqual(travel.shut_roads(self.left(False)), set())

    def test_the_way_round(self):
        visited = {7, 8, 10, 38}
        self.assertEqual(travel.route(8, (10,), visited, shut=travel.shut_roads(self.left(True))), ([8, 7, 10], 12))
        self.assertEqual(travel.route(8, (38,), visited, shut=travel.shut_roads(self.left(True))), ([8, 38], 2))
        self.assertEqual(travel.route(8, (10,), visited, shut=travel.shut_roads(self.left(False))), ([8, 38, 10], 4))

    def test_with_the_party_there(self):
        grid, ds = 0x40000, 0x1000

        def game_at(square, col, row):
            def read(at, n):
                if at == ds * 16 + travel.GRID:
                    return struct.pack("<HH", 0, grid // 16)
                self.assertEqual((at, n), (grid + self.ROW * 128 + self.COL, 1))
                return bytes([square])
            return SimpleNamespace(guest=SimpleNamespace(read=read), ds=ds, party_position=lambda: (col * 16 + 8, row * 16 + 8))
        for square, col, row, shut in ((64, 118, 86, {(38, 8)}), (64, 125, 83, {(38, 10)}), (64, 122, 83, {(38, 8)}),
                                       (64, 125, 60, {(38, 8)}), (0, 118, 86, set()), (96, 123, 83, set())):
            self.assertEqual(travel.shut_roads(self.left(True), game_at(square, col, row), 38), shut, (square, col, row))


class Choices(unittest.TestCase):
    """What a click on a place says."""
    def choice(self, place, area, areas=(), sequel=False, **options):
        return worldmapscreen.WorldMap("", False, sequel, worldmap.travels(areas, area, sequel), print, **options)._way(place)

    def test_the_way_and_its_hours(self):
        self.assertEqual(self.choice("Wagon Train", 7, (8,))[:2], ([7, 8], "Wagon Train: 6 hours"))
        self.assertEqual(self.choice("Jann Oasis", 1, (50, 59), True)[:2], ([1, 50, 59], "Jann Oasis: 10 days"))
        self.assertEqual(self.choice("El's Temple", 1, (55,), True)[:2], ([1, 55], "El's Temple: less than an hour"))
        self.assertEqual(self.choice("Wagon Train", 7, (8,), timed=False).words, "Wagon Train")  # (trips take no time)

    def test_why_there_is_none(self):
        w = worldmapscreen
        for words, *asked in (
                (w.FIGHT, "Wagon Train", 7, (8,), False, True), (w.NO_ROAD, "Draj", 38), (w.OPEN_GROUND, "Fields", 41, (38,)),
                (w.SILT, "Merchants' Isle", 7, (36,)), (w.SILT, "Red Sands", 36, (7,)), (w.SILT, "Druid's Isle", 36, (25,)),
                (w.NO_ROAD, "Elven Pens", 19, (20,)), (w.TAPESTRY, "Volcano", 50, (61,), True), (w.TAPESTRY, "Tyr", 61, (50,), True),
                (w.OPEN_GROUND, "Humbleton", 51, (1,), True)):
            place, area, areas, sequel, fighting = (*asked, *((), False, False)[len(asked) - 2:])
            self.assertEqual(self.choice(place, area, areas, sequel, fighting=fighting)[:2], (None, words), asked)
        self.assertIsNone(self.choice("Red Sands", 7, (8,)))  # (there already)

    def test_a_click_a_second_click_and_travel(self):
        gone = []
        pages = worldmapscreen.WorldMap("", False, False, worldmap.travels((8, 7), 7, False), gone.append)
        train = pages._names().index("Wagon Train")
        after = pages.ask(train)
        self.assertEqual((after.choice.areas, after.choice.place, pages.choice), ([7, 8], "Wagon Train", None))
        self.assertIn(worldmapscreen.TRAVEL, after._button_places()[0])
        self.assertIsNone(after.ask(train).choice)
        self.assertIsNone(after.ask(worldmapscreen.GO))
        self.assertEqual(gone, [[7, 8]])


class Log:
    """The dice log as a trip sees it: the area, the screen and SAVE_REQ."""
    def __init__(self, area, sequel=False):
        self.area_now, self.fight, self.screen, self.request, self.flags, self.up = area, 0, 1, 0, set(), True
        guest = SimpleNamespace(read=lambda at, n: struct.pack("<H", self.request), write=self._write)
        self.game = SimpleNamespace(region=lambda: self.area_now, fight_on=lambda: self.fight, _word=lambda at: self.screen,
                                    guest=guest, flag=lambda n: n in self.flags)
        self.words, self.way, self.notices = "", 0, []
        self.quicksave, self.tsr_hdr = SimpleNamespace(layout=SimpleNamespace(screen_is=0, req=2), _running=True, _asked=None,
                                                       notice=self._notice, banner=self._banner, run=self._run,
                                                       take_back=lambda _: self._run(_, 0)), 0x100

    def _write(self, at, data):
        raise AssertionError("SAVE_REQ is the quick saves' to write: they wait for its answer")

    def _run(self, _, request):
        self.request = request

    def _banner(self, _, text, area=0):
        self.words, self.way = text, area

    def _notice(self, _):
        self.notices.append(self.words)
        self.request = quicksave.REQ_NOTICE

    def _map_up(self):
        return self.up


@patch.object(travel, "foes_near", return_value=False)
class Steps(unittest.TestCase):
    def start(self, *areas, sequel=False):
        self.log, self.trip, self.now = Log(areas[0]), travel.Trip(areas, sequel), 100.0
        return self.log

    def tick(self, after=0.0):
        self.now += after
        return self.trip.tick(self.log, self.now)

    def leave(self):
        """The wait on the map, then the road asked for."""
        self.assertTrue(self.tick())
        self.assertTrue(self.tick(travel.SETTLE))
        road, self.log.request = self.log.request, 0
        return road

    def test_two_roads(self, _):
        log = self.start(8, 7, 10)
        self.assertEqual(self.leave(), travel.number((8, 7)))
        self.assertTrue(self.tick(1))  # (the way out under way)
        log.area_now, log.up = 7, False
        self.assertTrue(self.tick(1))
        log.up = True
        self.assertEqual(self.leave(), travel.number((7, 10)))
        log.area_now = 10
        self.assertFalse(self.tick(1))

    def test_foes_a_fight_a_talk_and_the_story_end_it(self, near):
        for change in ("foes", "fight", "talk", "elsewhere"):
            with self.subTest(change):
                log = self.start(8, 7, 10)
                self.leave()
                log.area_now, near.return_value = 7, change == "foes"
                if change != "foes":  # (seen as soon as the map is up)
                    self.assertTrue(self.tick(1))
                if change == "fight":
                    log.fight = 1
                elif change == "talk":
                    log.screen = quicksave.WINDOW_UP
                elif change == "elsewhere":
                    log.area_now = 3
                self.assertFalse(self.tick(travel.SETTLE))
                self.assertEqual(log.request, quicksave.REQ_NOTICE if change == "foes" else 0)
                self.assertEqual(log.notices, [travel.WAYLAID] if change == "foes" else [])
        near.return_value = False

    def test_the_banner_after_a_save_under_way(self, near):
        log = self.start(8, 7, 10)
        self.leave()
        log.area_now, near.return_value, log.request = 7, True, quicksave.REQ_SAVE
        self.assertTrue(self.tick(1))
        log.request, log.quicksave._asked = quicksave.DONE, ()
        self.assertTrue(self.tick(1))  # (its answer not read yet)
        self.assertEqual((log.notices, log.request), ([], quicksave.DONE))
        log.quicksave._asked = None
        self.assertFalse(self.tick(1))
        self.assertEqual((log.notices, log.request), ([travel.WAYLAID], quicksave.REQ_NOTICE))
        near.return_value = False

    def test_foes_who_talk_first(self, near):
        """Tyr's robbers: the banner waits for the fight after the talk, and is gone if none comes."""
        for fight, left in ((1, travel.WAYLAID), (0, "")):
            with self.subTest(fight=fight):
                log = self.start(8, 7, 10)
                self.leave()
                log.area_now, near.return_value, log.up = 7, True, False
                self.assertTrue(self.tick(1))
                log.screen = quicksave.WINDOW_UP
                for _ in range(3):
                    self.assertTrue(self.tick(9))
                log.screen, log.up = 1, True
                self.assertTrue(self.tick(1))
                log.fight = fight
                self.assertFalse(self.tick(travel.TALKED))
                self.trip.take_back(log)
                self.assertEqual((log.words, log.notices, log.request), (left, [], 0))
                near.return_value = False

    def test_the_banner_waits_for_a_fight_on_the_way(self, _):
        """Written with the road to an area on the way, for a fight there alone, seen first by the Loader or not; gone if
        anything else ends the trip, another game is loaded, or the road to its end is taken."""
        for change, left in (("fight at once", travel.WAYLAID), ("fight", travel.WAYLAID), ("fight before it", ""),
                             ("talk", ""), ("load", "")):
            with self.subTest(change):
                log = self.start(8, 7, 10)
                self.leave()
                self.assertEqual((log.words, log.way), (travel.WAYLAID, 7))
                if change != "fight before it":
                    log.area_now, log.up = 7, False
                if change not in ("fight at once", "fight before it"):
                    self.assertTrue(self.tick(1))
                    log.up = True
                    self.assertTrue(self.tick())
                log.fight, log.screen = "fight" in change or change == "load", quicksave.WINDOW_UP if change == "talk" else 1
                self.assertFalse(self.tick(1))
                self.trip.take_back(log, change == "load")
                self.assertEqual((log.words, log.notices), (left, []))
        log = self.start(8, 7, 10)
        self.leave()
        log.area_now = 7
        self.assertEqual((self.leave(), log.words), (travel.number((7, 10)), ""))

    def test_foes_where_it_starts_dont(self, near):
        near.return_value = True
        self.start(8, 7)
        self.assertEqual(self.leave(), travel.number((8, 7)))
        near.return_value = False

    def test_a_road_that_never_leaves(self, _):
        self.start(8, 7)
        self.leave()
        self.assertTrue(self.tick(travel.STUCK - 1))
        self.assertFalse(self.tick(2))

    def test_the_serf_ends_it_at_the_white_sands(self, _):
        log = self.start(38, 10, 7)
        log.flags.add(travel.SERF)
        self.leave()
        log.area_now = 10
        self.assertFalse(self.tick(1))

    def test_a_save_first(self, _):
        log = self.start(8, 7)
        log.request = quicksave.REQ_SAVE
        self.tick(), self.tick(travel.SETTLE)
        self.assertEqual(log.request, quicksave.REQ_SAVE)
        log.request, log.quicksave._asked = quicksave.DONE, (quicksave.REQ_SAVE, self.now, "Quick", 1, "")
        self.assertTrue(self.tick(1))  # (its answer not read yet)
        self.assertEqual(log.request, quicksave.DONE)
        log.quicksave._asked = None
        self.assertTrue(self.tick(1))
        self.assertEqual(log.request, travel.number((8, 7)))

    def test_a_window_before_the_first_road(self, _):
        log = self.start(8, 7)
        log.screen, log.up = quicksave.WINDOW_UP, False  # (the game menu the map was opened from, on its way down)
        self.assertTrue(self.tick())
        log.screen, log.up = quicksave.ON_MAP, True
        self.assertTrue(self.tick(1))
        log.screen = quicksave.WINDOW_UP
        self.assertFalse(self.tick(.5))

    def test_a_road_not_taken_is_asked_for_no_more(self, _):
        log = self.start(8, 7)
        self.tick(), self.tick(travel.SETTLE)
        self.trip.take_back(log)
        self.assertEqual(log.request, 0)


class Passes(unittest.TestCase):
    def test_a_load_just_before_and_one_after(self):
        for passes, kept in (((True, True, False), True), ((False, True), False), ((True, False, True), False)):
            with self.subTest(passes):
                log = dicelog.DiceLog.__new__(dicelog.DiceLog)
                log._trip = trip = travel.Trip([10, 7, 8])
                with patch.object(trip, "tick", return_value=True), patch.object(trip, "take_back"):
                    for at, loading in enumerate(passes):
                        self.assertEqual(log._trip_pass(loading, float(at)), [])
                self.assertEqual(log._trip is trip, kept)


class Foes(unittest.TestCase):
    def test_near_far_and_other_people(self):
        for sequel, thing, area, foe in ((False, npclights.SL_THING, 7, 149), (True, npclights.RAV_THING, 50, 204)):
            table = bytearray(game.MAP_THING_COUNT * thing.size)
            gd = SimpleNamespace(ds=0, flag=lambda n: n == travel.FOES_HERE, guest=SimpleNamespace(
                read=lambda at, n: bytes(table[at - thing.things:at - thing.things + n])))
            struct.pack_into("<HH", table, thing.feet, 60 * 16, 60 * 16)
            at = (game.PARTY_SIZE + 3) * thing.size

            def put(kind, squares):
                struct.pack_into("<h", table, at + thing.obj, kind if sequel else -kind)
                struct.pack_into("<HH", table, at + thing.feet, (60 + squares) * 16, 60 * 16)
                return travel.foes_near(gd, area, sequel)
            self.assertEqual([put(foe, travel.SEEN), put(foe, travel.SEEN + 1), put(1, 2)], [True, False, False])
            self.assertFalse(travel.foes_near(gd, 38, sequel))
        gd.flag = lambda n: False
        self.assertFalse(travel.foes_near(gd, 7))


class Scripts(unittest.TestCase):
    """Made from the games' files."""
    def chunks(self, variable, sequel):
        folder = os.environ.get(variable)
        if not folder:
            self.skipTest(f"needs {variable}")
        original, fields = gpl.load_scripts((Path(folder) / "GPLDATA.GFF").read_bytes())
        return original, fields, travel.script_chunks(original, {}, sequel)

    def moves(self, code, fields):
        return [[arg[1] for arg in op.args[1:4]] for op in gpl.decode(code, fields)
                if op.code == travel.MOVE and op.args[0] == ("n", travel.PARTY)]

    def test_shattered_lands(self):
        original, fields, made = self.chunks("DSUN_SL", False)
        for road, (square, _) in travel.SL_ROADS.items():
            with self.subTest(road):
                key = "GPL ", travel.number(road)
                self.assertNotIn(key, original)
                self.assertEqual(self.moves(made[key], fields), [[road[1], *square]])
                self.calls_land(made[key], {**original, **made}, fields)
        self.assertTrue(made["GPL ", travel.EDGES].startswith(original["GPL ", travel.EDGES]))

    def test_the_games_own_landings(self):
        """Each road comes in where the game's own does: a move of the party in the edges' script or an area's."""
        original, fields, _ = self.chunks("DSUN_SL", False)
        own = [move for key, code in original.items() if key[0] == "GPL " for move in self.moves(code, fields)]
        for road, (square, _) in travel.SL_ROADS.items():
            if road != (11, 10):  # (Teaquetzl's gate moves the party by its locals, 177:1415)
                self.assertIn([road[1], *square], own)

    def calls_land(self, code, chunks, fields):
        for op in gpl.walk(gpl.decode(code, fields)):
            if op.code == travel.CALL and all(kind == "n" for kind, _ in op.args):
                (_, place), (_, script) = op.args
                self.assertIn(place, {o.at for o in gpl.decode(chunks["GPL ", script], fields)}, (place, script))

    def test_wake_of_the_ravager(self):
        original, fields, made = self.chunks("DSUN_WOTR", True)
        for script, _ in travel.WAKE_LEAVE.values():
            self.assertTrue(made["GPL ", script].startswith(original["GPL ", script]))
        for road, (square, _) in travel.WAKE_ROADS.items():
            with self.subTest(road):
                key = "GPL ", travel.number(road, True)
                self.assertNotIn(key, original)
                self.assertEqual(self.moves(made[key], fields), [] if road[0] == 50 else [[road[1], *square]])  # (Tyr's own routine)
                self.calls_land(made[key], {**original, **made}, fields)

    def test_no_way_over_a_wall(self):
        """Wake's places the party can't walk out of by the edges: a trip can't start there (El's Temple by 251's landing,
        the way out of the Skull tunnels and the surrender's, GPL 246)."""
        def held(area, col, row):
            words = {travel.COL: str(col), travel.ROW: str(row)}
            return eval(" ".join(words.get(part) or (part if isinstance(part, str) else str(part[1])) for part in travel.INSIDE[area]))
        for area, col, row, inside in ((55, 104, 73, True), (55, 66, 20, True), (55, 25, 48, True), (55, 18, 80, True),
                                       (55, 51, 96, False), (55, 14, 76, False), (55, 105, 90, False),
                                       (1, 56, 40, True), (1, 60, 45, False), (59, 27, 8, True), (59, 60, 60, False)):
            with self.subTest(area=area, col=col, row=row):
                self.assertEqual(held(area, col, row), inside)

    def test_the_drugged_slave(self):
        """The edge to the ssurran camp keeps the flag that Dagger's band has been: before Hototo's comes it must stay clear."""
        original, fields, _ = self.chunks("DSUN_SL", False)
        fixed = scriptfixes.script_chunks(original, {})["GPL ", 80]
        for code, value in ((original["GPL ", 80], ("n", 1)), (fixed, ("var", 0x8D, 338))):
            self.assertEqual(gpl.op_at(code, 0x20B, fields).args[0], value)


if __name__ == "__main__":
    unittest.main()
