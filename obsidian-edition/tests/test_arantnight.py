"""Arant's guards by night (dsloader/arantnight.py): his camp's master script by the hour."""

import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areas, arantnight as an, gff, gpl, kalzith, npclights, scriptfixes, stealth, worldgear  # noqa: E402
from test_nighthunters import Run  # noqa: E402

SL = os.environ.get("DSUN_SL", "")
KEY = ("MAS ", an.AREA)
ON, FAR = 20, 999


def stand_in() -> bytes:
    """A master script whose first command is long enough for a jump."""
    return gpl.encode_op((0x16, [("n", 100), ("var", 7, 77)])) + bytes((gpl.FILL,)) * 8 + b"\x31"


class Camp(Run):
    """What the script does to the camp as the party arrives: the guards made, by square, and the quest number."""

    def __init__(self, script, hour, quest=0, flags=(), arant=True):
        super().__init__(script, hour)
        self.quest, self.flags, self.arant = quest, set(flags), arant
        self.guards, self.gone, self.orders = [], [], None
        self.play(script)

    def term(self, x):
        if x[0] == "var" and x[1] == 141:
            return int(x[2] in self.flags)
        if tuple(x) == ("var", 135, an.QUEST):
            return self.quest
        if x[0] == "op" and x[1].code == 0x80:
            return ON if self.arant else FAR
        return super().term(x)

    def run(self, parts):
        def one():
            part = parts.pop(0)
            return self.run(parts) if part == "(" else self.term(part)
        total = one()
        while parts:
            sign = parts.pop(0)
            if sign == ")":
                break
            b = one()
            total = {"+": total + b, "-": total - b, "*": total * b, "/": total // (b or 1), "<": int(total < b),
                     ">": int(total > b), "==": int(total == b), "&": total & b, "|": total | b, "^": total ^ b,
                     "and": int(bool(total and b))}[sign]
        return total

    def play(self, script):
        at = 0
        test = True
        while True:
            op = self.ops[at]
            after = next((n for n in self.order if n > at), None)
            if op.code == gpl.FILL and at < len(stand_in()):
                break  # (the game's own script goes on from here)
            if op.code == 0x31:
                break
            if op.code == 0x18:
                test = bool(self.term(op.args[0]))
            elif op.code == 0x3E and not test:
                after = op.args[0][1]
                if self.ops[after].code == 0x3F:  # (an "else": past the jump of the part not run)
                    after = next(n for n in self.order if n > after)
            elif op.code in (0x3F, 0x64):
                after = op.args[0][1]
                if after < len(stand_in()):
                    break
            elif op.code == 0x5E:
                self.gone.append(-op.args[0][1])
            elif op.code == 0x25:
                self.guards.append((-op.args[0][1], (op.args[2][1], op.args[3][1])))
            elif op.code == 0x16 and tuple(op.args[1]) == ("var", 7, an.QUEST):
                self.quest = self.term(op.args[0])
            at = after


