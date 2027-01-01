"""Walk the repaired GOG conversations. Answers are destinations in the game's
menus, so each choice must actually be offered. Keep saved state between talks.
"""
import operator
import os
from collections import Counter
from pathlib import Path
import unittest

from dsloader import gpl, ravscripts, scriptfixes


class Talk:
    """The GPL subset used here. Model the party and map inputs, follow the
    decoded tests, calls, replies and awards. Ignore presentation and animation.
    """
    operators = {"<=": operator.le, "==": operator.eq, "!=": operator.ne, ">": operator.gt, "<": operator.lt,
                 "+": operator.add, "-": operator.sub, "*": operator.mul, "&": operator.and_,
                 "|": operator.or_, "^": operator.xor, "and": lambda a, b: a and b, "or": lambda a, b: a or b}

    def __init__(self, scripts, *flags):
        self.scripts = scripts
        self.flags = {n: 1 for n in flags}
        self.numbers, self.inventory, self.distances = {}, Counter(), {}
        self.xp, self.visits, self.moves = [], [], []
        self.fields, self.squares, self.made = {}, {}, False
        self.disarm = True
        self.money, self.take_limit, self.near = 0, 32767, 999
        self.fighting = 0  # (N32: talked to in a fight)

    def value(self, t):
        if t[0] == "n":
            return t[1]
        if t[0] == "var":
            return self.bank[t[1] & 127].get(t[2], 0)
        if t[0] == "field":
            return self.fields.get((t[1], *t[2]), 0)
        if t[0] == "op":
            return self.action(t[1])
        assert t[0] == "expr", t
        parts = iter(t[1])

        def term():
            part = next(parts)
            return expression() if part == "(" else self.value(part)

        def expression():
            result = term()
            for op in parts:
                if op == ")":
                    break
                result = self.operators[op](result, term())
            return result
        return expression()

    def action(self, op):
        a = op.args
        if op.code in (30, 31):
            return self.value(a[0])
        if op.code == 82:
            return 1
        if op.code == 57:
            return 1
        if op.code == 34 and self.value(a[0]) == 3:
            return self.disarm
        if op.code == 34 and self.value(a[0]) == 48:  # what a talk keeps on the creature
            return 0
        if op.code == 128:
            return self.distances.get(self.value(a[1]), self.near)
        if op.code == 51:
            return self.inventory[self.value(a[3][0][2])]
        if op.code == 56:
            return self.answers.pop(0)
        if op.code == 73:  # no spent wand in the templar's possessions
            return 0
        if op.code == 65:
            return self.distances.get(self.value(a[0]), 999) < 999
        if op.code == 92:
            item = self.value(a[1])
            taken = min(self.take_limit, self.value(a[0]), self.inventory[item])
            self.inventory[item] -= taken
            return taken
        raise AssertionError(op)

    def run(self, script, at, *choices, answers=()):
        self.bank = {10: {}, 5: {}, 1: {}, 6: {}, 2: {}, 7: self.numbers, 9: {37: 1, 38: 2, 32: self.fighting}, 13: self.flags, 14: {}}
        self.answers, self.menus, self.wordless = list(answers), [], []  # (WORDLESS: replies shown with an empty line)
        replies, stack, switches, tests, kept = list(choices), [], [], [], {}
        for _ in range(1500):
            self.visits.append((script, at))
            op, at = self.scripts[script][at]
            code, a = op.code, op.args
            if code == 24:
                test = self.value(a[0])
            elif code == 62:
                # The game keeps the test's low byte for the ELSE, and a false IF goes to the ELSE or ENDIF itself.
                tests.append(test & 255)
                if not test:
                    at = a[0][1]
            elif code == 63:
                if tests[-1]:
                    at = a[0][1]
            elif code == 103:
                tests.pop()  # (none left: the game ends the script)
            elif code == 100 or (code == 99 and not test):
                at = a[0][1]
            elif code == 22 and a[1][0] == "field":
                self.fields[a[1][1], *a[1][2]] = self.value(a[0])
            elif code == 22:
                self.bank[a[1][1] & 127][a[1][2]] = self.value(a[0])
            elif code == 123:
                self.bank[a[0][1] & 127][a[0][2]] = self.value(a[0]) - self.value(a[1])
            elif code == 122:
                self.bank[a[0][1] & 127][a[0][2]] = self.value(a[0]) + self.value(a[1])
            elif code == 23:
                switches.append([self.value(a[0]), False])
            elif code == 39:
                if switches[-1][0] != self.value(a[0]):
                    at = a[1][1]
                else:
                    switches[-1][1] = True
            elif code == 41:  # none of the cases
                if switches[-1][1]:
                    at = a[0][1]
            elif code == 97:
                switches.pop()
            elif code in (19, 20, 72):
                stack.append((script, at, tests[:]))
                if code == 72:
                    offered = [r["goto"][1] for r in a[0]["replies"] if self.value(r["if"])]
                    self.offered = offered
                    self.menus.append(offered)
                    self.wordless += [r["goto"][1] for r in a[0]["replies"] if self.value(r["if"])
                                      and r["text"][:2] == ("var", 129) and not self.bank[1].get(r["text"][2])]
                    assert replies and replies[0] in offered, (script, op.at, replies, offered)
                    at = replies.pop(0)
                else:
                    at = a[0][1]
                    if code == 20:
                        script = a[1][1]
            elif code in (49, 53) or (code == 25 and not stack):
                assert not replies and not self.answers, (replies, self.answers)
                return
            elif code in (21, 25):
                back, at, tests = stack.pop()
                # Back from another script the game clears the locals (0D0BEh). A 34 of 29 before the call and of 30
                # after it, the sequel's alone, keep them.
                if back != script:
                    for local in (1, 2, 5, 14):
                        self.bank[local].clear()
                script = back
            elif code == 10 and a[0][0] == "var":
                self.bank[a[0][1] & 127][a[0][2]] = a[1][1]
            elif code == 6:
                self.bank[a[0][1] & 127][a[0][2]] = self.value(a[0]) + 1
            elif code == 3:
                self.bank[a[0][1] & 127][a[0][2]] = self.value(a[0]) - 1
            elif code == 12:
                self.money += self.value(a[0])
            elif code == 33:
                self.xp.append(tuple(map(self.value, a)))
            elif code == 9:  # where a thing stands
                self.bank[9][33] = self.squares.get(a[0][2] if len(a[0]) > 2 else -a[0][1], 0)
            elif code == 37:
                self.made = True
            elif code == 60:
                self.moves.append(tuple(map(self.value, a)))
            elif code in (65, 92):
                self.action(op)
            elif code == 34 and a[0] == ("n", 29):
                kept = {local: dict(self.bank[local]) for local in (1, 2, 5, 14)}
            elif code == 34 and a[0] == ("n", 30):
                self.bank.update(kept)
            elif code not in (8, 10, 27, 28, 29, 34, 42, 57, 64, 79, 80, 81, 84, 93, 94, 99, 111):
                raise AssertionError((script, op))
        raise AssertionError(self.visits[-15:])


