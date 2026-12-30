"""Falling, bleeding and Raise Dead by the book (deathrules.py), in both games."""

import os
import random
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import aoo, combatlog, deathrules, game, psiblast
from test_dicelog import CREATURES, HDR, SHEETS, make_game

OVER = 1900  # (a free place in the stand-in's header)
RAISE = 77


class Rolls(random.Random):
    def __init__(self, *rolls):
        super().__init__()
        self.rolls = list(rolls)

    def randint(self, a, b):
        return self.rolls.pop(0)


class Case(unittest.TestCase):
    def setUp(self):
        self.log = make_game()
        self.gd, self.m = self.log.game, self.log.guest.mem
        self.clock, self.turn, self.fighting = 1000, 0x29, True
        patches = [mock.patch.object(deathrules, "TSR_OVER", OVER),
                   mock.patch.object(deathrules, "RAV_OVER", OVER),
                   mock.patch.object(self.gd, "game_time", lambda: self.clock),
                   mock.patch.object(self.gd, "whose_turn", lambda: self.turn),
                   mock.patch.object(self.gd, "in_combat", lambda: self.fighting),
                   mock.patch.object(self.gd, "creation_up", lambda: False),
                   mock.patch.object(self.gd, "spell_name", lambda n: "Raise Dead" if n == RAISE else f"spell {n}")]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        self.said = []
        self.rules = deathrules.Rules(lambda member, text: self.said.append((member, text)))
        for member in range(3):
            self.put(member, hp=20, status=game.STATUS_OKAY)
            self.sheet(member, game.SHEET_MAX_HP, "<h", 40)
            self.stand(member, 10 + 5 * member, 10)

    def put(self, member, hp=None, status=None):
        at = CREATURES + member * game.CREATURE_SIZE
        if hp is not None:
            struct.pack_into("<h", self.m, at, hp)
        if status is not None:
            self.m[at + game.CREATURE_STATUS] = status

    def sheet(self, member, field, form, value):
        struct.pack_into(form, self.m, SHEETS + member * game.SHEET_SIZE + field, value)

    def con(self, member, con):
        self.m[SHEETS + member * game.SHEET_SIZE + game.SHEET_ABILITIES + 2] = con

    def stand(self, member, x, y):
        struct.pack_into("<HH", self.m, self.gd.ds * 16 + aoo.POSITIONS + member * aoo.POSITION_SIZE, x * 16, y * 16)

    def state(self, member):
        at = CREATURES + member * game.CREATURE_SIZE
        return struct.unpack_from("<h", self.m, at)[0], self.m[at + game.CREATURE_STATUS]

    def most(self, member):
        return struct.unpack_from("<h", self.m, SHEETS + member * game.SHEET_SIZE + game.SHEET_MAX_HP)[0]

    def tick(self):
        return self.rules.tick(self.gd, HDR, False, RAISE)

    def past_zero(self, member, points):
        """What the helper counts as a blow takes MEMBER POINTS past its last hit point."""
        at = HDR + OVER + 2 * member
        struct.pack_into("<H", self.m, at, struct.unpack_from("<H", self.m, at)[0] + points & 0xFFFF)

    def fall(self, member, points):
        self.past_zero(member, points)
        self.put(member, hp=0, status=game.OUT_COLD)
        return self.tick()

    def round(self, rounds=1):
        self.clock += 60 * rounds
        return self.rules.new_round(self.gd, rounds, False)


