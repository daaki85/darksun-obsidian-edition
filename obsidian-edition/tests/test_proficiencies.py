"""The proficiencies gladiators, rangers, thieves and fighters learn (proficiencies.py): who learns what and when, the
rolls and what they do, and both helpers' part of them, run in an emulator."""
import re
import struct
import types
import unittest
from pathlib import Path

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, x86_const as reg
except ImportError:  # (the emulator is optional: these cases skip without it)
    Uc = None

from dsloader import dicelog, game, kits, launch, proficiencies as p, specialize, speciesenemy, worldlights
from test_dsclog_drawing import DOS, build
from test_speciesenemy import Guest, Party

CLERIC, FIGHTER, GLADIATOR, PSIONICIST, RANGER, THIEF = 1, 9, 10, 12, 13, 17
INC = (Path(DOS) / "shared_routines.inc").read_text()
EQUS = {name: int(n) for name, n in re.findall(r"^((?:PR|PF|PROF)_\w+|\w+_TO_HIT|\w+_BONUS|TUMBLE_AC|TAUNT_HIT|SEEKER_BOW)\s+equ\s+(\d+)\b",
                                               INC, re.M)}


class LearningTests(unittest.TestCase):
    def test_the_levels(self):
        self.assertEqual(p.learned({GLADIATOR: 2}, []), {})
        self.assertEqual(p.learned({GLADIATOR: 9}, []), {p.TAUNTING: 3, p.ARMOR: 5, p.ACTING: 7, p.WEAKNESS: 9})
        most = p.learned({GLADIATOR: 21}, [])
        self.assertNotIn(p.WEAKNESS, most)  # (Exploit Weakness has its place)
        self.assertEqual(most[p.RELENTLESS], 21)
        self.assertEqual(p.learned({RANGER: 18}, []), {p.ALERTNESS: 3, p.CAMOUFLAGE: 5, p.HUNTING: 7, p.DRAW: 9, p.BLIND: 12,
                                                       p.SEASONED: 15, p.OFF_HAND: 18})
        self.assertEqual(p.learned({FIGHTER: 11, THIEF: 12}, []), {p.TUMBLING: 1, p.JUGGLING: 3, p.CLOSE: 6, p.BLIND: 12})
        self.assertEqual(p.learned({1: 20, PSIONICIST: 2}, []), {})

    def test_the_kits(self):
        self.assertIn(p.BACKSTAB, p.learned({RANGER: 7}, [kits.STALKER]))
        self.assertIn(p.WOUNDS, p.learned({RANGER: 6}, [kits.SEEKER]))
        self.assertNotIn(p.WOUNDS, p.learned({RANGER: 6}, []))
        self.assertEqual(p.learned({CLERIC: 1, RANGER: 6}, [kits.RESCUER])[p.WOUNDS], 6)
        self.assertNotIn(p.WOUNDS, p.learned({CLERIC: 9, RANGER: 5}, [kits.RESCUER]))  # (its ranger level alone)
        self.assertEqual({k: p.change(p.EXPLOIT, k) for k in ((), (kits.CHAMPION,), (kits.BRUTE,))},
                         {(): -2, (kits.CHAMPION,): -4, (kits.BRUTE,): 0})
        self.assertEqual(p.change(p.TAUNTING, [kits.BRUTE]), -2)
        self.assertEqual(p.change(p.ARMOR, [kits.TWIN_BLADE]), -4)
        self.assertEqual(p.change(p.HUNTING, [kits.STALKER]), -3)
        self.assertEqual((p.change(p.DRAW, []), p.change(p.DRAW, [kits.JUSTIFIER])), (-8, -8))
        self.assertNotIn(p.CAMOUFLAGE, p.learned({RANGER: 18}, [kits.JUSTIFIER]))
        self.assertEqual(p.change(p.RELENTLESS, []), -8)
        thief = lambda *kids: p.learned({THIEF: 12}, kids)
        self.assertEqual(thief().keys() - thief(kits.ASSASSIN).keys(), {p.JUGGLING})
        self.assertEqual(thief().keys() - thief(kits.SCOUT).keys(), {p.CLOSE})
        self.assertEqual([(p.change(p.JUGGLING, [k]), p.change(p.CLOSE, [k])) for k in (kits.SWASHBUCKLER, kits.SHINOBI, kits.GHETTO)],
                         [(-2, 0), (0, -2), (-2, 2)])

    def test_a_natural_20_always_fails(self):
        self.assertTrue(p.Check(p.HUNTING, p.WIS, 24, -1, 19).made)
        self.assertFalse(p.Check(p.HUNTING, p.WIS, 24, -1, 20).made)
        self.assertEqual(p.Check(p.ALERTNESS, p.WIS, 14, 1, 3).text(), "d20 = 3, needs 15 or less (WIS 14 + 1)")
        self.assertEqual(p.Check(p.TUMBLING, p.DEX, 17, 0, 18).text(), "d20 = 18, needs 17 or less (DEX 17)")

    def test_a_seekers_bow(self):
        bow = bytes((2,)) + bytes(7) + b"\x81" + bytes(11)
        self.assertEqual([kits.forbids(kits.SEEKER, bow, kits.BOW, False, sphere=2, level=n) for n in (8, 9)],
                         [kits.forbids(kits.SEEKER, bow, kits.BOW, False, sphere=2), False])

    def test_the_switch(self):
        self.assertTrue(p.on({}))
        self.assertFalse(p.on({p.SETTING: False}))
        self.assertIs(launch.SWITCH_DEFAULTS[p.SETTING], True)


class Side(Party):
    """A party and its foes with abilities, levels and what the module asks of a game."""

    def __init__(self, *people, kit=(), levels=(), scores=(18, 16, 15, 12, 14, 12)):
        super().__init__(*people, kit=kit)
        self.levels, self.scores, self.fight = list(levels), scores, False
        self.armour, self.heavy, self.hp, self.ds = True, False, {}, Party.ds
        struct.pack_into("<HH", self.guest.bytes, self.ds * 16 + game.CREATURES_PTR, 0, 0x3000)
        for i, (_, _, classes) in enumerate(people):
            self.put(i, game.SHEET_CLASSES, bytes(classes).ljust(3, b"\0"))
            self.put(i, game.SHEET_LEVELS, bytes([self.levels[i]] * len(classes)).ljust(3, b"\0"))
            self.put(i, game.SHEET_MAX_HP, struct.pack("<h", 50))

    def class_level(self, i, cls):
        return self.levels[i] if i < len(self.people) and cls in self.people[i][2] else 0

    def creature(self, i):
        out = bytearray(super().creature(i))
        struct.pack_into("<h", out, 0, self.hp.get(i, 50))
        out[game.CREATURE_ABILITIES:game.CREATURE_ABILITIES + 6] = bytes(self.scores)
        out[game.CREATURE_SIDE] = self.sides.get(i, 2 if i >= 4 else 0)
        out[game.CREATURE_STATUS] = self.statuses.get(i, 1)
        return bytes(out)

    def kit_ids(self, i):
        return self.kits if i == 0 else []

    combatant_creature = staticmethod(lambda c: c)
    combatant_name = property(lambda self: self.creature_name)
    in_combat = property(lambda self: lambda: self.fight)
    is_foe = staticmethod(lambda rec: rec[game.CREATURE_SIDE] == 2)
    sides, statuses, sky, beasts = {}, {}, True, {}
    outdoors = property(lambda self: lambda i: self.sky)
    helpless = staticmethod(lambda i: None)
    holds_shield = staticmethod(lambda i: False)
    str_damage = staticmethod(lambda n: 2)
    armour_worn = property(lambda self: lambda i: self.armour)
    heavy_armour_worn = property(lambda self: lambda i: self.heavy)
    saves_now = staticmethod(lambda i: [game.SaveNow(12, 12, [])])


