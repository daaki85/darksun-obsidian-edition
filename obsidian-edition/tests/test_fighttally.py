"""A fight's tally (fighttally.py): the summary the dice log writes as a fight ends."""
import unittest

from dsloader.fighttally import FightTally

PARTY = {"Seneca", "Jenna", "Lex"}


class FightTallyTests(unittest.TestCase):
    def test_fight_started_again_with_skipped_rounds(self):
        """The game starts the fight again (round 1, no end told), its first rounds passed at once: they all count."""
        tally = FightTally(PARTY.__contains__)
        tally.feed(["Round 9: Lex 25", "Guard is killed",
                    "Rounds 1-2 go by at once: no one in the fight can act", "Round 3: Lex 25"])
        self.assertEqual(tally.end(), ["Fight over: 12 rounds, 1 kill; the party dealt 0 damage and took 0"])

    def test_summary(self):
        t = FightTally(PARTY.__contains__)
        t.feed([
            "Round 1: Seneca 29, Guard 24",
            "Seneca attacks Arena Guard BACKSTAB with Bone Hayneedle +1 (1d4+1): d20 = 15, needs 4+ (85%), hits AC -3, target AC 8 -> HIT",
            "    THAC0 19 = 12",
            "  Seneca hits Arena Guard for 11: 1d4 = [3]",
            "Arena Guard's saving throw vs Poison (10 damage) from Seneca (paralysis/poison/death): d20 = 7, needs 13 (40% to save) -> failed",
            "  Arena Guard takes 10 from Poison (10 damage) and 11 from the hit, now 0/30 HP",
            "Arena Guard is killed",
            "Round 2: Jenna 32, Guard 20",
            "Guard attacks Jenna with Bone Spear (1d8): d20 = 15, needs 13+ (40%), hits AC 1, target AC 3 -> HIT",
            "  Guard hits Jenna for 6: 1d8 = [6]",
            "  Jenna now 19/25 HP (-6)",
            "Jenna attacks Guard: d20 = 3, needs 9+ (60%), hits AC 15, target AC 5 -> miss",
            "  Guard takes 7 from Magic Missile, now 3/10 HP",  # (no cast or line named its caster: no one's)
        ])
        self.assertEqual(t.end(), [
            "Fight over: 2 rounds, 1 kill; the party dealt 21 damage and took 6",
            "    Seneca: 1 of 1 attacks hit, 21 dealt, 1 kill",
            "    Jenna: 0 of 1 attacks hit, took 6",
        ])
        self.assertEqual(t.end(), [])  # (afresh: nothing until a round)

    def test_monsters_spells_not_the_partys(self):
        """A monster's spell on its own side (its caster named on a save) is not damage the party
        dealt, nor does a member who cast the same spell earlier get it; a kill after it is no
        member's."""
        t = FightTally(PARTY.__contains__)
        t.feed([
            "Round 1: Lex 20, Mage 18",
            "Guard's saving throw vs Fireball from Lex (petrification/polymorph): d20 = 3, needs 13 -> failed",
            "  Guard takes 12 from Fireball, now 8/20 HP",
            "Guard's saving throw vs Fireball from Mage (petrification/polymorph): d20 = 3, needs 13 -> failed",
            "  Guard takes 9 from Fireball, now 0/20 HP",
            "Guard is killed",
            "Jenna's saving throw vs Fireball from Mage (petrification/polymorph): d20 = 3, needs 13 -> failed",
            "  Jenna takes 5 from Fireball, now 20/25 HP",
        ])
        self.assertEqual(t.end(), [
            "Fight over: 1 round, 1 kill; the party dealt 12 damage and took 5",
            "    Lex: 12 dealt",
            "    Jenna: took 5",
        ])

    def test_spell_attack_names_its_caster(self):
        """A spell's attack roll names its caster: its damage the caster's."""
        t = FightTally(PARTY.__contains__)
        t.feed([
            "Round 1: Lex 20",
            "Lex's Acid Arrow at Templar: attack d20 = 12, needs 4+ (85%) (THAC0 12 (a fighter's of the "
            "caster's level), +4 DEX; target AC 4) -> HIT",
            "  Templar takes 3 from Acid Arrow, now 7/10 HP",
            "Mage's Magical Stone at Templar: attack d20 = 12, needs 4+ (85%) (THAC0 19; target AC 4) -> HIT",
            "  Templar takes 4 from Magical Stone, now 3/10 HP",
        ])
        self.assertEqual(t.end()[:2], ["Fight over: 1 round, 0 kills; the party dealt 3 damage and took 0",
                                       "    Lex: 3 dealt"])

    def test_cast_names_its_caster(self):
        """A cast's record names its caster (cast()): a spell with no save or attack roll, Magic
        Missile, is its caster's; a monster's cast of it is not the party's."""
        t = FightTally(PARTY.__contains__)
        t.feed(["Round 1: Lex 20, Mage 18"])
        t.cast("Lex", "Magic Missile")
        t.feed(["  Guard takes 7 from Magic Missile, now 3/10 HP"])
        t.cast("Mage", "Magic Missile")
        t.feed(["  Templar takes 5 from Magic Missile, now 5/10 HP"])
        t.cast("?", "Magic Missile")  # (a caster with no name now: the last one kept)
        t.feed(["  Jenna takes 4 from Magic Missile, now 21/25 HP"])
        self.assertEqual(t.end(), ["Fight over: 1 round, 0 kills; the party dealt 7 damage and took 4",
                                   "    Lex: 7 dealt", "    Jenna: took 4"])

    def test_spell_named_from(self):
        """A spell whose name has " from " in it: its caster after the last one, or none."""
        t = FightTally(PARTY.__contains__)
        t.feed([
            "Round 1: Lex 20",
            "Guard's saving throw vs Protection from Evil from Lex (spell): d20 = 3, needs 13 -> failed",
            "  Guard takes 2 from Protection from Evil, now 8/10 HP",
            "Guard's saving throw vs Protection from Fire (spell): d20 = 3, needs 13 -> failed",
            "  Guard takes 1 from Protection from Fire, now 7/10 HP",
        ])
        self.assertEqual(t.end()[:2], ["Fight over: 1 round, 0 kills; the party dealt 2 damage and took 0",
                                       "    Lex: 2 dealt"])

    def test_nothing_before_a_round(self):
        t = FightTally(PARTY.__contains__)
        t.feed(["Seneca attacks Guard: d20 = 15, needs 4+ (85%), hits AC -3, target AC 8 -> HIT"])
        self.assertEqual(t.end(), [])

    def test_the_fight_started_again(self):
        """Round 1 again with no end told (a foe out of sight for a moment): one fight, all of it told."""
        t = FightTally(PARTY.__contains__)
        t.feed(["Round 1: Seneca 29", "Round 2: Seneca 29", "Guard is killed", "Round 1: Seneca 30", "Round 1: Seneca 30",
                "Captain is killed"])
        self.assertEqual(t.end()[0], "Fight over: 4 rounds, 2 kills; the party dealt 0 damage and took 0")

    def test_damage_is_what_was_taken_off(self):
        """Damage counts as the hit points gone: not a roll that took none (a slime and blunt weapons), one cut
        down (a skeleton and edged ones), or what is over at a kill."""
        t = FightTally(PARTY.__contains__)
        t.feed([
            "Round 1: Seneca 29, Slime 24",
            "  Seneca hits Slime for 5: 1d4 = [3] +2 STR 18",
            "  Seneca hits Slime for 7: 1d4 = [3] +4 STR 20",
            "  Slime takes none of the 12 damage: immune to crushing",
            "  Jenna hits Skeleton for 21: 1d8 = [5] +16",
            "  Skeleton now 24/25 HP (-1: 1 of the 21 rolled, edged weapons do 1)",
            "  Lex hits Skeleton for 9: 1d8 = [5] +4",
            "  Jenna hits Skeleton for 30: 1d8 = [8] +22",
            "  Skeleton now 0/25 HP (-24)",
            "Skeleton is killed",
            "  Jenna hits Rat for 4: 1d4 = [4]",
            "  Lex hits Rat for 6: 1d6 = [6]",
            "  Rat takes none of the 4 damage: a protection or resistance took it",
            "  Rat now 2/8 HP (-6)",
        ])
        self.assertEqual(t.end(), [
            "Fight over: 1 round, 1 kill; the party dealt 31 damage and took 0",
            "    Jenna: 16 dealt, 1 kill",
            "    Lex: 15 dealt",
        ])

    def test_reduced_hits_leave_the_next_kill_to_its_attacker(self):
        for loss, line in ((7, "now 4/11 HP (-7: 7 of the 14 rolled, non-magical weapons do half)"),
                           (0, "takes none of the 14 damage: immune to crushing")):
            with self.subTest(loss=loss):
                t = FightTally(PARTY.__contains__)
                t.feed(["Round 1: Jenna 25",
                        "  Jenna hits Rampager for 8: 1d8 = [8]",
                        "  Jenna hits Rampager for 6: 1d8 = [6]",
                        "  Rampager " + line,
                        "  Lex hits Rampager for 8: 1d8 = [8]",
                        "  Rampager now 0/11 HP (-4)",
                        "Rampager is killed"])
                self.assertEqual(t.end(), [
                    f"Fight over: 1 round, 1 kill; the party dealt {loss + 4} damage and took 0",
                    *(["    Jenna: 7 dealt"] if loss else []),
                    "    Lex: 4 dealt, 1 kill"])

    def test_a_point_over_the_roll_leaves_the_next_hit(self):
        """Pethius's hits "for 17", 14 and 16 took 18, 15 and 7: his tally said 33, the last 7 nobody's (#1955)."""
        t = FightTally(PARTY.__contains__)
        t.feed(["Round 1: Jenna 25",
                "  Jenna hits Draxan for 17: 1d8 = [5]",
                "  Lex hits Draxan for 14: 1d8 = [2]",
                "  Draxan now 22/40 HP (-18)",
                "  Jenna hits Draxan for 16: 1d8 = [4]",
                "  Draxan now 7/40 HP (-15)",
                "  Draxan now 0/40 HP (-7)",
                "Draxan is killed"])
        self.assertEqual(t.end(), ["Fight over: 1 round, 1 kill; the party dealt 40 damage and took 0",
                                   "    Jenna: 25 dealt, 1 kill", "    Lex: 15 dealt"])

    def test_half_damage_shared_by_two_attackers(self):
        t = FightTally(PARTY.__contains__)
        t.feed(["Round 1: Jenna 25",
                "  Jenna hits Rampager for 8: 1d8 = [8]",
                "  Lex hits Rampager for 7: 1d8 = [7]",
                "  Rampager now 4 HP (-7: 7 of the 15 rolled, non-magical weapons do half)",
                "  Seneca hits Rampager for 8: 1d8 = [8]",
                "  Rampager now 0 HP (-4)",
                "Rampager is killed"])
        self.assertEqual(t.end(), [
            "Fight over: 1 round, 1 kill; the party dealt 11 damage and took 0",
            "    Jenna: 4 dealt", "    Lex: 3 dealt", "    Seneca: 4 dealt, 1 kill"])

    def test_stopped_blow_cannot_take_the_next_kill(self):
        for stopped in ("    Stoneskin on Guard: the blow stopped, one charge used, 2 left",
                        "    Guard (a thri-kreen of the 7th level or higher) tries to dodge a missile: "
                        "d20 = 12, needs 9+ -> dodged: no damage"):
            with self.subTest(stopped=stopped):
                t = FightTally(PARTY.__contains__)
                t.feed(["Round 1: Jenna 25", "  Jenna hits Guard for 8: 1d8 = [8]", stopped,
                        "  Lex hits Guard for 4: 1d8 = [4]", "  Guard now 0 HP (-4)", "Guard is killed"])
                self.assertEqual(t.end(), ["Fight over: 1 round, 1 kill; the party dealt 4 damage and took 0",
                                           "    Lex: 4 dealt, 1 kill"])

    def test_a_charmed_member(self):
        """A member who strikes another (charmed) dealt the foes nothing: the other took it. A helpless one
        takes more than the roll."""
        t = FightTally(PARTY.__contains__)
        t.feed([
            "Round 1: Seneca 29",
            "  Seneca hits Jenna for 7: 1d8 = [7]",
            "  Jenna now 11/25 HP (-14)",
            "  Jenna now 6/25 HP (-5)",  # (a trap's: nobody's hit)
        ])
        self.assertEqual(t.end(), ["Fight over: 1 round, 0 kills; the party dealt 0 damage and took 19",
                                   "    Jenna: took 19"])

    def test_dropped(self):
        """A game loaded in the middle of a fight: nothing is told of it, then or later."""
        t = FightTally(PARTY.__contains__)
        t.feed(["Round 1: Seneca 29", "Guard is killed"])
        t.drop()
        self.assertEqual(t.end(), [])

    def test_a_fight_that_starts_again_is_told_whole(self):
        """The game ends a fight with no foe in sight and begins it again at round 1 (the Isles' captain and his guards):
        an end not told between is one fight, with the rounds of all its parts."""
        t = FightTally(PARTY.__contains__)
        t.feed(["Round 1: Seneca 29", "Guard is killed", "Round 1: Seneca 29", "Round 2: Seneca 29", "Guard is killed",
                "Round 1: Seneca 30", "Guard is killed"])
        self.assertEqual(t.end()[0], "Fight over: 4 rounds, 3 kills; the party dealt 0 damage and took 0")
        t.feed(["Round 1: Seneca 29"])
        self.assertEqual(t.end()[0], "Fight over: 1 round, 0 kills; the party dealt 0 damage and took 0")


if __name__ == "__main__":
    unittest.main()
