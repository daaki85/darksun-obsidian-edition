"""The elven evenings (dsloader/elvenevenings.py): who is out at which hour, the dance, the attack, and the copies."""

import os
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areas, art, dataitems, game, gff, gpl, kalzith, stealth, wotrart  # noqa: E402
from dsloader import elvenevenings as ee  # noqa: E402
from test_nighthunters import Run  # noqa: E402

FILES = {False: os.environ.get("DSUN_SL", ""), True: os.environ.get("DSUN_WOTR", "")}
PLACES = ((ee.SL, False), (ee.WAKE, True))
HOOKS = {0x6A: (4, 5), 0x1B: (0, 1), 0x6E: (0, 1), 0x6F: (0, 1), 0x65: (0, 1), 0x14: (0, 1)}  # a script named: (place, number)


class Square(Run):
    """One of a place's scripts run: who is on the map after it, and the lines said."""

    def __init__(self, place, part, hour, there=(), at=(0, 0), flags=(), night=True):
        self.place, self.scripts = place, ee.scripts(place, night)
        super().__init__(self.scripts[place.scripts + part], hour)
        self.there, self.at, self.flags = dict.fromkeys(there, 1), at, flags
        self.hooks, self.text, self.walk = [], "", None
        self.play()

    def term(self, x):
        if x[0] == "op":
            return 5 if -x[1].args[1][1] in self.there else ee.AWAY
        if x[0] == "var" and x[1] == 141:
            return int(x[2] in self.flags)
        if tuple(x) in (ee.FOUND_X, ee.FOUND_Y):
            return self.at[(ee.FOUND_X, ee.FOUND_Y).index(tuple(x))]
        return super().term(x)

    def run(self, parts):
        if ">" in parts:
            return int(self.term(parts[0]) > self.term(parts[2]))
        return super().run(parts)

    def play(self):
        at, tests = 0, []
        while at is not None:
            op = self.ops[at]
            at = next((n for n in self.order if n > at), None)
            args = [self.term(a) if a[0] in ("n", "expr") else a for a in op.args]
            if op.code == 0x18:
                tests.append(bool(args[0]))
            elif op.code == 0x67:
                tests.pop()
            elif op.code == 0x3E and not tests[-1] or op.code == 0x3F and tests[-1]:
                at = args[0]
            elif op.code == 0x5E:
                self.there.pop(-args[0], None)
            elif op.code == 0x25:
                self.there[-args[0]] = args[1]
            elif op.code == 0x14:  # (always ARRIVE, the last thing CROSS does)
                self.ops = {o.at: o for o in gpl.decode(self.scripts[args[1]], b"")}
                self.order, at, tests = sorted(self.ops), 0, []
            elif op.code == 0x3C:
                self.walk = tuple(args[:2])
            elif op.code == 0x4F and args[1][0] == "str":
                self.text += args[1][1]
            elif op.code in HOOKS:
                self.hooks.append((op.code, args))


class Evenings(unittest.TestCase):
    def test_out_by_night_only(self):
        for place, _ in PLACES:
            crowd = dict(zip(ee.DANCERS, place.dancers)) | {ee.FIRE: 1, ee.GAMBLER: 1}
            if place.trader:
                crowd[ee.TRADER] = 1
            for part in (ee.ARRIVE, ee.CROSS):
                for hour in range(24):
                    night = stealth.night_hour(hour)
                    got = Square(place, part, hour)
                    self.assertEqual(got.there, crowd if night else {}, (hour, part))
                    self.assertEqual(bool(got.hooks), night)
                    self.assertEqual(set(Square(place, part, hour, crowd).there), set(crowd) if night else set())
            self.assertEqual(Square(place, ee.ARRIVE, 22, crowd, night=False).there, {})  # (Day and night off)
            for flag in place.hostile:
                self.assertEqual(Square(place, ee.ARRIVE, 22, flags=(flag,)).there, {})

    def test_a_called_script_goes_back(self):
        """19h goes back to the script that called (14h). 31h and 15h end that one too: Tyr stayed black by day,
        its master script never reaching the command that lights the screen."""
        for place, _ in PLACES:
            for night in (True, False):
                made = {n: gpl.decode(code, b"") for n, code in ee.scripts(place, night).items()}
                called = {op.args[1][1] for ops in made.values() for op in ops if op.code == 0x14} \
                    | {place.scripts + ee.ARRIVE}  # (the master script's)
                self.assertEqual(called, {place.scripts + ee.ARRIVE})
                for number in called:
                    ends = [op.code for op in made[number][1:] if op.code in (0x15, 0x19, 0x31)]
                    self.assertEqual(ends[0], 0x19, number)

    def test_struck_they_stay_away_for_the_night(self):
        for place, _ in PLACES:
            left = Square(place, ee.FLEE, 22, ee._objects(place))
            self.assertEqual((set(left.there), left.text.strip()), ({ee.FIRE}, ee.LINES["flee"]))
            for part in (ee.ARRIVE, ee.CROSS):
                again = Square(place, part, 23, left.there)
                self.assertEqual((set(again.there), again.hooks), ({ee.FIRE}, []))
                self.assertEqual(Square(place, part, 9, left.there).there, {})

    def test_the_dance_goes_round(self):
        """From where each pair starts, six squares and back, the fire always inside the ring."""
        for place, _ in PLACES:
            for _, _, start in [p for p in ee._posts(place) if p[0] in ee.DANCERS]:
                at, seen = start, []
                for _ in range(12):
                    at = Square(place, ee.DANCE, 22, ee._objects(place), at).walk
                    seen.append(at)
                self.assertEqual(seen[:6], seen[6:])
                self.assertEqual(len(set(seen)), 6)
                self.assertNotIn(place.fire, seen)
                self.assertTrue(all(abs(x - place.fire[0]) <= 4 and abs(y - place.fire[1]) <= 4 for x, y in seen))

    def test_dawn_ends_it(self):
        for place, _ in PLACES:
            dawn = Square(place, ee.DANCE, 6, ee._objects(place))
            self.assertEqual((dawn.there, dawn.text.strip(), dawn.walk), ({}, ee.LINES["dawn"], None))

    def test_no_dawn_in_the_night(self):
        """Ended before morning (the caravan attacked, Day and night switched off): the sky doesn't pale."""
        for place, _ in PLACES:
            crowd = ee._objects(place)
            for early in [{"night": False}, *({"flags": (flag,)} for flag in place.hostile)]:
                over = Square(place, ee.DANCE, 23, crowd, **early)
                self.assertEqual((over.there, over.text.strip()), ({}, ee.LINES["flee"]), early)
                self.assertEqual(Square(place, ee.DANCE, 6, crowd, **early).text.strip(), ee.LINES["dawn"])