def four(*first, kit=(), level=9, foe=5, **kw):
    """The member to look at, three fighters below 12 and a foe."""
    fighters = [(name, 1, [FIGHTER]) for name in ("Lex", "Wulf", "Kay")]
    return Side(first, *fighters, ("Zombie", game.UNDEAD, [FIGHTER]), kit=kit, levels=(level, 5, 5, 5, foe), **kw)


AT = 0x8000


class Helped(p.Proficiencies):
    """The Loader's side with a helper at AT that begins fights as PROF_ROUND_T does."""

    def __init__(self, rolls=lambda a, b: 3):
        super().__init__(rolls)
        self.time = 0.0

    def go(self, gd, seconds=1.0):
        self.time += seconds
        return self.update(gd, 0, "a load", self.time)

    def begin(self, gd):
        b = gd.guest.bytes
        b[AT + p.NOW:AT + p.NOW + p.TABLE] = b[AT:AT + p.TABLE]
        b[AT + p.FIGHTS] += 1
        b[AT + p.ROUND] = 1
        gd.fight = True
        return self.go(gd)


class RowTests(unittest.TestCase):
    def setUp(self):
        old, p.place = p.place, lambda guest, tsr_hdr: AT
        self.addCleanup(setattr, p, "place", old)
        self.addCleanup(setattr, p, "ON", p.ON)

    def effects(self, gd, rolls=lambda a, b: 3):
        helped = Helped(rolls)
        helped.go(gd)
        said = helped.begin(gd)
        return helped.of(0), said

    def test_a_gladiators(self):
        e, said = self.effects(four("Darok", 1, [GLADIATOR]))
        self.assertEqual((e.double, e.act, e.ac, e.bonus, e.flags), (1, 0b10, 1, 0, 0))
        self.assertEqual(said, [
            "Darok uses Armor Skill: d20 = 3, needs 14 or less (DEX 16 - 2) -> AC 1 better this fight",
            "Darok uses Arena Acting: d20 = 3, needs 11 or less (CHA 12 - 1) -> +3 to hit and damage in round 2",
            "Darok uses Identify Weakness: d20 = 3, needs 12 or less (WIS 14 - 2) -> double damage and -4 to hit in round 1"])
        e, _ = self.effects(four("Darok", 1, [GLADIATOR], level=21))
        self.assertEqual((e.double, e.bonus, e.flags), (0b11, 1, p.PF_MORE | p.PF_BLIND))
        self.assertEqual(self.effects(four("Darok", 1, [GLADIATOR], kit=[kits.CHAMPION]))[0].ac, 2)
        self.assertEqual(self.effects(four("Darok", 1, [GLADIATOR], kit=[kits.TWIN_BLADE]))[0].act, 0b110)

    def test_failed_and_out_of_place(self):
        gd = four("Darok", 1, [GLADIATOR])
        gd.armour = False
        e, said = self.effects(gd, lambda a, b: 19)
        self.assertEqual(e, p.Effects())
        self.assertEqual([line.rsplit(" -> ")[1] for line in said], ["fails", "fails"])  # (no armor: no Armor Skill)

    # what Codex's review of 2026-12-31 found
    def started(self, *who, rolls=lambda a, b: 3, **kw):
        gd, helped = four(*who, **kw), Helped(rolls)
        helped.go(gd)
        helped.begin(gd)
        return gd, helped

    def test_the_switch_off_ends_a_taunt_and_camouflage(self):
        gd, helped = self.started("Darok", 1, [GLADIATOR], rolls=lambda a, b: 1, scores=(18, 16, 15, 12, 12, 12))
        helped.attacked(gd, 0, 4)
        self.assertEqual(helped.enraged, {0: 4})
        helped.on = False
        helped.go(gd)
        self.assertEqual(gd.guest.read(AT + p.TAUNT, 8), b"\xff" * 8)
        helped.on = True
        helped.go(gd)
        self.assertEqual(gd.guest.read(AT + p.TAUNT, 8), b"\4\0" + b"\xff" * 6)
        gd, helped = self.started("Jenna", 1, [RANGER])
        self.assertEqual(gd.camouflaged, {0})
        helped.on = False
        helped.go(gd)
        self.assertEqual(gd.camouflaged, frozenset())

    def test_a_fight_begun_with_its_attacks_read(self):
        gd, helped = four("Darok", 1, [GLADIATOR], scores=(18, 16, 15, 12, 12, 12)), Helped(lambda a, b: 1)
        helped.go(gd)
        b = gd.guest.bytes
        b[AT + p.FIGHTS] += 1
        b[AT + p.ROUND] = 1
        gd.fight = True
        self.assertEqual(len(helped.sync(gd)), 3)
        self.assertEqual((helped.doubles(0, 1), helped.number), (p.WEAKNESS, 1))
        self.assertEqual(len(helped.attacked(gd, 0, 4)), 2)
        self.assertEqual(helped.sync(gd), [])

    def test_a_load_and_a_companion_who_joins(self):
        gd, helped = self.started("Darok", 1, [GLADIATOR])
        helped.update(gd, 0, "a load", helped.time + 1, True)  # (the pass's own check: somebody came)
        self.assertEqual(helped.of(0).double, 1)
        gd.fight = False
        helped.update(gd, 0, "another load", helped.time + 2)
        self.assertEqual((helped.of(0), any(gd.guest.read(AT + p.NOW, p.TABLE))), (p.Effects(), False))

    def test_attached_in_a_fight(self):
        gd, helped = self.started("Jenna", 1, [RANGER], level=18, rolls=lambda a, b: 1)
        gd.guest.write(AT + p.TAUNT, b"\4\0")
        row = gd.guest.read(AT + p.NOW, p.PR_TUMBLE)
        late = Helped()
        self.assertEqual(late.go(gd) + late.go(gd), [])
        self.assertEqual((late.of(0), late.enraged), (helped.of(0), {0: 4}))
        self.assertEqual((gd.guest.read(AT + p.NOW, p.PR_TUMBLE), gd.camouflaged), (row, {0}))
        gd, _ = self.started("Darok", 1, [GLADIATOR], level=21, rolls=lambda a, b: 1)
        late = Helped()
        late.go(gd)
        self.assertEqual((late.of(0).double, late.of(0).act, late.of(0).bonus, late.of(0).flags & p.PF_MORE), (3, 2, 1, p.PF_MORE))
        self.assertEqual(late.attacked(gd, 0, 4), [])

    def test_a_tumble_roll_for_each_round(self):
        rolled = [3]
        gd, helped = self.started("Fayna", 1, [THIEF], rolls=lambda a, b: rolled[0])
        rolled[0] = 19
        for number in range(1, 10):
            gd.guest.bytes[AT + p.ROUND] = number
            helped.go(gd)
            bit = gd.guest.read(AT + p.NOW + p.PR_TUMBLE, 1)[0] >> (number - 1 & 7) & 1
            self.assertEqual(bit, number < 9, number)

    def test_a_tumble_is_told_once(self):
        gd, helped = self.started("Fayna", 1, [THIEF])
        b = gd.guest.bytes
        b[AT + p.TRIED], b[AT + p.BY], b[AT + p.AT] = 1, 4, 1
        self.assertEqual(helped.tumbled(gd, 0, 4, 1), [("target tumbles", -4)])
        self.assertEqual(helped.tumbled(gd, 0, 4, 1), [])
        self.assertEqual(len(helped.go(gd)), 1)
        helped.begin(gd)
        self.assertEqual(helped.tumbled(gd, 0, 4, 1), [])  # (the last fight's: the thief has acted in this one's first round)

    def test_wounds_tended_before_the_next_fight(self):
        gd, helped = self.started("Jenna", 1, [RANGER], kit=[kits.SEEKER], level=6)
        gd.hp, gd.fight = {1: 30}, False
        helped.go(gd, 0.1)
        said = helped.begin(gd)
        self.assertTrue(any(p.WOUNDS in line for line in said))
        self.assertEqual(struct.unpack("<h", gd.guest.read(0x30000 + game.CREATURE_SIZE, 2))[0], 36)

    def test_the_stunned_are_tended_too(self):
        gd = four("Jenna", 1, [RANGER], kit=[kits.SEEKER], level=6)
        gd.hp = {1: 30}
        for status, short in ((1, 20), (2, 20), (3, 20), (4, 0), (5, 0), (8, 0)):
            gd.statuses = {1: status}
            self.assertEqual(p.Proficiencies._wounds(gd, 1), short, status)

    def test_camouflage_under_a_roof(self):
        gd, helped = self.started("Jenna", 1, [RANGER])
        gd.sky = False
        helped.go(gd)
        self.assertEqual(gd.camouflaged, frozenset())
        gd.sky = True
        helped.go(gd)
        self.assertEqual(gd.camouflaged, {0})

    def test_both_games_say_when_a_game_is_read_in(self):
        from dsloader import ravlog
        for log in (dicelog.DiceLog, ravlog.RavDiceLog):
            self.assertLessEqual({"proficiencies", "proficiencies_load"}, {step.name for step in log.PASS}, log)

    def test_a_taunt_after_the_swing_was_worked_out(self):
        """Both swings of one attack have the THAC0 from before the taunt: the log goes by the game's number."""
        locals_ = {game.SETUP_THAC0_LOCAL: 12, game.SETUP_BONUS_LOCAL: 1}
        e = types.SimpleNamespace(parent_local=locals_.get)
        parts = [(p.TACTICS, 1), ("target enraged", 1)]
        self.assertEqual(dicelog.DiceLog._rage_counted(e, 8, 1, [("elf", 1)], parts), [(p.TACTICS, 1)])
        self.assertEqual(dicelog.DiceLog._rage_counted(e, 7, 1, [("elf", 1)], parts), parts)
        self.assertEqual(dicelog.DiceLog._rage_counted(e, 5, 1, [("elf", 1)], parts), parts)

    def test_a_class_lost_or_a_place_left(self):
        gd, helped = self.started("Darok", 1, [GLADIATOR])
        gd.levels = (2, 5, 5, 5, 5)
        helped.go(gd)
        self.assertEqual(helped.of(0), p.Effects())
        gd, helped = self.started("Darok", 1, [GLADIATOR])
        gd.creature_name = lambda i: "Another"
        helped.go(gd)
        self.assertEqual((helped.of(0), gd.guest.read(AT + p.NOW, 3)), (p.Effects(), bytes(3)))
        gd, helped = self.started("Darok", 1, [GLADIATOR])
        gd.in_party = lambda i: i != 0
        helped.go(gd)
        self.assertEqual(helped.of(0), p.Effects())

    def test_a_member_dropped_before_the_fight_rolls_nothing(self):
        """Dropped by View Character, whether the Loader has looked since or not, and somebody else in the place."""
        gd, helped = four("Darok", 1, [GLADIATOR]), Helped(lambda a, b: 2)
        helped.go(gd)
        gd.in_party = lambda i: 0 < i < 4
        self.assertEqual(helped.begin(gd), [])
        gd, helped = four("Darok", 1, [GLADIATOR]), Helped(lambda a, b: 2)
        helped.go(gd)
        gd.in_party = lambda i: 0 < i < 4
        helped.go(gd)
        self.assertEqual((helped.next.checks.get(0), helped.next.owners.get(0), helped.begin(gd)), (None, None, []))
        gd, helped = four("Darok", 1, [GLADIATOR]), Helped(lambda a, b: 2)
        helped.go(gd)
        name = gd.creature_name
        gd.creature_name = lambda i: "Another" if i == 0 else name(i)
        self.assertEqual(helped.begin(gd), [])
        gd, helped = four("Darok", 1, [GLADIATOR]), Helped(lambda a, b: 2)
        helped.go(gd)
        self.assertEqual(len(helped.begin(gd)), 3)  # (with nobody dropped)

    def test_a_taunt_waits_for_a_foe(self):
        gd, helped = self.started("Darok", 1, [GLADIATOR], rolls=lambda a, b: 1, scores=(18, 16, 15, 12, 12, 12))
        gd.sides = {4: 4}
        self.assertEqual(helped.attacked(gd, 0, 4), [])
        gd.sides = {}
        self.assertEqual(len(helped.attacked(gd, 0, 4)), 2)

    def test_a_rangers(self):
        gd = four("Jenna", 1, [RANGER], level=18)
        gd.give(0, speciesenemy.UNDEAD)
        gd.guest.bytes[gd.ds * 16 + game.STR_TO_HIT + 18] = 1
        e, _ = self.effects(gd)
        self.assertEqual((e.alert, e.hunt, e.others, e.draw_hit, e.draw_damage, e.flags), (1, 4, 2, 1, 2, p.PF_OFF_HAND | p.PF_BLIND | p.PF_CAMOUFLAGE))
        for kit, alert, hunt, others, stab in ((kits.JUSTIFIER, 3, 4, 2, 0), (kits.SEEKER, 1, 2, 1, 0), (kits.STALKER, 1, 4, 2, 3)):
            gd.kits, gd.fight = [kit], False
            e, _ = self.effects(gd)
            self.assertEqual((e.alert, e.hunt, e.others, e.stab), (alert, hunt, others, stab))
            self.assertEqual(gd.camouflaged, set() if kit == kits.JUSTIFIER else {0})

    def test_no_species_enemy_no_hunting(self):
        e, said = self.effects(four("Jenna", 1, [RANGER], level=15))
        self.assertEqual((e.hunt, e.others), (0, 0))
        self.assertFalse(any(p.HUNTING in line for line in said))

    def test_an_arrows_strong_draw(self):
        """A check for each arrow, rolled before it flies: the helper's count says which."""
        gd, rolled = four("Jenna", 1, [RANGER]), iter([10, 11] * 1000)
        gd.guest.bytes[gd.ds * 16 + game.STR_TO_HIT + 18] = 1
        helped = Helped(lambda a, b: next(rolled))
        helped.go(gd)
        said = helped.begin(gd)
        self.assertFalse(any(p.DRAW in line for line in said))
        ready = list(helped._arrows.next[0])
        self.assertEqual(gd.guest.read(AT + p.DRAWS, 1)[0], sum(1 << n for n, d20 in enumerate(ready) if d20 <= 10))
        gd.guest.bytes[AT + p.ARROWS] = 2
        helped.sync(gd)
        said = []
        for d20 in ready[:2]:
            shot = helped.arrow(gd, 0, True)
            said.append(helped.arrow_text(0, shot))
            self.assertEqual(helped.damage(0, 0, False, True, 3), [(p.DRAW, 2)] if d20 <= 10 else [])
            self.assertEqual(helped.damage(0, 0, False, False, 3), [])
        self.assertEqual(sorted(said), ["Strong Draw: d20 = 10, needs 10 or less (STR 18 - 8) -> +1 to hit and +2 damage",
                                        "Strong Draw: d20 = 11, needs 10 or less (STR 18 - 8) -> fails"])
        self.assertIsNone(helped.arrow(gd, 0, True))  # (none shot)
        gd.guest.bytes[AT + p.ARROWS] = 3  # (shot since the pass began)
        self.assertEqual(helped.arrow(gd, 0, True).d20, ready[2])
        gd.guest.bytes[AT + p.ARROWS] = 4  # (its line lost: not the next one's)
        for _ in range(p.AHEAD_PASSES + 1):
            helped.sync(gd)
        self.assertIsNone(helped.arrow(gd, 0, True))
        self.assertIsNone(helped.arrow(gd, 1, True))
        gd.fight = False
        helped.go(gd, 1)
        helped.go(gd, 5)
        gd.guest.bytes[AT + p.ARROWS] = 5  # (the shot that begins a fight)
        self.assertEqual((helped.now, helped.arrow(gd, 0, True).score), (None, 18))
        gd.scores = (15, 16, 15, 12, 14, 12)
        gd.str_damage = lambda n: 0
        helped.go(gd)
        gd.guest.bytes[AT + p.ARROWS] = 6
        self.assertIsNone(helped.arrow(gd, 0, True))  # (nothing STR adds)

    def test_a_tumbler(self):
        gd = four("Fayna", 1, [THIEF])
        rolls = iter([3] * 1000)
        e, said = self.effects(gd, lambda a, b: next(rolls))
        self.assertEqual((e.tumble, e.flags, said), (0xFF, p.PF_TUMBLER | p.PF_JUGGLER, []))
        gd.heavy = True
        self.assertEqual(self.effects(gd)[0].flags, 0)

    def test_close_quarters(self):
        """A thief's from level 6, rolled only away from the open sky; not for a beast's claws."""
        gd = four("Fayna", 1, [THIEF])
        e, said = self.effects(gd)
        self.assertEqual((e.flags & p.PF_CLOSE, said), (0, []))
        gd.sky = False
        e, said = self.effects(gd)
        self.assertEqual((e.flags & p.PF_CLOSE, e.makers()), (p.PF_CLOSE, {p.CLOSE}))
        self.assertEqual(said, ["Fayna uses Close-quarter Fighting: d20 = 3, needs 16 or less (DEX 16) -> "
                                "+2 to hit this fight with fists and piercing or bludgeoning melee weapons"])
        self.assertEqual(self.effects(gd, lambda a, b: 17)[0].flags & p.PF_CLOSE, 0)
        gd.beasts = {0: "wyvern"}
        self.assertEqual(self.effects(gd)[0].flags & p.PF_CLOSE, 0)

    def test_close_quarters_weapons(self):
        gd = four("Fayna", 1, [THIEF])
        gd.sky, helped = False, Helped()
        helped.go(gd)
        helped.begin(gd)
        types = {specialize.kind_of(t): t for t in range(100) if specialize.kind_of(t) is not None}
        works = {kind for kind, t in types.items() if helped.close(0, t, False)}
        self.assertEqual(works, p.CLOSE_WEAPONS & types.keys())
        self.assertNotIn(specialize.KINDS.index("long sword"), works)
        self.assertEqual(helped.close(0, None, False), [(p.CLOSE, 2)])  # (fists)
        self.assertEqual(helped.close(0, types[specialize.KINDS.index("dagger")], True), [])  # (thrown)
        self.assertEqual(helped.close(1, None, False), [])
        gd = four("Fayna", 1, [THIEF], kit=[kits.GHETTO])
        gd.sky, helped = False, Helped()
        helped.go(gd)
        self.assertTrue(helped.begin(gd)[0].endswith("needs 18 or less (DEX 16 + 2) -> +2 to hit this fight with daggers in melee"))
        self.assertEqual({kind for kind, t in types.items() if helped.close(0, t, False)}, {kits.DAGGER})
        self.assertEqual(helped.close(0, None, False), [])

    def test_a_catch(self):
        """Each catch tried has a check rolled before it, and is told with the throw's line."""
        gd, rolled = four("Fayna", 1, [THIEF]), iter([14, 15] * 1000)
        dagger, bow = (next(t for t in range(100) if specialize.kind_of(t) == specialize.KINDS.index(k)) for k in ("dagger", "bow"))
        helped = Helped(lambda a, b: next(rolled))
        helped.go(gd)
        helped.begin(gd)
        self.assertEqual(helped.of(0).flags, p.PF_TUMBLER | p.PF_JUGGLER)
        ready = list(helped._catches.next[0])
        self.assertEqual(gd.guest.read(AT + p.CATCHES, 1)[0], sum(1 << n for n, d20 in enumerate(ready) if d20 <= 14))
        self.assertIsNone(helped.caught(gd, 0, dagger))  # (none tried)
        gd.guest.bytes[AT + p.TOSSES] = 2
        self.assertIsNone(helped.caught(gd, 0, bow))
        self.assertIsNone(helped.caught(gd, 1, dagger))
        self.assertEqual(sorted(helped.caught_text(helped.caught(gd, 0, dagger)) for _ in range(2)),
                         ["Juggling: d20 = 14, needs 14 or less (DEX 16 - 2) -> caught, no damage",
                          "Juggling: d20 = 15, needs 14 or less (DEX 16 - 2) -> fails"])
        self.assertIsNone(helped.caught(gd, 0, dagger))
        gd.heavy = True
        helped.go(gd)
        self.assertEqual(helped.of(0).flags, 0)

    def test_over_and_the_next(self):
        gd, helped = four("Darok", 1, [GLADIATOR]), Helped()
        helped.go(gd)
        helped.begin(gd)
        self.assertTrue(any(gd.guest.read(AT + p.NOW, p.TABLE)))
        self.assertEqual(len(helped.begin(gd)), 3)  # (an arena's next wave, the fight never over between)
        gd.fight = False
        helped.go(gd)
        helped.go(gd, 3.0)
        self.assertFalse(any(gd.guest.read(AT + p.NOW, p.TABLE)))
        self.assertTrue(any(gd.guest.read(AT, p.TABLE)))
        self.assertEqual(helped.of(0), p.Effects())

    def test_the_switch_off(self):
        gd, helped = four("Darok", 1, [GLADIATOR]), Helped()
        helped.go(gd)
        helped.begin(gd)
        helped.on = False
        helped.go(gd)
        self.assertFalse(any(gd.guest.read(AT, 2 * p.TABLE)) or gd.guest.read(AT + p.BOWS, 1)[0])
        self.assertEqual((helped.of(0), helped.attacked(gd, 0, 4), p.any_bow(20)), (p.Effects(), [], False))
        helped.on = True
        helped.go(gd)
        self.assertTrue(p.any_bow(9))

    def test_taunting(self):
        gd = four("Darok", 1, [GLADIATOR], scores=(18, 16, 15, 12, 13, 12))
        helped = Helped()
        helped.go(gd)
        helped.begin(gd)
        said = helped.attacked(gd, 0, 4)
        self.assertEqual(said, ["Darok uses Taunting on Zombie: d20 = 3, needs 13 or less (WIS 13) -> works",
                                "Zombie's save against paralysis: d20 = 3, needs 12+ -> failed, enraged this fight: "
                                "2 worse to hit, AC 1 worse, +1 damage"])
        self.assertEqual(struct.unpack("<4H", gd.guest.read(AT + p.TAUNT, 8))[0], 4)
        self.assertEqual(helped.attacked(gd, 0, 4), [])  # (the first foe alone)
        self.assertEqual(helped.to_hit(4, 4, 0, 1), [("enraged", -2)])
        self.assertEqual(helped.to_hit(1, 1, 4, 1), [("target enraged", 1)])
        self.assertEqual(helped.damage(4, 4, False, False, 1), [("enraged", 1)])

    def test_who_isnt_taunted(self):
        for gd, why in ((four("Darok", 1, [GLADIATOR]), "no effect, Zombie has WIS 14"),
                        (four("Darok", 1, [GLADIATOR], foe=14, scores=(18, 16, 15, 12, 13, 12)), "no effect, Zombie is level 14")):
            helped = Helped()
            helped.go(gd)
            helped.begin(gd)
            self.assertEqual(helped.attacked(gd, 0, 1), [])  # (one of the party)
            self.assertTrue(helped.attacked(gd, 0, 4)[0].endswith(why))
            self.assertEqual(helped.enraged, {})

    def test_what_is_learned_is_told_once(self):
        gd, helped = four("Darok", 1, [GLADIATOR], level=8), Helped()
        self.assertEqual(helped.go(gd), [])
        gd.levels[0] = 9
        self.assertEqual(helped.go(gd), ["Darok has learned Identify Weakness."])
        self.assertEqual(helped.go(gd), [])
        gd.levels[0] = 12
        self.assertEqual(helped.update(gd, 0, "another load", 99.0), [])

    def test_tending_wounds(self):
        gd, helped = four("Jenna", 1, [RANGER], kit=[kits.SEEKER], level=9), Helped(lambda a, b: min(b, 3))
        gd.hp = {0: 50, 1: 30, 2: 48, 3: 0}
        helped.go(gd)
        helped.begin(gd)
        gd.fight = False
        helped.go(gd)
        self.assertEqual(helped.go(gd, 3.0), ["Jenna uses Tend Wounds: d20 = 3, needs 12 or less (WIS 14 - 2) -> heals 3d3 each: "
                                             "Lex +9, Wulf +2"])
        self.assertEqual(struct.unpack("<h", gd.guest.read(0x30000 + game.CREATURE_SIZE, 2))[0], 39)

    def test_a_rescuer_tends_wounds(self):
        """A cleric/ranger: the dice by its ranger level, with none of its cures' 1 more a die."""
        gd, helped = four("Jenna", 4, [CLERIC, RANGER], kit=[kits.RESCUER], level=7), Helped(lambda a, b: min(b, 3))
        whole = gd.class_level
        gd.class_level = lambda i, cls: 9 if cls == CLERIC and whole(i, cls) else whole(i, cls)
        gd.hp = {1: 30}
        helped.go(gd)
        helped.begin(gd)
        gd.fight = False
        helped.go(gd)
        self.assertEqual(helped.go(gd, 3.0), ["Jenna uses Tend Wounds: d20 = 3, needs 12 or less (WIS 14 - 2) -> heals 2d3 each: Lex +6"])

    def test_two_who_tend_wounds(self):
        """Each makes a check of their own, the second for what the first left."""
        gd, helped = four("Jenna", 1, [RANGER], kit=[kits.SEEKER], level=9), Helped(lambda a, b: min(b, 3))
        helped.go(gd)
        helped.begin(gd)
        gd.hp, gd.fight = {1: 36}, False
        gd.kit_ids = lambda i: [kits.SEEKER] if i == 0 else [kits.RESCUER] if i == 2 else []
        sheets = gd.class_level
        gd.class_level = lambda i, cls: 6 if i == 2 and cls == RANGER else sheets(i, cls)
        gd.put(2, game.SHEET_CLASSES, bytes((CLERIC, RANGER, 0)))
        write = gd.guest.write

        def healed(at, data):
            write(at, data)
            if at == 0x30000 + game.CREATURE_SIZE:
                gd.hp[1], = struct.unpack("<h", data)
        gd.guest.write = healed
        helped.go(gd)
        said = [line for line in helped.go(gd, 3.0) if p.WOUNDS in line]
        self.assertEqual([line.split("-> ")[1] for line in said], ["heals 3d3 each: Lex +9", "heals 2d3 each: Lex +5"])

    def test_blind_fighting_halves_the_dark(self):
        gd, helped = four("Lara", 1, [FIGHTER], level=12), Helped()
        dark = [("starlight", -3), ("in magical darkness", -4), ("target in magical darkness", 4), ("moonlight", -1)]
        helped.go(gd)
        self.assertEqual(helped.blind(0, dark), dark)
        helped.begin(gd)
        self.assertEqual([n for _, n in helped.blind(0, dark)], [-1, -2, 4, 0])
        self.assertEqual(helped.blind(1, dark), dark)


