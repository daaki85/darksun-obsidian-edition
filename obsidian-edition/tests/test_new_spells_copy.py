"""The New spells box and the copy of the game's files the game runs on, in both games (the audit of
2026-12-13's lead, played on 2026-12-14: playtest/logs/2026-12-14-new-spells-mid-game.md).

Wake of the Ravager keeps the new spells' records, icons and texts in the Loader's copy of RESOURCE.GFF, which is
made as the game starts and only with the box ticked (ravager.skipped leaves them out with it unticked, and
resources_fixed leaves them out of a file their maker cannot read). DSCLOG2 lists a new spell for whoever knows
it whenever its rule is on, and the game's record reader answers a null pointer for a record its file does not
hold. So with the box ticked in play, in a game started with it unticked, the USE screen listed slots with no
icon whose name and numbers were the interrupt table's. The dice log now sets the rule only over a copy that
holds the records, so a box ticked in play takes effect from the game's next start, as the Options tab says.

The sequel's tests run its dice log as the Loader starts it (test_rav_switches' Sequel) over a made-up copy in
the Loader's dos folder, and tick the box as the window does (viewer._options_changed: the dice log's
set_rules); each looks at the word DSCLOG2 reads its rules from.

Shattered Lands has nothing to wait for: its copy of RESOURCE.GFF holds the new spells' icons and texts whatever
the box says (launch.prepare_patched_game gives its writers no word of it: test_audit_prepare's
test_the_new_spells_box_changes_no_copy), and the records are DSCLOG's own, made in the game's memory when the
rule comes on (test_dsclog's test_rule_set_in_play). ShatteredLandsStartTests shows the first on the player's
real files (DSUN_SL), and that its dice log is told the rule as the box says, over any copy."""

import os
import sys
import tempfile
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import tkinter  # noqa: F401  (the only thing allowed to be missing: the viewer's own imports must not hide)
except ImportError:  # no tkinter in this Python
    viewer = None
else:
    from dsloader import viewer
from dsloader import (dicelog, game, gff, icons, launch, prepcache, ravager, ravhigh, ravlog, ravspells,  # noqa: E402
                      sfxvolume)
from test_core import build_gff  # noqa: E402
from test_rav_switches import Sequel, SwitchTests  # noqa: E402

SL = os.environ.get("DSUN_SL")
NEW_RECORDS = range(ravspells.FIRST, ravhigh.SPELLS_END)  # (the records the copy gains: DATA 320-337)


def resources(new_spells, but=()):
    """A RESOURCE.GFF in little: three of the game's own spell records, and with NEW_SPELLS the new spells'
    records too (all of them but those numbered in BUT)."""
    spells = [0, 115, 319] + [spell for spell in NEW_RECORDS if new_spells and spell not in but]
    return build_gff({("DATA", spell): bytes([spell & 0xFF]) * ravager.SPELL_SIZE for spell in spells})


class InCopyTests(unittest.TestCase):
    """ravspells.in_copy: whether a RESOURCE.GFF's bytes hold the new spells' records."""

    def test_the_records_are_320_to_341(self):
        self.assertEqual((NEW_RECORDS[0], NEW_RECORDS[-1], len(NEW_RECORDS)), (320, 341, 22))
        self.assertEqual(ravhigh.SPELLS_END, ravlog.SPELLS_END)  # (the dice log's table ends with them too)

    def test_a_copy_with_every_record_has_them(self):
        self.assertTrue(ravspells.in_copy(resources(True)))

    def test_the_games_own_file_has_none(self):
        self.assertFalse(ravspells.in_copy(resources(False)))

    def test_a_copy_short_of_one_record_has_not(self):
        """Each of the four makers' records counts: the six wizard spells', the two priests', the 8th- and
        9th-level ones', the high priest spells' (ravspells.chunks makes them all or, failing, none)."""
        for spell in (ravspells.GRACE, ravspells.FRIENDS, ravspells.WHIRLWIND, ravspells.RESTORE_YOUTH,
                      ravhigh.FIRST, ravhigh.SPELLS_END - 1):
            with self.subTest(spell=spell):
                self.assertFalse(ravspells.in_copy(resources(True, but=(spell,))))

    def test_a_file_that_is_no_gff_has_none_and_a_broken_index_is_an_error(self):
        self.assertFalse(ravspells.in_copy(b"MZ" + bytes(40)))
        whole = resources(True)
        with self.assertRaises(gff.GffError):
            ravspells.in_copy(whole[:len(whole) - 30])  # (cut off inside its table of contents)