class BleedingTests(Case):
    def test_seven_rounds_from_minus_three(self):
        """The plan's own case: a member with 6 hit points hit for 9 falls at -3 and dies seven rounds on."""
        self.tick()
        self.assertEqual(self.fall(0, 3), ["Dag falls Out Cold, bleeding at -3 HP (dies at -10)"])
        for points in range(4, 10):
            self.assertEqual(self.round(), [f"Dag bleeds, now at -{points}"])
            self.assertEqual(self.tick(), [])
        self.assertEqual(self.state(0), (0, game.OUT_COLD))
        self.assertEqual(self.round(), ["Dag is at -10: Dag dies"])
        self.assertEqual(self.state(0), (0, 5))
        self.assertEqual((self.round(), self.tick()), ([], []))

    def test_hurt_again(self):
        """Blows on the fallen add up (the game forgot each one), and past -10 they kill at once."""
        self.tick()
        self.fall(0, 0)
        self.past_zero(0, 4)
        self.assertEqual(self.tick(), ["Dag takes 4 more damage, bleeding at -4 HP"])
        self.past_zero(0, 6)
        self.assertEqual(self.tick(), ["Dag is at -10: Dag dies"])
        self.assertEqual(self.state(0), (0, 5))

    def test_a_cure_stops_it(self):
        self.tick()
        self.fall(0, 8)
        self.put(0, hp=5, status=game.STATUS_OKAY)
        self.assertEqual((self.tick(), self.round(3)), ([], []))
        self.assertEqual(self.state(0), (5, game.STATUS_OKAY))
        self.assertEqual(self.fall(0, 1), ["Dag falls Out Cold, bleeding at -1 HP (dies at -10)"])  # (a new fall, from the start)

    def test_healed_and_down_between_two_looks_is_one_fall(self):
        self.tick()
        self.fall(0, 2)
        self.past_zero(0, 1)
        self.tick()
        self.assertEqual(self.rules.bleeding.below, {0: 3})

    def bind(self):
        self.tick()
        self.fall(0, 2)
        self.stand(1, 11, 11)
        self.turn = 1
        self.tick()

    def test_bound_by_a_companion_beside(self):
        self.bind()
        self.assertEqual(self.round(), ["Daaki binds Dag's wounds: Dag stays at -2"])
        self.assertEqual((self.round(), self.round(5)), ([], []))
        self.turn = 0x29
        self.past_zero(0, 1)  # (hurt again: bleeding again)
        self.assertEqual(self.tick(), ["Dag takes 1 more damage, bleeding at -3 HP"])
        self.assertEqual(self.round(), ["Dag bleeds, now at -4"])

    def test_bound_from_the_fallen_ones_own_square(self):
        """A walk can end on it."""
        self.bind()
        self.stand(1, *(v >> 4 for v in struct.unpack_from("<HH", self.m, self.gd.ds * 16 + aoo.POSITIONS)))
        self.assertEqual(self.round(), ["Daaki binds Dag's wounds: Dag stays at -2"])

    def test_not_bound_by_one_who_fought_or_stood_off_or_had_no_turn(self):
        self.bind()
        self.rules.bleeding.acted(1)
        self.assertEqual(self.round(), ["Dag bleeds, now at -3"])
        self.tick()
        self.stand(1, 12, 10)
        self.assertEqual(self.round(), ["Dag bleeds, now at -4"])
        self.stand(1, 11, 10)
        self.turn = 0x29
        self.assertEqual(self.round(), ["Dag bleeds, now at -5"])

    def test_not_bound_by_one_held(self):
        self.bind()
        with mock.patch.object(self.gd, "effects", lambda: [game.Effect(1, 1, game.PARALYZED_EFFECT)]):
            self.assertEqual(self.round(), ["Dag bleeds, now at -3"])

    def test_the_fight_over(self):
        """The game wakes whoever is alive with a hit point; the next fall starts anew."""
        self.tick()
        self.fall(0, 9)
        self.fighting = False
        self.put(0, hp=1, status=game.STATUS_OKAY)
        self.assertEqual(self.tick(), [])
        self.assertEqual(self.rules.bleeding.below, {})

    def test_a_new_fights_first_round(self):
        self.tick()
        self.fall(0, 9)
        self.assertEqual(self.rules.new_round(self.gd, 1, True), [])
        self.assertEqual(self.state(0), (0, game.OUT_COLD))

    def test_a_game_loaded(self):
        """The clock gone back: what was counted is another game's. One down in the save bleeds from 0."""
        self.tick()
        self.fall(0, 9)
        self.clock = 100
        self.assertEqual(self.tick(), [])
        self.past_zero(0, 3)  # (the words of the game left)
        self.assertEqual(self.tick(), ["Dag falls Out Cold, bleeding at 0 HP (dies at -10)"])

    def test_switched_off(self):
        self.tick()
        self.rules.on = False
        self.assertEqual((self.fall(0, 9), self.round(5)), ([], []))
        self.assertEqual(self.state(0), (0, game.OUT_COLD))

    def test_cured_as_the_round_begins(self):
        """Healed after the last look: the round's point is not taken, nor the dead status given."""
        self.tick()
        self.fall(0, 9)
        self.put(0, hp=8, status=game.STATUS_OKAY)
        self.assertEqual(self.round(), [])
        self.assertEqual(self.state(0), (8, game.STATUS_OKAY))

    def test_psionic_blasts_wounds_are_none(self):
        """The hit points Psionic Blast took are imagined: they don't put the member below 0."""
        self.tick()
        struct.pack_into("<h", self.m, HDR + psiblast.TSR_BLAST, 12)
        self.assertEqual(self.fall(0, 14), ["Dag falls Out Cold, bleeding at -2 HP (dies at -10)"])

    def test_put_down_by_psionic_blast_alone(self):
        """Imagined wounds put them down with hit points of their own left: no bleeding, till real ones run out."""
        self.tick()
        struct.pack_into("<h", self.m, HDR + psiblast.TSR_BLAST, 12)
        self.assertEqual(self.fall(0, 2), [])
        self.assertEqual(self.round(20), [])
        self.assertEqual(self.state(0), (0, game.OUT_COLD))
        self.assertEqual(self.fall(0, 13), ["Dag falls Out Cold, bleeding at -3 HP (dies at -10)"])

    def test_foes_and_followers_are_the_games(self):
        self.tick()
        at = CREATURES + 7 * game.CREATURE_SIZE
        self.m[at + game.CREATURE_STATUS] = game.OUT_COLD
        self.assertEqual((self.tick(), self.round(20)), ([], []))
        self.assertEqual(self.m[at + game.CREATURE_STATUS], game.OUT_COLD)


