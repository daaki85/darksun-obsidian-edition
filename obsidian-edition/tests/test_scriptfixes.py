"""Tests for scriptfixes.py: the game's own script bugs mended in the Loader's copy of GPLDATA."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import gpl, scriptfixes as sf

GPLDATA = os.environ.get("DSUN_GPLDATA")


def script_with(script: int, size: int = 0x800) -> bytes:
    """A made-up script holding the bytes each repair of SCRIPT expects, where it expects them
    (SIZE long, or longer for the last of them)."""
    code = bytearray(max([size] + [r.at + len(r.was) + 0x10 for r in sf.REPAIRS if r.script == script]))
    for r in sf.REPAIRS:
        if r.script == script:
            code[r.at:r.at + len(r.was)] = r.was
    return bytes(code)


def _value(parts, values, at=0):
    """An expression's value (its parts as gpl.decode gives them, VALUES for its variables), read
    as the game does: left to right, brackets first. With AT, (value, where it stopped)."""
    ops = {">": lambda a, b: a > b, "==": lambda a, b: a == b, "<": lambda a, b: a < b, "and": lambda a, b: bool(a and b),
           "or": lambda a, b: bool(a or b)}
    value, op, i = None, None, at
    while i < len(parts):
        p = parts[i]
        if p == ")":
            break
        if p == "(":
            term, i = _value(parts, values, i + 1)
        elif isinstance(p, str):
            op = p
            i += 1
            continue
        else:
            term = values.get(p, p[1] if p[0] == "n" else None)
        value = term if op is None else ops[op](value, term)
        i += 1
    return (value, i) if at else value


class RepairTests(unittest.TestCase):
    def test_each_repair_lands(self):
        for script in {r.script for r in sf.REPAIRS}:
            code = script_with(script)
            fixed = sf.repaired(script, code)
            for r in sf.REPAIRS:
                if r.script != script:
                    continue
                if len(r.now) == len(r.was):
                    self.assertEqual(fixed[r.at:r.at + len(r.now)], r.now)
                    continue
                # a jump to the detour, past the script's end and its exit, then exits to WAS's length
                self.assertEqual(fixed[r.at], sf.JUMP)
                start = int.from_bytes(fixed[r.at + 1:r.at + 3], "big")
                self.assertGreater(start, len(code))
                self.assertEqual(fixed[len(code)], sf.EXIT)
                self.assertEqual(set(fixed[r.at + 3:r.at + len(r.was)]), {sf.EXIT} if len(r.was) > 3 else set())
                detour = fixed[start:start + len(r.now) + 3]
                for i in range(len(r.now)):  # (relocated addresses aside)
                    if not any(j <= i < j + 2 for j in r.relocate):
                        self.assertEqual(detour[i], r.now[i])
                for j in r.relocate:
                    self.assertEqual(int.from_bytes(detour[j:j + 2], "big"),
                                     int.from_bytes(r.now[j:j + 2], "big") + start)
                # and back to the bytes after WAS
                self.assertEqual(detour[len(r.now):], bytes((sf.JUMP,)) + (r.at + len(r.was)).to_bytes(2, "big"))

    def test_the_arenas_gate_says_why_it_stays_shut(self):
        """Said while a bout's foes live (8; 16 is up before the first bout), it isn't won yet (11) and
        no fight is on (137, 32); the game's own test comes after."""
        repair, = (r for r in sf.REPAIRS if (r.script, r.at) == (3, 0x73E))
        self.assertTrue(repair.now.endswith(repair.was))
        ask = gpl.decode(repair.now[:-len(repair.was)], b"")[0]
        self.assertEqual(ask.code, sf.TEST)
        begun, won, fight = ("var", 141, 8), ("var", 141, 11), ("var", 137, 32)
        for values in ((b, w, f) for b in (0, 1) for w in (0, 1) for f in (0, 1)):
            said = _value(ask.args[0][1], dict(zip((begun, won, fight), values)))
            self.assertEqual(bool(said), values == (1, 0, 0), values)

    def test_the_slavers_wait_for_a_party_further_behind(self):
        for script, at, squares, more in ((46, 0x1A8, 10, 25), (94, 0x76D, 8, 18)):
            repair, = (r for r in sf.SLAVERS_LEAD if r.script == script)
            self.assertIn(repair, sf.REPAIRS)
            self.assertEqual((repair.at, len(repair.now)), (at, len(repair.was)))
            self.assertEqual((repair.was[:-1], repair.was[-1], repair.now[-1]), (repair.now[:-1], squares, more))

    def test_slime_book_thief(self):
        """Dagolar's slime book: magical training reads it as before; without it, a read languages roll by the
        character acting, whose success prints the thief's line and goes on at the passage (1A7h), its failure
        the game's "no magical training"; every IF lands on an ELSE or an ENDIF."""
        code = script_with(56)
        fixed = sf.repaired(56, code)
        start = int.from_bytes(fixed[0x126:0x128], "big")
        ops = gpl.decode(fixed[start:], b"")
        by = {o.at + start: o for o in ops}
        tests = [o for o in ops if o.code == sf.TEST]
        self.assertEqual(tests[0].args[0][1][-2:], [">", ("n", 0)])
        self.assertIn(("n", 415), tests[0].args[0][1])
        roll = tests[2].args[0][1][1]
        self.assertEqual((roll[1].code, roll[1].args), (gpl.DO_ACTION, [("n", 3), sf.ACTOR, ("n", 7), ("n", 0)]))
        for o in ops:
            if o.code == sf.IF:
                self.assertIn(by[o.args[0][1]].code, (sf.ELSE, sf.ENDIF))
        self.assertIn((sf.JUMP, [("n", 0x1A7)]), [(o.code, o.args) for o in ops])
        self.assertEqual((ops[-1].code, ops[-1].args), (sf.JUMP, [("n", 0x134)]))
        self.assertTrue(any("thief's knowledge" in t for o in ops for t in gpl.strings(o.args)))

    def test_shorter_print_before_another_print_leaves_one_space(self):
        first = sf.say("One  small ")
        code = first + sf.say("step.")
        repairs = sf.text_repairs([(1, 0, "One  small", "One small")], 1, code, strict=True)
        fixed = sf.repaired(1, code, repairs)
        jump = gpl.op_at(fixed, 0)
        self.assertEqual(jump.code, sf.JUMP)
        line, back = gpl.decode(fixed[jump.args[0][1]:], b"")
        self.assertEqual((back.code, back.args), (sf.JUMP, [("n", len(first))]))
        self.assertEqual("".join(gpl.strings([line, gpl.op_at(fixed, len(first))])), "One small step.")

    def test_same_length_repairs_keep_the_length(self):
        same = [r for r in sf.REPAIRS if r.script == 100 and len(r.now) == len(r.was)]
        self.assertTrue(same)
        self.assertEqual(len(sf.repaired(100, script_with(100, 0xA00), same)), 0xA00)
        self.assertTrue(all(len(r.now) >= len(r.was) >= 3 or len(r.now) == len(r.was) for r in sf.REPAIRS))

    def test_lengthened_checks_read_through_the_character_record(self):
        # .71 before race, sex or the flags word, where the game read them from the combat record
        for r in sf.REPAIRS:
            if len(r.now) > len(r.was) and (r.script in (31, 42, 203) or (r.script, r.at) == (80, 0x8D7)):
                self.assertIn(bytes.fromhex("80250247"), r.now)
                self.assertNotIn(bytes.fromhex("802501"), r.now)

    def test_grate_hack_wants_a_melee_weapon(self):
        """The weapon search (137 at A79h): an item in either hand (slot field 85: 3 or 10) whose
        kind (field 72) is none of NOT_MELEE; on a find the game's flag and naming (41h), then out
        of the loop to its RETURN, not round again (that copied the next item over the found)."""
        search = next(r for r in sf.REPAIRS if (r.script, r.at) == (137, 0xA79))
        ops = gpl.decode(search.now, b"")
        parts = ops[0].args[0][1]
        self.assertEqual(ops[0].code, sf.TEST)
        self.assertEqual(parts.count(sf.HELD), 2)
        for kind in sf.NOT_MELEE:
            self.assertIn(("n", kind), parts)
            self.assertEqual(parts[parts.index(("n", kind)) - 2], sf.KIND)
        self.assertEqual([(o.code, o.args) for o in ops[1:]],
                         [(sf.IF, [("n", 0xA8F)]), (0x16, [("n", 1), ("var", 14, 3)]),
                          (0x41, [("var", 137, 43)]), (sf.JUMP, [("n", 0xA96)])])

    def test_grate_attack_rolls_strength_and_award_once(self):
        grate = next(r for r in sf.REPAIRS if (r.script, r.at) == (137, 0xB5C))
        self.assertTrue(grate.now.startswith(bytes.fromhex("18e28c528f1ee1da")))  # TEST (RAND(30)) <
        self.assertIn(bytes.fromhex("b180250117"), grate.now)  # the member's STR (field 17h)
        self.assertEqual(grate.now[-3:], grate.was[-3:])  # its IF, to "fails to damage the lock", kept
        award = next(r for r in sf.REPAIRS if r.script == 204)
        self.assertTrue(award.now.startswith(bytes.fromhex("18cd02b7d78f00")))  # TEST flag 695 == 0
        self.assertEqual(award.now[7], sf.IF)
        self.assertEqual(int.from_bytes(award.now[8:10], "big"), len(award.now) - 1)  # to its ENDIF
        self.assertEqual(award.now[10:-1], award.was)
        self.assertEqual(award.now[-1], sf.ENDIF)
        self.assertEqual(award.relocate, (8,))

    def test_messenger_trigger_as_mas_9_registers_it(self):
        # MAS 9 at 6Ch: while flag 339 is 0, the sight trigger, entry 1 of GPL 133 on -1297, range 15
        messenger = [r for r in sf.REPAIRS if r.script == 58]
        self.assertEqual([r.at for r in messenger], [0x1A, 0x99, 0xCC])
        for r in messenger:
            self.assertTrue(r.now.startswith(r.was))  # the flag still set first
            self.assertIn(bytes.fromhex("18cd0153d78f003e"), r.now)
            self.assertIn(bytes.fromhex("1b000100859105118f0f"), r.now)
            self.assertEqual(int.from_bytes(r.now[13:15], "big"), len(r.now) - 1)  # to its ENDIF
        serf = next(r for r in sf.REPAIRS if r.script == 60)
        self.assertEqual((serf.was[-1], serf.now[-1], serf.now[:-1]), (14, 127, serf.was[:-1]))

    def test_the_groves_ambush_is_the_funguss(self):
        """The Undermountain's fungus grove: the mark, its test and the next ambush are all of the fungus found (var 40)."""
        repair = next(r for r in sf.REPAIRS if (r.script, r.at) == (200, 0x4D2))
        for code, who in ((repair.was, 38), (repair.now, 40)):
            op = gpl.decode(code + b"\x31", bytes(256))[0]
            self.assertEqual((op.code, op.args), (0x1C, [("n", 757), ("n", 198), ("var", 137, who), ("n", 25)]))

    def test_balkazar_dismisses_only_his_vrocks(self):
        """Each vrock goes as it is found, before the sound and the puff, while a party member's step can put
        its own number in the same place; the commands are the game's, in another order."""
        repair = next(r for r in sf.REPAIRS if r.script == 162)
        was, now = ([(o.code, o.args) for o in gpl.decode(code + b"\x31", b"")] for code in (repair.was, repair.now))
        self.assertEqual([code for code, _ in now[:3]], [0x5E, 0x5D, 0x22])
        self.assertEqual([code for code, _ in was[:3]], [0x5D, 0x22, 0x5E])
        self.assertEqual((len(repair.now), now[0][1][0]), (len(repair.was), sf.MADE))

    def test_the_noted_one_goes_before_its_puff(self):
        """Three more scripts note one creature and take it away: the same two commands, the taking first."""
        for script, at in ((49, 0x51C), (90, 0xC9B), (9, 0x109)):
            repair = next(r for r in sf.REPAIRS if (r.script, r.at) == (script, at))
            self.assertEqual([o.code for o in gpl.decode(repair.now + b"\x31", b"")][:2], [0x5E, 0x22], script)
            self.assertEqual(repair.now, repair.was[-11:] + repair.was[:-11], script)

    def test_magera_thanks_end_in_peace(self):
        """Both goodbyes of the leaders' thanks go to the thanks' own farewell, not to the first meeting's challenge."""
        both = [r for r in sf.REPAIRS if r.script == 215 and "goodbye" in r.what]
        self.assertEqual([r.at for r in both], [0x176A, 0x1804])
        for r in both:
            self.assertEqual(r.was.replace(b"\x0d\xfc", b"\x18\xa0"), r.now)

    def test_ambush_orders_its_own_guards(self):
        # each guard made alone, then the orders to the one made (local big number 40); no kind of
        # guard ordered as a whole; Pehtucl's by his kind
        ambush = next(r for r in sf.REPAIRS if (r.script, r.at) == (145, 0xE7D))
        ops = gpl.decode(ambush.now, b"")
        made = [o.args[:2] for o in ops if o.code == sf.CREATE]
        self.assertEqual(made, [[("n", -90), ("n", 1)]] * 4 + [[("n", -293), ("n", 1)]])
        ordered = [o.args[-1] if o.code == sf.HUNT else o.args[2] for o in ops if o.code in (sf.HUNT, sf.NO_ORDERS, sf.SIGHT)]
        self.assertEqual(ordered, [sf.MADE] * 15 + [("n", -37)] * 3)
        for kind in (-90, -293):
            self.assertNotIn(("n", kind), [a for o in ops if o.code != sf.CREATE for a in o.args])
        was = gpl.decode(ambush.was, b"")
        self.assertEqual([o.args[2] for o in was if o.code == sf.SIGHT], [("n", -90), ("n", -293), ("n", -37)])
        self.assertEqual(sorted({tuple(o.args[2:]) for o in ops if o.code == sf.CREATE}),
                         sorted({tuple(o.args[2:]) for o in was if o.code == sf.CREATE}))  # (where, as the game's)

    def test_fountain_masks_the_passage_too(self):
        fountain = next(r for r in sf.REPAIRS if (r.script, r.at) == (137, 0xFB5))
        test, = [o for o in gpl.decode(fountain.now, b"") if o.code == sf.TEST]
        self.assertEqual(fountain.now[-3:], bytes.fromhex("3e1081"))  # (its IF, to the alarm, kept)
        masked = lambda x, y: _value(test.args[0][1], {sf.X: x, sf.Y: y})
        for x, y in ((54, 74), (80, 95), (60, 94), (55, 93), (53, 93), (42, 95), (42, 91)):
            self.assertTrue(masked(x, y), (x, y))  # the room, as the game's, and the passage west of it
        for x, y in ((41, 94), (35, 94), (53, 80), (46, 86), (81, 94), (60, 73), (50, 90)):
            self.assertFalse(masked(x, y), (x, y))  # the alarm, as the game's
        game, = [o for o in gpl.decode(fountain.was, b"") if o.code == sf.TEST]
        for x in range(30, 90):
            for y in range(60, 97):
                if _value(game.args[0][1], {sf.X: x, sf.Y: y}):
                    self.assertTrue(masked(x, y))

    def test_too_long_a_script_left_alone(self):
        code = script_with(31, sf._longest())
        self.assertEqual(sf.repaired(31, code), code)

    def test_other_bytes_left_alone(self):
        # (another release, or a script the Loader changed there)
        code = bytes(0x800)
        self.assertEqual(sf.repaired(100, code), code)
        self.assertEqual(sf.repaired(5, script_with(100)), script_with(100))

    def test_chunks_from_the_loaders_changes_first(self):
        game = {("GPL ", 68): script_with(68), ("GPL ", 100): bytes(0x700)}
        out = {("GPL ", 100): script_with(100, 0x700)}
        changed = sf.script_chunks(game, out)
        self.assertEqual(set(changed), {("GPL ", 68), ("GPL ", 100)})
        self.assertEqual(sf.script_chunks({}, {}), {})


