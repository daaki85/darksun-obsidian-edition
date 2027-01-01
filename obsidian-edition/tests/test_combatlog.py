import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import combatlog as c

# the arena's opening show, as the dice log wrote it
FIGHT = """Round 1: Defiler 29, Rampager 29, Slig 27
    Defiler 29 = 20 + 4 (0-9 roll) +5 DEX, tie broken by 103 (0-199 roll)
Defiler's turn
Fireball damage: 9d6 = [4 + 6 + 1 + 6 + 1 + 4 + 5 + 4 + 1] = 32 (1d6 for each caster level: 9 at caster level 9)
Slig's saving throw vs Fireball from Defiler (spell): d20 = 11, needs 16 (25% to save) -> failed: full damage, 32
Rampager magic resistance 25% vs Fireball: d100 = 28 -> not resisted
Rampager's saving throw vs Fireball from Defiler (spell): d20 = 14, needs 8 (65% to save) -> saved: half damage, 13 of 27
  Slig takes 18 from Fireball, now 0/18 HP
Slig is killed
Dice: 1d6 = 3
Rampager's turn
Rampager attacks Defiler: d20 = 20 (natural 20), needs 16+ (25%), hits AC -13, target AC -9 -> HIT
    THAC0 7 = 7
  Rampager hits Defiler for 4: 2d6 = [1 + 3]
  Defiler now 14/18 HP (-4)
Defiler attacks Rampager with Bone Dagger (1d4): d20 = 11, only a 20 hits (5%), hits AC 8, target AC -4 -> miss
Defiler's saving throw vs Fear from Rampager (spell): d20 = 20 (natural 20) -> saved""".splitlines()
NAMES = {"Defiler": "monster", "Rampager": "monster", "Slig": "monster", "Gerakis": "member0"}


class FakeFont:
    """Every character 5 pixels wide, 9 high: ink on the top row, shadow on the second."""
    height = 9

    def glyph(self, ch):
        return 5, bytes([c.FONT_INK] * 5 + [c.FONT_SHADOW] * 5 + [0] * 35)


class XpTests(unittest.TestCase):
    AWARD = ["XP for Arena Guard x2 (worth 240), Slig (worth 270):",
             "  Gerakis +1,216 XP (+101 bonus: Fighter, STR 16; Preserver, INT 19)", "  K'ratchek +16 XP",
             "  Dag +0 XP (no bonus: 9 for Fighter, STR 17 held at the cap)",
             "  Mirch +1,105 XP (+1,005 bonus, Fighter: STR 18)"]
    NAMES = {"Gerakis": "member0", "K'ratchek": "member1", "Dag": "member2", "Mirch": "member3", "Slig": "monster"}

    def lines(self, level):
        log = c.Log()
        log.add(self.AWARD)
        return log.at(level, self.NAMES)

    def test_a_row_for_each_member(self):
        """An award in the panel: its head, then each member on a row of their own, set in, without what earned the
        bonus (the Loader's log has it); the class that earned it when another didn't, in detail; at the least without the bonus."""
        for level in (c.DETAIL, c.SHORT):
            self.assertEqual([(ln.text, ln.depth, ln.side) for ln in self.lines(level)],
                             [(self.AWARD[0], 0, None), ("Gerakis +1,216 (+101 bonus)", 1, "party"),
                              ("K'ratchek +16", 1, "party"), ("Dag +0 (no bonus)", 1, "party"),
                              (f"Mirch +1,105 (+1,005 bonus{', Fighter' if level == c.DETAIL else ''})", 1, "party")], level)
        self.assertEqual([ln.text for ln in self.lines(c.MINIMAL)][1:], ["Gerakis +1,216", "K'ratchek +16", "Dag +0",
                                                                      "Mirch +1,105"])
        self.assertEqual({ln.kind for ln in self.lines(c.SHORT)}, {"other"})
        self.assertEqual(c.line_kind("  Slig now 0/18 HP (-18)"), "damage")

    def test_the_party_filter_keeps_the_head(self):
        self.assertEqual(len(c.filtered(self.lines(c.SHORT), "party")), 5)


