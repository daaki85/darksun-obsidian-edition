"""Trips between areas take hours and a fire ring asks whether to rest or only wait (camp.py; TRIPS AND WAITS in the two
helpers). The helpers' part runs in a CPU emulator (needs unicorn and nasm)."""
import shutil
import struct
import unittest
from unittest.mock import Mock

from dsloader import camp, combatlog, dicelog, game, gamepatch, gpl, ravager

try:
    from test_unseen_helpers import IMAGE, STACK, Game, Uc, tail_label
except NameError:  # (that module needs the emulator to be read at all)
    Uc = None
    Game = object

HOUR = camp.HOUR
RIDE = camp.RIDE
CLOCK = 0x70000
DUSK, DAWN = camp.DUSK, camp.DAWN


class Trips(Game):
    def __init__(self, sequel, scale=1):
        super().__init__(sequel)
        self.base = IMAGE + 16 * self.sym["TAIL_PARAS"] if sequel else 16 * self.read(IMAGE + self.sym["tail_seg"])
        self.clock_at, self.scale_at, self.region_at = (0x9C0C, 0x9C0A, 0x140C) if sequel else (0x9B72, 0x9B70, 0x117C)
        self.scale = scale
        self.word(self.ds * 16 + self.clock_at, 0, CLOCK // 16)
        self.cpu.mem_write(self.ds * 16 + self.scale_at, bytes([scale]))
        self.travel(True)
        self.clock(0)

    def at(self, name):
        return IMAGE + self.sym[name] if self.sequel else self.base + tail_label(self.asm, name)

    def travel(self, on):
        self.word(IMAGE + self.sym["rules_hi"], game.RULE_TRAVEL >> 16 if on else 0)

    def clock(self, seconds=None):
        if seconds is not None:
            self.cpu.mem_write(CLOCK, struct.pack("<i", seconds * self.scale))
        return struct.unpack("<i", self.cpu.mem_read(CLOCK, 4))[0] // self.scale

    def run(self, name, *words):
        """The near routine NAME with WORDS from [BP+6] on: its carry."""
        self.word(STACK * 16 + 0x806, *words)
        self.word(STACK * 16 + 0x6FE, 0xFFF0)
        self.set(cs=self.base // 16, ds=self.ds, ss=STACK, sp=0x6FE, bp=0x800, gs=self.cs, es=0x7300)
        self.cpu.emu_start(self.at(name), self.base + 0xFFF0, count=20000)
        assert self.get("sp") == 0x700
        return bool(self.get("eflags") & 1)

    def trip(self, left, entered, x=40, y=40):
        """The hours a trip takes, the area in memory moved on as the game's own two instructions did."""
        self.word(self.ds * 16 + self.region_at, left)
        before = self.clock()
        told = self.run("trip_taken", entered, x, y)
        assert self.read(self.ds * 16 + self.region_at) == entered
        gone = self.clock() - before
        assert told == bool(gone)
        if told:
            frame = struct.unpack("<HiHHH", self.cpu.mem_read(self.at("time_frame"), 12))
            assert frame[:2] == (0, gone * self.scale) or frame[:2] == (0, gone), frame
        return gone // HOUR

    def wait(self, asked):
        before = self.clock()
        only = self.run("wait_taken", 0, asked)
        gone = self.clock() - before
        frame = struct.unpack("<HiHHH", self.cpu.mem_read(self.at("time_frame"), 12))
        assert frame[0] == (1 if only else 2) and frame[4] == asked, frame
        if not only:  # (the game's own rest puts on the last eight hours, one rest however long the wait)
            assert self.read(STACK * 16 + 0x808) == 8
            gone += 8 * HOUR
        assert only == (gone < 8 * HOUR) and frame[1] == gone, (frame, gone)
        return gone / HOUR


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class HelperTests(unittest.TestCase):
    def test_desert_and_skimmer_trips(self):
        trips = Trips(False)
        for left, entered, hours in ((38, 10, 2), (8, 7, 6), (10, 11, 4), (36, 16, 2), (25, 12, 6)):
            self.assertEqual((trips.trip(left, entered), trips.trip(entered, left)), (hours, hours), (left, entered))
        for left, entered in ((38, 40), (40, 41), (41, 42), (46, 47), (12, 21), (9, 9), (41, 38)):  # (doors and stairs)
            self.assertEqual(trips.trip(left, entered), 0, (left, entered))

    def test_the_ride_counts_from_where_it_was_boarded(self):
        trips = Trips(False)
        self.assertEqual((trips.trip(36, RIDE), trips.trip(RIDE, 25)), (0, 4))
        self.assertEqual((trips.trip(37, RIDE), trips.trip(RIDE, 12)), (0, 6))
        self.assertEqual((trips.trip(36, RIDE), trips.trip(RIDE, 36)), (0, 0))  # (back where it began)
        self.assertEqual((trips.trip(RIDE, 25), trips.trip(RIDE, 12)), (4, 6))  # (a save made on it)

    def test_a_ride_loaded_during_another(self):
        """The Loader forgets where the ride before a load was boarded, and only that one's (camp.Ride, #1562)."""
        from types import SimpleNamespace
        t = Trips(False)
        guest = SimpleNamespace(read=lambda at, n: bytes(t.cpu.mem_read(at, n)), write=lambda at, b: t.cpu.mem_write(at, bytes(b)))
        gd = SimpleNamespace(game_time=t.clock, region=lambda: t.read(t.ds * 16 + t.region_at),
                             _word=lambda at: screen[0])
        screen = [1]  # (4: a map being read in)
        ride, hdr = camp.Ride(), IMAGE + t.sym["hdr"]
        look = lambda: ride.look(guest, hdr, gd)
        look()
        t.trip(20, 36)
        look()
        self.assertEqual(t.trip(36, 49, 66, 49), 0)
        for _ in range(3):  # (a ride left alone keeps it)
            t.clock(t.clock() + 1)
            look()
        self.assertEqual(t.read(t.at("boarded_at")), 36)
        t.clock(t.clock() - 5000)  # (another ride's save loaded, bound for 36)
        look()
        self.assertEqual(t.trip(49, 36, 69, 82), 4)
        t.trip(36, 49, 66, 49)
        look()
        t.word(t.ds * 16 + t.region_at, 22)  # (a save on another map, then one aboard)
        look()
        self.assertEqual(t.trip(49, 36, 69, 82), 4)

        def looks(*seen):
            for screen[0] in seen:
                look()
        looks(1)
        t.trip(36, 49, 66, 49)
        looks(4, 4, 1, 2, 1)  # (boarding, a talk aboard)
        self.assertEqual(t.read(t.at("boarded_at")), 36)
        for ahead in (0, 1, 60):  # (a ride's save loaded, its clock this near: the map read in again, #1577)
            with self.subTest(ahead=ahead):
                t.clock(t.clock() + ahead)
                looks(2, 4, 4, 1)
                self.assertEqual(t.read(t.at("boarded_at")), camp.RIDE)
                self.assertEqual(t.trip(49, 36, 69, 82), 4)
                looks(4, 1)
                t.trip(36, 49, 66, 49)
                looks(4, 1)
        looks(4)  # (landing: the new map read in, the ride's number there for a moment)
        self.assertEqual(t.read(t.at("boarded_at")), 36)

    def test_a_ride_loaded_while_the_helper_is_read_in_part(self):
        """A first read cut short is made again, and a load seen before that still counts (#1619)."""
        from types import SimpleNamespace
        for short in (0, 1, 2, 3):
            with self.subTest(short=short):
                t, cut = Trips(False), [short]

                def read(at, n):
                    if n == camp.TAIL_READ and cut[0]:
                        cut[0] -= 1
                        n = 16
                    return bytes(t.cpu.mem_read(at, n))
                guest = SimpleNamespace(read=read, write=lambda at, b: t.cpu.mem_write(at, bytes(b)))
                gd = SimpleNamespace(game_time=t.clock, region=lambda: t.read(t.ds * 16 + t.region_at), _word=lambda at: 1)
                ride, hdr = camp.Ride(), IMAGE + t.sym["hdr"]
                self.assertEqual(t.trip(36, 49, 66, 49), 0)
                t.clock(10000)
                ride.look(guest, hdr, gd)
                t.clock(5000)  # (another ride's save loaded, bound for 36)
                for _ in range(3):
                    ride.look(guest, hdr, gd)
                    t.clock(t.clock() + 1)
                self.assertEqual(t.trip(49, 36, 69, 82), 4)

    def test_magic_takes_no_time(self):
        trips = Trips(False)
        self.assertEqual((trips.trip(20, 26, 73, 80), trips.trip(20, 26, 73, 81)), (0, 4))

    def test_the_sequels_trips(self):
        trips = Trips(True)
        self.assertEqual([trips.trip(*way) for way in ((1, 50), (50, 1), (50, 59), (59, 50), (50, 51))], [2, 2, 240, 240, 0])

    def test_off_and_a_clock_in_other_units(self):
        for sequel, way, hours in ((False, (8, 7), 6), (True, (50, 59), 240)):
            trips = Trips(sequel, scale=2)
            self.assertEqual(trips.trip(*way), hours)
            trips.travel(False)
            self.assertEqual(trips.trip(*way), 0)

    def test_waits(self):
        for sequel in (False, True):
            trips = Trips(sequel)
            trips.travel(False)  # (no part of the switch)
            self.assertEqual([trips.wait(camp.WAIT_HOURS | n) for n in (1, 2, 4)], [1, 2, 4])
            for hour, asked, gone in ((8, DUSK, 10), (17.5, DUSK, 0.5), (18, DUSK, 24), (2, DAWN, 4), (6, DAWN, 24), (23, DAWN, 7), (22, DAWN, 8),
                                      (22.01, DAWN, 7.99)):
                trips.clock(int((3 * 24 + hour - 8) * HOUR))
                self.assertEqual(trips.wait(asked), gone, (hour, asked))


class MenuTests(unittest.TestCase):
    def test_the_patches_run_the_menu(self):
        for name, patches in (("sl", gamepatch.PATCHES), ("wotr", ravager.PATCHES)):
            patch, = (p for p in patches if p.name == "fire_ring")
            self.assertIn(b"\x68" + struct.pack("<H", camp.SCRIPT[name]), patch.replacement)
            self.assertEqual(camp.script_chunks(name), {("GPL ", camp.SCRIPT[name]): camp.script(name)})

    def test_the_menu(self):
        for name in camp.SCRIPT:
            code = camp.script(name)
            self.assertNotEqual(code[0], 0x19)  # (run from its first byte, where the games' scripts have an end)
            ops = list(gpl.walk(gpl.decode(code, b"")))
            asked = [op.args[2][1] for op in ops if op.code == gpl.DO_ACTION]
            self.assertEqual(sorted(asked), sorted([8, 8, DUSK, DAWN, 0x101, 0x102, 0x104]))
            menus = [op.args[0] for op in ops if op.code == 0x48]
            self.assertEqual([m["title"][1] for m in menus], [camp.TITLE, camp.WAIT_TITLE])
            for menu in menus:
                texts = [r["text"][1] for r in menu["replies"]]
                self.assertLessEqual(len(texts), 5)  # (what the window shows at once)
                self.assertTrue(all(t.startswith("  ") for t in texts[:-1]) and not texts[-1].startswith(" "), texts)

    def test_the_switch(self):
        self.assertEqual(game.rules_from_settings({}) & game.RULE_TRAVEL, game.RULE_TRAVEL)
        self.assertEqual(game.rules_from_settings({"travel_time": False}) & game.RULE_TRAVEL, 0)
        self.assertTrue(ravager.RULES_PORTED & game.RULE_TRAVEL)


class LineTests(unittest.TestCase):
    def test_lines(self):
        said = (camp.travelled(4 * HOUR, 10, 11), camp.travelled(4 * HOUR, 36, 25), camp.travelled(4 * HOUR, RIDE, 36),
                camp.travelled(2 * HOUR, 22, 36), camp.travelled(240 * HOUR, 50, 59, True), camp.travelled(2 * HOUR, 1, 50, True),
                camp.waited(HOUR, 0x101), camp.waited(int(7.6 * HOUR), DUSK), camp.waited(600, DAWN), camp.waited(12 * HOUR, DAWN, True), camp.rested(8 * HOUR + 40))
        self.assertEqual(said, (
            "The party traveled 4 hours.", "The party traveled 4 hours by skimmer.", "The party traveled 4 hours by skimmer.",
            "The party traveled 2 hours.", "The party traveled 10 days with the caravan.", "The party traveled 2 hours.",
            "The party waited 1 hour.", "The party waited 7 hours, until dusk.", "The party waited 10 minutes, until dawn.",
            "The party waited 12 hours, until dawn, and rested.",
            "The party rested 8 hours."))
        for line in said:
            self.assertTrue(combatlog.HOURS.match(line), line)

    def entry(self, kind, *args):
        entry = Mock(raw=kind)
        entry.arg.side_effect = dict(zip(range(6, 18, 2), args)).get
        return entry

    def test_the_log_tells_them_once(self):
        log = object.__new__(dicelog.DiceLog)
        log.proficient = Mock()
        log.game, log._hp, log._name, log._trip = Mock(sequel=False), {}, lambda member: "Cilla", None
        log.deaths = Mock()

        def passes(clock, *entries, loading=False):
            log.game.game_time.return_value = clock
            for entry in entries:
                log._rest(entry, 0)
            return log._rest_pass(loading)
        heal = self.entry(dicelog.REST_HEAL, 0, 10, 0, 10, 10, 10)
        low = 12 * HOUR - 0x10000  # (the log reads each half as a signed word)
        self.assertEqual(log._rest(self.entry(dicelog.REST_TIME, 1, low, 0, 0, 0, DAWN), 0), ["The party waited 12 hours, until dawn."])
        self.assertEqual(log._rest(self.entry(dicelog.REST_TIME, 0, 4 * HOUR, 0, 10, 11, 0), 0), ["The party traveled 4 hours."])
        self.assertEqual(passes(1000), [])
        self.assertEqual(passes(1000 + 8 * HOUR, heal), [])  # (another member's line may still come)
        self.assertEqual(passes(1002 + 8 * HOUR, heal), [])
        self.assertEqual(passes(1004 + 8 * HOUR), ["The party rested 8 hours."])
        self.assertEqual(passes(1005 + 8 * HOUR), [])
        # A wait long enough to be a rest: one line, after its members'.
        self.assertEqual(log._rest(self.entry(dicelog.REST_TIME, 2, low, 0, 0, 0, DAWN), 0), [])
        self.assertEqual(passes(1010 + 20 * HOUR, heal), [])
        self.assertEqual(passes(1011 + 20 * HOUR), ["The party waited 12 hours, until dawn, and rested."])
        # A rest of no hours (the sequel's volcano), then hours of play and a wait: no rest told.
        self.assertEqual(passes(80000) + passes(80001, heal) + passes(80002) + passes(80500), [])
        self.assertEqual(passes(80501 + HOUR, self.entry(dicelog.REST_TIME, 1, HOUR, 0, 0, 0, 0x101)), [])
        # A game loaded in between.
        self.assertEqual(passes(90000) + passes(90001, heal) + passes(130000, loading=True) + passes(130001), [])


if __name__ == "__main__":
    unittest.main()