class Attack:
    """One helper, and the weapon attack routine's frame in the game it is for."""
    SLOTS = {"dsclog.asm": dict(target=0x494A, turn=0x4979, things=(0x3972 - 0x4356, 0xC36), init=(0x4356 - 0x37BD, 0xD9), first=0x55A,
                                bonus=0x12, swing=0x14, made=0x0A, going=0x0C, items=(0x165D, 0x15, 0x11), rear=(0x1A, 0x24, 0x20, 2),
                                types=(0x1669, 20, 4)),
             "dsclog2.asm": dict(target=0x4206, turn=0x426D, things=(0x3F49 - 0x47E0, 0x0C33), init=(0x47E0 - 0x3C4F, 0xDC), first=0x54E,
                                 bonus=0x14, swing=0x16, made=0x0C, going=0x0E, items=(0x19C1, 0x17, 0x13), rear=(0x19, 0x21, 0x1E, 1),
                                 types=(0x19CD, 15, 2))}
    TSR, DS, SS, BP, STOP = 0x1000, 0x6000, 0x7000, 0x800, 0x0500

    def __init__(self, asm):
        exe, self.sym = build(str(Path(DOS) / asm))
        self.at = self.SLOTS[asm]
        image = exe[struct.unpack_from("<H", exe, 8)[0] * 16:]
        self.tail = self.TSR + self.sym["TAIL_PARAS"]
        self.wake = asm == "dsclog2.asm"
        self.cpu = Uc(UC_ARCH_X86, UC_MODE_16)
        self.cpu.mem_map(0, 0x100000)
        self.cpu.mem_write(self.TSR * 16, image)
        for i in range(8):  # (the combatants: creatures of the same number)
            seg, off = self.at["things"]
            self.cpu.mem_write((self.DS + seg) * 16 + off + 3 * i, struct.pack("<BH", 2, i))
        self.frame(0x0A, 12)
        self.frame(0x0E, 0)
        self.frame(0x12, 5)
        self.frame(0x16, 1)
        self.frame(0x18, 0)
        self.ds(self.at["target"], 5)
        self.ds(self.at["turn"], 5)

    def frame(self, at, value=None, size=2):
        """The word at [BP+AT]."""
        where = self.SS * 16 + self.BP + at
        if value is None:
            return int.from_bytes(self.cpu.mem_read(where, size), "little", signed=True)
        self.cpu.mem_write(where, (value & (1 << 8 * size) - 1).to_bytes(size, "little"))

    def ds(self, at, value):
        self.cpu.mem_write(self.DS * 16 + at, struct.pack("<H", value & 0xFFFF))

    def label(self, name):
        return self.TSR * 16 + self.sym[name]

    def rows(self, *rows, name="prof_rows"):
        self.cpu.mem_write(self.label(name), b"".join(e.row() for e in rows).ljust(p.TABLE, b"\0"))

    def round(self, n):
        self.cpu.mem_write(self.label("prof_round"), bytes([n]))

    def call(self, name, **regs):
        """The tail's routine NAME run; its registers after."""
        cpu, get = self.cpu, lambda r: getattr(reg, "UC_X86_REG_" + r.upper())
        cpu.mem_write(self.STOP, b"\xF4")
        base = dict(ax=0x1111, bx=0x2222, cx=0x3333, dx=0x4444, si=0x5555, di=0x6666)
        base.update(regs)
        # (a near return in the tail's segment, to a HLT there)
        stop = self.sym["TAIL_PARAS"] and 0xFFF0
        cpu.mem_write(self.tail * 16 + stop, b"\xF4")
        sp = 0x700
        cpu.mem_write(self.SS * 16 + sp, struct.pack("<H", stop))
        for r, v in dict(base, cs=self.tail, ds=self.DS, es=0x100, ss=self.SS, gs=self.TSR, fs=0x200, sp=sp, bp=self.BP).items():
            cpu.reg_write(get(r), v)
        cpu.emu_start(self.label(name), self.tail * 16 + stop, count=3000)
        after = {r: cpu.reg_read(get(r)) for r in (*base, "sp", "bp", "ds", "es", "gs")}
        assert (after["sp"], after["bp"], after["ds"], after["es"], after["gs"]) == (sp + 2, self.BP, self.DS, 0x100, self.TSR), (name, after)
        return {r: (after[r] ^ 0x8000) - 0x8000 for r in base}, base