@unittest.skipUnless(GPLDATA and os.path.isfile(GPLDATA), "needs the game's GPLDATA.GFF (DSUN_GPLDATA)")
class FountainTests(unittest.TestCase):
    """In the Loader's copy of the game's scripts: Pehtucl's ambush (GPL 145) orders only the
    guards it makes, and the fountain (GPL 137) masks a yell in the passage before it."""

    @classmethod
    def setUpClass(cls):
        from dsloader import kalzith
        with open(GPLDATA, "rb") as f:
            data = f.read()
        cls.game, cls.types = gpl.load_scripts(data)
        cls.out = kalzith.script_chunks(data)

    def ops(self, script):
        return gpl.decode(self.out[("GPL ", script)], self.types)

    def test_ambush(self):
        game = gpl.decode(self.game[("GPL ", 145)], self.types)
        ops = self.ops(145)
        at = {o.at: o for o in ops}
        self.assertEqual((at[0xE7D].code, at[0xEDB].args), (sf.JUMP, [("n", 0), ("var", 13, 555)]))
        detour = [o for o in ops if o.at >= at[0xE7D].args[0][1]]
        detour = detour[:[(o.code, o.args) for o in detour].index((sf.JUMP, [("n", 0xEDB)])) + 1]  # (the guavas' follows)
        self.assertEqual(detour[-1].code, sf.JUMP)
        self.assertEqual(detour[-1].args, [("n", 0xEDB)])
        ordered = lambda o: o.code in (sf.HUNT, sf.NO_ORDERS, sf.SIGHT)
        self.assertEqual(sum(1 for o in detour if o.code == sf.CREATE), 5)
        self.assertEqual({(o.args[-1] if o.code == sf.HUNT else o.args[2]) for o in detour if ordered(o)},
                         {sf.MADE, ("n", -37)})
        # the kinds ordered as a whole now only where the alarm is up (Pehtucl's other cases)
        kinds = lambda ops: sorted(o.at for o in ops if o.code == sf.HUNT and o.args[0] in (("n", -90), ("n", -293)))
        self.assertEqual(kinds(game), [0x169, 0x16D, 0xE99, 0xE9D])
        self.assertEqual(kinds(ops), [0x169, 0x16D])

    def test_guavas(self):
        """Pehtucl's four guavas are made new (9999), not counted off the first one in his pack."""
        gives = [[o.args for o in gpl.walk(ops) if o.code == 0x39 and o.at < 0x60F and ("n", -31031) in o.args]
                 for ops in (gpl.decode(self.game[("GPL ", 145)], self.types), self.ops(145))]
        self.assertEqual(gives, [[[("n", 4), ("n", -31031), ("var", 137, 37), ("n", who)]] for who in (-37, 9999)])

    def test_guavas_left(self):
        """Those the talker has no room for are tried on every member's pack, what each takes counted off, then laid down new
        with a line; the game's laid them down (2Fh) out of his one guava."""
        at = {o.at: o for o in self.ops(145)}
        self.assertEqual((at[0x60F].code, at[0x618].code), (sf.JUMP, sf.ENDIF))
        ops, left = [o for o in at.values() if o.at >= at[0x60F].args[0][1]], ("var", 0x82, 0)
        ops = ops[:[(o.code, o.args) for o in ops].index((sf.JUMP, [("n", 0x618)]))]
        gives = [o.args for o in gpl.walk(ops) if o.code == 0x39]
        self.assertEqual(gives, [[left, ("n", -31031), ("n", n), ("n", 9999)] for n in range(4)])
        self.assertEqual([o.args[:2] for o in ops if o.code == 0x25], [[("n", -31031), left]])
        self.assertFalse([o for o in ops if o.code == 0x2F])

    def test_gifts_laid_down_whole(self):
        """Mehtar and the Warren Chief lay down (2Fh) as many of the fruit and the helm as the word at +02h says: 1 left
        them a copy of it."""
        for script, thing, spell in ((37, 31021, 113), (125, 30019, 7)):
            laid = [[o.args[0] for o in gpl.walk(ops) if o.code == 0x2F and ("n", -thing) in o.args]
                    for ops in (gpl.decode(self.game[("GPL ", script)], self.types), self.ops(script))]
            self.assertEqual(laid, [[("n", 1)], [("n", spell)]])

    def test_fountain(self):
        ops = self.ops(137)
        at = {o.at: o for o in ops}
        self.assertEqual(at[0xFB2].code, 0x09)  # (the one yelling located)
        self.assertEqual(at[0xFB5].code, sf.JUMP)
        start = at[0xFB5].args[0][1]
        test = at[start]
        self.assertEqual(test.code, sf.TEST)
        self.assertTrue(_value(test.args[0][1], {sf.X: 53, sf.Y: 94}))
        self.assertFalse(_value(test.args[0][1], {sf.X: 35, sf.Y: 94}))
        after = [o for o in ops if o.at > start]
        self.assertEqual((after[0].code, after[0].args), (sf.IF, [("n", 0x1081)]))
        self.assertEqual((after[1].code, after[1].args), (sf.JUMP, [("n", 0xFD0)]))


