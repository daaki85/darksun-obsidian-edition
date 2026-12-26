"""The four messengers and their letters (dsloader/messengers.py): who rides when, what the save keeps, the copies."""

import os
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import (areahooks, areas, areastory, dataitems, game, gff, gpl, islesart, itemtables, kalzith,  # noqa: E402
                      messengers as ms, names, quests)

SL = os.environ.get("DSUN_SL", "")
HOOKS = {0x6A: (4, 5), 0x1B: (0, 1), 0x6D: (0, 1), 0x6E: (0, 1), 0x6F: (0, 1), 0x65: (0, 1), 0x14: (0, 1)}


class Table(unittest.TestCase):
    def test_numbers(self):
        self.assertEqual(list(ms.SCRIPTS), [ms.script_of(m, part) for m in ms.MESSENGERS for part in range(ms.PARTS)])
        self.assertTrue(set(ms.SCRIPTS) <= set(kalzith.LOADER_SCRIPTS))
        self.assertEqual(len(set(ms.OBJECTS)), len(ms.OBJECTS))
        for letter in (*(m.letter for m in ms.PEOPLE), ms.UNSENT):  # (the pack's Use button is only for these)
            self.assertIn(letter, range(30029, 31000))
        self.assertTrue(names.OWN + names.EXTRA <= min(ms.UNSENT_NAME, *islesart.NAMES))  # (past the Loader's own names)
        self.assertNotIn(ms.UNSENT_NAME, islesart.NAMES)
        self.assertEqual(ms.SEWERS._replace(area=0, post=0, way=0), ms.FIELDS._replace(area=0, post=0, way=0))

    def test_bits_are_each_ones_own(self):
        """Four bits a messenger and one for the scroll left lying in the low word, a bit a letter in the high one."""
        bits = [ms._bit(m, w) for m in ms.PEOPLE for w in (ms.GONE, ms.THROWN, ms.WOUNDED, ms.READ)]
        bits += [ms.LEFT_LYING, *(ms.intercepted(n) for n in range(1, 5))]
        self.assertEqual(len(set(bits)), len(bits))
        self.assertTrue(all(0 <= bit < 16 for _, bit in bits))
        self.assertEqual({word for word, _ in bits}, {ms.WORD, ms.WORD + 1})
        self.assertEqual([ms.intercepted(n) for n in range(1, 5)], [(239, 0), (239, 1), (239, 2), (239, 3)])
        self.assertNotIn(ms.LONG, areastory.LONGS["sl"])

    def test_lines_fit(self):
        for line in (ms.FALLS, ms.FALLS_FULL, ms.LIES):
            self.assertLessEqual(len(line), 160)
            self.assertNotIn("\u2014", line)