class RaisingTests(Case):
    def setUp(self):
        super().setUp()
        self.con(0, 16)
        self.put(0, hp=0, status=5)
        self.fighting = False
        self.weak = []
        for name, stand_in in (("put_on", lambda gd, who, effect, spell: self.weak.append((who, effect, spell))),):
            p = mock.patch.object(deathrules.wornpower, name, stand_in)
            p.start()
            self.addCleanup(p.stop)
        p = mock.patch.object(deathrules, "con_hp", lambda gd, sheet, con: {16: 8, 15: 4}.get(con, 0))
        p.start()
        self.addCleanup(p.stop)
        self.tick()

    def raise_up(self, *rolls, hp=1):
        self.rules.raising.rng = Rolls(*rolls)
        self.con(0, 15)
        self.put(0, hp=hp, status=game.STATUS_OKAY)
        return self.tick()

    def test_survives(self):
        self.assertEqual(self.raise_up(96), [
            "Raising Dag from the dead: d100 = 96, needs 96 or less (CON 16) -> survives",
            "Dag is raised with 1 less CON and 4 hit points less at full health, and can't act until a rest, Heal or Free Action"])
        self.assertEqual((self.state(0), self.most(0)), ((1, game.STATUS_OKAY), 36))
        self.assertEqual(self.weak, [(0, effect, RAISE) for effect in deathrules.WEAK])
        self.assertEqual(self.tick(), [])  # (once)

    def test_what_came_of_it_is_in_the_combat_log_out_of_a_fight(self):
        for roll, last in ((96, "Dag is raised"), (97, "Dag is gone for good")):
            with self.subTest(roll=roll):
                self.setUp()
                panel = combatlog.Log()
                panel.add(self.raise_up(roll), rolls_only=True)
                self.assertEqual(len(panel.lines), 2)
                self.assertTrue(panel.lines[-1][1].startswith(last))

    def test_fails(self):
        self.assertEqual(self.raise_up(97), [
            "Raising Dag from the dead: d100 = 97, needs 96 or less (CON 16) -> fails", "Dag is gone for good"])
        self.assertEqual((self.state(0), self.most(0), self.weak), ((0, deathrules.GONE), 40, []))
        self.assertEqual(self.tick(), [])

    def test_woken_some_other_way(self):
        """The story's healers bring the dead back with their CON whole: no roll."""
        self.put(0, hp=40, status=game.STATUS_OKAY)
        self.assertEqual(self.tick(), [])
        self.assertEqual(self.most(0), 40)

    def test_reincarnated(self):
        self.con(0, 15)
        self.sheet(0, game.SHEET_RACE, "B", 4)
        self.put(0, hp=1, status=game.STATUS_OKAY)
        self.assertEqual(self.tick(), [])

    def test_a_game_loaded(self):
        self.clock = 5
        self.con(0, 15)
        self.put(0, hp=1, status=game.STATUS_OKAY)
        self.assertEqual((self.tick(), self.tick()), ([], []))

    def test_switched_off(self):
        self.rules.on = False
        self.assertEqual(self.raise_up(100), [])
        self.assertEqual(self.state(0), (1, game.STATUS_OKAY))

    def test_switched_off_in_the_sequel(self):
        """Its own Raise Dead rolls all the same: what comes of it is left as the game made it, and nothing is told."""
        self.rules.on = False
        with mock.patch.object(type(self.gd), "sequel", True):
            self.rules.raising.rolled = 97  # (the book's failure, the game's success)
            self.assertEqual((self.raise_up(), self.state(0)), ([], (1, game.STATUS_OKAY)))
            self.put(0, hp=0, status=5)
            self.tick()
            self.rules.raising.rolled = 100
            self.put(0, status=deathrules.GONE)
            self.assertEqual((self.tick(), self.state(0)), ([], (0, deathrules.GONE)))

    def test_the_sequels_own_roll(self):
        """Its d100 is the one that counts: kinder than the book from CON 14 up, so made a failure here."""
        with mock.patch.object(type(self.gd), "sequel", True):
            self.rules.raising.rolled = 97
            self.assertEqual("Dag is gone for good", self.raise_up()[1])
            self.assertEqual(self.state(0), (0, deathrules.GONE))

    def test_the_sequels_own_failure(self):
        with mock.patch.object(type(self.gd), "sequel", True):
            self.rules.raising.rolled = 100
            self.put(0, status=deathrules.GONE)
            self.assertEqual(self.tick(), ["Raising Dag from the dead: d100 = 100, needs 96 or less (CON 16) "
                                           "-> fails", "Dag is gone for good"])

    def test_the_sequels_roll_read_a_pass_late(self):
        with mock.patch.object(type(self.gd), "sequel", True):
            self.put(0, status=deathrules.GONE)
            self.assertEqual((self.tick(), self.tick()), ([], []))
            self.rules.raising.rolled = 100
            self.assertEqual("Dag is gone for good", self.tick()[1])
            self.assertEqual(self.tick(), [])

    def test_the_sequels_roll_read_a_pass_early(self):
        with mock.patch.object(type(self.gd), "sequel", True):
            self.rules.raising.rolled = 97
            self.assertEqual((self.tick(), self.tick()), ([], []))
            self.assertEqual("Dag is gone for good", self.raise_up()[1])

    def test_a_raising_with_no_roll_in_the_sequel(self):
        """A script's: told once no roll has come."""
        with mock.patch.object(type(self.gd), "sequel", True):
            said = [self.raise_up()] + [self.tick() for _ in range(deathrules.ROLL_PASSES + 2)]
            self.assertEqual([len(s) for s in said if s], [1])
            self.assertEqual(self.most(0), 36)

    def test_the_sequels_font_heals_at_once(self):
        """Raise Dead, then Heal, before a look: no more hit points than the new most."""
        with mock.patch.object(type(self.gd), "sequel", True):
            self.rules.raising.rolled = 5
            self.raise_up(hp=40)
            self.assertEqual((self.state(0)[0], self.most(0), self.weak), (36, 36, []))


