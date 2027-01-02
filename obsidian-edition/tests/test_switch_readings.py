"""One reading of each Options switch. A settings.json edited by hand can hold a null or a 0 where the
Loader writes true or false, and every reader of a switch must then take it the same way: the Options
tab's box, the dice log on its own (`play`: no window sets its switches there), both games' copies
made at a start, and Dark Sun Recompiled's environment. The cooked vulture's switch was read two ways.
The window's part needs tkinter and a display (else skipped: run under xvfb-run for it)."""

import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import dicelog, game, gamepatch, launch, ravager, ravspells, ravui  # noqa: E402

try:
    import tkinter as tk
    from dsloader import newrelease, viewer
    from dsloader.layout import Layout
except ImportError:  # no tkinter in this Python
    viewer = None

LAYOUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "layouts", "shattered_lands.json")
MISSING = "missing"  # (no key in the file at all)
# what a hand-edited file may hold for a switch, and a file with none of the keys
VALUES = (None, 0, False, MISSING)


def settings_with(keys, value) -> dict:
    return {} if value == MISSING else {key: value for key in keys}


def alone(settings: dict) -> dicelog.DiceLog:
    """The dice log with no window, its switches from SETTINGS (as `play` makes it)."""
    log = dicelog.DiceLog(None)
    log.use_settings(settings)
    return log


class VultureTests(unittest.TestCase):
    def test_one_reading_of_the_switch(self):
        """The cooked vulture's switch set to null or 0 by hand: the game's copy was written with Dinos's
        question in (launch.content: on unless false), while the dice log took the switch for off (bool),
        so with no Loader window the party got his XP and no rest. One reading, the content's: on unless
        false. Shattered Lands' (the sequel has no vulture)."""
        for value, on in ((None, True), (0, True), (False, False), (MISSING, True), (True, True)):
            settings = settings_with(["vulture"], value)
            self.assertIs(launch.content(settings)["vulture"], on, repr(value))  # (the game's copy)
            self.assertIs(launch.effective_switches(settings)["vulture"], on, repr(value))  # (a report's list)
            self.assertIs(alone(settings).vulture_on, on, repr(value))


class FloatingTextTests(unittest.TestCase):
    def test_the_older_box(self):
        """How much floats over figures: its own setting first, then the older box's "Names over figures"."""
        off, short, every = dicelog.FLOATING
        for settings, level in (({}, every), ({"floating_names": False}, off), ({"floating_names": 0}, off), ({"floating_names": None}, every),
                                ({"floating_names": True}, every), ({"floating_text": short, "floating_names": False}, short),
                                ({"floating_text": "?"}, every)):
            self.assertEqual(dicelog.floating_text(settings), level, settings)
            self.assertEqual(launch.effective_switches(settings)["floating_text"], level)
            log = alone(settings)
            self.assertEqual((log.floating_names, log.floating_results), (level != off, level == every))