class LinesTests(unittest.TestCase):
    def setUp(self):
        self.log = c.Log()
        self.log.add(FIGHT)

    def test_kinds(self):
        self.assertEqual(c.line_kind("Round 2: Defiler 34"), "round")
        self.assertEqual(c.line_kind("Rampager's turn"), "turn")
        self.assertEqual(c.line_kind(FIGHT[4]), "save")
        self.assertEqual(c.line_kind(FIGHT[5]), "save")
        self.assertEqual(c.line_kind(FIGHT[11]), "hit")
        self.assertEqual(c.line_kind(FIGHT[15]), "miss")
        self.assertEqual(c.line_kind(FIGHT[12]), "detail")
        self.assertEqual(c.line_kind(FIGHT[13]), "damage")
        self.assertEqual(c.line_kind(FIGHT[3]), "damage")
        self.assertEqual(c.line_kind("Slig is killed"), "other")

    def test_not_the_fight(self):
        self.assertFalse(any(line.startswith("Dice:") for _, line in self.log.lines))

    def test_rolls_only(self):
        """Out of a fight, only lines with a roll, and those under them."""
        log = c.Log()
        log.add(["Cilla starts with more gear: Belt, Boots", "Cilla hides in shadows: d100 = 81, needs 25 or "
                 "less -> seen", "  (her cloak's +10)", "Character creation: STR 3d6 = 12", "Gerakis HP: 1d12 = 7",
                 "Gerakis sells Wooden Club for 1 ceramic piece",
                 "Cilla sells 2 things for 90 ceramic pieces: Belt 30, Boots 60",
                 "Cilla buys Guava for 5 ceramic pieces"],
                rolls_only=True)
        self.assertEqual([line for _, line in log.lines], [
            "Cilla hides in shadows: d100 = 81, needs 25 or less -> seen", "  (her cloak's +10)",
            "Gerakis HP: 1d12 = 7", "Gerakis sells Wooden Club for 1 ceramic piece",
            "Cilla sells 2 things for 90 ceramic pieces: Belt 30, Boots 60", "Cilla buys Guava for 5 ceramic pieces"])

    def test_a_spells_damage_with_what_was_added(self):
        for line, want in (("Fireball damage: 2d6 = [3 + 5] = 8 (1d6 for each caster level: 2 at caster level 2)", "2d6 = 8"),
                           ("Fireball damage: 2d6 = [3 + 5] +1 Prayer = 9 (1d6 for each caster level: 2 at caster level 2)", "2d6 = 9"),
                           ("Cause Serious Wounds damage: 2d8 = [3 + 5] +1 +2 Wilderness Avenger = 11", "2d8 = 11")):
            self.assertEqual(c.shorten(line, c.SHORT), line.split(":")[0] + ": " + want)

    def test_a_save_rolled_for_the_dead(self):
        """In Detail alone: nothing came of it."""
        line = "Pethius's saving throw vs Fireball from Lanthazla (spell): Pethius is already dead -> unaffected"
        self.assertEqual([c.shorten(line, level) for level in (c.DETAIL, c.SHORT, c.MINIMAL)], [line, None, None])

    def test_short(self):
        texts = [line.text for line in self.log.at(c.SHORT, NAMES)]
        self.assertEqual(texts, [
            "ROUND 1",
            "Defiler's turn",
            "Fireball damage: 9d6 = 32",
            "Slig fails to save vs Fireball (rolled 11, needed 16+)",
            "Rampager fails to resist Fireball (MR 25%: 28)",
            "Rampager saves vs Fireball (rolled 14, needed 8+)",
            "Slig takes 18 from Fireball, now 0/18 HP",
            "Slig is killed",
            "Rampager's turn",
            "Rampager hits Defiler for 4 (20 vs 16+)",  # the damage on the attack's line, outcome first
            "Defiler now 14/18 HP (-4)",
            "Defiler misses Rampager (11 vs 20+)",
            "Defiler saves vs Fear (rolled 20)",
        ])

    def test_least(self):
        texts = [line.text for line in self.log.at(c.MINIMAL, NAMES)]
        self.assertEqual(texts, [
            "ROUND 1",
            "Slig fails to save vs Fireball",
            "Rampager saves vs Fireball",
            "Slig takes 18 from Fireball, now 0/18 HP",
            "Slig is killed",
            "Rampager hits Defiler for 4",
            "Defiler misses Rampager",
            "Defiler saves vs Fear",
        ])

    def test_detail(self):
        lines = self.log.at(c.DETAIL, NAMES)
        self.assertEqual(len(lines), len(FIGHT))  # (all but the unlabelled die, the round's order a line of its own)
        self.assertEqual(lines[0], c.Line("round", None, "ROUND 1", 0))  # (the order after the rule)
        self.assertEqual(lines[1], c.Line("detail", None, "Defiler 29, Rampager 29, Slig 27", 1))
        self.assertEqual(lines[2].text, "Defiler 29 = 20 + 4 (0-9 roll) +5 DEX, tie broken by 103 (0-199 roll)")
        self.assertEqual(lines[2].depth, 2)

    def test_skipped_rounds_stay_visible_at_every_level_and_filter(self):
        log = c.Log()
        log.add(["Round 3 goes by at once: no one in the fight can act",
                 "Rounds 4-5 go by at once: no one in the fight can act", "Round 6: Gerakis 25"])
        markers = ["ROUND 3 SKIPPED", "ROUNDS 4-5 SKIPPED", "ROUND 6"]
        for level in (c.MINIMAL, c.SHORT, c.DETAIL):
            for filt in ("party", "damage", "saves"):
                with self.subTest(level=level, filt=filt):
                    self.assertEqual([row.text for row in c.filtered(log.at(level, NAMES), filt)], markers)
        self.assertEqual(log.at(c.DETAIL, NAMES)[1].text, "no one in the fight can act")

    def test_sides(self):
        lines = {line.text: line.side for line in self.log.at(c.SHORT, NAMES)}
        self.assertEqual(lines["Rampager's turn"], "monster")
        self.assertIsNone(lines["ROUND 1"])
        self.assertIsNone(lines["Fireball damage: 9d6 = 32"])
        log = c.Log()
        log.add(["Gerakis attacks Slig: d20 = 5, needs 11+ (50%), hits AC 5, target AC 6 -> miss"])
        self.assertEqual(log.at(c.SHORT, NAMES)[0].side, "party")

    def test_percent_rolls(self):
        line = "Cilla hides in shadows: d100 = 85, needs 25 or less (50, halved in daylight) -> seen"
        self.assertEqual(c.shorten(line, c.SHORT), "Cilla hides in shadows: seen (rolled 85, needed 25 or less)")
        self.assertEqual(c.shorten(line, c.MINIMAL), "Cilla hides in shadows: seen")
        line = ("Cilla moves silently: d100 = 1, needs 57 or less -> unheard: their next attack this turn is "
                "from behind (a backstab, if the weapon can do one)")
        self.assertEqual(c.shorten(line, c.SHORT), "Cilla moves silently: unheard (rolled 1, needed 57 or less)")
        line = "Cilla uses Night Vision: d20 = 9, needs 12 or less (WIS 14 - 2) -> sees in the dark this fight"
        self.assertEqual(c.shorten(line, c.SHORT), "Cilla uses Night Vision: sees in the dark this fight (rolled 9, needed 12 or less)")
        self.assertEqual(c.shorten(line, c.MINIMAL), "Cilla uses Night Vision: sees in the dark this fight")

    def test_attack_that_hits_on_anything_but_a_1(self):
        line = ("Gerakis attacks Slig with Bone Axe (1d8): d20 = 7, hits on anything but a 1 (95%), hits AC -3, "
                "target AC 7 -> HIT")
        self.assertEqual(c.shorten(line, c.SHORT), "Gerakis hits Slig (7 vs 2+)")
        self.assertEqual(c.shorten(line, c.MINIMAL), "Gerakis hits Slig")

    def test_attack_settled_whatever_the_roll(self):
        """A helpless target's hit, or a miss for a cloak or winds, gives its reason, not a roll that says otherwise."""
        line = ("Gerakis attacks Slig from behind with Bone Axe (1d8): d20 = 5, needs 14+ (35%), hits AC 9, "
                "target AC 0 -> {}")
        self.assertEqual(c.shorten(line.format("HIT (Paralyzed)"), c.SHORT), "Gerakis hits Slig (Paralyzed, from behind)")
        self.assertEqual(c.shorten(line.format("miss (Storm of Vengeance)"), c.SHORT),
                         "Gerakis misses Slig (Storm of Vengeance, from behind)")

    def test_save_with_modifiers(self):
        """A save with its modifiers shown is shortened too, to its total against the need."""
        line = ("Mountain Stalker's saving throw vs Fireball from Dag (spell): d20 = 9, doubled against fire = 18, "
                "needs 16 (25% to save) -> failed: full damage, 12")
        self.assertEqual(c.shorten(line, c.SHORT), "Mountain Stalker fails to save vs Fireball (rolled 18, needed 16+)")
        line = "Dag's saving throw vs Web from Slig (spell): d20 = 13 +2 Blessed = 15, needs 14 (40% to save) -> saved"
        self.assertEqual(c.shorten(line, c.SHORT), "Dag saves vs Web (rolled 15, needed 14+)")
        self.assertEqual(c.shorten(line, c.MINIMAL), "Dag saves vs Web")

    def test_backstab_in_the_brackets(self):
        """How the attack came (a backstab, from behind, unseen) goes with its roll, after the damage."""
        log = c.Log()
        log.add(["Seneca attacks Slig BACKSTAB with Bone Hayneedle +1 (1d4+1): d20 = 15, needs 4+ (85%), "
                 "hits AC -3, target AC 8 -> HIT", "  Seneca hits Slig for 11: 1d4 = [3]"])
        self.assertEqual(log.at(c.SHORT, NAMES)[-1].text, "Seneca hits Slig for 11 (15 vs 4+, backstab)")
        self.assertEqual(log.at(c.MINIMAL, NAMES)[-1].text, "Seneca hits Slig for 11")

    def test_multiplied_damage(self):
        """A backstab's or a helpless target's multiple brackets the working: still the attack's line."""
        for working in ("(1d4 = [3] +4 STR 18) x2 backstab",
                        "(1d4 = [4] +1 weapon +4 STR 18) x2 Paralyzed: a helpless target takes double"):
            log = c.Log()
            log.add(["Seneca attacks Slig with Bone Hayneedle +1 (1d4+1): d20 = 15, needs 4+ (85%), "
                     "hits AC -3, target AC 8 -> HIT", f"  Seneca hits Slig for 18: {working}"])
            self.assertEqual(log.at(c.SHORT, NAMES)[-1].text, "Seneca hits Slig for 18 (15 vs 4+)")
            self.assertEqual(log.at(c.MINIMAL, NAMES)[-1].text, "Seneca hits Slig for 18")

    def test_damage_without_its_attack_keeps_its_own_line(self):
        log = c.Log()
        log.add(["  Rampager hits Defiler for 4: 2d6 = [1 + 3]"])
        self.assertEqual(log.at(c.SHORT, NAMES)[0].text, "Rampager hits Defiler for 4")
        self.assertEqual(log.at(c.MINIMAL, NAMES)[0].text, "Rampager hits Defiler for 4")

    def test_spell_attack(self):
        """A spell's attack roll (dicelog's _spell_to_hit): a hit or a miss; in short what came of it and
        its roll ("Lex's Magic Missile misses Guard (9 vs 10+)"), its "takes" line joined to a hit as a
        weapon's damage, the HP after it its own line; at the least only what came of it."""
        miss = ("Lex's Magic Missile at Guard: attack d20 = 9, needs 10+ (55%) (THAC0 13, +3 DEX; target AC 4) "
                "-> MISS: the spell does nothing and the 2 damage rolled is lost")
        hit = ("Lex's Acid Arrow at Templar: attack d20 = 12, needs 4+ (85%) (THAC0 12 (a fighter's of the "
               "caster's level), +4 DEX; target AC 4) -> HIT")
        touch = ("Guard's Chill Touch at Lex: touch attack d20 = 20 (natural 20), only a 20 hits (5%) (THAC0 18, "
                 "+3 STR; target AC -9) -> HIT")
        self.assertEqual([c.line_kind(x) for x in (miss, hit, touch)], ["miss", "hit", "hit"])
        self.assertEqual(c.shorten(miss, c.SHORT), "Lex's Magic Missile misses Guard (9 vs 10+)")
        self.assertEqual(c.shorten(miss, c.MINIMAL), "Lex's Magic Missile misses Guard")
        self.assertEqual(c.shorten(touch, c.SHORT), "Guard's Chill Touch hits Lex (20 vs 20+)")
        self.assertEqual(c.shorten(miss, c.DETAIL), miss)
        log = c.Log()
        log.add([miss, hit, "  Templar takes 3 from Acid Arrow, now 7/10 HP", touch,
                 "  Guard takes 2 from Magic Missile, now 1/10 HP"])
        names = {"Lex": "member0", "Guard": "monster", "Templar": "monster"}
        self.assertEqual([(x.kind, x.side, x.text) for x in log.at(c.SHORT, names)], [
            ("miss", "party", "Lex's Magic Missile misses Guard (9 vs 10+)"),
            ("hit", "party", "Lex's Acid Arrow hits Templar for 3 (12 vs 4+)"),
            ("damage", "monster", "Templar now 7/10 HP"),
            ("hit", "monster", "Guard's Chill Touch hits Lex (20 vs 20+)"),
            ("damage", "monster", "Guard takes 2 from Magic Missile, now 1/10 HP")])  # (not that hit's: its own)
        self.assertEqual([x.text for x in log.at(c.MINIMAL, names)][:3], [
            "Lex's Magic Missile misses Guard", "Lex's Acid Arrow hits Templar for 3", "Guard's Chill Touch hits Lex"])
        self.assertEqual(len(log.at(c.DETAIL, names)), 5)

    def test_turn_undead_rest_and_manual_kinds(self):
        """Turn Undead's lines a hit when it works and a miss when not; HP back at a rest damage's
        colour, a cast at a rest other; the manual's monsters' and spells' lines each a kind."""
        for line, kind in (
                ("Ester turns Skeleton: d20 = 9, needs 10+ (priest level 3 vs 2 HD, AD&D's table) -> not turned: "
                 "can't try again on it this fight", "miss"),
                ("Ester turns Skeleton: d20 = 12, needs 10+ (priest level 3 vs 2 HD, AD&D's table) -> turned: flees "
                 "3d4 = 7 rounds (Afraid)", "hit"),
                ("Ester can't turn Skeleton again: failed against it this fight", "miss"),
                ("Ester turns Skeleton: destroyed automatically (D) (priest level 6 vs 1 HD, AD&D's table)", "hit"),
                ("Ester turns Skeleton: destroyed, along with the first of its kind (up to 2 more can be)", "hit"),
                ("Ester turns Skeleton: turned: flees 3d4 = 6 rounds (Afraid), automatically (T) (priest level 4 vs "
                 "1 HD, AD&D's table)", "hit"),
                ("Ester turns Skeleton: no chance (priest level 2 vs 6 HD, AD&D's table)", "miss"),
                ("Ester turns Zombie: d20 = 5, needs 10+ (priest level 3 vs 2 HD) -> not turned", "miss"),
                ("Ester turns Zombie: d20 = 15, needs 10+ (priest level 3 vs 2 HD) -> destroyed", "hit"),
                ("At rest: Ester casts Cure Light Wounds on Lex (1st-level slots: 2 left)", "other"),
                ("Lex rests 8 hours: +3, +2 (CON 16) = +5, now 25/40 HP", "damage"),
                ("Cell Adjustment: 1d4 = 3 -> Lex healed 3 HP, and Lex is cured of disease", "damage"),
                ("Cloudkill: Guard dies (under 4 HD: no save; it counts as level 3 for saves)", "damage"),
                ("Shadow drains 1 STR from Lex: Weakened for 2d4 = 5 turns (no save)", "damage"),
                ("    Guard takes 4 damage: Rainbow Pattern's hold on it ends", "detail"),
                ("Djinni turns invisible (14 rounds) and makes 5 mirror images of itself", "other"),
                ("Chill Touch on Skeleton, undead: no damage, no STR lost; Afraid 1d4 = 3 rounds instead", "other")):
            self.assertEqual(c.line_kind(line), kind, line)

    def test_save_against_a_spell_named_from(self):
        """A save against "Protection from Evil" (a caster named or not): the spell's name whole."""
        for line in ("Guard's saving throw vs Protection from Evil from Lex (spell): d20 = 7, needs 13 -> failed",
                     "Guard's saving throw vs Protection from Evil (spell): d20 = 7, needs 13 -> failed"):
            self.assertEqual(c.shorten(line, c.MINIMAL), "Guard fails to save vs Protection from Evil")
        line = "Guard's saving throw vs Fireball from Lex (petrification/polymorph): d20 = 7, needs 13 -> saved"
        self.assertEqual(c.shorten(line, c.SHORT), "Guard saves vs Fireball (rolled 7, needed 13+)")

    def test_history_is_kept_to_its_length(self):
        log = c.Log()
        log.add([f"Slig is killed {n}" for n in range(c.HISTORY + 10)])
        self.assertEqual(len(log.lines), c.HISTORY)
        self.assertEqual(log.lines[0][1], "Slig is killed 10")


