"""Opening hours, and the game's own people who keep them, on the players' real game files."""
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areas, areastory, areaeditstory, game, gpl  # noqa: E402
from tests.test_areahooks import FLAGS, GAMES, build  # noqa: E402

# Someone who stands once on a stock map of each game: (area, object, column, row).
PEOPLE = {"sl": (34, 240, 28, 32), "wotr": (50, 207, 92, 13)}


def value(parts, clock):
    """The game's arithmetic for an hour test: brackets first, then left to right, whole numbers."""
    def term():
        part = parts.pop(0)
        if part == "(":
            total = run()
            return total
        return clock if part == areastory.CLOCK else part[1]

    def run():
        total = term()
        while parts:
            sign = parts.pop(0)
            if sign == ")":
                return total
            other = term()
            total = {"+": lambda: total + other, "-": lambda: total - other, "*": lambda: total * other,
                     "/": lambda: total // other, "<": lambda: int(total < other)}[sign]()
        return total
    parts = list(parts)
    return run()


class Hours(unittest.TestCase):
    def test_every_hour_of_three_days(self):
        for first, last in ((6, 18), (18, 6), (0, 1), (23, 0), (7, 8)):
            test = areastory.Story.predicate(type("S", (), {"stock": type("T", (), {"game": "sl"})})(),
                                             {"hour": [first, last]}, False)
            for clock in range(0, 3 * game.DAY, 1800):
                hour = game.hour_of(clock)
                within = first <= hour < last if first < last else hour >= first or hour < last
                self.assertEqual(value(test, clock), within, (first, last, hour))

    def test_window_text(self):
        self.assertEqual(areaeditstory.parse_test("hour 6 18"), {"hour": [6, 18]})
        self.assertEqual(areaeditstory.test_text({"hour": [18, 6]}), "hour 18 6")
        self.assertEqual(areaeditstory.test_text("Hour of need"), "flag Hour of need")


@unittest.skipUnless(all(GAMES.values()), "needs both games")
class Shifts(unittest.TestCase):
    def moves(self, name, area, spec):
        """The places and the people that the area's script sees to before its stock commands."""
        stock, scripts = build(name, shifts=[spec])
        old, new = stock.scripts["MAS ", area], scripts["MAS ", area]
        first = gpl.decode(old, b"")[1].at
        self.assertEqual(new[first:len(old)], old[first:])
        code = gpl.decode(new, b"")
        self.assertEqual(code[0].code, 0x64)
        start = code[0].args[0][1]
        return [(op.code, [arg[1] for arg in op.args]) for op in code if op.at >= start and op.code in (0x5E, 0x25)]

    def test_the_areas_script_moves_them(self):
        for name, (area, obj, x, y) in PEOPLE.items():
            with self.subTest(name):
                spec = {"object": obj, "area": area, "hours": [6, 18], "flag": "Pact"}
                off, home = [-obj, 255, 99, 99, 0], [-obj, 1, x, y, 6, 0]
                self.assertEqual(self.moves(name, area, spec),
                                 [(0x5E, off), (0x25, home)])
                self.assertEqual(self.moves(name, area, {**spec, "away": [[30, 31]]}),
                                 [(0x5E, off), (0x25, [-obj, 1, 30, 31, 6, 0]), (0x5E, off), (0x25, home)])

    def test_everyone_with_one_number(self):
        made = self.moves("sl", 4, {"object": 82, "area": 4, "hours": [6, 18], "flag": "Pact"})
        self.assertEqual([code for code, _ in made], [0x5E] + [0x25] * 12)
        self.assertEqual(len({tuple(args[2:4]) for _, args in made[1:]}), 12)

    def test_the_dead_stay_dead(self):
        for name, (area, obj, x, y) in PEOPLE.items():
            with self.subTest(name):
                spec = {"object": obj, "area": area, "hours": [6, 18], "flag": "Pact", "left": "Alive"}
                _, scripts = build(name, shifts=[spec], counters={"Alive": 196})
                code = gpl.decode(scripts["MAS ", area], b"")
                ops = [op for op in code if op.at >= code[0].args[0][1]]
                take = next(n for n, op in enumerate(ops) if op.code == 0x5E)
                # Counted before and after they go, and made only while the counter says there is one more.
                self.assertEqual([op.code for op in ops[take - 1:take + 2]], [0x16, 0x5E, 0x16])
                make = next(n for n, op in enumerate(ops) if op.code == 0x25)
                self.assertIn("196", str([op.args for op in ops[make - 3:make]]))

    def test_refusals(self):
        spec = {"object": 240, "area": 34, "hours": [6, 18], "flag": "Pact"}
        for change, message in (({"object": 999}, "No object 999"), ({"area": 12}, "not one of the game's own maps"),
                                ({"area": 4, "object": 82, "away": [[30, 31]]}, "12 squares"),
                                ({"left": "Nobody"}, "No counter named Nobody"),
                                ({"hours": [6, 6]}, "two different hours")):
            with self.subTest(change), self.assertRaisesRegex(ValueError, message):
                build("sl", shifts=[{**spec, **change}])

    def test_a_test_without_hours_takes_them_away_for_good(self):
        """Draj's old slave pens, half empty once the war is won: a routine of its own, on every arrival."""
        for name, (area, obj, _, _) in PEOPLE.items():
            with self.subTest(name):
                flag = {"object": obj, "area": area, "if": "Pact"}
                stock, scripts = build(name, shifts=[flag])
                added = [n for kind, n in scripts if kind == "GPL " and (kind, n) not in stock.scripts]
                code = gpl.decode(scripts["GPL ", next(n for n in added if any(
                    op.code == 0x5E for op in gpl.decode(scripts["GPL ", n], b"")))], b"")
                self.assertEqual([op.code for op in code], [0x19, 0x18, 0x3E, 0x5E, 0x67, 0x19])
                self.assertEqual([arg[1] for arg in code[3].args], [-obj, 255, 99, 99, 0])
        for change, message in (({"if": None}, "hours or a test"), ({"object": [240, 999]}, "No object 999"),
                                ({"object": []}, "object numbers of the people"),
                                ({"area": 12}, "not one of the game's own maps")):
            spec = {k: v for k, v in {"object": 240, "area": 34, "if": "Pact", **change}.items() if v is not None}
            with self.subTest(change), self.assertRaisesRegex(ValueError, message):
                build("sl", shifts=[spec])


if __name__ == "__main__":
    unittest.main()