class TableTests(unittest.TestCase):
    def test_survival(self):
        """Player's Handbook, table 3."""
        book = {1: 30, 3: 40, 9: 70, 13: 90, 14: 92, 15: 94, 16: 96, 17: 98, 18: 100, 25: 100}
        self.assertEqual({con: deathrules.survival(con) for con in book}, book)
        self.assertEqual(len(deathrules.SURVIVAL), 26)


class ConTests(Case):
    def test_a_warriors_and_anothers(self):
        self.sheet(0, game.SHEET_LEVELS, "B", 12)
        bonuses = {16: 2, 17: 3, 15: 1}
        with mock.patch.object(self.gd, "level_hp_con_bonus", lambda con: bonuses[con]):
            sheet = self.gd.sheet(0)  # (a fighter: 9 dice)
            self.assertEqual([deathrules.con_hp(self.gd, sheet, con) for con in (17, 16)], [27, 18])
            with mock.patch.object(self.gd, "level_hp_group", lambda cls: 3), \
                    mock.patch.object(self.gd, "level_hp_rule", lambda cls: game.LevelHp(6, 9, 2)):
                self.assertEqual([deathrules.con_hp(self.gd, sheet, con) for con in (17, 16, 15)], [18, 18, 9])


class UnseenTests(Case):
    """The dead stay out of sight on the next map (deathrules.Unseen)."""
    LIST = 0x7A000

    def setUp(self):
        super().setUp()
        self.unseen = deathrules.Unseen()
        ds = self.gd.ds * 16
        pointer, places = deathrules.DRAW_LIST[False]
        struct.pack_into("<HH", self.m, ds + pointer, 0, self.LIST >> 4)
        for member in range(3):  # (each at another place of the list)
            struct.pack_into("<h", self.m, ds + places + member * aoo.POSITION_SIZE, 5 - member)
            struct.pack_into("<BH", self.m, self.LIST + 8 * (5 - member) + 5, 0x8F, member)
        patch = mock.patch.object(self.gd, "combatant_creature", lambda member: member)
        patch.start()
        self.addCleanup(patch.stop)

    def flags(self, member):
        return self.m[self.LIST + 8 * (5 - member) + 5]

    def test_the_dead_are_marked_and_the_living_are_not(self):
        self.put(1, hp=0, status=5)
        self.put(2, hp=0, status=game.OUT_COLD)
        self.unseen.tick(self.gd)
        self.assertEqual([self.flags(m) for m in range(3)], [0x8F, 0x9F, 0x8F])

    def test_raised_by_a_script(self):
        self.put(1, hp=0, status=5)
        self.unseen.tick(self.gd)
        self.put(1, hp=1, status=game.STATUS_OKAY)
        self.unseen.tick(self.gd)
        self.assertEqual(self.flags(1), 0x8F)

    def test_a_mark_of_the_game_s_own_on_the_living_stays(self):
        self.m[self.LIST + 8 * 5 + 5] = 0x9F  # (what throws a missile, while it flies)
        self.unseen.tick(self.gd)
        self.assertEqual(self.flags(0), 0x9F)

    def test_a_list_being_made(self):
        self.put(1, hp=0, status=5)
        struct.pack_into("<H", self.m, self.LIST + 8 * 4 + 6, 77)  # (another thing's entry)
        self.unseen.tick(self.gd)
        self.assertEqual(self.flags(1), 0x8F)


if __name__ == "__main__":
    unittest.main()