class HeaderTests(unittest.TestCase):
    def test_header(self):
        status = {"round": 2, "now": ("Gerakis", 30), "next": [("Cermak", 25), ("Cilla", 20)]}
        self.assertEqual(c.header(status), "Round 2: Gerakis, then Cermak, Cilla")
        self.assertEqual(c.header({"round": 3, "now": ("Slig", 1), "next": []}), "Round 3: Slig")
        self.assertEqual(c.header({"round": 3, "now": None, "next": [("Slig", 1)]}), "Round 3: then Slig")
        self.assertEqual(c.header(None), "")

    def test_fit(self):
        font = FakeFont()
        self.assertEqual(c.fit(font, "Round 2: Gerakis", 200), "Round 2: Gerakis")
        # (5 pixels a character: 32 in 160, the "..." in them)
        self.assertEqual(c.fit(font, "Round 2: Gerakis, then Cermak, Cilla", 160), "Round 2: Gerakis, then Cermak...")
        self.assertEqual(c.fit(font, "Round 2: Gerakis, then Cermak, Cilla", 155), "Round 2: Gerakis...")


class DrawingTests(unittest.TestCase):
    def test_coloured(self):
        self.assertEqual(c.coloured("Rampager attacks Defiler: 3 vs 16+ miss", "log miss", NAMES),
                         [("Rampager", "monster"), (" attacks ", "log miss"), ("Defiler", "monster"),
                          (": 3 vs 16+ miss", "log miss")])
        # a longer name first, a name only as a whole word
        self.assertEqual(c.coloured("Slig Leader hits Sligs", "log hit", {"Slig": "monster", "Slig Leader": "member1"}),
                         [("Slig Leader", "member1"), (" hits Sligs", "log hit")])

    def test_wrap(self):
        font = FakeFont()
        rows = c.wrap(font, [("aaaa bbbb cccc", "x")], 50, 30)
        self.assertEqual(["".join(t for t, _ in row) for row in rows], ["aaaa bbbb", "cccc"])
        rows = c.wrap(font, [("aaaaaaaaaaaa", "x")], 25, 25)  # a word too long for a row: cut
        self.assertEqual(["".join(t for t, _ in row) for row in rows], ["aaaaa", "aaaaa", "aa"])

    def test_draw(self):
        dac = bytes(range(256)) * 3
        ink = c.inks(dac)
        background = c.render(dac, ink)
        self.assertEqual(len(background), c.PANEL_W * c.PANEL_H)
        log = c.Log()
        log.add(FIGHT)
        lines = log.at(c.SHORT, NAMES)
        picture = c.draw(background, FakeFont(), ink, "Round 1: Defiler", lines, NAMES)
        self.assertEqual(len(picture), len(background))
        self.assertNotEqual(picture, background)
        # the last rows of the log at the well's foot: its last line's first letter at TEXT_X, in
        # the monster's colour, its pip before it
        rows = c.rows_of(FakeFont(), lines, NAMES)
        last = max(n for n, row in enumerate(rows) if row[0] is not None)
        self.assertEqual(rows[last][2][0], ("Defiler", "monster"))  # ("Defiler's save vs Fear: 20, saved")
        y = c.WELL[1] + 2 + (c.ROWS - (len(rows) - last)) * c.LINE_H
        self.assertEqual(picture[y * c.PANEL_W + c.TEXT_X], ink["monster"])
        self.assertEqual(picture[(y + 3) * c.PANEL_W + c.WELL[0] + 2], ink["monster"])
        # no font: the frame alone, the handle the whole bar
        self.assertEqual(c.draw(background, None, ink, "Round 1", lines, NAMES),
                         c.draw(background, None, ink, "", [], {}))