OBJECTS = os.environ.get("DSUN_OBJECTS")


@unittest.skipUnless(GPLDATA and os.path.isfile(GPLDATA), "needs the game's GPLDATA.GFF (DSUN_GPLDATA)")
class OpenDSTriageTests(unittest.TestCase):
    """One repair from OpenDS's triage, in the Loader's copy of the scripts (the whole
    pipeline's, so the Elven Leader's cloak in the same script is there too)."""

    @classmethod
    def setUpClass(cls):
        from dsloader import kalzith
        with open(GPLDATA, "rb") as f:
            data = f.read()
        cls.game, cls.types = gpl.load_scripts(data)
        cls.out = kalzith.script_chunks(data)

    def ops(self, script, game=False):
        return gpl.decode((self.game if game else self.out)[("GPL ", script)], self.types)

    def test_elven_leader_goodbye_returns(self):
        was = next(o for o in self.ops(46, True) if o.at == 0x4FA).args[0]["replies"]
        now = next(o for o in self.ops(46) if o.at == 0x4FA).args[0]["replies"]
        self.assertEqual([r["goto"][1] for r in was], [0x637, 0x6C2, 0x756, 0x898])
        self.assertEqual([r["goto"][1] for r in now], [0x637, 0x6C2, 0x756, 0x583])
        self.assertEqual(next(o for o in self.ops(46) if o.at == 0x583).code, 0x15)  # a return
        self.assertEqual(now[3]["text"], was[3]["text"])
        # the other menu's replies that reach the arrest are the game's
        other = next(o for o in self.ops(46) if o.at == 0x58D).args[0]["replies"]
        self.assertEqual([r["goto"][1] for r in other], [0x927, 0x898, 0x898, 0xB30])
        # and with the Elven Leader's cloak on, its code after the script's end is there too
        from dsloader import kalzith
        with open(GPLDATA, "rb") as f:
            cloaked = kalzith.script_chunks(f.read(), cloak=True)[("GPL ", 46)]
        self.assertGreater(len(cloaked), len(self.game[("GPL ", 46)]))
        after = next(o for o in gpl.decode(cloaked, self.types) if o.at == 0x4FA).args[0]["replies"]
        self.assertEqual(after[3]["goto"][1], 0x583)