def scripts(folder, numbers, wake=False):
    data = (Path(folder) / "GPLDATA.GFF").read_bytes()
    if wake:
        data = ravscripts.script_fixed(data)[0]
    chunks, types = gpl.load_scripts(data)
    if not wake:
        chunks.update(scriptfixes.script_chunks(chunks, {}))
    result = {}
    for i in numbers:
        ops = gpl.decode(chunks["GPL ", i], types)
        result[i] = {op.at: (op, after.at) for op, after in zip(ops, ops[1:] + [ops[-1]])}
    return result


@unittest.skipUnless(os.environ.get("DSUN_SL"), "requires Shattered Lands")
class SpringsAndWarrens(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.code = scripts(os.environ["DSUN_SL"], (74, 120, 125, 128, 148, 153, 164))
        data = (Path(os.environ["DSUN_SL"]) / "GPLDATA.GFF").read_bytes()
        chunks, types = gpl.load_scripts(data)
        cls.handlers = {}
        for op in gpl.decode(chunks["MAS ", 6], types):
            if op.code in (101, 102):
                at, script, kind = (t[1] for t in op.args)
                cls.handlers[op.code, kind] = script, at
            if op.code == 112:
                tool, kind, at, script = (t[1] for t in op.args)
                cls.handlers[tool, kind] = script, at

    def dome(self, game, domes, index, event, *choices):
        # Dispatch using the actual region bindings, retaining each object's
        # kind across visits. Picks use the second object as their target.
        target = 32808 if event < 0 else 32807
        game.fields[32807, 72] = event
        game.fields[target, 72] = domes[index]
        game.squares = {39 if event > 0 else 40: (17, 65)[index]}
        script, at = self.handlers[event, domes[index]]
        game.made = False
        game.run(script, at, *choices)
        if not game.made:  # (making the ambush loads the area again, and what the script changed is lost: played)
            domes[index] = game.fields[target, 72]

    def test_domes(self):
        for event in (102, 101, -1381, -1382):
            game = Talk(self.code)
            domes = [-2028, -2028]
            self.dome(game, domes, 0, event)  # missed the cord
            game.fields[32805, 26] = 18
            self.dome(game, domes, 0, event, 1916)  # leave
            self.dome(game, domes, 0, event, 1471)
            self.dome(game, domes, 0, 102)
            self.dome(game, domes, 0, 101)
            self.assertEqual(domes, [-2025, -2028])
            self.dome(game, domes, 0, -1381 if event > 0 else -1382)
            self.assertEqual(domes, [-2027, -2028])
            self.assertEqual(game.xp, [(1, 500)])
            self.dome(game, domes, 1, 102, 1471)
            self.assertEqual(game.xp, [(1, 500)] * 2)

    def test_sprung_domes(self):
        for first in (0, 1):
            for event in (102, 101, -1381, -1382):
                for choice in (1471, 1636):
                    game = Talk(self.code)
                    domes = [-2028, -2028]
                    game.fields[32805, 26] = 18
                    game.disarm = False
                    self.dome(game, domes, first, event, choice)
                    self.assertTrue(game.made)
                    game.disarm = True
                    self.dome(game, domes, first, 101)  # an ordinary dome, whatever touches it next
                    self.dome(game, domes, first, -1381)
                    self.assertEqual((domes[first], domes[1 - first]), (-2027, -2028))
                    self.assertEqual(game.xp, [])
                    self.dome(game, domes, 1 - first, event, 1471)  # the other dome still pays
                    self.assertEqual(game.xp, [(1, 500)])

    def test_sprung_dome_picked_first(self):
        for tool in (-1381, -1382):
            game = Talk(self.code)
            domes = [-2028, -2028]
            game.fields[32805, 26] = 18
            self.dome(game, domes, 1, tool, 1636)
            self.dome(game, domes, 1, tool)
            self.assertEqual((domes, game.xp), ([-2028, -2027], []))

    def test_both_clearances(self):
        for wand in (False, True):
            for alliance in (False, True):
                with self.subTest(wand=wand, alliance=alliance):
                    game = Talk(self.code, 486)
                    game.flags[135] = int(alliance)
                    game.distances[-97] = 3
                    choices = [2404, 2566, 2649] if alliance else []
                    if wand:
                        game.inventory[-30120] = 1
                        game.run(153, 96, 1330, 1867, 1963, *choices, answers=[1])
                        self.assertEqual(game.inventory[-30120], 0)
                    else:
                        game.flags[5] = 1
                        game.run(148, 1924, *choices)
                    self.assertIn((61, 2, -97), game.moves)
                    self.assertTrue(game.flags[485])
                    self.assertEqual(bool(game.flags.get(484)), alliance)
                    game.run(128, 60)
                    self.assertEqual(game.xp, ([(32766, 500)] if alliance else []) +
                                     [(32766, 6000 if wand else 4000)])

    def test_no_worker_left(self):
        game = Talk(self.code, 135, 5)
        game.run(148, 1924)
        self.assertEqual(game.xp, [(32766, 4000)])
        self.assertNotIn(484, game.flags)

    def test_saved_after_the_fight(self):
        for answers in ((2566, 2649), (2529,), (2404, 2746)):
            game = Talk(self.code, 135, 485)
            game.run(128, 60, *answers)
            game.run(128, 60)
            self.assertTrue(game.flags[483])
            self.assertEqual(game.xp, [(32766, 500)] if 2649 in answers else [])

    def test_chief(self):
        for questions in ([], [5128], [4579, 8455], [4579, 7396, 8455, 7844, 8333]):
            game = Talk(self.code, 436)
            game.run(120, 1, 4972, *questions, 5301, 5948)
            game.run(120, 1, 5948)
            self.assertEqual(game.xp, [(32766, 500)])
            self.assertTrue(game.flags[479])

    def test_chief_old_save_and_refusal(self):
        game = Talk(self.code, 440, 450)
        game.run(120, 1, 4972, 5301, 5948)
        self.assertEqual(game.xp, [(32766, 500)])
        game = Talk(self.code)
        game.run(120, 1, 5694, 5948, answers=[0])
        self.assertTrue(game.flags[480])
        game.run(120, 1, 5948)
        self.assertNotIn((125, 287), game.visits[game.visits.index((125, 1438)):])
        self.assertEqual(game.xp, [])

    def test_rescued(self):
        game = Talk(self.code, 440, 449, 431)
        game.run(120, 1, 5948)
        game.run(120, 1)
        self.assertTrue(game.flags[464])
        self.assertEqual(game.xp, [(32766, 5000)])


class AfterAShop(unittest.TestCase):
    """The shop's screen clears the talk's box: words have to follow it, or the menu comes back under an empty one."""

    def spoken(self, code, script, shop):
        """The first words from SHOP on, straight through the script's jumps, or None at its return."""
        at = shop
        for _ in range(40):
            op, at = code[script][at]
            if op.code in (21, 25, 49):
                return None
            if op.code == 100:
                at = op.args[0][1]
            if op.code == 79 and op.args[1][0] == "str":
                return op.args[1][1]
        return None

    @unittest.skipUnless(os.environ.get("DSUN_SL"), "requires Shattered Lands")
    def test_kel(self):
        code = scripts(os.environ["DSUN_SL"], (25,))
        self.assertEqual(self.spoken(code, 25, 0x590), scriptfixes.KEL_BUYS)

    @unittest.skipUnless(os.environ.get("DSUN_WOTR"), "requires Wake of the Ravager")
    def test_road_traders_and_jann(self):
        code = scripts(os.environ["DSUN_WOTR"], (43, 54), True)
        self.assertEqual(self.spoken(code, 43, 0x647), ravscripts.TRADER_ASKS)
        repair = next(r for r in ravscripts.SCRIPT_DETOURS if r.what == "jann_no_gift")
        spoken = next(op.at for op, _ in code[54].values() if op.code == 79 and op.args[1] == ("str", ravscripts.JANN_ASKS))
        thanks = 0x1F82
        # what the gifts are worth now, what they were worth before, and whether he turned one down
        for now, before, refused, asks, thanked in ((0, 0, 0, 1, 0), (5, 5, 0, 1, 0), (0, 0, 1, 0, 0), (9, 5, 0, 0, 1)):
            with self.subTest(now=now, before=before, refused=refused):
                game = Talk(code)
                game.numbers.update({18: now, 26: before})
                bank = {10: {}, 5: {}, 1: {}, 6: {}, 2: {}, 7: game.numbers, 9: {}, 13: game.flags, 14: {43: refused}}
                seen, at = [], repair.at
                game.bank, test = bank, 0
                while at != 0x1FC7 and at != thanks:
                    seen.append(at)
                    op, at = code[54][at]
                    if op.code == 24:
                        test = game.value(op.args[0])
                    elif (op.code == 62 and not test) or op.code == 100:
                        at = op.args[0][1]
                self.assertEqual((spoken in seen, at == thanks), (bool(asks), bool(thanked)))


@unittest.skipUnless(os.environ.get("DSUN_WOTR"), "requires Wake of the Ravager")
class Wake(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.code = scripts(os.environ["DSUN_WOTR"], (27, 69, 70, 104, 150, 264), True)

    def test_limited_then_proof(self):
        for stage, picks in ((0, 2), (1, 1), (2, 3)):
            game = Talk(self.code)
            game.numbers.update({41: 2, 46: stage})
            game.run(69, 1)
            self.assertEqual((game.numbers[14], game.numbers[46]), (picks, 4))
            self.assertEqual(game.xp, [(32766, 3000 * picks)])
            game.numbers[14] = 0
            game.run(69, 1, 655)
            game.inventory[-30052] = 1
            game.run(69, 1, 835)
            self.assertNotIn((70, 1094), game.visits)
            self.assertEqual(game.numbers[46], 4)
            game.run(69, 1, 335)
            self.assertEqual(game.inventory[-30052], 0)
            self.assertEqual(game.numbers[46], 5)
            game.run(69, 1)
            self.assertEqual(game.visits.count((70, 1094)), 2)
            self.assertEqual(sum(x for _, x in game.xp[1:]), 75000)

    def test_old_premature_thanks(self):
        game = Talk(self.code, 175)
        game.numbers.update({46: 4, 14: 1})
        game.run(69, 1, 745)
        self.assertNotIn((70, 1094), game.visits)
        self.assertEqual(game.numbers[14], 1)
        game.inventory[-30052] = 1
        game.run(69, 1, 335)
        self.assertIn((70, 1094), game.visits)

    def test_hide_sales(self):
        for item, offer, paid in ((-3019, 4114, 128), (-3335, 4260, 512)):
            game = Talk(self.code)
            game.numbers[86] = 32
            game.inventory[item] = 2
            game.run(150, 1, offer, offer, 2454, answers=[0, 1])
            self.assertNotIn(offer, game.offered)
            self.assertEqual(game.money, 2000)
            self.assertTrue(game.numbers[86] & paid)
            for qty in (2, 1):
                game.inventory[item] = qty
                game.run(150, 1, offer, offer, 2454, answers=[0, 1])
                self.assertNotIn(offer, game.offered)
                self.assertEqual(game.inventory[item], 0)
            self.assertEqual(game.money, 5000)
            self.assertEqual(game.xp, [(32766, 30000)])

    def test_hides_remaining(self):
        for paid in (0, 128):
            game = Talk(self.code)
            game.numbers[86] = 32 | paid
            game.inventory.update({-3019: 3, -3335: 1})
            for limit in (0, 1):
                game.take_limit = limit
                game.run(150, 1, 4114, 4260, 2454, answers=[1, 0])
                self.assertIn(4114, game.offered)
                self.assertIn(4260, game.offered)
                self.assertEqual(game.money, 1000 if paid and limit else 0)
                self.assertEqual(len(game.xp), int(not paid and limit))
            self.assertEqual(game.inventory[-3019], 2)

    def test_no_second_first_deal(self):
        for offer, paid in ((4114, 128), (4260, 512)):
            for answer in (0, 1):
                game = Talk(self.code)
                game.numbers[86] = 32 | 128 | 512
                game.inventory.update({-3019: 2, -3335: 2})
                game.run(150, 1, offer, 2454, answers=[answer])
                self.assertEqual((game.money, game.xp, len(game.answers)), (2000 * answer, [], 0))

    def test_generoe_pays_once(self):
        game = Talk(self.code)
        game.near = 1
        game.run(264, 132)
        self.assertEqual(game.xp, [(32766, 5000)])
        self.assertTrue(game.flags[598])
        game.run(264, 132)
        self.assertEqual(game.xp, [(32766, 5000)])

    def test_asquir(self):
        game = Talk(self.code)
        game.run(104, 1, 863, 967)
        self.assertTrue(game.numbers[20] & 2)
        game.run(104, 1, 2999, 5425)  # failed Charisma
        self.assertEqual(game.xp, [])
        game.fields[32805, 31] = 18
        game.run(104, 1, 2999)
        self.assertEqual(game.xp, [(1, 250)])
        game.run(104, 1, 2999)
        self.assertEqual(game.visits.count((104, 3016)), 2)
        self.assertEqual(game.xp, [(1, 250)])
        game.run(104, 1, 1506)  # How did you die?
        self.assertEqual(game.xp, [(1, 250)] * 2)

    def test_asquir_pays_each_question_once(self):
        chunks, types = gpl.load_scripts((Path(os.environ["DSUN_WOTR"]) / "GPLDATA.GFF").read_bytes())
        places = [op.at for op in gpl.decode(chunks["GPL ", 104], types) if op.code == 19 and op.args[0][1] == 7156]
        self.assertEqual(len(places), 15)
        game = Talk(self.code)
        for visit in range(2):
            for at in places:
                self.check(game, at, calm=False)
                self.assertEqual(len(game.xp), 15 if visit else places.index(at))
                self.check(game, at, calm=True)
                self.assertEqual(len(game.xp), 15 if visit else places.index(at) + 1)
        self.assertEqual(set(game.xp), {(1, 250)})

    def check(self, game, at, calm):
        """Asquir's Charisma check as the question at AT asks it, up to its answer."""
        game.fields[32805, 31] = 18 if calm else 0
        code, after = self.code[104], at + 3
        held = code[after]
        code[after] = held[0]._replace(code=49, args=[]), after
        try:
            game.run(104, at)
        finally:
            code[after] = held
        self.assertEqual(bool(game.bank[14].get(33)), calm)


class NoReplyLeft(unittest.TestCase):
    """The two talks that ran a menu with no line on (playtest/logs/2026-12-30-stuck-talks.md)."""

    @unittest.skipUnless(os.environ.get("DSUN_SL"), "requires Shattered Lands")
    def test_kalinin_with_everyone_dead(self):
        code = scripts(os.environ["DSUN_SL"], (208, 210))
        game = Talk(code, 316, 9)
        game.fields[32805, 28] = 18
        game.run(208, 0x9E0, 3655, 1916)  # ("It was a big battle. I tried to save them.", believed)
        self.assertEqual(game.menus[0], [3655, 3890])
        self.assertEqual(len(game.xp), 1)
        game = Talk(code, 316, 9)
        game.run(208, 0x9E0, 3890)  # ("I killed them like I'm going to kill you!")
        self.assertIn((210, 993), game.visits)

    @unittest.skipUnless(os.environ.get("DSUN_WOTR"), "requires Wake of the Ravager")
    def test_asim_drac_in_a_fight(self):
        code = scripts(os.environ["DSUN_WOTR"], (57,), True)
        game = Talk(code)
        game.fighting = 1
        game.run(57, 1, 1531, 3275, 3450, 4650)
        self.assertEqual(game.menus[0], [1439, 1505, 1531])
        self.assertTrue(all(game.menus))
        self.assertIn(4650, game.menus[1])
        for reply in (1439, 1505):
            game = Talk(code)
            game.fighting = 1
            game.run(57, 1, reply)


class RedEgg(unittest.TestCase):
    """Traxiss's red egg gives one of Notaku's eggs, however far off its script thinks it lies."""

    def test_taken(self):
        if not os.environ.get("DSUN_WOTR"):
            self.skipTest("requires DSUN_WOTR")
        game = Talk(scripts(os.environ["DSUN_WOTR"], (241,), wake=True))
        game.inventory[-1703] = 1
        game.near = 999
        game.run(241, 866)
        given = [op.args for script, at in game.visits for op in [game.scripts[script][at][0]] if op.code == 57]
        self.assertEqual(len(given), 1)
        self.assertIn(("n", -3018), given[0])
        self.assertEqual(game.inventory[-1703], 0)


class Remembered(unittest.TestCase):
    """People keep in mind what the party told them, did for them or gave them."""

    def talk(self, name, number, *others):
        if not os.environ.get(name):
            self.skipTest(f"requires {name}")
        return Talk(scripts(os.environ[name], (number, *others), wake=name == "DSUN_WOTR"))

    def test_kimindi_has_her_pick(self):
        game = self.talk("DSUN_WOTR", 274)
        game.inventory[-628] = 1
        # Caught? I won't report you. Why your hands? Have my pick. Goodbye.
        game.run(274, 0x19B, 0x431, 0x5F6, 0x69E, 0x717, 0xAE9)
        self.assertNotIn(0x8EC, game.offered)  # (money)
        self.assertEqual(game.xp, [(32766, 5000)])
        for angry in ((0x481,), (0x5F6,)):  # and the next visits
            game.run(274, 0x19B, 0x431, *angry, 0xAE9)
            self.assertNotIn(0x69E, game.offered)
        other = self.talk("DSUN_WOTR", 274)
        other.run(274, 0x19B, 0x431, 0x5F6, 0x69E, 0xAE9)
        self.assertIn(0x8EC, other.offered)
        other.run(274, 0x19B, 0x431, 0x5F6, 0xAE9)
        self.assertIn(0x69E, other.offered)

    def test_the_pickmen_know_their_own(self):
        game = self.talk("DSUN_WOTR", 282, 293)
        game.scripts[293][1] = game.scripts[293][1][0]._replace(code=21, args=[]), 1
        game.inventory[-628] = 1
        game.run(282, 0x11, 0x30F, 0x428)
        self.assertEqual(game.numbers[136], ravscripts.HIRED)
        game.run(282, 0x11, 0x57D, 0x5F1)
        said = [op.args[1][1] for script, at in game.visits for op in [game.scripts[script][at][0]]
                if op.code == 79 and op.args[1][0] == "str"]
        self.assertIn(ravscripts.BACK_ALREADY, said)
        self.assertEqual(sum("look like miners" in words for words in said), 1)
        self.assertNotIn(0x30F, game.offered)

    def test_masina_answers_again(self):
        game = self.talk("DSUN_WOTR", 65)
        game.fields[32807, 25] = 16  # (flag 95, as she keeps it)
        # We need to know about her: enemies? That's all. And once more.
        game.run(65, 1, 0x490, 0x1369, 0x12DA, 0x490, 0x1369, 0x1435, 0x12DA, 0xDD0)

    def test_ptar(self):
        game = self.talk("DSUN_WOTR", 46)
        game.numbers[45] = 1
        game.run(46, 1, 0x7E0, 0x13AA)  # too weak to buy her: his last word
        self.assertEqual(game.numbers[45], 4)
        game = self.talk("DSUN_WOTR", 46)
        game.numbers.update({41: 10, 45: 1})  # she is free
        game.run(46, 1, 0x94F)
        self.assertNotIn(0x7E0, game.offered)
        self.assertIn(0x1F20, game.offered)

    def test_aposs_asks_once(self):
        game = self.talk("DSUN_SL", 1)
        game.numbers[1] = 1
        game.run(1, 1, 0x2D3, 0x32D, 0x6C2, 0x7BB, 0x88A, 0x88A)
        asked = [(0x2D3 in menu, 0x6C2 in menu) for menu in game.menus]
        self.assertEqual(asked[:4], [(True, False), (False, False), (False, True), (False, False)])
        game.inventory[-30050] = 1
        game.numbers[1] = 1
        game.run(1, 1, 0x6C2, 0x88A, 0x88A)
        self.assertNotIn(0x2D3, game.menus[0])


class WordlessReplies(unittest.TestCase):
    """Replies whose words the script keeps in a string, offered before it had put them in: an empty line to pick (issue 2078)."""

    def talk(self, name, *numbers):
        if not os.environ.get(name):
            self.skipTest(f"requires {name}")
        return Talk(scripts(os.environ[name], numbers, wake=name == "DSUN_WOTR"))

    def test_kovar(self):
        thanks, hatred, civil = 0x42B, 0xA82, 0xB4B
        refuse, go_on = (0x4C1, 0x4DF, 0x56A), 0x40E
        game = self.talk("DSUN_WOTR", 12, 14)
        game.run(12, 1, thanks, hatred, civil, *refuse, go_on)
        self.assertLessEqual({hatred, civil}, set(game.menus[1]))
        self.assertEqual(game.wordless, [])
        game = self.talk("DSUN_WOTR", 12, 14)
        game.run(12, 1, thanks, *refuse, go_on)
        self.assertEqual(game.wordless, [])

    def test_lukyan(self):
        who, doing, goodbye, weaklings = 0x597, 0x689, 0x11DC, 0xE14
        game = self.talk("DSUN_SL", 40, 74)
        game.flags[65] = 1  # (the bandits are dead)
        game.run(40, 1, weaklings, who, doing)
        self.assertLessEqual({who, doing}, set(game.menus[1]))
        self.assertEqual(game.wordless, [])
        for known in (0, 1):  # (197: he has said who he is)
            game = self.talk("DSUN_SL", 40, 74)
            game.flags.update({138: 1, 199: 1, 197: known})  # (the war is won, and the terror bloom still asked for)
            game.run(40, 1, goodbye)
            self.assertEqual(who in game.menus[0], not known)
            self.assertEqual(game.wordless, [])


class Elses(unittest.TestCase):
    """An ELSE goes by its IF's low byte alone: no test that can be 256, 512... may have one."""

    def test_wide_masks(self):
        for name, wake in (("DSUN_SL", False), ("DSUN_WOTR", True)):
            with self.subTest(name):
                if not os.environ.get(name):
                    self.skipTest(f"requires {name}")
                data = (Path(os.environ[name]) / "GPLDATA.GFF").read_bytes()
                chunks, types = gpl.load_scripts(ravscripts.script_fixed(data)[0] if wake else data)
                if not wake:
                    chunks.update(scriptfixes.script_chunks(chunks, {}))
                found = []
                for key, code in chunks.items():
                    try:
                        ops = gpl.decode(code, types)
                    except gpl.ScriptError:
                        continue
                    codes = {op.at: op.code for op in ops}
                    for test, then in zip(ops, ops[1:]):
                        if test.code == 24 and then.code == 62 and codes.get(then.args[0][1]) == 63 \
                                and test.args[0][0] == "expr" and "&" in test.args[0][1]:
                            words = test.args[0][1]
                            mask = words[words.index("&") + 1]
                            if not {"==", "!=", "<", ">", "<=", ">="} & {w for w in words if isinstance(w, str)} \
                                    and not (mask[0] == "n" and 0 < mask[1] < 256):
                                found.append((key, test.at))
                self.assertEqual(found, [])