class PlanarTests(unittest.TestCase):
    def test_planar(self):
        """Each row its four planes' bytes in turn (DSCLOG's PANEL_BLIT copies a plane's run whole)."""
        picture = bytes(range(16))  # two rows of 8
        self.assertEqual(c.planar(picture, 8), bytes((0, 4, 1, 5, 2, 6, 3, 7, 8, 12, 9, 13, 10, 14, 11, 15)))


class FakeGuest:
    def __init__(self):
        self.mem = bytearray(0x10000)

    def read(self, addr, size):
        return bytes(self.mem[addr:addr + size])

    def write(self, addr, data):
        self.mem[addr:addr + len(data)] = data


class FakeGame:
    def __init__(self):
        self.guest = FakeGuest()


HDR = 0x1000


class ScrollingTests(unittest.TestCase):
    def test_scroll_to(self):
        self.assertIsNone(c.scroll_to(None, 50))
        self.assertEqual(c.scroll_to(10, 50), 10)
        self.assertEqual(c.scroll_to(-4, 50), 0)
        self.assertIsNone(c.scroll_to(50 - (c.ROWS - 1), 50))  # the last rows: following again
        self.assertIsNone(c.scroll_to(0, 3))  # (all of it in view)

    def test_handle(self):
        top, height = c.handle(None, 4)
        self.assertEqual((top, height), (c.TRACK[1] + 1, c.TRACK_H))  # all in view: the whole bar
        top, height = c.handle(None, 60)  # following: at the foot
        self.assertEqual(top + height, c.TRACK[1] + 1 + c.TRACK_H)
        self.assertEqual(c.handle(0, 60)[0], c.TRACK[1] + 1)  # the oldest: at the top
        self.assertGreaterEqual(c.handle(0, 1000)[1], c.HANDLE_MIN)

    def press(self, panel, game, x, y, held=1, at=None):
        hits = c.struct.unpack_from("<H", game.guest.mem, HDR + c.TSR_MOUSE + 6)[0] + 1
        mx, my = at or (x, y)
        game.guest.mem[HDR + c.TSR_MOUSE:HDR + c.TSR_MOUSE + 12] = c.struct.pack(
            "<hhHHhh", mx, my, held, hits, x, y)
        panel.mouse(game, HDR)

    def test_mouse(self):
        panel, game = c.Panel(), FakeGame()
        panel._rows = 60
        panel.mouse(game, HDR)  # (the count as it stands: no press)
        bar_x = c.PANEL_X0 + (c.TRACK[0] + c.TRACK[2]) // 2
        top, height = c.handle(None, 60)
        self.press(panel, game, bar_x, c.PANEL_Y0 + top - 3)  # above the handle: a page back
        self.assertEqual(panel.first, 60 - c.ROWS - (c.ROWS - 1))
        self.assertEqual(panel._back_rows, 60)
        # the handle dragged to the top: the oldest rows
        top, height = c.handle(panel.first, 60)
        self.press(panel, game, bar_x, c.PANEL_Y0 + top + 1)
        self.press(panel, game, bar_x, c.PANEL_Y0 + top + 1, at=(bar_x, c.PANEL_Y0))
        self.assertEqual(panel.first, 0)
        # ... and to the foot: following again
        game.guest.mem[HDR + c.TSR_MOUSE + 2:HDR + c.TSR_MOUSE + 4] = c.struct.pack("<h", c.PANEL_Y0 + c.PANEL_H)
        panel.mouse(game, HDR)
        self.assertIsNone(panel.first)
        # let go: moving no longer drags
        self.press(panel, game, bar_x, c.PANEL_Y0 + c.TRACK[1] + 2)  # (a page back, the handle at the foot)
        first = panel.first
        game.guest.mem[HDR + c.TSR_MOUSE + 4:HDR + c.TSR_MOUSE + 6] = bytes(2)
        panel.mouse(game, HDR)
        game.guest.mem[HDR + c.TSR_MOUSE + 2:HDR + c.TSR_MOUSE + 4] = c.struct.pack("<h", c.PANEL_Y0)
        panel.mouse(game, HDR)
        self.assertEqual(panel.first, first)
        # the chip: the newest
        x0, y0, x1, y1 = c.chip_rect()
        self.press(panel, game, c.PANEL_X0 + x0 + 5, c.PANEL_Y0 + y0 + 3, held=0)
        self.assertIsNone(panel.first)

    def test_wheel(self):
        panel = c.Panel()
        panel._rows = 40
        panel.wheel(1)
        self.assertEqual(panel.first, 40 - c.ROWS - c.WHEEL_ROWS)
        panel.wheel(-5)
        self.assertIsNone(panel.first)
        panel.pointer = (c.PANEL_X0 + 5, c.PANEL_Y0 + 5)
        self.assertTrue(panel.over())
        panel.pointer = (c.PANEL_X0 - 1, c.PANEL_Y0 + 5)
        self.assertFalse(panel.over())

    def test_chip(self):
        dac = bytes(range(256)) * 3
        ink = c.inks(dac)
        log = c.Log()
        log.add(FIGHT)
        lines = log.at(c.DETAIL, NAMES)
        picture = c.draw(c.render(dac, ink), FakeFont(), ink, "", lines, NAMES, 0, 3)
        x0, y0, x1, y1 = c.chip_rect()
        self.assertEqual(picture[y0 * c.PANEL_W + x0], ink["outline"])
        self.assertEqual(picture[(y0 + 1) * c.PANEL_W + x0 + 1], ink["stone"])