@unittest.skipUnless(GPLDATA and os.path.isfile(GPLDATA), "needs the game's GPLDATA.GFF (DSUN_GPLDATA)")
class PrisonerNameTests(unittest.TestCase):
    """The arena's tied-up prisoner (script 5): the party's name, offered after his "who are you?",
    takes its flag off and gets his plea for water, in the Loader's whole copy of the scripts."""

    @classmethod
    def setUpClass(cls):
        from dsloader import kalzith
        with open(GPLDATA, "rb") as f:
            data = f.read()
        cls.game, cls.types = gpl.load_scripts(data)
        cls.out = kalzith.script_chunks(data)

    def op(self, code, at):
        r = gpl._Reader(code, self.types)
        r.i = at
        return gpl._op(r)

    def test_name_reply(self):
        game, out = self.game[("GPL ", 5)], self.out[("GPL ", 5)]
        menu = self.op(out, 0x5BF).args[0]["replies"]
        self.assertEqual((menu[0]["text"], menu[0]["goto"], menu[0]["if"]),
                         (("str", "<name>"), ("n", 0x701), ("var", 142, 6)))
        # in the game: the mumble again (the routine that may ask "who are you?" and set the flag again)
        self.assertEqual((self.op(game, 0x701).code, self.op(game, 0x701).args), (0x13, [("n", 0x65E)]))
        self.assertEqual(self.op(game, 0x6CE).args, [("n", 1), ("var", 14, 6)])
        # now: to a detour that takes the flag off and pleads for water, then back to the return
        jump = self.op(out, 0x701)
        self.assertEqual(jump.code, sf.JUMP)
        clear = self.op(out, jump.args[0][1])
        self.assertEqual((clear.code, clear.args), (0x16, [("n", 0), ("var", 14, 6)]))
        plea = self.op(out, clear.at + 5)
        self.assertEqual(plea.args, self.op(game, 0x6D8).args)
        back = self.op(out, plea.at + len(bytes.fromhex(sf.PRISONER_NAME_NOW)) - 5)
        self.assertEqual((back.code, back.args), (sf.JUMP, [("n", 0x704)]))
        self.assertEqual(self.op(out, 0x704).code, 0x15)  # (the reply's return, as the game's)