class SequelTests(SwitchTests):
    """The sequel's dice log over a copy of the game's files with or without the new spells' records."""

    def copy(self, new_spells):
        """The Loader's copy of the sequel's RESOURCE.GFF written (again) in its dos folder, with or without
        the new spells' records: what a start with the New spells box ticked or unticked leaves there. Its
        path."""
        os.makedirs(launch.DOS_DIR, exist_ok=True)
        path = os.path.join(launch.DOS_DIR, ravager.RESOURCE_COPY)
        with open(path, "wb") as f:
            f.write(resources(new_spells))
        self.stamp = getattr(self, "stamp", 1_000_000_000) + 60  # (each copy a minute newer than the last)
        os.utime(path, (self.stamp, self.stamp))
        return path

    def play(self, copy_has, **settings):
        """The sequel started over a copy made with or without the new spells (COPY_HAS), the saved settings
        SETTINGS, the Loader's dice log attached."""
        scene = Sequel(self)
        scene.resources = self.copy(copy_has)
        return scene.start(**settings)

    def tick_box(self, play, on):
        """The New spells box ticked or unticked in play: the window saves it and gives the dice log the
        tab's rules at once (viewer._options_changed)."""
        play.log.set_rules(game.rules_from_settings({"new_spells": on}))

    def in_force(self, play):
        """Whether the new spells' rule is on in the game: in the word DSCLOG2 reads (its header's rules), and
        the same in the Loader's own count of the rules (the dice log's lines, its game's records)."""
        told = bool(play.word(dicelog.TSR_RULES) & game.RULE_NEW_SPELLS)
        self.assertEqual(bool(game.RULES_IN_FORCE & game.RULE_NEW_SPELLS), told)
        self.assertEqual(bool(play.log.game.rules & game.RULE_NEW_SPELLS), told)
        return told

    def test_ticked_in_play_over_a_copy_without_them_the_rule_waits(self):
        """The reported case: started with the box unticked (the copy has no record for them), the box ticked
        in play. DSCLOG2 must not be told, or it lists spells the game has no record, icon or text for."""
        play = self.play(False, new_spells=False)
        self.assertFalse(self.in_force(play))
        self.tick_box(play, True)
        self.assertFalse(self.in_force(play))
        play.tick()
        self.assertFalse(self.in_force(play))

    def test_ticked_in_play_it_takes_effect_from_the_next_start(self):
        """The game started again after the box was ticked: the next start's copy has the records, and the
        same dice log, attached again as the window attaches it, turns the rule on."""
        play = self.play(False, new_spells=False)
        self.tick_box(play, True)
        self.assertFalse(self.in_force(play))
        play.resources = self.copy(True)  # (the next start makes the copy with them: the box is ticked now)
        play.restart()
        self.assertTrue(self.in_force(play))

    def test_started_ticked_over_a_copy_without_them_the_rule_is_off(self):
        """A copy the new spells could not be made for (ravager.resources_fixed leaves them out of a file
        their maker cannot read) with the box ticked from the start: the same blank slots, so the same wait."""
        play = self.play(False)
        self.assertFalse(self.in_force(play))
        self.tick_box(play, True)
        self.assertFalse(self.in_force(play))

    def test_over_a_copy_with_them_the_box_works_at_once_both_ways(self):
        """Started with the box ticked: unticking it in play turns the rule off at once, as before, and
        ticking it again turns it on at once (the copy has the records all along)."""
        play = self.play(True)
        self.assertTrue(self.in_force(play))
        self.tick_box(play, False)
        self.assertFalse(self.in_force(play))
        self.tick_box(play, True)
        self.assertTrue(self.in_force(play))

    def test_unticked_in_play_it_stays_off_after_a_restart(self):
        play = self.play(True)
        self.tick_box(play, False)
        play.restart()  # (inside the same DOSBox: the same copy, with them)
        self.assertFalse(self.in_force(play))

    def test_only_the_new_spells_rule_waits(self):
        """Every other rule the sequel has is told to DSCLOG2 as before, over a copy without the new spells."""
        play = self.play(False, new_spells=False)
        self.tick_box(play, True)
        asked = game.rules_from_settings({}) & ravager.RULES_PORTED
        told = play.word(dicelog.TSR_RULES) | play.word(dicelog.TSR_RULES_HI) << 16
        self.assertEqual(told, asked & ~game.RULE_NEW_SPELLS)
        self.assertTrue(asked & game.RULE_NEW_SPELLS)

    @unittest.skipIf(viewer is None, "needs tkinter")
    def test_the_windows_tabs_count_the_rule_as_the_game_has_it(self):
        """The window's own records of the game (the Spells tab's list, the Characters tab's sums) are made
        with the tab's rules: the new spells' counted only over a copy that has them, as the dice log's are."""
        for copy_has in (False, True):
            with self.subTest(copy_has=copy_has):
                play = self.play(copy_has)
                window = types.SimpleNamespace(dice=play.log, ds=play.log.game.ds, guest=play.guest,
                                               _rules=lambda: game.rules_from_settings({}))
                records = viewer.Viewer._game_data(window)
                self.assertIsInstance(records, ravlog.RavGameData)
                self.assertEqual(bool(records.rules & game.RULE_NEW_SPELLS), copy_has)
                self.assertEqual(records.rules, play.log.game.rules)

    def test_with_no_file_found_the_rule_is_as_the_box_says(self):
        """No copy in the dos folder and no game folder found (nothing to read the truth from): as before."""
        play = Sequel(self).start()
        self.assertTrue(self.in_force(play))
        self.tick_box(play, False)
        self.assertFalse(self.in_force(play))
        self.tick_box(play, True)
        self.assertTrue(self.in_force(play))