class StatesTests(unittest.TestCase):
    def setUp(self):
        self.panel, self.game = c.Panel(), FakeGame()
        self.panel.mouse(self.game, HDR)

    def press(self, px, py):
        """A press at PX, PY in the panel as it is now."""
        hits = c.struct.unpack_from("<H", self.game.guest.mem, HDR + c.TSR_MOUSE + 6)[0] + 1
        x, y = c.PANEL_X0 + px, self.panel.g.top + py
        self.game.guest.mem[HDR + c.TSR_MOUSE:HDR + c.TSR_MOUSE + 12] = c.struct.pack("<hhHHhh", x, y, 0, hits, x, y)
        self.panel.mouse(self.game, HDR)

    def test_sizes(self):
        for g in c.SIZES.values():
            self.assertEqual(g.top + g.height, c.PANEL_Y0 + c.PANEL_H)  # (the foot stays)
            self.assertLessEqual(g.height, 130)  # (DSCLOG's PANEL_H_MOST)
            if g.rows:
                self.assertLessEqual(g.text_y + g.rows * c.LINE_H, g.well[3] + 1)
        self.assertEqual(c.SIZES[c.DOCKED].well, c.WELL)

    def test_buttons(self):
        plus, minus = c.PLUS_X0 + 3, c.MINUS_X0 + 3
        self.press(plus, 5)
        self.assertEqual(self.panel.size, c.EXPANDED)
        self.press(plus, 5)  # (as big as it gets)
        self.assertEqual(self.panel.size, c.EXPANDED)
        self.press(minus, 5)
        self.press(minus, 5)
        self.assertEqual(self.panel.size, c.COLLAPSED)
        self.press(minus, 5)
        self.assertEqual(self.panel.size, c.COLLAPSED)

    def test_level_chip(self):
        x0, y0, x1, y1 = c.level_rect(None)
        self.assertEqual(self.panel.level, c.SHORT)
        self.press(x0 + 2, y0 + 2)
        self.assertEqual(self.panel.level, c.DETAIL)
        self.press(x0 + 2, y0 + 2)
        self.assertEqual(self.panel.level, c.MINIMAL)

    def test_filters(self):
        self.panel.font = FakeFont()
        self.panel.resize(c.EXPANDED)
        rects = dict(c.filter_rects(FakeFont(), self.panel.g))
        x0, y0, x1, y1 = rects["saves"]
        self.press(x0 + 2, y0 + 2)
        self.assertEqual(self.panel.filter, "saves")
        self.panel.resize(c.DOCKED)  # (no filters' row: all of it again)
        self.assertEqual(self.panel.filter, "all")
        log = c.Log()
        log.add(FIGHT)
        lines = log.at(c.SHORT, NAMES)
        self.assertTrue(all(ln.kind in ("save", "round") for ln in c.filtered(lines, "saves")))
        self.assertIn("Slig is killed", [ln.text for ln in c.filtered(lines, "damage")])
        self.assertEqual(c.filtered(lines, "party"), [ln for ln in lines if ln.kind == "round"])

    def test_l_key(self):
        """L with the panel shown hides it (the Loader shows it again on the next L)."""
        self.panel.resize(c.EXPANDED)
        self.panel.open = True
        keys = HDR + c.TSR_KEYS
        self.panel.mouse(self.game, HDR)
        count = c.struct.unpack_from("<H", self.game.guest.mem, keys)[0]
        self.game.guest.mem[keys:keys + 2] = c.struct.pack("<H", count + 1)
        self.panel.mouse(self.game, HDR)
        self.assertFalse(self.panel.open)
        self.assertEqual(self.panel.size, c.EXPANDED)  # (its size kept for next time)
        self.assertEqual(self.panel.keys(self.game, HDR), 0)  # (counted once)

    def test_a_new_dsclog_counts_from_its_own_start(self):
        """The game started again in the same DOSBox (both games): the new DSCLOG counts L and the presses from 0.
        Reattached, the panel takes that as where it starts, not as L pressed (which hid it) or a press; and it
        writes its PANEL_ON to the new one though it had last written the same to the old."""
        keys = HDR + c.TSR_KEYS
        self.game.guest.mem[keys:keys + 2] = c.struct.pack("<H", 7)  # (L pressed in the game left behind)
        self.panel.mouse(self.game, HDR)
        self.panel.open = True  # (shown again)
        self.panel._on = True  # (shown, as last written to the old DSCLOG)
        self.game.guest.mem[keys:keys + 2] = c.struct.pack("<H", 0)  # (the new one's)
        self.panel.reattached()
        self.panel.mouse(self.game, HDR)
        self.assertTrue(self.panel.open)
        self.assertIsNone(self.panel._on)  # (written anew at the next update)

    def test_l_label(self):
        """The header's L, left of the level chip: a click on it hides the panel, as L does."""
        self.panel.mouse(self.game, HDR)
        x0, y0, x1, y1 = c.key_rect(self.panel.font, self.panel.g)
        self.assertLess(x1, c.level_rect(self.panel.font, self.panel.g)[0])
        self.panel.open = True
        self.press((x0 + x1) // 2, (y0 + y1) // 2)
        self.assertFalse(self.panel.open)

    def test_no_a_button(self):
        """The header has no A any more (the game's A key turns animations on and off, so a button
        A read as a key it isn't): left of the L is header text."""
        self.assertFalse(hasattr(c, "arena_rect"))
        self.assertFalse(hasattr(self.panel, "arena"))

    def test_calendar_only_on_visible_date(self):
        p = self.panel
        p.font = FakeFont()
        g = self.game.guest
        for offset, value in ((c.TSR_PANEL_SEG, 0x800), (c.TSR_HDR_OFF, 0),
                              (c.TSR_DAC, 0x2000), (c.TSR_FAR_SEG, HDR // 16)):
            c.struct.pack_into("<H", g.mem, HDR + offset, value)
        for size in (c.DOCKED, c.EXPANDED):
            p.resize(size)
            p.update(self.game, HDR, True, 1, "15 Macro, 08:00", dated=True)
            end = c.HEADER_X + len("15 Macro") * 5
            self.press(end, 5)
            self.assertFalse(p.calendar_requested)
            # A slow press must release inside DOSBox before the overlay opens.
            x, y = p.g.x0 + c.HEADER_X, p.g.top + 5
            hits = c.struct.unpack_from("<H", g.mem, HDR + c.TSR_MOUSE + 6)[0] + 1
            for held in (1, 1, 0):
                c.struct.pack_into("<hhHHhh", g.mem, HDR + c.TSR_MOUSE, x, y, held, hits, x, y)
                p.mouse(self.game, HDR)
                self.assertEqual(p.calendar_requested, not held)
            p.calendar_requested = False
            self.press(end - 1, 5)
            self.assertTrue(p.calendar_requested)
            p.calendar_requested = False
            p.update(self.game, HDR, True, 1, "Round 1")
            self.press(c.HEADER_X, 5)
            self.assertFalse(p.calendar_requested)
        p.log.add(FIGHT)
        p.resize(c.COLLAPSED)
        p.update(self.game, HDR, True, 1, "15 Macro, 08:00", dated=True)
        self.press(c.HEADER_X, 5)
        self.assertFalse(p.calendar_requested)

    def test_arena_count_in_the_header(self):
        """Between fights in the arena, the header says the count, docked or
        expanded ('?' when not known yet); collapsed keeps the newest line, and outside them the
        header is the round."""
        g = self.game.guest
        g.mem[HDR + c.TSR_PANEL_SEG:HDR + c.TSR_PANEL_SEG + 2] = c.struct.pack("<H", 0x800)
        g.mem[HDR + c.TSR_HDR_OFF:HDR + c.TSR_HDR_OFF + 2] = c.struct.pack("<H", 0)
        g.mem[HDR + c.TSR_DAC:HDR + c.TSR_DAC + 2] = c.struct.pack("<H", 0x2000)
        g.mem[HDR + c.TSR_FAR_SEG:HDR + c.TSR_FAR_SEG + 2] = c.struct.pack("<H", HDR // 16)  # (DAC in the far block)
        self.panel.log.add(FIGHT)
        for size in (c.DOCKED, c.EXPANDED):
            self.panel.resize(size)
            self.panel.update(self.game, HDR, True, 1, "", NAMES, 2, True)
            self.assertEqual(self.panel._shown[1], "Arena fights: 2")
        self.panel.update(self.game, HDR, True, 1, "", NAMES, None, True)
        self.assertEqual(self.panel._shown[1], "Arena fights: ?")
        self.panel.resize(c.COLLAPSED)
        self.panel.update(self.game, HDR, True, 1, "", NAMES, 2, True)
        self.assertNotEqual(self.panel._shown[1], "Arena fights: 2")
        self.panel.resize(c.DOCKED)
        self.panel.update(self.game, HDR, True, 1, "Round 1", NAMES, 2)
        self.assertEqual(self.panel._shown[1], "Round 1")
        self.assertEqual(c.arena_line(None), "Arena fights: ?")
        self.assertEqual((c.ARENA_REGIONS, c.ARENA_REGION), ((0x29, 0x2A), 0x2A))

    def test_clock_line(self):
        """Out of a fight, but in the arena: the game's day and time of day, its 0 at 08:00 of day 1 (game.CLOCK_START)."""
        # (the clock's 0 is 08:00 of day 1, as the light has it: game.CLOCK_START)
        self.assertEqual(c.clock_line(0), "15 Macro, 08:00")
        self.assertEqual(c.clock_line(33), "15 Macro, 08:00")
        self.assertEqual(c.clock_line(16 * 3600), "16 Macro, 00:00")
        self.assertEqual(c.clock_line(46 * 86400 + 6 * 3600 + 20 * 60 + 59), "26 Fifthover, 14:20")
        self.assertEqual(c.clock_line(0, True), "15 Octavus, 08:00")  # (Wake of the Ravager's)
        self.assertEqual(c.clock_line(365 * 86400 - 8 * 3600), "5 Macro, 00:00")

    def test_scrolled_back_keeps_its_line_when_history_is_full(self):
        """Scrolled back with the HISTORY lines all kept: a new line pushes the oldest out, and the panel keeps
        the same line at the top of the well and counts the new row for the Latest chip (Codex's #870)."""
        from unittest import mock
        g = self.game.guest
        g.mem[HDR + c.TSR_PANEL_SEG:HDR + c.TSR_PANEL_SEG + 2] = c.struct.pack("<H", 0x800)
        g.mem[HDR + c.TSR_HDR_OFF:HDR + c.TSR_HDR_OFF + 2] = c.struct.pack("<H", 0)
        g.mem[HDR + c.TSR_DAC:HDR + c.TSR_DAC + 2] = c.struct.pack("<H", 0x2000)
        g.mem[HDR + c.TSR_FAR_SEG:HDR + c.TSR_FAR_SEG + 2] = c.struct.pack("<H", HDR // 16)
        self.panel.font = FakeFont()
        self.panel.level = c.DETAIL
        drawn = []

        def draw(background, font, ink, top, lines, names, first, new, *rest):
            drawn.append((lines[c.top_row(first, len(lines))].text, new))
            return bytes(c.PANEL_W * self.panel.g.height)
        for start in (c.HISTORY - 1, c.HISTORY):  # (one short of full: the control; full)
            with self.subTest(start=start):
                self.panel.log, self.panel.first, self.panel._back_rows, self.panel._dropped = c.Log(), None, 0, 0
                self.panel._shown = None
                self.panel.log.add([f"Note {n}" for n in range(start)])
                with mock.patch.object(c, "draw", draw):
                    self.panel.update(self.game, HDR, True, 1, "Round 1", NAMES)
                    self.panel.wheel(3)
                    self.panel.update(self.game, HDR, True, 1, "Round 1", NAMES)
                    seen = drawn[-1][0]
                    self.panel.log.add([f"Note {start}"])
                    self.panel.update(self.game, HDR, True, 1, "Round 1", NAMES)
                self.assertEqual(drawn[-1], (seen, 1))

    def test_update_writes_the_size(self):
        g = self.game.guest
        g.mem[HDR + c.TSR_PANEL_SEG:HDR + c.TSR_PANEL_SEG + 2] = c.struct.pack("<H", 0x800)
        g.mem[HDR + c.TSR_HDR_OFF:HDR + c.TSR_HDR_OFF + 2] = c.struct.pack("<H", 0)
        g.mem[HDR + c.TSR_DAC:HDR + c.TSR_DAC + 2] = c.struct.pack("<H", 0x2000)
        g.mem[HDR + c.TSR_FAR_SEG:HDR + c.TSR_FAR_SEG + 2] = c.struct.pack("<H", HDR // 16)  # (DAC in the far block)
        self.panel.resize(c.COLLAPSED)
        self.panel.log.add(FIGHT)
        self.panel.update(self.game, HDR, True, 1, "Round 1", NAMES)
        self.assertEqual(c.struct.unpack_from("<HH", g.mem, HDR + c.TSR_PANEL_TOP),
                         (c.SIZES[c.COLLAPSED].top, c.SIZES[c.COLLAPSED].height))
        self.assertEqual(c.struct.unpack_from("<H", g.mem, HDR + c.TSR_PANEL_NEW)[0], 1)

    def test_full_color_in_recompiled(self):
        """Once the program has read the colors' file, the picture has the file's numbers and says so; before, the palette's."""
        import tempfile
        g = self.game.guest
        g.mem.extend(bytes(0x100000 - len(g.mem)))
        g.mem[HDR + c.TSR_PANEL_SEG:HDR + c.TSR_PANEL_SEG + 2] = c.struct.pack("<H", 0x800)
        g.mem[HDR + c.TSR_FAR_SEG:HDR + c.TSR_FAR_SEG + 2] = c.struct.pack("<H", 0x200)
        self.panel.update(self.game, HDR, True, 1, "Round 1", NAMES)
        self.assertEqual(self.panel._ink, c.inks(bytes(768), self.panel.ink_first))
        self.assertEqual(g.mem[c.COLORS_AT:c.COLORS_AT + 5], bytes(5))
        g.mem[c.COLORS_AT:c.COLORS_AT + 4] = c.COLORS_READ
        self.panel.update(self.game, HDR, True, 1, "Round 1", NAMES)
        self.assertEqual(g.mem[c.COLORS_AT:c.COLORS_AT + 5], b"LOG1\1")
        size = c.PANEL_W * self.panel.g.height
        self.assertEqual(bytes(g.mem[0x8000:0x8000 + size]),
                         c.planar(c.draw(c.render(b"", c.FULL_INKS), None, c.FULL_INKS, "Round 1", [], NAMES, None), c.PANEL_W))
        with tempfile.TemporaryDirectory() as folder:
            c.write_colors(folder)
            with open(c.os.path.join(folder, c.COLORS_FILE), "rb") as f:
                data = f.read()
        self.assertEqual(data[:8], c.COLORS_MAGIC)
        for name, colour in c.COLOURS.items():
            n = c.FULL_INKS[name]
            self.assertEqual(tuple(data[8 + 3 * n:11 + 3 * n]), c.rgb(colour))

    def test_the_hidden_panel_is_drawn_in_the_next_area_s_palette(self):
        """DSCLOG puts the picture it has back on a new area's first view: it is in that area's colours by then, the
        panel still hidden (its frame was specked with pink in Draj, 2026-12-23)."""
        g = self.game.guest
        g.mem[HDR + c.TSR_PANEL_SEG:HDR + c.TSR_PANEL_SEG + 2] = c.struct.pack("<H", 0x800)
        g.mem[HDR + c.TSR_HDR_OFF:HDR + c.TSR_HDR_OFF + 2] = c.struct.pack("<H", 0)
        g.mem[HDR + c.TSR_DAC:HDR + c.TSR_DAC + 2] = c.struct.pack("<H", 0x2000)
        g.mem[HDR + c.TSR_FAR_SEG:HDR + c.TSR_FAR_SEG + 2] = c.struct.pack("<H", HDR // 16)  # (DAC in the far block)
        old, new = (bytes((i * a + k * 29) % 64 for i in range(256) for k in range(3)) for a in (7, 11))
        g.mem[HDR + 0x2000:HDR + 0x2000 + 768] = old
        self.panel.update(self.game, HDR, True, 1, "Round 1", NAMES)
        self.panel.update(self.game, HDR, False, 1, "", NAMES)
        g.mem[HDR + c.TSR_PANEL_NEW:HDR + c.TSR_PANEL_NEW + 2] = bytes(2)
        before = bytes(g.mem[0x8000:0x8000 + 2000])
        self.assertTrue(self.panel.stale(new))
        self.panel.update(self.game, HDR, False, 1, "Round 1", NAMES, area=new)
        self.assertNotEqual(bytes(g.mem[0x8000:0x8000 + 2000]), before)
        self.assertEqual(self.panel._ink, c.inks(new, self.panel.ink_first))
        self.assertEqual(c.struct.unpack_from("<H", g.mem, HDR + c.TSR_PANEL_NEW)[0], 1)
        self.assertEqual(c.struct.unpack_from("<H", g.mem, HDR + c.TSR_PANEL_ON)[0], 0)
        self.assertFalse(self.panel.stale(new))



if __name__ == "__main__":
    unittest.main()


class OnlyOnTheMapTests(unittest.TestCase):
    def test_put_away_while_the_map_is_not_the_screen(self):
        """The panel is asked for only while the map is the screen (the game's DS:0BC9h is 1): a
        window, a screen, a menu or a talk (2) takes it off (it was drawn over the save and load
        windows), and it is back with the map; L's choice (open) is left as it was."""
        import struct
        from test_now import dag
        from test_dicelog import DS
        from dsloader import quicksave
        log = dag()
        log.combat_log, log._panel.open, log._font_tried = True, True, True
        g = log.game
        g.in_combat, g.region, g.number, g.game_time = (lambda: False), (lambda: 0x29), (lambda n: None), (lambda: 0)
        asked = []
        log._panel.update = lambda gd, hdr, on, *rest, **kw: asked.append(bool(on))
        for screen, shown in ((1, True), (2, False), (3, False), (0, False), (1, True)):
            struct.pack_into("<H", log.guest.mem, DS * 16 + quicksave.SCREEN_IS, screen)
            log._update_panel(0.0)
            self.assertEqual(asked[-1], shown, screen)
            self.assertTrue(log._panel.open)
        log._panel.open = False  # (hidden with L: not shown on the map either)
        log._update_panel(0.0)
        self.assertFalse(asked[-1])

    def test_a_window_in_a_fight_leaves_the_panel_on_in_recompiled(self):
        """Dark Sun Recompiled hides it under a window by itself; taken off, it was gone for all of the foes' turns."""
        import struct
        from test_now import dag
        from test_dicelog import DS
        from dsloader import guestmem, quicksave
        log = dag()
        log.combat_log, log._panel.open, log._font_tried = True, True, True
        g = log.game
        fight = [True]
        g.in_combat, g.region, g.number, g.game_time = (lambda: fight[0]), (lambda: 0x29), (lambda n: None), (lambda: 0)
        g.combatants, log.round_status = dict, lambda: ""
        asked = []
        log._panel.update = lambda gd, hdr, on, *rest, **kw: asked.append(bool(on))

        def shown(screen):
            struct.pack_into("<H", log.guest.mem, DS * 16 + quicksave.SCREEN_IS, screen)
            log._update_panel(0.0)
            return asked[-1]
        self.assertFalse(shown(quicksave.WINDOW_UP))  # (DOSBox: the helper would draw it over the window)
        mark = guestmem.RECOMPILED_MARK
        log.guest.mem[guestmem.RECOMPILED_ADDR:guestmem.RECOMPILED_ADDR + len(mark)] = mark
        self.assertTrue(shown(quicksave.WINDOW_UP))
        self.assertFalse(shown(quicksave.MAP_LOADS))
        self.assertTrue(shown(quicksave.ON_MAP))
        log.quicksave.load_up = True
        self.assertFalse(shown(quicksave.WINDOW_UP))
        log.quicksave.load_up = False
        fight[0] = False
        self.assertFalse(shown(quicksave.WINDOW_UP))


class ArenaHeaderTests(unittest.TestCase):
    def test_arena_count_only_once_known(self):
        """The dice log's header out of a fight: in the arena the count of arena fights once the
        game has shown it (kept from the slave pens too), until then the time, as everywhere else."""
        from test_now import dag
        log = dag()
        log._panel.open, log._font_tried = True, True
        log._map_up = lambda: True
        g = log.game
        region, number = [0x2A], [None]
        g.in_combat, g.region, g.number = (lambda: False), (lambda: region[0]), (lambda n: number[0])
        g.game_time = lambda: 3600
        seen = []
        log._panel.update = lambda gd, hdr, on, palettes, top="", names=None, count=None, in_arena=False, dated=False, **kw: \
            seen.append((top, count, in_arena))
        log._update_panel(0.0)
        self.assertEqual(seen[-1], ("15 Macro, 09:00", None, False))
        region[0], number[0] = 0x29, 3  # (the pens: read there, the time shown)
        log._update_panel(0.0)
        self.assertEqual(seen[-1], ("15 Macro, 09:00", 3, False))
        region[0], number[0] = 0x2A, None  # (the arena: the count as last read)
        log._update_panel(0.0)
        self.assertEqual(seen[-1][1:], (3, True))


def test_sequel_inks_skip_its_cycled_colours():
    """The sequel cycles 1-31 (fire's run): an ink there shimmered orange to yellow and back on
    Daaki's panel, 2026-12-06. From SEQUEL_FIRST, an exact match at 20 is passed over."""
    dac = bytearray(768)
    dac[20 * 3:20 * 3 + 3] = bytes((63, 41, 0))  # #FFA600 at 20
    dac[40 * 3:40 * 3 + 3] = bytes((58, 40, 0))  # near it at 40
    assert c.nearest(bytes(dac), (255, 166, 0)) == 20
    assert c.nearest(bytes(dac), (255, 166, 0), c.SEQUEL_FIRST) == 40
    assert min(c.inks(bytes(dac), c.SEQUEL_FIRST).values()) >= c.SEQUEL_FIRST


def _dac(colours):
    """A palette with COLOURS (hex) from index 32 on, the rest black."""
    dac = bytearray(768)
    for i, h in enumerate(colours):
        r, g, b = c.rgb(h)
        dac[(32 + i) * 3:(32 + i) * 3 + 3] = bytes((r >> 2, g >> 2, b >> 2))
    return bytes(dac)


def test_inks_keep_the_design_where_the_palette_has_it():
    """Shattered Lands (from FIRST): a palette holding the design's own colours gives the lines
    those colours (the readable pass only for a line whose nearest falls short)."""
    dac = _dac(sorted(set(c.COLOURS.values())))
    ink = c.inks(dac)
    for name in c.TEXT_INKS:
        assert c.dac_rgb(dac, ink[name]) == tuple(v >> 2 << 2 | v >> 6 for v in c.rgb(c.COLOURS[name])), name


def test_sequel_inks_read_and_stay_apart():
    """A palette like the sequel's in Tyr (no true red or green near the design's, its interface
    greys and the well's light #38384D): every line's ink reads at SEQUEL_READABLE or better on every
    shade of the well, and kinds the design keeps apart are kept apart (Daaki's AODA check,
    2026-12-08: monster names, saves and party member 1 were 4.6-4.7:1, member 1 = saves)."""
    dac = _dac(["#38384D", "#281441", "#1C1C28", "#0C0C0C", "#202020", "#DBDBDB", "#C7C7D7", "#B2B2B2",
                "#FFFFFF", "#DB965D", "#E39A96", "#C7716D", "#6DAAEF", "#20CFCF", "#AEAA8E", "#04AE20",
                "#6D9200", "#E7A200", "#FFB614", "#FFCF00", "#DB9EF3", "#D371D3", "#EFBA82", "#DFA269",
                "#BAA69A", "#797992", "#59596D", "#9E9EB2", "#A6A6BE"])
    old_last = c.LAST
    try:
        c.LAST = 253
        ink = c.inks(dac, c.SEQUEL_FIRST)
    finally:
        c.LAST = old_last
    wells = [c.dac_rgb(dac, ink[k]) for k in ("well0", "well1", "well2", "well3")]
    for name in c.TEXT_INKS:
        assert min(c.contrast(c.dac_rgb(dac, ink[name]), w) for w in wells) >= c.SEQUEL_READABLE, name
    assert ink["member0"] != ink["log save"]
    assert ink["monster"] != ink["log damage"]
    hit = c.dac_rgb(dac, ink["log hit"])
    assert hit[1] > hit[0] and hit[1] > hit[2]  # (green, as designed)


def test_design_inks_read_on_every_shade_of_the_well():
    """The design's own colours (Shattered Lands' palette has them) read at READABLE or better on
    every shade of the well, its lightest speckle (#3A3A5A) too: the monster names' red was 4.0:1
    there (2026-12-08)."""
    for name in c.TEXT_INKS:
        for well in ("well0", "well1", "well2", "well3"):
            assert c.contrast(c.rgb(c.COLOURS[name]), c.rgb(c.COLOURS[well])) >= c.READABLE, (name, well)


def test_shattered_lands_inks_read_where_the_area_lacks_the_design():
    """Shattered Lands: an area whose palette has no light enough red (its nearest to the monster
    names' #FF8484 is #EB6D61, 3.7:1 on the well's #383855, the SL Windows check of 2026-12-08)
    gives the names a colour that reads at READABLE; lines whose nearest reads keep it."""
    cols = sorted(set(v for k, v in c.COLOURS.items() if k != "monster" and not k.startswith("well")))
    dac = _dac(["#282841", "#30304D", "#383855", "#EB6D61", "#FF9A75"] + cols)
    ink = c.inks(dac)
    wells = [c.dac_rgb(dac, ink[k]) for k in ("well0", "well1", "well2", "well3")]
    for name in c.TEXT_INKS:
        assert min(c.contrast(c.dac_rgb(dac, ink[name]), w) for w in wells) >= c.READABLE, name
    assert c.dac_rgb(dac, ink["monster"]) == (0xFF, 0x9A, 0x75)  # (the nearest that reads)