@unittest.skipUnless(GPLDATA and os.path.isfile(GPLDATA), "needs the game's GPLDATA.GFF (DSUN_GPLDATA)")
class ZombieDoorTests(unittest.TestCase):
    """The secret door of the pens' zombie (script 137), run by its flags: it shuts as the zombie dies, once, and a door
    the button has opened stays open, or opens again in a save where a way back into the pens had shut it."""

    @classmethod
    def setUpClass(cls):
        from dsloader import kalzith
        with open(GPLDATA, "rb") as f:
            data = f.read()
        cls.game, cls.types = gpl.load_scripts(data)
        cls.out = kalzith.script_chunks(data)

    def run_from(self, at, flags, out=True):
        """What the script does from AT to its exit: the squares shut and opened, the words, the handler given up."""
        code, done = (self.out if out else self.game)[("GPL ", 137)], []
        reader = gpl._Reader(code, self.types)
        reader.i, held = at, True
        for _ in range(200):
            op = gpl._op(reader)
            if op.code == 0x31:
                return done
            if op.code == sf.TEST:
                (term, _, value), = [[t for t in op.args[0][1] if isinstance(t, (tuple, str)) and t not in ("(", ")")][:3]]
                held = flags.get(term[2], 0) == value[1] if term[:2] == ("var", 141) else True  # (gone, and by the cell)
            elif op.code == sf.IF and not held or op.code == sf.JUMP:
                reader.i = op.args[0][1]
            elif op.code == sf.ELSE:
                reader.i = op.args[0][1]
            elif op.code == gpl.DO_ACTION and op.args[0][1] in (10, 11):
                done.append({10: "shut", 11: "open"}[op.args[0][1]])
            elif op.code == 0x16 and op.args[1][:2] == ("var", 13):
                flags[op.args[1][2]] = op.args[0][1]
            elif op.code == sf.IDLE:
                done.append("never again")
            elif op.code == sf.PRINT and op.args[1][0] == "str":
                done.append(op.args[1][1].strip())
        self.fail("no exit")

    HANDLER, BUTTON = 0x177A, 0x1953
    def test_stalker_pen_after_pressing_the_button(self):
        flags = {518: 1, 519: 0}
        self.assertEqual(self.run_from(0x1C54, flags), [])
        self.assertEqual(flags[519], 0)
        self.assertEqual(self.run_from(0x1C54, {518: 1, 519: 1}), [])

    def test_thank_the_elder_returns_to_one_question(self):
        code = self.out["GPL ", 122]
        self.assertEqual(gpl.op_at(code, 0x105C, self.types).args, [("n", 0x105F)])
        self.assertEqual(gpl.op_at(code, 0x432, self.types).args, [("n", 0x18D0)])

    def test_arena_call_does_not_greet_mirlons_party(self):
        code = self.out["GPL ", 141]
        jump = gpl.op_at(code, 0x66B, self.types)
        self.assertEqual(jump.code, sf.JUMP)
        start = jump.args[0][1]
        ops = [op for op in gpl.decode(code, self.types) if op.at >= start]
        self.assertIn(("var", 141, 498), ops[0].args[0][1])
        self.assertIn(("var", 135, sf.MIRLON_SENT), ops[0].args[0][1])
        self.assertEqual((ops[2].code, ops[2].args), (sf.JUMP, [("n", 0x7E7)]))
        self.assertEqual(ops[4].code, 23)

    TOLD = "hears a secret door shut and lock."

    def test_it_shuts_once_as_the_zombie_dies(self):
        flags = {}
        self.assertEqual(self.run_from(self.HANDLER, flags), ["shut"] * 4 + [self.TOLD, "never again"])
        self.assertEqual(self.run_from(self.HANDLER, flags), [])

    def test_a_way_back_in_leaves_an_opened_door(self):
        flags = {sf.DOOR_OPENED: 1}  # (and 317 cleared by the pens' master script)
        self.assertEqual(self.run_from(self.HANDLER, dict(flags), out=False), ["shut"] * 4 + [self.TOLD])  # (the game's)
        for told in (0, 1):
            self.assertEqual(self.run_from(self.HANDLER, flags | {sf.DOOR_SHUT_TOLD: told}), ["open"] * 4 + ["never again"])

    def test_the_button(self):
        flags = {sf.DOOR_SHUT_TOLD: 1, 517: 1}
        self.assertEqual(self.run_from(self.BUTTON, flags), ["hears a click as the secret door to the west opens."] + ["open"] * 4)
        self.assertEqual(flags[sf.DOOR_OPENED], 1)
        self.assertEqual(self.run_from(self.BUTTON, flags), ["presses the button, but nothing happens."])


@unittest.skipUnless(GPLDATA and os.path.isfile(GPLDATA), "needs the game's GPLDATA.GFF (DSUN_GPLDATA)")
class MirlonSentTests(unittest.TestCase):
    """The pens' main door: each reply keeps what was said (MIRLON_SENT), and Kurzak's arrival
    reads it, not Mirlon's gem flag (512), in the Loader's whole copy of the scripts."""

    @classmethod
    def setUpClass(cls):
        from dsloader import kalzith
        with open(GPLDATA, "rb") as f:
            data = f.read()
        cls.game, cls.types = gpl.load_scripts(data)
        cls.out = kalzith.script_chunks(data)

    def run_reply(self, goto):
        """The commands a door reply runs, through the jump to its detour, up to the jump back."""
        ops = {o.at: o for o in gpl.decode(self.out[("GPL ", 137)], self.types)}
        jump = ops[goto]
        self.assertEqual(jump.code, sf.JUMP)
        at, out = jump.args[0][1], []
        while ops[at].code != sf.JUMP:
            out.append(ops[at])
            at = next(a for a in sorted(ops) if a > at)
        return out

    def test_door_replies_keep_what_was_said(self):
        menu = next(o for o in gpl.decode(self.game[("GPL ", 137)], self.types) if o.at == 0x1554)
        gotos = {r["text"][1].strip(): r["goto"][1] for r in menu.args[0]["replies"]}
        sent = ("var", 7, sf.MIRLON_SENT)
        for text, value in (("Let me in! Mirlon sent me.", 1), ("Summon Kurzak! I want to fight!", 0),
                            ("Take me to the Arena! I want a fight!", 0)):
            first = self.run_reply(gotos[text])[0]
            self.assertEqual((first.code, first.args), (0x16, [("n", value), sent]), text)

    def test_kurzak_asks_what_was_said(self):
        test = next(o for o in gpl.decode(self.out[("GPL ", 141)], self.types) if o.at == 0x7ED)
        parts = test.args[0][1]
        self.assertIn(("var", 0x87, sf.MIRLON_SENT), parts)
        self.assertIn(("var", 0x8D, 498), parts)  # (Mirlon coming along: the door offers his reply alone)
        self.assertNotIn(("var", 0x8D, 512), parts)

