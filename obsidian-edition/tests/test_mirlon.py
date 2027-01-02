"""Mirlon once Pehtucl is dead or Semyon free (mirlon.py), with the game's files: the
scripts run as the game runs them, for what is said and done."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import gpl, kalzith, leftovers, messengers, mirlon as m, scriptfixes, semyon  # noqa: E402
from dsloader.gifts import GIVE  # noqa: E402

SL = os.environ.get("DSUN_SL", "")
IF, ELSE, ENDIF = 0x3E, 0x3F, 0x67
TALK, WAY, DROPPED = 0x349, 0x1525, 1  # (script 143's: his talk, his walk's script, the gem dropped on him)
ASKS, GEM, REPEAT = "  How do I get there? ", "  I've got the gem. ", "  Could you repeat those directions?"


def bits(*which):
    """The messengers' long number with these bits on."""
    return sum(1 << 16 * (word - messengers.WORD) + bit for word, bit in which)


KNOWS = bits(m.HEARD, m.ROLLED, m.KNOWS)


class Run:
    """SCRIPT run from AT: FLAGS set (the rest 0), Pehtucl dead or not, the party's replies as PICKS."""

    def __init__(self, script, fields, at, flags=(), dead=True, picks=(), step=0, locals_=(), has=(), fight=0, long=0, phase=0, full=(), made=True, sent=0):
        self.ops = {o.at: o for o in gpl.decode(script, fields)}
        starts = sorted(self.ops)
        self.after = dict(zip(starts, starts[1:]))
        self.vars = {(13, f): 1 for f in flags} | {(14, n): 1 for n in locals_} | {(7, 13): step, (7, 3): phase, (10, messengers.LONG): long, (7, scriptfixes.MIRLON_SENT): sent}
        self.dead, self.picks, self.has, self.fight = dead, list(picks), dict(has), fight
        self.made, self.rolls = made, []  # (whether an ability check is made; who rolled, with what modifier, on what)
        self.full = set(full)  # (whose packs have no room)
        self.text, self.offered, self.did, self.stack, self.ifs, self.way = "", [], [], [], [], True
        while at is not None:
            at = self.step(at)

    def value(self, x):
        if x[0] == "n":
            return x[1]
        if x[0] == "var":
            if x[1:] == (137, 32):
                return self.fight
            return self.vars.get((x[1] & 0x7F, x[2]), 0)
        if x[0] == "op":
            return self.command(x[1])
        if x[0] == "expr":
            words = [str(int(y)) if isinstance(y, bool) else y if isinstance(y, str) else f"({self.value(y)})" for y in x[1]]
            return int(eval(" ".join(words)))  # (the game's words for it are Python's)
        return 0

    def command(self, op):
        if op.code == m.DISTANCE:
            return m.GONE_AWAY if self.dead and op.args[1] == ("n", -m.PEHTUCL) else 5
        if op.code == gpl.ABILITY_CHECK:
            self.rolls.append((op.args[0], *op.args[1:]))
            return int(self.made)
        if op.code == 0x33:  # (whether the party has it)
            return int((op.args[3][0][2][1], m.PARTY) in self.has)
        if op.code == 0x38:  # (a question: yes)
            return 1
        if op.code == m.TAKE:
            who = (op.args[1][1], self.value(op.args[2]))
            if who[1] == m.PARTY:
                who = next((h for h in self.has if h[0] == who[0] and h[1] >= 0), who)
            had = self.has.pop(who, 0)
            self.did.append(("take", *who, self.value(op.args[3]))) if had else None
            return had
        if op.code == GIVE:
            what, to = op.args[1][1], self.value(op.args[2])
            self.did.append((GIVE, 1, what, to, self.value(op.args[3])))
            if to in self.full:
                return 0
            self.has[what, to] = 1
            return 1
        return 0

    def step(self, at):
        op, on = self.ops[at], self.after.get(at)
        code, a = op.code, op.args
        if code == m.TEST:
            self.way = bool(self.value(a[0]))
        elif code == m.LOOP:
            return on if self.way else a[0][1]
        elif code == IF:
            self.ifs.append(self.way)
            return on if self.way else a[0][1]
        elif code == ELSE:  # (come to from the IF that failed, it does nothing)
            return a[0][1] if self.ifs[-1] else on
        elif code == ENDIF:
            self.ifs.pop()  # (one too many ends the game's script with BAD GPL EXIT)
        elif code == m.GOTO:
            return a[0][1]
        elif code == m.SAY and a[1][0] == "str":
            self.text += a[1][1]
        elif code == m.SET:
            value = self.value(a[0])
            self.vars[a[1][1:]] = int(bool(value)) if a[1][1] == 14 else value  # (14: one bit, as in the game)
        elif code == 0x13:
            self.stack.append(on)
            return a[0][1]
        elif code == m.RETURN:
            return self.stack.pop() if self.stack else None
        elif code == m.END or on is None:
            return None
        elif code in (m.TAKE, GIVE):
            self.command(op)
        elif code in (m.STOP, m.NEAR, 0x3C, 0x41):
            self.did.append((code, *[self.value(x) for x in a]))
        elif code == m.MENU:
            shown = [r for r in a[0]["replies"] if self.value(r["if"])]
            self.offered.append([r["text"][1] if r["text"][0] == "str" else r["text"] for r in shown])
            if not self.picks:
                return None
            pick = self.picks.pop(0)
            self.stack.append(on)
            return next(r["goto"][1] for r in shown if r["text"] == ("str", pick))
        elif code == 0x17:  # a SWITCH, its cases and its default
            self.case, self.met = self.value(a[0]), False
        elif code == 0x27:
            if self.value(a[0]) != self.case:
                return a[1][1]
            self.met = True
        elif code == 0x29 and self.met:
            return a[0][1]
        return on

    def bit(self, word_bit):
        """A bit of the messengers' long number."""
        return self.vars.get((10, messengers.LONG), 0) >> (16 * (word_bit[0] - messengers.WORD) + word_bit[1]) & 1