class World:
    """One of our scripts run: the numbers and flags it tests, who is on the map, what the pack holds."""

    def __init__(self, scripts, flags=(), numbers=(), there=(), pack=(), leader=(100, 80), away=5, full=False):
        self.scripts, self.flags, self.numbers = scripts, dict(flags), dict(numbers)
        self.there, self.pack, self.at, self.away, self.full = set(there), list(pack), leader, away, full
        self.var, self.text, self.hooks, self.fight, self.made = {}, "", [], False, []
        self.struck = (0, 0)

    def value(self, x):
        kind = x[0]
        if kind == "n":
            return x[1]
        if kind == "expr":
            return self.expr(list(x[1]))
        if kind == "field":
            return self.struck[0] if x[2] == [72] else self.struck[1]
        if kind == "op":
            op = x[1]
            if op.code == 0x80:
                return self.away if -self.value(op.args[1]) in self.there else 999
            if op.code == 0x33:
                return self.pack.count(-op.args[3][0][2][1])
            raise AssertionError(hex(op.code))
        if x[1] == 141:
            return self.flags.get(x[2], 0)
        if x[1] == 135:
            return self.numbers.get(x[2], 0)
        if x[1] == 138:
            return self.numbers.get(200 + 2 * x[2], 0) | self.numbers.get(201 + 2 * x[2], 0) << 16
        return self.var.get(tuple(x[1:]), 0)

    def expr(self, parts):
        def one():
            p = parts.pop(0)
            return self.expr(parts) if p == "(" else self.value(p)
        total = one()
        while parts:
            sign = parts.pop(0)
            if sign == ")":
                break
            b = one()
            total = {"+": lambda: total + b, "-": lambda: total - b, "/": lambda: total // b,
                     "<": lambda: int(total < b), ">": lambda: int(total > b), "==": lambda: int(total == b), "!=": lambda: int(total != b),
                     "and": lambda: int(bool(total and b)),
                     "or": lambda: int(bool(total or b)), "&": lambda: total & b, "|": lambda: total | b}[sign]()
        return total

    def run(self, number):
        ops = {o.at: o for o in gpl.decode(self.scripts[number], b"")}
        order, tests, at = sorted(ops), [], sorted(ops)[1]
        while at is not None:
            op, args = ops[at], ops[at].args
            at = next((n for n in order if n > at), None)
            if op.code == 0x18:
                tests.append(bool(self.value(args[0])))
            elif op.code == 0x67:
                tests.pop()
            elif op.code == 0x3E and not tests[-1] or op.code == 0x3F and tests[-1]:
                at = self.value(args[0])
            elif op.code == 0x16:
                self.put(args[1], self.value(args[0]))
            elif op.code == 0x5E:
                self.there.discard(-self.value(args[0]))
            elif op.code == 0x25:
                self.there.add(-self.value(args[0]))
                self.made.append((-self.value(args[0]), self.value(args[1])))
            elif op.code == 0x39 and not self.full:
                self.pack.append(-self.value(args[1]))
            elif op.code == 0x09:
                self.var[137, 33], self.var[137, 34] = self.at
            elif op.code == 0x4F and args[1][0] == "str":
                self.text += args[1][1]
            elif op.code == 0x35:
                self.fight = True
            elif op.code in HOOKS and op.code != 0x14:
                self.hooks.append((op.code, *(self.value(args[i]) for i in HOOKS[op.code])))
            elif op.code in (0x15, 0x19, 0x31):
                return self
        return self

    def put(self, where, value):
        kind, slot = where[1], where[2]
        if kind == 13:
            self.flags[slot] = value
        elif kind == 7:
            self.numbers[slot] = value
        elif kind == 10:  # (a long number: two halves, as areastory names them)
            self.numbers[200 + 2 * slot], self.numbers[201 + 2 * slot] = value & 0xFFFF, value >> 16
        else:
            self.var[{2: 130}.get(kind, kind), slot] = value