class PlainValueTests(unittest.TestCase):
    """A hand-edited null reads as the switch's default and a 0 or 1 as off or on, for every switch: before,
    null and 0 were off for What hurts a monster, Names over figures, Fuller starting gear and the rule
    changes (bool) but on for the rest (on unless false), so a 0 typed to switch one off left it on."""

    def setUp(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        patcher = mock.patch.object(launch, "SETTINGS", os.path.join(d, "settings.json"))
        patcher.start()
        self.addCleanup(patcher.stop)

    def read(self, value) -> dict:
        launch.save_settings({key: value for key in launch.SWITCH_KEYS})
        return launch.load_settings()

    def test_every_switch_key_is_a_switch(self):
        """SWITCH_KEYS: the switches with a box, each on or off (a default of True or False), nothing else."""
        for key in launch.SWITCH_KEYS:
            default = launch.SWITCH_DEFAULTS.get(key, True)
            self.assertIsInstance(default, bool, key)
        for key in ("monster_info", "vulture", "new_items", "steady_pace", "journal", "new_spells", "kits",
                    ravui.SETTING, launch.WIDE_VIEW_SETTING, launch.FULL_LOG_SETTING):
            self.assertIn(key, launch.SWITCH_KEYS)
        for key in ("rings", "cycles", "picture", "combat_log_level", "floating_text"):
            self.assertNotIn(key, launch.SWITCH_KEYS)

    def test_null_is_the_default(self):
        settings = self.read(None)
        for key in launch.SWITCH_KEYS:
            self.assertNotIn(key, settings)  # (as if never set: each reader's own default)
        log = alone(settings)
        self.assertTrue(log.monster_info and log.floating_names and log.starting_gear and log.vulture_on)
        self.assertEqual(log.rules & sum(bit for _, bit in game.RULE_SETTINGS),
                         sum(bit for _, bit in game.RULE_SETTINGS))

    def test_zero_is_off_and_one_is_on(self):
        for value, on in ((0, False), (1, True)):
            settings = self.read(value)
            for key in launch.SWITCH_KEYS:
                self.assertIs(settings[key], on, key)
            log = alone(settings)
            for key, read in (("hit_chance", log.hit_chance), ("move_back", log.move_back),
                              ("vulture", log.vulture_on), ("monster_info", log.monster_info),
                              ("quick_save", log.quicksave.keys)):
                self.assertIs(read, on, (key, value))
            self.assertIs(launch.content(settings)["vulture"], on)
            self.assertIs(game.setting_on(settings, "kits"), on)
            self.assertEqual("new_items" not in ravager.skipped(settings), on)


@unittest.skipIf(viewer is None, "needs tkinter")
class BoxTests(unittest.TestCase):
    """Every switch's box on the Options tab against the Loader's other readers of the same file."""

    # the switches with a box: the tab's own, the new content's, the rule changes' and the Journal tab's
    KEYS = ([key for key, default in launch.SWITCH_DEFAULTS.items() if isinstance(default, bool)]
            + ["kalzith", "semyon", "vulture", "steady_pace", "journal"] + [key for key, _ in game.RULE_SETTINGS])

    def setUp(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        for target, name, value in ((launch, "SETTINGS", os.path.join(d, "settings.json")),
                                    (launch, "GAME_LOCK", os.path.join(d, "game.lock")),
                                    (launch, "find_game_dir", lambda *a: None),
                                    (viewer.midiout, "devices", lambda: None),  # (whatever this computer has)
                                    (viewer.dosboxx, "BUNDLED_DIR", os.path.join(d, "mod-dosbox-x"))):
            patcher = mock.patch.object(target, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.addCleanup(viewer.dosboxx._USABLE.clear)

    def shown(self) -> dict:
        """{key: its box} of a window opened on the settings file as it is."""
        try:
            root = tk.Tk()
        except tk.TclError:
            self.skipTest("needs a display")
        try:
            root.withdraw()

            def no_game():
                raise OSError("no game in a test")
            v = viewer.Viewer(root, Layout.load(LAYOUT), no_game)
            root.update_idletasks()
            return dict(v._option_values(), journal=v.keep_journal.get())
        finally:
            root.destroy()

    def others(self, settings: dict) -> dict:
        """{(key, the reader): on} for every other reader of a switch with a box."""
        log = alone(settings)
        copy, skip = launch.content(settings), ravager.skipped(settings)
        env = launch.recompiled_switches_env(settings, {})
        log_reads = {"monster_info": log.monster_info, "starting_gear": log.starting_gear, "hit_chance": log.hit_chance, "hit_hover": log.hit_hover,
                     "aoo_count": log.aoo_count, "night_tint": log.night_tint, "move_back": log.move_back,
                     "strong_spells": log.strong_spells, "death_rules": log.deaths.on, "species_enemy": log.species.on, "proficiencies": log.proficient.on,
                     "quick_save": log.quicksave.keys,
                     "autosave": log.quicksave.auto, "vulture": log.vulture_on,
                     "defiler_scrolls": log.defiler_scrolls, launch.NEW_ITEMS: log.arena_ring,
                     "journal": log.journal is not None}
        log_reads.update({key: bool(log.rules & bit) for key, bit in game.RULE_SETTINGS})
        out = {(key, "the dice log alone"): on for key, on in log_reads.items()}
        out.update({(key, "Shattered Lands' copy"): copy[key] for key in ("kalzith", "semyon", "vulture", "steady_pace")})
        out.update({(launch.NEW_ITEMS, "Shattered Lands' copy"): all(copy[part] for part in launch.ITEM_PARTS),
                    (launch.NEW_ITEMS, "the sequel's copy"): "new_items" not in skip,
                    ("new_spells", "the sequel's copy"): ravspells.SKIP not in skip,
                    (ravui.SETTING, "the sequel's copy"): ravui.SKIP not in skip,
                    ("steady_pace", "the sequel's copy"): not set(gamepatch.STEADY_PACE) <= skip,
                    (launch.WIDE_VIEW_SETTING, "Dark Sun Recompiled"): env.get("DS_WIDE") != "0",
                    (launch.GLIDE_SETTING, "Dark Sun Recompiled"): env.get("DS_WIDE_GLIDE") != "0",
                    (launch.LIGHT_SETTING, "Dark Sun Recompiled"): env.get("DS_WIDE_LIGHT") != "0",
                    (launch.LIFT_SETTING, "Dark Sun Recompiled"): env.get("DS_WIDE_LIFT") != "0",
                    (launch.RICH_SETTING, "Dark Sun Recompiled"): env.get("DS_WIDE_RICH") != "0",
                    (launch.SUN_SETTING, "Dark Sun Recompiled"): env.get("DS_WIDE_SUN") != "0",
                    (launch.RELIEF_SETTING, "Dark Sun Recompiled"): env.get("DS_WIDE_RELIEF") != "0",
                    (launch.HD2D_SETTING, "Dark Sun Recompiled"): env.get("DS_HD2D") == "2",
                    (launch.STEREO_SETTING, "Dark Sun Recompiled"): env.get("DS_SOUND_STEREO") != "0",
                    (launch.ECHO_SETTING, "Dark Sun Recompiled"): env.get("DS_SOUND_ECHO") != "0",
                    (launch.FPS_SETTING, "Dark Sun Recompiled"): env.get("DS_FPS", "").startswith("1"),
                    (launch.FULL_LOG_SETTING, "Dark Sun Recompiled"): env.get("DS_LOG") == "full"})
        with mock.patch.object(launch, "recompiled_now", return_value=None), mock.patch.dict(os.environ):
            for name in (newrelease.SAID, "RECOMPLAUNCHER_DATA"):
                os.environ.pop(name, None)
            out[(newrelease.SETTING, "the question for a new version")] = newrelease.mine(settings) is not None
        for key, on in launch.effective_switches(settings).items():  # (a report's list, where it says on or off)
            if key in self.KEYS and (key in copy or key in dict(game.RULE_SETTINGS)):
                out[(key, "a report's list")] = on
        return out

    def test_every_box_shows_what_the_other_readers_do(self):
        """With every switch null, 0, false or missing in settings.json, each box shows what the dice log
        on its own, the games' copies and Dark Sun Recompiled make of the same file (a null the default,
        a 0 off: launch.plain_switches, PlainValueTests)."""
        for value in VALUES:
            launch.save_settings(settings_with(self.KEYS, value))
            settings = launch.load_settings()
            shown, others = self.shown(), self.others(settings)
            self.assertEqual(set(self.KEYS) - {key for key, _ in others}, set(), "a switch with no other reader checked")
            split = {f"{key}: its box {shown[key]}, {reader} {on}" for (key, reader), on in others.items()
                     if shown[key] is not on}
            self.assertEqual(split, set(), repr(value))


if __name__ == "__main__":
    unittest.main()