@unittest.skipUnless(os.path.isfile(os.path.join(SL, "GPLDATA.GFF")), "needs the game (DSUN_SL)")
class MirlonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(SL, "GPLDATA.GFF"), "rb") as f:
            raw = f.read()
        cls.stock, cls.fields = gpl.load_scripts(raw)
        cls.made = kalzith.script_chunks(raw)

    def run_(self, at, number=m.SCRIPT, **state):
        return Run(self.made["GPL ", number], self.fields, at, **state)

    def test_every_change_is_in_and_fits(self):
        ops = {o.at: o.code for o in gpl.decode(self.made["GPL ", m.SCRIPT], self.fields)}
        self.assertEqual({ops[at] for at in (*m.MENUS, *m.LEADING_ENDS, *(at for at, _, _ in m.CHANGES))}, {m.GOTO})

    def test_told_of_the_death(self):
        """On the way or in his cell; he says nothing of it by himself."""
        for flags in ((m.GEM_GIVEN, m.OFFERED), (m.GEM_GIVEN, m.LEADS, m.OFFERED)):
            with self.subTest(flags=flags):
                was = Run(self.stock["GPL ", m.SCRIPT], self.fields, TALK, flags=flags)
                run = self.run_(TALK, flags=flags, picks=(m.TELL,), long=KNOWS)
                self.assertEqual(run.offered[0], [m.TELL, *was.offered[0]])
                self.assertEqual(run.text, was.text + "".join(m.SCENE))
                self.assertTrue(run.bit(m.MOURNED))
                self.assertIn((m.STOP, -m.MIRLON), run.did)
                self.assertEqual(run.offered[1], [m.ASK_GEM, m.LEAVE])
                self.assertEqual(run.vars.get((13, m.LEADS), 0), int(m.LEADS in flags))  # (the guards ask it)

    def hands_it_over(self, *picks, **state):
        """The gem given in this talk, and then PICKS."""
        return self.run_(TALK, flags=(m.ESCAPE_TALK, m.OFFERED, 31), has={(-m.GEMS[0], m.PARTY): 1}, picks=(GEM, *picks), **state)

    def test_only_after_the_directions(self):
        """(Daaki's, 2027-01-01.) Not as the gem is given, but once he has said the way and the check is made."""
        run = self.hands_it_over(ASKS, m.TELL)
        self.assertIn(ASKS, run.offered[1])
        self.assertNotIn(m.TELL, run.offered[0] + run.offered[1])
        self.assertEqual(run.offered[2][0], m.TELL)
        self.assertEqual(run.rolls, [(m.ACTOR, ("n", m.AS_IT_IS), ("n", m.INT))])
        self.assertTrue(run.bit(m.MOURNED))

    def test_one_check_for_the_whole_game(self):
        run = self.hands_it_over(ASKS, REPEAT, made=False)
        self.assertEqual((len(run.rolls), run.bit(m.ROLLED), run.bit(m.KNOWS)), (1, 1, 0))
        self.assertFalse(any(m.TELL in menu for menu in run.offered))
        after = self.run_(TALK, flags=(m.GEM_GIVEN, m.OFFERED), long=run.vars[10, messengers.LONG])
        self.assertEqual(after.rolls, [])
        self.assertNotIn(m.TELL, after.offered[0])
        self.assertIn("  You're coming with me! ", after.offered[0])  # (he can still lead them there)

    def test_the_templar_killed_after_the_directions(self):
        """No check while he lives; at the next talk then."""
        run = self.hands_it_over(ASKS, dead=False)
        self.assertEqual((run.rolls, run.bit(m.HEARD), run.bit(m.ROLLED)), ([], 1, 0))
        later = dict(flags=(m.GEM_GIVEN, m.OFFERED), long=run.vars[10, messengers.LONG])
        self.assertEqual(self.run_(TALK, **later, dead=False).rolls, [])
        for made in (True, False):
            again = self.run_(TALK, **later, made=made)
            self.assertEqual((len(again.rolls), m.TELL in again.offered[0]), (1, made))

    def test_gone_that_way_needs_no_check(self):
        """Let in by Kurzak on his word, also after a check they failed; not if they never heard the way."""
        flags = (m.GEM_GIVEN, m.OFFERED)
        for before in ((m.HEARD, m.LET_IN), (m.HEARD, m.ROLLED, m.LET_IN)):
            run = self.run_(TALK, flags=flags, long=bits(*before), made=False)
            self.assertEqual((run.rolls, run.offered[0][0]), ([], m.TELL))
        self.assertNotIn(m.TELL, self.run_(TALK, flags=flags, long=bits(m.LET_IN)).offered[0])

    def test_let_in_and_offered(self):
        for flags, let_in in (((), 1), ((m.LEADS,), 0)):
            run = self.run_(0x7ED, number=m.KURZAK_SCRIPT, flags=flags, sent=1)
            self.assertEqual((run.bit(m.LET_IN), run.vars[7, 91], run.vars[7, 13]), (let_in, 12, 2))
        for flags, sent, met in (((), 0, 0), ((), 1, 1), ((m.LEADS,), 0, 1)):
            run = self.run_(0x302, number=m.OFFER_SCRIPT, flags=flags, sent=sent)
            self.assertEqual((run.bit(m.MET), run.vars[13, m.OFFERED]), (met, 1))

    def test_told_as_he_leads(self):
        for phase, line in ((2, "Sh! Keep quiet till we're past Kurzak."), (3, "Everything will be clear soon. Just keep going.")):
            state = dict(flags=(m.GEM_GIVEN, m.LEADS, m.OFFERED), phase=phase, long=KNOWS)
            run = self.run_(TALK, **state, picks=(m.TELL, m.LEAVE))
            self.assertEqual(run.offered, [[m.TELL, m.LEAVE], [m.ASK_GEM, m.LEAVE]])
            self.assertEqual(run.text, line + " " * (len(run.text) - len(line) - len("".join(m.SCENE))) + "".join(m.SCENE))
            run = self.run_(TALK, **state, picks=(m.LEAVE,))
            self.assertEqual((run.text.strip(), run.bit(m.MOURNED)), (line, 0))
            self.assertEqual(self.run_(TALK, **state, dead=False).offered, [])

    def test_not_told(self):
        """No plan made with him, or a party that hasn't heard his directions: his talk as the game has it."""
        for flags in ((), (m.OFFERED,), (m.ESCAPE_TALK, m.OFFERED), (m.GEM_GIVEN,), (m.LEADS, m.GEM_GIVEN), (m.GEM_GIVEN, m.OFFERED),
                      (m.LEADS, m.GEM_GIVEN, m.OFFERED)):
            with self.subTest(flags=flags):
                was, run = Run(self.stock["GPL ", m.SCRIPT], self.fields, TALK, flags=flags), self.run_(TALK, flags=flags)
                self.assertEqual((run.text, run.offered), (was.text, was.offered))

    def test_alive_as_the_game_has_it(self):
        ops = self.stock["GPL ", m.SCRIPT]
        for flags in ((), (m.ESCAPE_TALK,), (m.GEM_GIVEN,)):
            with self.subTest(flags=flags):
                was = Run(ops, self.fields, TALK, flags=flags, dead=False)
                now = self.run_(TALK, flags=flags, dead=False)
                self.assertEqual((now.text, now.offered), (was.text, was.offered))
                self.assertTrue(now.text)

    def test_the_gem_back(self):
        """From him, or from Merzol, whom the game's talk hands it to; once."""
        told = dict(flags=(m.GEM_GIVEN, m.OFFERED), picks=(m.TELL, m.ASK_GEM), long=KNOWS)
        for owner in (m.MIRLON, m.MERZOL):
            run = self.run_(TALK, **told, has={(-1081, -owner): 1})
            self.assertIn(m.GIVES_IT, run.text)
            self.assertIn(("take", -1081, -owner, 9999), run.did)
            self.assertIn((GIVE, 1, -1081, 0, 9999), run.did)
            self.assertTrue(run.bit(m.GEM_BACK))
            self.assertEqual(run.has, {(-1081, 0): 1})
        run = self.run_(TALK, **told)
        self.assertIn(m.HASNT_IT, run.text)
        self.assertTrue(run.bit(m.GEM_BACK))
        self.assertEqual(run.has, {})  # (the new one gone again)

    def test_the_gem_with_full_packs(self):
        """To the next member with room; with none it stays with whoever had it, and can be asked for again (#1951)."""
        told = dict(flags=(m.GEM_GIVEN, m.OFFERED), picks=(m.TELL, m.ASK_GEM), long=KNOWS)
        for gem in m.GEMS:
            for owner in (m.MIRLON, m.MERZOL):
                with self.subTest(gem=gem, owner=owner):
                    run = self.run_(TALK, **told, has={(-gem, -owner): 1}, full=(0, 1))
                    self.assertEqual((run.has, run.bit(m.GEM_BACK)), ({(-m.GEMS[0], 2): 1}, 1))
                    self.assertNotIn(m.TOO_FULL, run.text)
                    run = self.run_(TALK, **told, has={(-gem, -owner): 1}, full=range(4))
                    self.assertEqual((run.has, run.bit(m.GEM_BACK)), ({(-gem, -owner): 1}, 0))
                    self.assertIn(m.TOO_FULL, run.text)
                    self.assertNotIn(m.GIVES_IT, run.text)
                    again = self.run_(TALK, flags=told["flags"], picks=(m.ASK_GEM,), has=run.has, long=run.vars[10, messengers.LONG])
                    self.assertEqual((again.has, again.bit(m.GEM_BACK)), ({(-m.GEMS[0], 0): 1}, 1))

    def test_the_gem_stolen_and_full_packs(self):
        """(Codex's, of #1927.) With full packs nothing is said of whether he has it; with room, he says he hasn't."""
        told = dict(flags=(m.GEM_GIVEN, m.OFFERED), picks=(m.TELL, m.ASK_GEM), long=KNOWS)
        run = self.run_(TALK, **told, full=range(4))
        self.assertTrue(run.text.strip().endswith(m.TOO_FULL))
        self.assertNotIn(m.GIVES_IT, run.text)
        self.assertNotIn(m.HASNT_IT, run.text)
        self.assertEqual((run.has, run.bit(m.GEM_BACK)), ({}, 0))
        self.assertIn(m.HASNT_IT, self.run_(TALK, **told).text)

    def test_once_he_knows(self):
        knows = dict(long=1 << 16 + m.MOURNED[1])
        run = self.run_(TALK, flags=(m.GEM_GIVEN, m.OFFERED), **knows)
        self.assertEqual((run.text.strip(), run.offered), (m.AFTER, [[m.ASK_GEM, m.LEAVE]]))
        run = self.run_(DROPPED, has={(-1081, 0): 1}, **knows)
        self.assertEqual((run.text.strip(), run.has), (m.NO_BRIBE, {(-1081, 0): 1}))
        self.assertIn(("take", -1081, 0, -m.MIRLON), self.run_(DROPPED, has={(-1081, 0): 1}).did)

    def test_the_gem_goes_to_him(self):
        """(The game's talk gives it to Merzol.)"""
        run = self.run_(0xFD6 + 1, dead=False)
        ops = [o for o in gpl.decode(self.made["GPL ", m.SCRIPT], self.fields) if o.code == m.TEST and "code=92" in str(o.args)
               and "('n', 32766)" in str(o.args) and "('n', 9999)" not in str(o.args) and o.at >= len(self.stock["GPL ", m.SCRIPT])]
        self.assertEqual(len(ops), 2)
        self.assertTrue(all(f"('n', {-m.MIRLON})" in str(o.args) for o in ops))
        self.assertTrue(run.text.startswith("Good, I'll take that."))

    def test_the_scene_at_the_templars(self):
        both = dict(flags=(m.LEADS, m.GEM_GIVEN, m.OFFERED), step=8)
        run = self.run_(m.SCENE_AT, **both)
        self.assertEqual(run.text, "".join(m.SCENE))
        self.assertNotIn(0x41, [d[0] for d in run.did])  # (no alarm)
        self.assertEqual(self.run_(m.SCENE_AT, **both, dead=False).text, "")
        run = self.run_(m.SCENE_AT, **both, fight=1)  # (waits for the fight's end)
        self.assertEqual((run.text, [d[0] for d in run.did]), ("", [m.NEAR]))
        run = self.run_(m.SCENE_AT, flags=(m.LEADS, m.GEM_GIVEN), step=8)  # (no offer heard: the game's, alarm and all)
        self.assertEqual((run.text, run.bit(m.MOURNED)), ("".join(m.SCENE), 1))
        self.assertIn((0x41, -m.MIRLON), run.did)

    def test_his_way_ends(self):
        """Past the last square he stops, where the game walks him to (0, 0)."""
        self.assertEqual(self.run_(WAY, step=8).did, [(m.STOP, -m.MIRLON)])
        self.assertNotIn((m.STOP, -m.MIRLON), self.run_(WAY, step=5).did)

    def test_whose_gem(self):
        for flags, words in (((), "It was owned by a slave named Semyon -- he's chained up in the arena. It's probably still on his body."),
                             ((semyon.PLACED, semyon.LEFT), m.SEMYON_BACK), ((semyon.PLACED, semyon.LEFT, semyon.DIED), m.SEMYON_GONE),
                             *(((flag,), m.SEMYON_WAS) for flag in m.SEMYON_LOOSE if flag != semyon.PLACED)):
            with self.subTest(flags=flags):
                run = self.run_(0x1219, flags=flags, dead=False)
                self.assertEqual(" ".join(run.text.split()), words)
                self.assertEqual(run.vars[13, 31], 1)

    def test_bits_are_free(self):
        theirs = {leftovers.SKULL_GIVEN, leftovers.WELL_CLEAN, leftovers.WELL_THANKED, leftovers.FORGED, (messengers.WORD + 1, 12)}
        theirs |= {messengers.LEFT_LYING, *(messengers.intercepted(n + 1) for n in range(messengers.LETTERS)),
                   *(messengers._bit(p, which) for p in messengers.PEOPLE for which in range(4))}
        ours = [m.MOURNED, m.GEM_BACK, m.HEARD, m.ROLLED, m.KNOWS, m.LET_IN, m.MET]
        self.assertEqual(len(set(ours)), len(ours))
        self.assertFalse(set(ours) & theirs)

    def test_lines_fit(self):
        for line in (m.AFTER, m.GIVES_IT, m.TOO_FULL, m.HASNT_IT, m.NO_BRIBE, m.SEMYON_WAS, m.SEMYON_BACK, m.SEMYON_GONE):
            self.assertLessEqual(len(line), 170)
            self.assertTrue(line.isascii())
        self.assertRegex(m.ASK_GEM, r"^  \S.{0,45}$")

    def test_not_the_games_script(self):
        self.assertEqual(m.script_chunks({("GPL ", m.SCRIPT): b"\x31"}, self.fields, {}), {})


if __name__ == "__main__":
    unittest.main()