@unittest.skipUnless(GPLDATA and os.path.isfile(GPLDATA) and OBJECTS and os.path.isfile(OBJECTS),
                     "needs the game's GPLDATA.GFF and SEGOBJEX.GFF (DSUN_GPLDATA, DSUN_OBJECTS)")
class NotMeleeTests(unittest.TestCase):
    def test_not_melee_kinds(self):
        """Every kind of item in the Loader's objects (the game's and its own) whose type is held in
        a hand (missile, shield or thrown: +00h & 16h) but has no melee bit is in NOT_MELEE, and
        nothing in NOT_MELEE is a melee weapon."""
        import struct
        import tempfile
        from dsloader import dataitems, game, gff, icons
        with open(GPLDATA, "rb") as f:
            types = gff.read_gff(f.read())[("IT1R", 1)]
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, icons.OBJECTS_FILE)
            icons.write_objects(OBJECTS, out, {})
            with open(out, "rb") as f:
                chunks = gff.read_gff(f.read())
        kinds = {}
        for (ctype, _), data in chunks.items():
            if ctype != "RDFF":
                continue
            try:
                items = dataitems.items_of(data)
            except ValueError:
                continue
            for rec in items:
                if len(rec) == game.ITEM_SIZE:
                    t = struct.unpack_from("<H", rec, game.ITEM_TYPE)[0]
                    if t * 20 < len(types):
                        kinds.setdefault(struct.unpack_from("<h", rec, 0)[0], set()).add(types[t * 20])
        hand = {k for k, flags in kinds.items() if all(f & 0x16 and not f & 1 for f in flags)}
        self.assertLessEqual(hand, set(sf.NOT_MELEE))
        self.assertFalse({k for k in sf.NOT_MELEE if any(f & 1 for f in kinds.get(k, ()))})


SL = os.environ.get("DSUN_SL")


@unittest.skipUnless(SL, "needs DSUN_SL (Shattered Lands' folder)")
class TextTests(unittest.TestCase):
    def test_typos_mended_in_the_copy(self):
        """Each typo is mended in the Loader's copy of GPLDATA.GFF, with every new piece of content on
        (their scripts changed first), and the typo is nowhere in its script."""
        import tempfile
        from dsloader import kalzith
        source = os.path.join(SL, kalzith.SCRIPTS_FILE)
        with tempfile.TemporaryDirectory() as d:
            dest = os.path.join(d, kalzith.SCRIPTS_FILE)
            kalzith.write_scripts(source, dest, cloak=True, tome=True, hay=True, champions=True, elves=True)
            with open(dest, "rb") as f:
                scripts, types = gpl.load_scripts(f.read())
        for number, at, words, mended in sf.TEXT_FIXES:
            with self.subTest(f"{number} {words}"):
                printed = "\n".join(t for o in gpl.decode(scripts[("GPL ", number)], types) for t in gpl.strings(o) if t)
                self.assertIn(mended, printed)
                if words not in mended:  # (a space added after it)
                    self.assertNotIn(words, printed)

    def test_shorter_text_padded(self):
        """A mended string shorter than the game's keeps the command's length, spaces after its last string."""
        with open(os.path.join(SL, "GPLDATA.GFF"), "rb") as f:
            scripts, types = gpl.load_scripts(f.read())
        r, = [r for r in sf.text_repairs(sf.TEXT_FIXES, 123, scripts[("GPL ", 123)], types, strict=True) if r.at == 0x969]
        self.assertEqual(len(r.now), len(r.was))
        replies = list(gpl.strings(gpl.op_at(r.now, 0, types)))
        self.assertIn("  Where are the flushing tunnels?", replies)
        self.assertIn("  What do you know about the high warrens?", replies)
        # The question mark uses the byte saved by the spelling fix.
        # Exercise padding with the original shorter correction alone as well.
        shorter = [(123, 0x969, "warrrens", "warrens")]
        r, = sf.text_repairs(shorter, 123, scripts["GPL ", 123], types, strict=True)
        self.assertEqual(len(r.now), len(r.was))
        self.assertIn("high warrens? ", "".join(gpl.strings(gpl.op_at(r.now, 0, types))))

    def test_semyon_stops_asking_after_admission(self):
        with open(os.path.join(SL, "GPLDATA.GFF"), "rb") as f:
            scripts, types = gpl.load_scripts(f.read())
        code = sf.repaired(5, scripts["GPL ", 5])
        jump = gpl.op_at(code, 0xBF0, types)
        self.assertEqual(jump.code, 0x64)
        set_question = gpl.op_at(code, jump.args[0][1], types)
        self.assertEqual(set_question.args, [("expr", [("var", 141, 29), "==", ("n", 0)]), ("var", 14, 20)])
        menu = gpl.op_at(code, 0xBFE, types).args[0]["replies"]
        question, = [r for r in menu if r["goto"] == ("n", 0x1682)]
        self.assertEqual(question["if"], ("var", 142, 20))


