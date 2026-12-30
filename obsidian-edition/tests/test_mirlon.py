"""Mirlon and the pens' others once Pehtucl is dead or Semyon free (mirlon.py), with the game's files: the
scripts run as the game runs them, for what is said and done."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import gpl, kalzith, leftovers, messengers, mirlon as m, pensasks, semyon  # noqa: E402

SL = os.environ.get("DSUN_SL", "")
ELSE = 0x3F
TALK, WAY, DROPPED = 0x349, 0x1525, 1  # (script 143's: his talk, his walk's script, the gem dropped on him)


class Run:
    """SCRIPT run from AT: FLAGS set (the rest 0), Pehtucl dead or not, the party's replies as PICKS."""

    def __init__(self, script, fields, at, flags=(), dead=True, picks=(), step=0, locals_=(), has=(), fight=0, ifs=()):
        self.ops = {o.at: o for o in gpl.decode(script, fields)}
        starts = sorted(self.ops)
        self.after = dict(zip(starts, starts[1:]))
        self.vars = {(13, f): 1 for f in flags} | {(14, n): 1 for n in locals_} | {(7, 13): step}
        self.dead, self.picks, self.has, self.fight = dead, list(picks), dict(has), fight
        self.text, self.offered, self.did, self.stack, self.ifs, self.way = "", [], [], [], list(ifs), True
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
        if op.code == m.TAKE:
            who = (op.args[1][1], self.value(op.args[2]))
            had = self.has.pop(who, 0)
            self.did.append(("take", *who, self.value(op.args[3]))) if had else None
            return had
        return 0

    def step(self, at):
        op, on = self.ops[at], self.after.get(at)
        code, a = op.code, op.args
        if code == m.TEST:
            self.way = bool(self.value(a[0]))
        elif code == m.LOOP:
            return on if self.way else a[0][1]
        elif code == m.IF:
            self.ifs.append(self.way)
            return on if self.way else a[0][1]
        elif code == ELSE:  # (come to from the IF that failed, it does nothing)
            return a[0][1] if self.ifs[-1] else on
        elif code == m.ENDIF:
            self.ifs.pop()  # (one too many ends the game's script with BAD GPL EXIT)
        elif code == m.GOTO:
            return a[0][1]
        elif code == m.SAY and a[1][0] == "str":
            self.text += a[1][1]
        elif code == m.SET:
            self.vars[a[1][1:]] = self.value(a[0])
        elif code == 0x13:
            self.stack.append(on)
            return a[0][1]
        elif code == m.RETURN:
            return self.stack.pop() if self.stack else None
        elif code == m.END or on is None:
            return None
        elif code == m.TAKE:
            self.command(op)
        elif code in (m.GIVE, m.STOP, m.NEAR, 0x3C, 0x41):
            self.did.append((code, *[self.value(x) for x in a]))
        elif code == m.MENU:
            shown = [r for r in a[0]["replies"] if self.value(r["if"])]
            self.offered.append([r["text"][1] if r["text"][0] == "str" else r["text"] for r in shown])
            if not self.picks:
                return None
            pick = self.picks.pop(0)
            self.stack.append(on)
            return next(r["goto"][1] for r in shown if r["text"] == ("str", pick))
        elif code == 0x17:  # (a SWITCH's cases aren't followed)
            return None
        return on

    def bit(self, word_bit):
        """A bit of the messengers' long number."""
        return self.vars.get((10, messengers.LONG), 0) >> (16 + word_bit[1]) & 1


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
        """Dinos's and the Trustee's scripts are the longest there are: a part that no longer fits is left out."""
        ops = {o.at: o.code for o in gpl.decode(self.made["GPL ", m.SCRIPT], self.fields)}
        self.assertEqual({ops[at] for at, _, _ in m.CHANGES}, {m.GOTO})
        for number, first, _, _ in m.OTHERS:
            at = next(o.at for o in gpl.decode(self.stock["GPL ", number], self.fields) if o.args[1:] == [("str", first)])
            self.assertLessEqual(len(self.made["GPL ", number]), pensasks.LONGEST)
            self.assertNotEqual(self.made["GPL ", number][at:at + 100], self.stock["GPL ", number][at:at + 100])

    def test_his_patron_dead(self):
        for flags in ((m.GEM_GIVEN,), (m.GEM_GIVEN, m.LEADS, m.OFFERED), (m.ESCAPE_TALK,), (m.GEM_EARLY,)):
            with self.subTest(flags=flags):
                run = self.run_(TALK, flags=flags)
                self.assertEqual(run.text, "".join(m.SCENE))
                self.assertTrue(run.bit(m.MOURNED))
                self.assertIn((m.STOP, -m.MIRLON), run.did)
                self.assertEqual(run.offered, [] if flags == (m.ESCAPE_TALK,) else [[m.ASK_GEM, m.LEAVE]])
                self.assertEqual(run.vars.get((13, m.LEADS), 0), int(m.LEADS in flags))  # (the guards ask it)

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
        for owner in (m.MIRLON, m.MERZOL):
            run = self.run_(TALK, flags=(m.GEM_GIVEN,), picks=(m.ASK_GEM,), has={(-1081, -owner): 1})
            self.assertIn(m.GIVES_IT, run.text)
            self.assertIn(("take", -1081, -owner, 9999), run.did)
            self.assertIn((m.GIVE, 1, -1081, 0, 9999), run.did)
            self.assertTrue(run.bit(m.GEM_BACK))
        run = self.run_(TALK, flags=(m.GEM_GIVEN,), picks=(m.ASK_GEM,))
        self.assertIn(m.HASNT_IT, run.text)
        self.assertNotIn(m.GIVE, [d[0] for d in run.did])

    def test_the_gem_goes_to_him(self):
        """(The game's talk gives it to Merzol.)"""
        run = self.run_(0xFD6 + 1, dead=False)
        ops = [o for o in gpl.decode(self.made["GPL ", m.SCRIPT], self.fields) if o.code == m.TEST and "code=92" in str(o.args)
               and "('n', 32766)" in str(o.args) and o.at >= len(self.stock["GPL ", m.SCRIPT])]
        self.assertEqual(len(ops), 2)
        self.assertTrue(all(f"('n', {-m.MIRLON})" in str(o.args) for o in ops))
        self.assertTrue(run.text.startswith("Good, I'll take that."))

    def test_no_plan_and_no_bribe(self):
        run = self.run_(TALK, picks=("  Let's talk escape.",))
        self.assertTrue(run.text.rstrip().endswith(m.NO_PLAN))
        self.assertNotIn("  Let's talk escape.", run.offered[1])
        run = self.run_(DROPPED, has={(-1081, 0): 1})
        self.assertEqual((run.text.strip(), run.has), (m.NO_BRIBE, {(-1081, 0): 1}))
        self.assertIn(("take", -1081, 0, -m.MIRLON), self.run_(DROPPED, dead=False, has={(-1081, 0): 1}).did)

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
        self.assertEqual(self.run_(WAY, step=5).did, [])

    def test_whose_gem(self):
        for flags, words in (((), "It was owned by a slave named Semyon -- he's chained up in the arena. It's probably still on his body."),
                             ((semyon.PLACED, semyon.LEFT), m.SEMYON_HERE), ((semyon.PLACED, semyon.DIED), m.SEMYON_DEAD),
                             *(((flag,), m.SEMYON_FREE) for flag in m.SEMYON_LOOSE)):
            with self.subTest(flags=flags):
                run = self.run_(0x1219, flags=flags, dead=False)
                self.assertEqual(" ".join(run.text.split()), words)
                self.assertEqual(run.vars[13, 31], 1)

    def test_the_others(self):
        for number, first, count, said in m.OTHERS:
            ops = list(gpl.decode(self.stock["GPL ", number], self.fields))
            i = next(i for i, o in enumerate(ops) if o.args[1:] == [("str", first)])
            game = " ".join("".join(o.args[1][1] for o in ops[i:i + count]).split())
            for dead in (False, True):
                with self.subTest(number=number, dead=dead):
                    text = " ".join(self.run_(ops[i].at, number=number, dead=dead, ifs=(True,)).text.split())  # (Dinos's is in an IF)
                    if dead:
                        self.assertFalse(text.startswith(game))
                        self.assertNotIn("the templar,", text)
                    else:
                        self.assertTrue(text.startswith(game), text)

    def test_bits_are_free(self):
        theirs = {leftovers.SKULL_GIVEN, leftovers.WELL_CLEAN, leftovers.WELL_THANKED, leftovers.FORGED, (messengers.WORD + 1, 12)}
        self.assertFalse({m.MOURNED, m.GEM_BACK} & theirs)

    def test_lines_fit(self):
        for line in (m.AFTER, m.GIVES_IT, m.HASNT_IT, m.NO_PLAN, m.NO_BRIBE, m.SEMYON_DEAD, m.SEMYON_HERE, m.SEMYON_FREE):
            self.assertLessEqual(len(line), 170)
            self.assertTrue(line.isascii())
        self.assertRegex(m.ASK_GEM, r"^  \S.{0,45}$")

    def test_not_the_games_script(self):
        self.assertEqual(m.script_chunks({("GPL ", m.SCRIPT): b"\x31"}, self.fields, {}), {})


if __name__ == "__main__":
    unittest.main()