class ShatteredLandsRuleTests(unittest.TestCase):
    """Shattered Lands' dice log tells DSCLOG the new spells' rule as the box says, whatever a copy of
    RESOURCE.GFF holds: the hold is the sequel's dice log's alone (RavDiceLog.set_rules)."""

    def test_the_rule_is_set_as_asked(self):
        for owner, name in ((game, "RULES_IN_FORCE"), (game, "BELT_IN_FORCE")):
            self.addCleanup(setattr, owner, name, getattr(owner, name))
        log = dicelog.DiceLog(None)  # (not attached: no header to write, the rules kept for the attach)
        with mock.patch.object(ravlog, "new_spells_in_copy", return_value=False) as asked:
            for on in (True, False, True):
                rules = game.rules_from_settings({"new_spells": on})
                log.set_rules(rules)
                self.assertEqual((log.rules, game.RULES_IN_FORCE), (rules, rules))
                self.assertEqual(bool(log.rules & game.RULE_NEW_SPELLS), on)
        asked.assert_not_called()


@unittest.skipUnless(SL, "needs DSUN_SL (Shattered Lands' folder)")
class ShatteredLandsStartTests(unittest.TestCase):
    """Shattered Lands' start on the player's real game files, with the New spells box unticked and ticked."""

    def copies(self, **settings):
        """The copies a start with SETTINGS makes of the game's files, in a dos folder of its own: {name: its
        bytes}, the record of when each was made left out (prepcache's file). The game's own folder is left as
        it is (the roster's sound effect volume, which a start sets there, is not this test's)."""
        with tempfile.TemporaryDirectory() as dos:
            with mock.patch.object(launch, "DOS_DIR", dos), mock.patch.object(sfxvolume, "set_roster"):
                self.assertIsNone(launch.prepare_patched_game(SL, dict(launch.SWITCH_DEFAULTS, **settings)))
                self.assertIsNone(launch.left_out_line())
            made = {}
            for name in sorted(os.listdir(dos)):
                if name != prepcache.CACHE_FILE:
                    with open(os.path.join(dos, name), "rb") as f:
                        made[name] = f.read()
            return made

    def test_the_copy_holds_the_new_spells_whatever_the_box_says(self):
        """The copies made with the box unticked are byte for byte those made with it ticked, and the
        resources' holds all sixteen new spells' icons (ICON 21000 + the spell) and descriptions (SPIN the
        spell + 1): a box ticked in play finds them there."""
        unticked, ticked = self.copies(new_spells=False), self.copies(new_spells=True)
        self.assertEqual(sorted(unticked), sorted(ticked))
        self.assertEqual([name for name in ticked if unticked[name] != ticked[name]], [])
        resources = unticked[icons.RESOURCE_FILE]
        new = range(game.GRACE_SPELL, game.NEW_SPELLS_END)
        self.assertEqual(len(new), 16)
        pictures, texts = gff.index_places(resources, "ICON"), gff.index_places(resources, "SPIN")
        self.assertEqual([spell for spell in new if 21000 + spell not in pictures], [])
        self.assertEqual([spell for spell in new if spell + 1 not in texts], [])
        with open(os.path.join(SL, icons.RESOURCE_FILE), "rb") as f:
            own = gff.index_places(f.read(), "ICON")
        self.assertEqual([spell for spell in new if 21000 + spell in own], [])  # (the game's own file has none)


if __name__ == "__main__":
    unittest.main()