@unittest.skipUnless(os.environ.get("DSUN_SL"), "needs Shattered Lands")
class StoryRepairs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from pathlib import Path
        from dsloader import gff
        folder = Path(os.environ["DSUN_SL"])
        cls.original, cls.fields = gpl.load_scripts((folder / "GPLDATA.GFF").read_bytes())
        cls.fixed = sf.script_chunks(cls.original, {})
        cls.objects = gff.read_gff((folder / "SEGOBJEX.GFF").read_bytes())

    def test_sites_and_returns(self):
        for repair in sf.SLIPS + sf.RESTORATIONS + sf._MASTER:
            with self.subTest(repair.what):
                key = ("MAS " if repair in sf._MASTER else "GPL ", repair.script)
                before, after = self.original[key], self.fixed[key]
                at = repair.at
                self.assertEqual(before[at:at + len(repair.was)], repair.was)
                expected = bytearray(repair.now)
                by_at = {op.at: op for op in gpl.decode(after, self.fields)}
                if len(expected) > len(repair.was):
                    self.assertEqual(by_at[at].code, sf.JUMP)
                    at = by_at[at].args[0][1]
                    for i in repair.relocate:
                        target = at + int.from_bytes(expected[i:i + 2], "big")
                        self.assertIn(by_at[target].code, (sf.ELSE, sf.ENDIF))
                        expected[i:i + 2] = target.to_bytes(2, "big")
                    back = by_at[at + len(expected)]
                    self.assertEqual((back.code, back.args), (sf.JUMP, [("n", repair.at + len(repair.was))]))
                self.assertEqual(after[at:at + len(expected)], expected)
                other = before[:repair.at] + b"\xff" + before[repair.at + 1:]
                self.assertEqual(sf.repaired(repair.script, other, [repair]), other)

    def test_the_arenas_gate_flag(self):
        """What the gate's words ask: flag 8 goes up as a bout's foes come out (GPL 2), down with the last of them (GPL 3)."""
        for script, at, value in ((2, 0x1518, 1), (3, 0x154, 0)):
            self.assertEqual(gpl.op_at(self.original["GPL ", script], at, self.fields).args, [("n", value), ("var", 13, 8)])

    def test_return_bluff(self):
        # No END SWITCH in the advice arm. Its assignment stands alone
        # and SSI's follow-up enables both challenges on the next menu.
        guard = self.fixed["GPL ", 215]
        self.assertEqual(guard[0xF5A:0xF62], bytes.fromhex("16e28d2ae18e1b67"))
        self.assertEqual(guard[0x1211:0x121B], bytes.fromhex("168f018e05168f018e1c"))
        self.assertEqual(sum(r.script == 215 and r.at == 0x4AE for r in sf.REPAIRS), 1)

    def test_cragg_history_before_the_bargain(self):
        code = self.fixed["GPL ", 168]
        for at, flag, value in ((0x1261, 34, 1), (0x140F, 34, 0), (0x1D1D, 37, 1)):
            self.assertEqual(gpl.op_at(code, at, self.fields).args, [("n", value), ("var", 14, flag)])
        start = gpl.op_at(code, 0x34D, self.fields).args[0][1]
        assignment = gpl.op_at(code, start + 5, self.fields)
        self.assertEqual(assignment.args[1], ("var", 14, 15))
        self.assertEqual(assignment.args[0], ("expr", [
            ("var", 141, 402), "or", ("var", 141, 403), "or", "(", ("var", 142, 37), "and",
            "(", ("var", 142, 34), "==", ("n", 0), ")", ")"]))

    def test_genie_endings(self):
        for at, flags in ((0x100F, [613, 612, 14]), (0x10D2, [611, 14])):
            code = self.fixed["GPL ", 168]
            start = gpl.op_at(code, at, self.fields).args[0][1]
            writes = gpl.decode(code[start:start + 6 * (len(flags) - 1) + 5], self.fields)
            self.assertEqual([o.args for o in writes], [
                [("n", 1), ("var", 13 if flag > 14 else 14, flag)] for flag in flags])
        code = self.fixed["GPL ", 167]
        start = gpl.op_at(code, 0xB2, self.fields).args[0][1]
        self.assertEqual(code[start:start+17], bytes.fromhex("168f018e02 16cd01938e05 16cd01928e06"))
        start = gpl.op_at(code, 0x4F9, self.fields).args[0][1]
        self.assertEqual(code[start:start+8], bytes.fromhex("168f018e08 6403fa"))

    def test_egrus_after_the_army(self):
        """With Draj's army beaten (138) he says one thing and goes; before, all as it was (#2056)."""
        code = self.fixed["GPL ", 107]
        start = gpl.op_at(code, 0x51C, self.fields).args[0][1]
        ops = [o for o in gpl.decode(code, self.fields) if o.at >= start][:6]
        self.assertEqual([o.code for o in ops], [0x22, sf.TEST, sf.IF, sf.PRINT, sf.JUMP, sf.ENDIF])
        self.assertEqual(ops[1].args, [("var", 141, 138)])
        self.assertEqual(ops[2].args, [("n", ops[5].at)])
        self.assertEqual(ops[3].args[0], ("n", sf.TALK))
        self.assertEqual(ops[4].args, [("n", 0x702)])
        self.assertEqual(gpl.op_at(code, 0x525, self.fields).args, [("var", 141, 407)])

    def test_scattered_replies(self):
        # Check the target of each original reply and its actual condition.
        for number, menu, flag, target in (
                (12, 0x75D, 20, 0xFC2), (34, 0x143, 2, 0x1D6),
                (37, 0x15C, 8, 0x709), (39, 0xCE6, 12, 0xE2A),
                (43, 0x268, 5, 0x4C4), (107, 0x5E4, 7, 0x8A0),
                (115, 0x269, 8, 0x490), (153, 0x20D, 4, 0x391),
                (160, 0x1771, 35, 0x1A9D), (189, 0x10D2, 19, 0x1908),
                (196, 0x1621, 25, 0x1707), (201, 0xB86, 22, 0x103D),
                (208, 0xD36, 17, 0xF5F), (214, 0x2BF, 15, 0xDAD),
                (215, 0xF62, 27, 0x11E3), (215, 0x101C, 28, 0x121C),
                (216, 0x2B4, 6, 0x4D3)):
            with self.subTest(number=number, flag=flag):
                code = self.fixed["GPL ", number]
                replies = gpl.op_at(code, menu, self.fields).args[0]["replies"]
                self.assertIn((("var", 142, flag), ("n", target)),
                              [(r["if"], r["goto"]) for r in replies])
                self.assertIn(("var", 14, flag), [o.args[1] for o in gpl.decode(code, self.fields)
                                                  if o.code == 0x16 and o.args[0] != ("n", 0)])

    def test_temple_memories(self):
        # Inspect what each dialogue actually writes, including the two
        # flags written together when the crystal takes Tristram.
        for script, site, expected in ((1, 0x53C, [287]), (64, 0xBC5, [660]),
                                       (163, 0x8C2, [596, 661]), (190, 0x1806, [662])):
            ops = {o.at: o for o in gpl.decode(self.fixed["GPL ", script], self.fields)}
            start = ops[site].args[0][1]
            end = next(at for at in ops if at >= start and ops[at].code == sf.JUMP)
            self.assertEqual([o.args for at, o in ops.items() if start <= at < end
                              and o.code == 0x16 and o.args[1][:2] == ("var", 13)],
                             [[("n", 1), ("var", 13, flag)] for flag in expected])
        # Only ask where she is if the original name and both capture flags
        # are clear. Old saves have 596 but lack 661.
        test = ops[ops[0x161A].args[0][1]]
        self.assertEqual(test.args, [("expr", ["(", ("var", 141, 3), "or", ("var", 141, 661),
                                              "or", ("var", 141, 596), ")", "==", ("n", 0)])])
        for n, site, flag in ((64, 0x625, 287), (190, 0x4CD, 660), (190, 0x4E6, 287), (190, 0x1A20, 662)):
            self.assertEqual(gpl.op_at(self.fixed["GPL ", n], site, self.fields).args,
                             [("var", 141, flag)])

    def test_caravan_visitor_and_tribesmen(self):
        from dsloader import game, dataitems, storyitems
        new = storyitems.object_chunks(self.objects)
        self.assertEqual(new["OJFF", 212], self.objects["OJFF", 205])
        self.assertNotIn(("SCMD", 212), new)
        rows, _ = dataitems.records(new["RDFF", 212])
        self.assertEqual([r.kind for r in rows], [2, 4])
        self.assertEqual(rows[0].data[game.CREATURE_NAME:].split(b"\0")[0], b"Alhena")
        self.assertEqual(int.from_bytes(rows[0].data[6:8], "little", signed=True), -212)
        for actor in (212, 241):
            raw = {**self.objects, **new}["RDFF", actor]
            self.assertFalse(dataitems.items_of(raw))
            self.assertEqual(dataitems.records(raw)[0][0].data[game.CREATURE_SIDE], 4)
        spawns = [o for o in gpl.decode(self.fixed["GPL ", 160], self.fields)
                  if o.code == 0x25 and o.args[0] == ("n", -241)]
        self.assertEqual(len(spawns), 3)
        self.assertEqual(len({tuple(o.args[2:4]) for o in spawns}), 3)

    def test_new_objects(self):
        from dsloader import dataitems, icons, storyitems, worldgear
        new = storyitems.object_chunks(self.objects)
        built = {**self.objects, **new}
        for obj in (1067, 1269, 2643):
            for kind in ("OJFF", "RDFF"):
                self.assertNotIn((kind, obj), self.objects)
                self.assertIn((kind, obj), new)
            pic = int.from_bytes(new["OJFF", obj][12:14], "little")
            self.assertTrue(icons.decode(built["BMP ", pic]))
            item = worldgear.game_object_item(built, obj)
            self.assertEqual(int.from_bytes(item[:2], "little", signed=True), -obj)
        self.assertFalse(storyitems.object_chunks(built))
        money = dataitems.items_of(new["RDFF", 1067])
        self.assertEqual(sum(int.from_bytes(it[6:8], "little") for it in money), 500)
        self.assertTrue(all(it[:2] == (-1387).to_bytes(2, "little", signed=True) for it in money))
        feather = worldgear.game_object_item(built, 1269)
        self.assertEqual((feather[6], feather[18]), (5, 47))
        helm = worldgear.game_object_item(built, 2643)
        self.assertEqual((helm[10], helm[18], helm[20]), (109, 6, 1))
        self.assertEqual(helm[14:16], bytes(2))
        self.assertEqual(sum(it[:2] == helm[:2] for it in dataitems.items_of(built["RDFF", 1205])), 1)