class Shift(unittest.TestCase):
    def setUp(self):
        self.script = an.script_chunks({KEY: stand_in()}, spear=True)[KEY]

    def test_ten_sleep_and_two_watch_at_night(self):
        for hour in range(24):
            camp = Camp(self.script, hour)
            if stealth.night_hour(hour):
                self.assertEqual([at for _, at in camp.guards], list(an.WATCH), hour)
                self.assertEqual(camp.quest, an.AWAY)
                self.assertEqual(camp.gone, [an.GUARD, worldgear.ARANT_SPEARMAN])
            else:
                self.assertEqual((camp.guards, camp.gone, camp.quest), ([], [], 0), hour)

    def test_all_twelve_back_by_day_once(self):
        for hour in range(24):
            camp = Camp(self.script, hour, quest=an.AWAY | 17)  # (the game's own bits kept)
            if stealth.night_hour(hour):
                self.assertEqual((camp.guards, camp.quest), ([], an.AWAY | 17), hour)
            else:
                self.assertEqual([at for _, at in camp.guards], list(an.POSTS), hour)
                self.assertEqual(camp.quest, 17)

    def test_the_spearman_keeps_his_spear(self):
        made = {at: obj for obj, at in Camp(self.script, 12, quest=an.AWAY).guards}
        self.assertEqual([at for at, obj in made.items() if obj == worldgear.ARANT_SPEARMAN], [an.SPEARMAN])
        plain = an.script_chunks({KEY: stand_in()})[KEY]  # (without the mod's weapons he is a guard like the rest)
        camp = Camp(plain, 12, quest=an.AWAY)
        self.assertEqual({obj for obj, _ in camp.guards}, {an.GUARD})
        self.assertEqual(camp.gone, [an.GUARD])

    def test_nobody_moves_after_a_fight_or_as_the_camp_leaves(self):
        for hour in (12, 23):
            for quest in (0, an.AWAY):
                for flag in (*an.FOUGHT, an.WON):
                    self.assertEqual(Camp(self.script, hour, quest, flags=[flag]).gone, [])
                for bit in (32, 64, 256, 512):
                    self.assertEqual(Camp(self.script, hour, quest | bit).gone, [])
                self.assertEqual(Camp(self.script, hour, quest, arant=False).gone, [])

    def test_day_and_night_off_only_brings_them_back(self):
        off = an.script_chunks({KEY: stand_in()}, night=False)[KEY]
        for hour in (12, 23):
            self.assertEqual(Camp(off, hour).gone, [])
            camp = Camp(off, hour, quest=an.AWAY)
            self.assertEqual((len(camp.guards), camp.quest), (12, 0))

    def test_the_watch_carries_torches(self):
        lit = {(col, row) for (_, obj), (kind, col, row) in npclights.SL[an.AREA].items() if obj == an.GUARD and kind == 1}
        self.assertEqual(lit, set(an.WATCH))


@unittest.skipUnless(os.path.isfile(os.path.join(SL, "GPLDATA.GFF")), "needs the game's files (DSUN_SL)")
class GameFile(unittest.TestCase):
    def test_the_posts_are_the_games(self):
        with open(os.path.join(SL, "RGN04.GFF"), "rb") as f:
            rows = list(areas.OBJECT.iter_unpack(gff.read_gff(f.read())["ETAB", an.AREA]))
        posts = [(row[0] // areas.SQ, row[1] // areas.SQ) for row in rows if row[4] == -an.GUARD]
        self.assertEqual(sorted(posts), sorted(an.POSTS))
        self.assertIn(an.SPEARMAN, posts)
        for (entry, obj), (_, col, row) in npclights.SL[an.AREA].items():
            self.assertEqual((rows[entry][4], rows[entry][0] // areas.SQ, rows[entry][1] // areas.SQ), (-obj, col, row))

    def test_the_quest_bit_is_free_and_the_script_fits(self):
        with open(os.path.join(SL, "GPLDATA.GFF"), "rb") as f:
            gpldata = f.read()
        chunks = gff.read_gff(gpldata)
        fields = next(v for k, v in chunks.items() if k[0] == "GPLX")[gpl.FIELD_TYPES_AT:]
        quest = ("var", 135, an.QUEST)
        masks = set()

        def look(node):
            if isinstance(node, gpl.Op):
                node = node.args
            if isinstance(node, dict):
                node = list(node.values())
            if isinstance(node, (list, tuple)):
                for i, part in enumerate(node):
                    if part == quest and i + 2 < len(node) and node[i + 1] in ("&", "|", "^"):
                        masks.add(node[i + 2][1])
                    look(part)
        # (the Loader's own scripts too: Karas's payment, scriptfixes.py, once had the same bit)
        made = {**chunks, **kalzith.script_chunks(gpldata, hay=True, champions=True, elves=True), KEY: chunks[KEY]}
        for key, script in made.items():
            if key[0] in ("GPL ", "MAS "):
                for op in gpl.decode(script, fields):
                    look(op.args)
        self.assertLessEqual({1024, scriptfixes.SOLD}, masks)
        self.assertFalse(any(mask & an.AWAY for mask in masks), masks)
        for night in (True, False):
            changed = an.script_chunks(chunks, night=night, spear=True)[KEY]
            self.assertTrue(gpl.decode(changed, fields))


if __name__ == "__main__":
    unittest.main()