@unittest.skipUnless(all(os.path.isfile(os.path.join(f, "GPLDATA.GFF")) for f in FILES.values()),
                     "needs both games' files (DSUN_SL, DSUN_WOTR)")
class GameFiles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stock = {wake: areas.Stock(folder, "wotr" if wake else "sl") for wake, folder in FILES.items()}

    def test_late_failures_and_collisions(self):
        for place, wake in PLACES:
            with self.subTest(area=place.area):
                files = self.stock[wake].files
                scripts = self.stock[wake].scripts.copy()
                objects = gff.read_gff(files["OBJEX.GFF" if wake else "SEGOBJEX.GFF"].read_bytes())
                self.assertIn(("MAS ", place.area), ee.script_chunks(scripts, None, wake))
                self.assertIn(("RDFF", ee.GAMBLER), ee.object_chunks(objects, wake))

                # The overlay invalidates the arrival hook after entries have been built.
                before = scripts.copy()
                overlay = {("MAS ", place.area): b""}
                self.assertEqual(ee.script_chunks(scripts, overlay, wake), {})
                self.assertEqual(scripts, before)
                self.assertEqual(overlay, {("MAS ", place.area): b""})

                for kind in ("OJFF", "RDFF", "BMP "):
                    with self.subTest(kind=kind):
                        occupied = {**objects, (kind, ee.GAMBLER): b"taken"}
                        before = occupied.copy()
                        self.assertEqual(ee.object_chunks(occupied, wake), {})
                        self.assertEqual(occupied, before)

                # The fire and dancers are built before the last figure needs its look.
                del objects["OJFF", place.people[1][-1]]
                before = objects.copy()
                self.assertEqual(ee.object_chunks(objects, wake), {})
                self.assertEqual(objects, before)

    def test_the_scripts(self):
        for place, wake in PLACES:
            stock = self.stock[wake].scripts
            for night in (True, False):
                made = ee.script_chunks(stock, None, wake, night)
                ours = {("GPL ", n) for n in ee.scripts(place)}
                self.assertFalse(ours & set(stock))
                talk = set() if wake or not night else {("GPL ", 26)}  # (Madame Larissa's)
                self.assertEqual(set(made), ours | talk | {("MAS ", place.area), kalzith.ENTRIES})
                after = {**stock, **made}
                entries = after[kalzith.ENTRIES]
                for key in ours | {("MAS ", place.area)}:
                    for op in gpl.decode(after[key], b""):
                        if op.code not in HOOKS:
                            continue
                        at, number = (op.args[i][1] for i in HOOKS[op.code])
                        if ("GPL ", number) in ours:  # (a save keeps a hook by its entry point)
                            self.assertEqual(kalzith.with_entry(entries, number, at), entries, (number, at))
            self.assertEqual(ee.script_chunks({**stock, ("GPL ", place.scripts): b""}, None, wake), {})

    def test_the_people(self):
        for place, wake in PLACES:
            files = self.stock[wake].files  # (the game's own: Stock.objects has these people already)
            stock = gff.read_gff(files["OBJEX.GFF" if wake else "SEGOBJEX.GFF"].read_bytes())
            made = ee.object_chunks(stock, wake)
            self.assertFalse(set(made) & set(stock))
            sheets = set()
            for obj in ee._objects(place)[1:]:
                rows, _ = dataitems.records(made["RDFF", obj])
                self.assertEqual(struct.unpack_from("<h", rows[0].data, 6)[0], -obj)
                sheets.add(rows[1].data)
                self.assertEqual(len(rows) - 2, len(ee.GOODS) if obj == ee.TRADER else 0)
            self.assertEqual(len(sheets), 1)  # (one of the few places a map has for sheets)
            fire = made["BMP ", ee.FIRE_PICTURE]
            rows = wotrart.decode_plnr(fire, 0) if wake else art.decode_frame(fire, 0)[2]
            self.assertGreater(sum(bool(p) for row in rows for p in row), 300)


class Words(unittest.TestCase):
    def test_short_enough(self):
        lines = [*ee.LINES.values(), ee.HELLO, ee.POOR, ee.RULES, ee.HONEST, ee.WON, ee.LOST, ee.TIED, ee.BYE,
                 ee.TRADER_HELLO, ee.TRADER_SHOP, ee.TRADER_SOLD, ee.WHY_NIGHT, ee.WHERE_FROM, ee.MOONS_PRICE,
                 ee.MOONS_POOR, ee.MOONS_LOOK, ee.MOONS_QUIET, *(text for _, text in ee.READINGS)]
        for line in lines:
            self.assertLessEqual(len(line), 160, line)
            self.assertNotIn("\u2014", line)


if __name__ == "__main__":
    unittest.main()