@unittest.skipUnless(os.path.isfile(os.path.join(SL, "GPLDATA.GFF")), "needs the game's files (DSUN_SL)")
class GameFiles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stock = areas.Stock(SL, "sl").scripts
        cls.fields = areahooks.fields(cls.stock)
        cls.made = ms.script_chunks(cls.stock)
        cls.scripts = {n: code for (kind, n), code in cls.made.items() if kind == "GPL " and n in (*ms.SCRIPTS, ms.UNSENT_SCRIPT)}

    def world(self, **kept):
        return World(self.scripts, **kept)

    def arrive(self, m, war, **kept):
        return self.world(numbers={ms.WAR[2]: war, **kept.pop("numbers", {})}, **kept).run(ms.script_of(m, ms.ARRIVE))

    def test_each_in_his_time_only(self):
        for m in ms.MESSENGERS:
            for war in range(4):
                here = m.obj in self.arrive(m, war).there
                self.assertEqual(here, war == m.stage, (m.area, war))
                self.assertEqual(m.obj in self.arrive(m, war, there=(m.obj,)).there, war == m.stage)
            gone = {ms.WORD: 1 << ms._bit(m, ms.THROWN if m.sure else ms.GONE)[1]}
            self.assertNotIn(m.obj, self.arrive(m, m.stage, numbers=gone).there)
        self.assertNotIn(7017, self.arrive(ms.PEOPLE[1], 2, flags={ms.COUNCIL: 1}).there)

    def test_the_fourth_gives_his_scroll_at_once(self):
        for m in (ms.FIELDS, ms.SEWERS):
            for full in (False, True):
                met = self.world(there=(m.obj,), full=full).run(ms.script_of(m, ms.THROW))
                self.assertEqual((met.fight, met.pack), (True, [] if full else [m.letter]))
                self.assertIn(ms.FALLS_FULL if full else ms.FALLS, met.text)
                self.assertTrue(met.numbers[239] & 8)
                self.assertEqual(bool(met.numbers[ms.WORD] >> ms.LEFT_LYING[1] & 1), full)
            # A blow at him first
            struck = self.world(there=(m.obj,)).run(ms.script_of(m, ms.WOUND))
            self.assertEqual(struck.pack, [m.letter])

    def test_no_way_down_without_the_fourth(self):
        for m in (ms.FIELDS, ms.SEWERS):
            stop = ms.script_of(m, ms.STOP)
            for there, away in (((), 5), ((m.obj,), 40), ((m.obj,), 5)):
                met = self.world(flags={ms.WAR_WON: 1}, there=there, away=away).run(stop)
                self.assertEqual((met.pack, met.fight), ([m.letter], True), (m.area, there, away))
                self.assertIn(m.obj, met.there)
            before = self.world().run(stop)  # (the war not won)
            self.assertEqual((before.pack, before.text), ([], ""))
            thrown, left = 1 << ms._bit(m, ms.THROWN)[1], 1 << ms.LEFT_LYING[1]
            again = self.world(flags={ms.WAR_WON: 1}, numbers={ms.WORD: thrown}).run(stop)
            self.assertEqual((again.pack, again.text), ([], ""))
            lying = self.world(flags={ms.WAR_WON: 1}, numbers={ms.WORD: thrown | left}).run(stop)
            self.assertIn(ms.LIES, lying.text)
            self.assertIn("nourishment", lying.text)
            self.assertFalse(lying.numbers[ms.WORD] & left)

    def test_a_dead_messenger_counts_as_stopped(self):
        for m in ms.PEOPLE:
            blow = self.world(there=(m.obj,), flags={ms.ROAD_CLEAR: 0})
            blow.struck = (-m.obj, 6)
            blow.run(ms.script_of(m, ms.WOUND))
            self.assertTrue(blow.numbers[239] >> m.stage & 1)
            self.assertEqual(blow.flags[ms.ROAD_CLEAR], int(m.area == 9))  # (then the slavers may meet)
            rode = self.world(there=(m.obj,), leader=m.way).run(ms.script_of(m, ms.RIDE))
            self.assertNotIn(m.obj, rode.there)
            self.assertFalse(rode.numbers.get(239, 0))
            self.assertTrue(rode.numbers[ms.WORD] >> ms._bit(m, ms.GONE)[1] & 1)

    def test_a_letter_had_or_read_counts(self):
        """However the party came by it: an older save's scroll too, always the first letter."""
        for kept, word in (({"pack": [30058]}, 1), ({"flags": {ms.LETTER_READ: 1}}, 1), ({}, 0),
                           ({"pack": [30060, 30061, 30062]}, 14)):
            for m in ms.MESSENGERS:
                self.assertEqual(self.arrive(m, 0, **kept).numbers.get(239, 0), word, kept)

    def test_each_letters_words(self):
        first = {30060: "scourge of Athas", 30061: "northern trade route", 30062: "nourishment"}
        for m in ms.PEOPLE:
            for war in range(4):  # (whatever the war's state)
                read = self.world(numbers={ms.WAR[2]: war}).run(ms.script_of(m, ms.LETTER))
                for letter, words in first.items():
                    self.assertEqual(words in read.text, letter == m.letter, (letter, war))
                self.assertEqual(read.numbers[16], ms.XP)
                self.assertTrue(read.numbers[239] >> m.stage & 1)
                read.numbers[16] = 0
                self.assertEqual(read.run(ms.script_of(m, ms.LETTER)).numbers[16], 0)  # (once)

    def test_the_unsent_letter(self):
        """Count Kalkin's: its words, its own name, and nothing kept or given for reading it."""
        read = self.world().run(ms.UNSENT_SCRIPT)
        self.assertEqual(read.text.replace(" ", ""), (ms.UNSENT_TEXT + ms.UNSENT_ENDS).replace(" ", ""))
        self.assertEqual(read.numbers, {})
        table = self.made[itemtables.NAMES_CHUNK]
        self.assertEqual(table[:len(self.stock[itemtables.NAMES_CHUNK])], self.stock[itemtables.NAMES_CHUNK])
        self.assertEqual(table[ms.UNSENT_NAME * itemtables.NAME_SIZE:].rstrip(b"\0"), b"Unsent Letter")
        whole = kalzith.script_chunks((Path(SL) / "GPLDATA.GFF").read_bytes(), messengers=True)[itemtables.NAMES_CHUNK]
        self.assertEqual((whole[names.RING * itemtables.NAME_SIZE:][:len(names.NAMES[names.RING])],
                          whole[ms.UNSENT_NAME * itemtables.NAME_SIZE:].rstrip(b"\0")),
                         (names.NAMES[names.RING], b"Unsent Letter"))  # (played 2026-12-23: the Loader's own names wiped it)
        stock = gff.read_gff((Path(SL) / "SEGOBJEX.GFF").read_bytes())
        self.assertFalse([key for key in stock if key[1] == ms.UNSENT])
        paper = dataitems.records(ms.object_chunks(stock)["RDFF", ms.UNSENT])[0]
        self.assertEqual(struct.unpack_from("<h", paper[0].data)[0], -ms.UNSENT)
        self.assertEqual(struct.unpack_from("<H", paper[0].data, game.ITEM_NAME)[0], ms.UNSENT_NAME)

    def test_a_layout_asks_which_letter_was_stopped(self):
        """{"letter": n} in a layout reads the messengers' bit, and {"here": n} finds one of the game's own people."""
        story = areastory.Story.__new__(areastory.Story)
        story.stock, story.rav = areas.Stock(SL, "sl"), False
        for word in (0, 1, 4, 15):
            world = self.world(numbers={239: word})
            for letter in range(1, ms.LETTERS + 1):
                self.assertEqual(bool(world.value(("expr", list(story.predicate({"letter": letter}, False))))),
                                 bool(word >> letter - 1 & 1), (word, letter))
        for there in ((), (29,)):
            self.assertEqual(self.world(there=there).value(("expr", list(story.predicate({"here": 29}, False)))), len(there))
        for wrong in ({"letter": 0}, {"letter": 5}, {"here": 0}):
            with self.assertRaises(ValueError):
                story.predicate(wrong, False)
        story.stock.game = "wotr"
        with self.assertRaisesRegex(ValueError, "Shattered Lands"):
            story.predicate({"letter": 1}, False)

    def test_a_letter_read_ends_the_errand(self):
        """The Journal's dispatch: each of the three letters' scripts sets one bit of its "done", beside its XP."""
        errand = next(q for q in quests.QUESTS if q.key == "dispatch")
        bits = {cond for cond in errand.done if cond[0] == "bit"}
        self.assertEqual(bits, {("bit", *ms._bit(m, ms.READ)) for m in ms.PEOPLE})
        for m in ms.PEOPLE:
            read = self.world().run(ms.script_of(m, ms.LETTER))
            self.assertEqual((read.numbers[16], read.numbers[ms.WORD]), (ms.XP, 1 << ms._bit(m, ms.READ)[1]))
            for word, status in ((read.numbers[ms.WORD], quests.FINISHED), (0, None)):
                numbers = bytearray(2 * (ms.WORD + 2))
                struct.pack_into("<H", numbers, 2 * ms.WORD, word)
                self.assertEqual(quests.status(errand, quests.State(bytes(101), bytes(numbers))), status)

    def test_the_first_letter_is_held(self):
        at, was, now = ms.LETTER_PICK
        script = self.made["GPL ", ms.STOCK_SCRIPT]
        self.assertEqual((self.stock["GPL ", ms.STOCK_SCRIPT][at:at + 3], script[at:at + 3]), (was, now))
        op = gpl.op_at(script, at, self.fields)
        self.assertEqual(op.args, [("n", 0)])

    def test_readable_on_every_map(self):
        for key in [k for k in self.stock if k[0] == "MAS " and k != ms.MASTER]:
            uses = {op.args[2][1]: op.args[1][1] for op in gpl.decode(self.made[key], self.fields) if op.code == 0x6D}
            for m in ms.PEOPLE:
                self.assertEqual(uses[-m.letter], ms.script_of(m, ms.LETTER), key)
            self.assertEqual(uses[-ms.STOCK_LETTER], ms.STOCK_SCRIPT, key)
            self.assertEqual(uses[-ms.UNSENT], ms.UNSENT_SCRIPT, key)
        chunks = dict(self.made)
        ms.readable(chunks, ("MAS ", 9))  # (once in it)
        self.assertEqual(chunks, self.made)

    def test_stock_speech_must_start_on_a_command(self):
        stock = gpl.decode(self.stock["GPL ", ms.STOCK_SCRIPT], self.fields)
        start, end = ms.SPHERE_AT
        self.assertEqual(ms._lines(stock, (start, end))[0].at, start)
        with self.assertRaises(gpl.ScriptError):
            ms._lines([op for op in stock if op.at != start], (start, end))

    def test_stock_map_without_messenger_scripts_is_unchanged(self):
        chunks = self.stock.copy()
        ms.readable(chunks, ("MAS ", ms.SEWERS.area))
        self.assertEqual(chunks, self.stock)

    def test_failed_install_keeps_stock_and_overlay_intact(self):
        drains = ("GPL ", ms.DRAINS_SCRIPT)
        self.assertIn(drains, self.made)
        before = self.stock.copy()
        for overlay in ({drains: b""}, {("GPL ", ms.UNSENT_SCRIPT): b"taken"}):
            with self.subTest(key=list(overlay)):
                saved = overlay.copy()
                self.assertEqual(ms.script_chunks(self.stock, overlay), {})
                self.assertEqual(overlay, saved)
                self.assertEqual(self.stock, before)

        missing = self.stock.copy()
        del missing["MAS ", ms.SEWERS.area]
        saved = missing.copy()
        self.assertEqual(ms.script_chunks(missing), {})
        self.assertEqual(missing, saved)

    def test_missing_messenger_picture_leaves_no_letters(self):
        stock = gff.read_gff((Path(SL) / "SEGOBJEX.GFF").read_bytes())
        sources = {k: v for k, v in stock.items() if k[1] not in ms.OBJECTS}
        self.assertIn(("RDFF", ms.UNSENT), ms.object_chunks(sources))
        del sources["OJFF", ms.STOCK_MESSENGER]
        before = sources.copy()
        self.assertEqual(ms.object_chunks(sources), {})
        self.assertEqual(sources, before)

    def test_the_copies(self):
        after = {**self.stock, **self.made}
        unused = {ms.script_of(m, ms.STOP) for m in ms.MESSENGERS if not m.sure}
        self.assertEqual(set(self.scripts), {*ms.SCRIPTS, ms.UNSENT_SCRIPT} - unused)
        entries = after[kalzith.ENTRIES]
        for n, code in self.scripts.items():
            for op in gpl.decode(code, b""):
                if op.code in HOOKS:
                    at, number = (op.args[i][1] for i in HOOKS[op.code])
                    if number in self.scripts:
                        self.assertEqual(kalzith.with_entry(entries, number, at), entries, (number, at))
        self.assertEqual(ms.script_chunks({**self.stock, ("GPL ", ms.FIRST_SCRIPT): b""}), {})

    def test_the_people(self):
        stock = gff.read_gff((Path(SL) / "SEGOBJEX.GFF").read_bytes())
        for key in [k for k in stock if k[1] in ms.OBJECTS]:  # (a patched install has them already)
            del stock[key]
        made = ms.object_chunks(stock)
        self.assertEqual({n for kind, n in made if kind == "RDFF"}, set(ms.OBJECTS))
        for m in ms.PEOPLE:
            rows, _ = dataitems.records(made["RDFF", m.obj])
            carried = {int.from_bytes(r.data[:2], "little", signed=True) for r in rows[2:]}
            self.assertEqual(-m.letter in carried, not m.sure)
            self.assertNotIn(-ms.STOCK_LETTER, carried)
        self.assertEqual(ms.object_chunks({**stock, ("RDFF", 7016): b""}), {})


if __name__ == "__main__":
    unittest.main()