@unittest.skipUnless(Uc, "needs unicorn")
class HelperTests(unittest.TestCase):
    def both(self):
        return [Attack(asm) for asm in Attack.SLOTS]

    def test_the_numbers_are_the_loaders(self):
        for name, value in EQUS.items():
            if hasattr(p, name):
                self.assertEqual(getattr(p, name), value, name)
        self.assertEqual(EQUS["PROF_ROW"], p.ROW)
        for asm in Attack.SLOTS:
            exe, sym = build(str(Path(DOS) / asm))
            image = exe[struct.unpack_from("<H", exe, 8)[0] * 16:]
            for name, weapons in (("close_kinds", {-1} | p.CLOSE_WEAPONS), ("catch_kinds", p.CAUGHT_WEAPONS)):
                bits, = struct.unpack_from("<I", image, sym[name])
                self.assertEqual({n - 1 for n in range(32) if bits >> n & 1}, weapons, name)  # (-1: no weapon)
            base = sym["enemy_bits"] + speciesenemy.PART
            self.assertEqual(image[base:base + 5], p.MARK)
            for name, at in (("prof_next", 0), ("prof_rows", p.NOW), ("prof_fights", p.FIGHTS), ("prof_taunt", p.TAUNT),
                             ("prof_tried", p.TRIED), ("prof_by", p.BY), ("prof_at", p.AT), ("prof_round", p.ROUND),
                             ("prof_seen", p.SEEN), ("prof_bows", p.BOWS), ("prof_draws", p.DRAWS), ("prof_arrows", p.ARROWS),
                             ("prof_catch", p.CATCHES), ("prof_tosses", p.TOSSES)):
                self.assertEqual(sym[name], base + 5 + at, (asm, name))

    def test_a_round_begins(self):
        for a in self.both():
            a.rows(p.Effects(bonus=1), name="prof_next")
            a.cpu.mem_write(a.label("prof_taunt"), bytes(8))
            a.ds(a.at["first"], 1)
            after, before = a.call("prof_round_t")
            self.assertEqual(after, before)
            self.assertEqual(a.cpu.mem_read(a.label("prof_rows"), p.TABLE), a.cpu.mem_read(a.label("prof_next"), p.TABLE))
            self.assertEqual(a.cpu.mem_read(a.label("prof_taunt"), 8), b"\xFF" * 8)
            a.ds(a.at["first"], 0)
            a.call("prof_round_t")
            self.assertEqual((a.cpu.mem_read(a.label("prof_round"), 1)[0], a.cpu.mem_read(a.label("prof_fights"), 1)[0]), (2, 1))

    def test_to_hit_and_damage_as_the_log_has_them(self):
        """The helper's to hit and damage against the dice log's, for every round, with the rows and foes that matter."""
        gladiator = p.Effects(double=0b11, act=0b110, bonus=1, flags=p.PF_BLIND)
        ranger = p.Effects(hunt=4, others=2, draw_hit=1, draw_damage=3)
        for a in self.both():
            bow = a.cpu.mem_read(a.label("kind_of_type"), 150).index(kits.BOW + 1)
            a.rows(gladiator, ranger)
            a.cpu.mem_write(a.label("prof_taunt") + 2, struct.pack("<H", 5))
            loader = p.Proficiencies()
            loader.now, loader.enraged = p.Fight(p.Dice([], []), effects={0: gladiator, 1: ranger}), {1: 5}
            for hated in (False, True):
                a.cpu.mem_write(a.label("enemy_bits") + 2, bytes([0b10 << 4 if hated else 0]))
                for member, target, missile, number in ((m, t, s, n) for m in (0, 1, 6, 5) for t in (4, 5) for s in (False, True)
                                                        for n in range(1, 10)):
                    a.round(number)
                    a.frame(0x0E, member)
                    a.frame(0x18, member)
                    a.frame(0x14, bow)
                    a.frame(0x16, 5 if missile else 1)
                    a.ds(a.at["target"], target)
                    a.frame(-a.at["bonus"], 10)
                    after, before = a.call("prof_hit_w" if a.wake else "prof_hit_t", ax=0)
                    want = sum(n for _, n in loader.to_hit(member, member, target, number))
                    self.assertEqual(after, dict(before, ax=want), (member, target, missile, number))
                    after, before = a.call("prof_damage_w" if a.wake else "prof_damage_t")
                    self.assertEqual(after, before)
                    want = sum(n for _, n in loader.damage(member, member, hated and target == 5 and member == 1, missile, number))
                    self.assertEqual(a.frame(-a.at["bonus"]), 10 + want, (member, target, missile, number, hated))
                    for blow, going, times in ((7, target, 2), (7, member, 1)):
                        a.frame(-4, blow)
                        a.frame(-a.at["going"], going)
                        a.call("prof_double_t")
                        self.assertEqual(a.frame(-4), blow * (times if loader.doubles(member, number) else 1))

    def test_blind_fighting(self):
        for a in self.both():
            a.rows(p.Effects(flags=p.PF_BLIND))
            a.round(3)
            hit = "prof_hit_w" if a.wake else "prof_hit_t"
            self.assertEqual([a.call(hit, ax=n)[0]["ax"] for n in (-1, -3, 0, 4)], [0, -1, 0, 4])
            a.cpu.mem_write(a.label("world_profiles"), bytes([worldlights.IN_DARK, 0]))
            self.assertEqual([a.call(hit, ax=n)[0]["ax"] for n in (-4, 0)], [-2, 2])
            a.frame(0x0E, 1)  # (another member)
            a.frame(0x18, 0)
            self.assertEqual(a.call(hit, ax=-4)[0]["ax"], -4)

    def test_attacks(self):
        for a in self.both():
            a.rows(p.Effects(flags=p.PF_MORE), p.Effects(flags=p.PF_OFF_HAND))
            off, size, slot = a.at["items"]
            a.cpu.mem_write(a.DS * 16 + off, struct.pack("<HH", 0x20, 0x8000))
            for skill, want in ((specialize.PLAIN, 3), (specialize.SPECIAL, 5), (specialize.GRAND, 5)):
                self.assertEqual(a.call("prof_attacks_t", ax=3, dx=skill)[0]["ax"], want)
            a.frame(0x0E, 1)
            for skill, hand, item, missile, halves, want in (
                    (specialize.EXPERT, 10, 5, 1, 2, 3), (specialize.PLAIN, 10, 5, 1, 2, 2), (specialize.EXPERT, 7, 5, 1, 2, 2),
                    (specialize.EXPERT, 10, -1, 1, 2, 2), (specialize.EXPERT, 10, 5, 4, 2, 2), (specialize.EXPERT, 10, 5, 1, 4, 4)):
                a.call("prof_attacks_t", ax=4, dx=skill)
                a.frame(0x12, item)
                a.frame(0x16, missile)
                a.cpu.mem_write(0x80000 + 0x20 + 5 * size + slot, bytes([hand]))
                after, before = a.call("prof_off_t", ax=halves)
                self.assertEqual(after, dict(before, ax=want), (skill, hand, item))

    def test_ac_initiative_and_the_stalkers_backstab(self):
        for a in self.both():
            a.rows(p.Effects(ac=2, alert=1, stab=3))
            a.frame(6, 0)
            self.assertEqual(a.call("prof_ac_t", ax=-1)[0]["ax"], -3)
            a.frame(6, 5)
            self.assertEqual(a.call("prof_ac_t", ax=-1)[0]["ax"], -1)
            for number, member, want in ((1, 0, 22), (2, 0, 20), (1, 1, 20), (1, 9, 20)):
                a.round(number)
                after, before = a.call("prof_init_t", dx=20, si=member)
                self.assertEqual(after, dict(before, dx=want))
            self.assertEqual([a.call("prof_stab_t", ax=n)[0]["ax"] for n in (2, 5)], [3, 5])
            behind, stab, thac0, size = a.at["rear"]
            off, record, weight = a.at["types"]
            a.cpu.mem_write(a.DS * 16 + off, struct.pack("<HH", 0x30, 0x8000))
            for member, rear, heavy, missile, want in ((0, 1, 0x28, 1, 1), (0, 0, 0x28, 1, 0), (0, 1, 0x29, 1, 0), (0, 1, 5, 4, 0), (1, 1, 5, 1, 0)):
                a.frame(-behind, rear, size)
                a.frame(-stab, 0, size)
                a.frame(-thac0, 15)
                a.frame(-4, 7)
                a.frame(0x0E, missile)
                a.cpu.mem_write(0x80000 + 0x30 + 7 * record + weight, bytes([heavy, 0]))
                after, before = a.call("prof_rear_t", si=member)
                self.assertEqual(after, before)
                self.assertEqual((a.frame(-stab, None, size), a.frame(-thac0)), (want, 15 - 2 * want))

    def test_strong_draw(self):
        for a in self.both():
            bow = a.cpu.mem_read(a.label("kind_of_type"), 150).index(kits.BOW + 1)
            a.rows(p.Effects(), p.Effects(draw_hit=2, draw_damage=5), name="prof_next")
            a.cpu.mem_write(a.label("prof_draws"), bytes([0xFF, 0b1011, 0xFF, 0xFF]))
            a.frame(0x14, bow)

            def shoot(member, missile, swings):
                out = []
                a.frame(0x0E, member)
                a.frame(0x16, missile)
                a.frame(0x0A, 12)
                a.frame(-a.at["bonus"], 3)
                a.frame(-a.at["made"], 0)
                for n in range(swings):
                    a.frame(-a.at["swing"], n)
                    after, before = a.call("prof_swing_w" if a.wake else "prof_swing_t")
                    self.assertEqual(after, before)
                    out.append((a.frame(0x0A), a.frame(-a.at["bonus"])))
                return out

            made, failed = (10, 8), (12, 3)
            self.assertEqual(shoot(1, 5, 3), [made, made, failed])
            self.assertEqual(shoot(1, 1, 2), [failed] * 2)  # (a blow with it)
            self.assertEqual(shoot(0, 5, 2), [failed] * 2)  # (no Strong Draw)
            self.assertEqual(shoot(5, 5, 1), [failed])
            self.assertEqual(shoot(1, 5, 1), [made])
            self.assertEqual(shoot(1, 5, 5), [failed] * 4 + [made])  # (the last call's arrow left its own numbers)
            a.frame(0x14, 0)  # (a sword thrown)
            self.assertEqual(shoot(1, 5, 1), [failed])
            self.assertEqual(a.cpu.mem_read(a.label("prof_arrows"), 4), bytes([0, 9, 0, 0]))

    def test_a_tumble(self):
        for a in self.both():
            gap, off = a.at["init"]
            swing = lambda: (a.call("prof_swing_w" if a.wake else "prof_swing_t"), a.frame(0x0A))[1]
            a.rows(p.Effects(), p.Effects(tumble=0b101, flags=p.PF_TUMBLER))
            a.frame(0x0E, 6)
            a.frame(0x18, 6)
            a.ds(a.at["target"], 1)
            for number, acted, missile, turn, want in ((1, False, 1, 5, 16), (2, False, 1, 5, 12), (3, True, 1, 5, 12), (3, False, 4, 5, 12),
                                                       (3, False, 1, 1, 12), (3, False, 1, 5, 16)):
                a.round(number)
                a.cpu.mem_write(a.label("prof_seen"), bytes(4))
                a.cpu.mem_write((a.DS - gap) * 16 + off + 4, struct.pack("<h", -1 if acted else 12))
                a.frame(0x16, missile)
                a.ds(a.at["turn"], turn)
                a.frame(0x0A, 12)
                a.frame(-a.at["swing"], 0)
                a.frame(-a.at["made"], 0)
                self.assertEqual(swing(), want, (number, acted, missile, turn))
                a.frame(-a.at["swing"], 1)
                self.assertEqual(swing(), 12)  # (the call's next swing: as it was)
                a.frame(-a.at["swing"], 2)
                self.assertEqual(swing(), 12)
            self.assertEqual((a.cpu.mem_read(a.label("prof_tried") + 1, 1)[0], a.cpu.mem_read(a.label("prof_at") + 1, 1)[0]), (3, 3))
            self.assertEqual(struct.unpack("<H", a.cpu.mem_read(a.label("prof_by") + 2, 2))[0], 6)
            a.frame(0x0A, 12)  # (tumbled from at the end of a call: another's THAC0 is its own)
            a.cpu.mem_write(a.label("prof_worse"), b"\4\0")
            a.frame(-a.at["swing"], 1)
            a.frame(-a.at["made"], 1)
            self.assertEqual(swing(), 12)

    def test_close_quarters(self):
        """To hit as the log has it, with every kind of weapon."""
        for a in self.both():
            kinds = bytes(a.cpu.mem_read(a.label("kind_of_type"), 155))
            self.addCleanup(setattr, specialize, "KIND_OF_TYPE", specialize.KIND_OF_TYPE)  # (each game's types, as its layout has them)
            specialize.KIND_OF_TYPE = {n: kind - 1 for n, kind in enumerate(kinds) if kind}
            members = {1: p.Effects(flags=p.PF_CLOSE), 2: p.Effects(flags=p.PF_CLOSE | p.PF_DAGGERS)}
            a.rows(p.Effects(), *members.values())
            loader = p.Proficiencies()
            loader.now = p.Fight(p.Dice([], []), effects=members)
            a.round(1)
            for member in (0, 1, 2, 5):
                a.frame(0x0E, member)
                a.frame(0x18, member)
                for kind in sorted({*kinds} - {0}):
                    for missile in (False, True):
                        a.frame(0x16, 5 if missile else 1)
                        a.frame(0x14, kinds.index(kind))
                        after, before = a.call("prof_hit_w" if a.wake else "prof_hit_t", ax=0)
                        want = sum(n for _, n in loader.close(member, kinds.index(kind), missile))
                        self.assertEqual(after, dict(before, ax=want), (member, kind, missile))
                a.frame(0x12, -1)  # (fists)
                a.frame(0x16, 1)
                want = sum(n for _, n in loader.close(member, None, False))
                self.assertEqual(a.call("prof_hit_w" if a.wake else "prof_hit_t", ax=0)[0]["ax"], want)
                a.frame(0x12, 5)

    def test_a_catch(self):
        for a in self.both():
            kinds = bytes(a.cpu.mem_read(a.label("kind_of_type"), 155))
            kind = lambda name: kinds.index(specialize.KINDS.index(name) + 1)
            a.rows(p.Effects(), p.Effects(flags=p.PF_JUGGLER))
            a.cpu.mem_write(a.label("prof_catch"), bytes([0xFF, 0b1101, 0xFF, 0xFF]))
            a.cpu.mem_write(a.label("prof_caught"), bytes(4))
            count = lambda: a.cpu.mem_read(a.label("prof_tosses") + 1, 1)[0]

            def thrown(number, d20=10, what="dagger", target=1, mode=5):
                a.round(number)
                a.frame(-6, d20)
                a.frame(0x0A, 12)  # (needs 10: AC 2)
                a.frame(0x0C, 2)
                a.frame(0x14, kind(what))
                a.frame(0x16, mode)
                a.ds(a.at["target"], target)
                after, before = a.call("prof_catch_w" if a.wake else "prof_catch_t")
                self.assertEqual(after, before)
                return bool(a.cpu.reg_read(reg.UC_X86_REG_EFLAGS) & 1)

            for no in (dict(d20=9), dict(d20=1), dict(what="bow"), dict(what="javelin"), dict(what="club"), dict(target=0),
                       dict(target=5), dict(mode=1)):
                self.assertFalse(thrown(1, **no), no)
            self.assertEqual(count(), 0)
            self.assertTrue(thrown(1))
            self.assertFalse(thrown(1))  # (one a round)
            self.assertFalse(thrown(2, what="darts"))  # (its check failed)
            self.assertEqual(count(), 2)
            self.assertTrue(thrown(3, 20, "staff sling"))
            self.assertTrue(thrown(4, 12, "chatkcha"))
            self.assertEqual(count(), 4)


if __name__ == "__main__":
    unittest.main()