@unittest.skipUnless(GPLDATA and os.path.isfile(GPLDATA), "needs the game's GPLDATA.GFF (DSUN_GPLDATA)")
class QuestionsClosedTests(unittest.TestCase):
    """No answer to a yes or no question leaves the talk at once with nothing said: its box would stand for ever."""

    @staticmethod
    def left_open(scripts, types):
        """(script, question's address) of each test of an answer whose Yes or No goes straight to an exit."""
        found = []
        for (kind, number), code in sorted(scripts.items()):
            try:
                ops = gpl.decode(code, types)
            except gpl.ScriptError:
                continue
            place = {op.at: i for i, op in enumerate(ops)}
            for i, op in enumerate(ops[:-1]):
                asks = any(q.code == 0x38 for a in op.args for q in gpl.walk(a))
                if not asks or op.code != sf.TEST or ops[i + 1].code != sf.IF:
                    continue
                for j in (i + 2, place[ops[i + 1].args[0][1]]):
                    j += ops[j].code == sf.ELSE and j != i + 2  # (No's side of an IF with an ELSE)
                    while ops[j].code in (sf.ENDIF, sf.ELSE, sf.JUMP):
                        j = j + 1 if ops[j].code == sf.ENDIF else place[ops[j].args[0][1]]
                    if ops[j].code == sf.EXIT:
                        found.append((kind, number, op.at))
        return found

    def test_shattered_lands(self):
        from dsloader import kalzith
        with open(GPLDATA, "rb") as f:
            data = f.read()
        scripts, types = gpl.load_scripts(data)
        self.assertEqual(self.left_open(scripts, types), [("GPL ", 109, 0x7F9)])  # (the seed's No)
        self.assertEqual(self.left_open({**scripts, **kalzith.script_chunks(data)}, types), [])

    @unittest.skipUnless(os.environ.get("DSUN_WOTR"), "needs Wake of the Ravager (DSUN_WOTR)")
    def test_wake_of_the_ravager(self):
        with open(os.path.join(os.environ["DSUN_WOTR"], "GPLDATA.GFF"), "rb") as f:
            self.assertEqual(self.left_open(*gpl.load_scripts(f.read())), [])

    def test_the_seed_kept(self):
        """No prints the two last things and goes on at the question's own end; Yes as before."""
        with open(GPLDATA, "rb") as f:
            scripts, types = gpl.load_scripts(f.read())
        code = sf.repaired(109, scripts["GPL ", 109])
        ops = {op.at: op for op in gpl.decode(code, types)}
        ask = ops[ops[0x801].args[0][1]]
        self.assertEqual((ops[0x801].code, ask.code), (sf.JUMP, sf.IF))
        self.assertEqual(ops[ask.at + 3].args, [("n", 0x804)])
        no = ask.args[0][1]
        self.assertEqual([(ops[at].code, ops[at].args[-1]) for at in (no, no + 5, no + 10)],
                         [(sf.PRINT, ("var", 134, 3)), (sf.PRINT, ("var", 134, 2)), (sf.JUMP, ("n", 0xA40))])


if __name__ == "__main__":
    unittest.main()
