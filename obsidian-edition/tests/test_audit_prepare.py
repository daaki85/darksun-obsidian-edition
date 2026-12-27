"""launch.prepare_patched_game's files, in a temporary dos folder (launch.DOS_DIR) and a fake game
folder, with the writers mocked (each writes a marker, or raises): the objects copy gating the
region copies and the scripts copy, stale region copies taken away, the scripts copy and RGN29 all
or nothing, the slave pens' clones going into Kalzith's RGN29 copy (or the region's own copy
without him), a failed write's earlier copy dropped, LEFT_OUT (left_out_line) saying what was
left out, and the game's own folder left as it was by a start that fails (the roster's sound effect
volume, sfxvolume, which a start sets there)."""

import contextlib
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import (areas, champions, dosboxx, folderlock, gamepatch, gamereports, icons, kalzith, launch,  # noqa: E402
                      scenepointer, sfxvolume, tome, worldgear)
from test_core import build_gff  # noqa: E402

REGIONS = worldgear.regions(worldgear.GIFTS + worldgear.MAGIC)
CLONES = tuple(g.clone[1] for g in worldgear.GIFTS + worldgear.MAGIC if g.clone)
# what a full objects copy reports as added (the clones, and the objects the scripts ask about)
ALL_NEW = tuple(sorted(set(CLONES) | {worldgear.ELVEN_CLOAK_OBJECT, tome.TOME_OBJECT, worldgear.HAYNEEDLE_OBJECT,
                                       champions.TOHR_KREEN}))
OBJECTS, SCRIPTS, PENS, RESOURCES = icons.OBJECTS_FILE, kalzith.SCRIPTS_FILE, kalzith.REGION_FILE, icons.RESOURCE_FILE
POINTER = scenepointer.POINTER_FILE


def _mark(dest, what="new"):
    with open(dest, "w") as f:
        f.write(what)


class PrepareTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.game, self.dos = os.path.join(tmp.name, "game"), os.path.join(tmp.name, "dos")
        os.mkdir(self.game)
        os.mkdir(self.dos)
        for name in ["DSUN.EXE", OBJECTS, SCRIPTS, RESOURCES, PENS] + [worldgear.region_file(r) for r in REGIONS]:
            _mark(os.path.join(self.game, name), "game")
        os.mkdir(os.path.join(self.game, "DOSBOX"))
        _mark(os.path.join(self.game, "DOSBOX", "DOSBox.exe"), "game")
        _mark(os.path.join(self.game, "dosbox_darksun.conf"), "game")
        self.calls = {"regions": {}, "pens": None, "scripts": None}
        self.fail = set()
        self.new_objects = ALL_NEW
        self.kalzith_object = True  # (whether the objects copy could have Kalzith's object)

        def write_objects(source, dest, on):
            if "objects" in self.fail:
                raise OSError("disk full")
            _mark(dest)
            return True, self.new_objects, self.kalzith_object

        def write_region(source, dest, region, gifts):
            if "region" in self.fail:
                raise OSError("locked")
            self.calls["regions"][region] = [g.clone[1] for g in gifts]
            _mark(dest)

        def write_scripts(source, dest, *args, lantern_slot=True, commander=False, night=True, spear=False,
                          elves=False, arena_foes=False, messengers=False, area_items=None):
            self.calls["scripts"], self.calls["night"] = args, night
            if "scripts" in self.fail:
                raise OSError("disk full")
            _mark(dest)

        def write_pens(source, dest, gifts=()):
            if "pens" in self.fail:
                raise OSError("disk full")
            self.calls["pens"] = [g.clone[1] for g in gifts]
            _mark(dest)

        def write_resources(source, dest, *args):
            if "resources" in self.fail:
                raise OSError("disk full")
            _mark(dest)
            return True

        def write_patched(source, dest, skip=frozenset()):
            if "patch" in self.fail:
                raise gamepatch.PatchError("not GOG's DSUN.EXE")
            _mark(dest)

        # the game's folder as it was: no test may see it written (every writer only reads it)
        self.game_files = self.snapshot(self.game)
        self.addCleanup(self.game_unchanged)
        for target, name, f in ((launch, "DOS_DIR", self.dos), (icons, "write_objects", write_objects),
                                (worldgear, "write_region", write_region), (kalzith, "write_scripts", write_scripts),
                                (kalzith, "write_region", write_pens), (icons, "write_resources", write_resources),
                                (gamepatch, "write_patched", write_patched),
                                (scenepointer, "write_pointer", lambda *a: False),
                                # a fake game has no maps for the Grey Isles' Act 1 (areas/sl) to build on
                                (areas, "LAYOUTS", Path(self.dos) / "no-layouts")):
            p = mock.patch.object(target, name, f)
            p.start()
            self.addCleanup(p.stop)

    def game_unchanged(self):
        """Every file of the game's folder as it was, none added but the lock's (a test may take one away first)."""
        now = self.snapshot(self.game)
        now.pop(folderlock.NAME, None)
        changed = sorted(name for name in now if self.game_files.get(name) != now[name])
        if changed:
            raise AssertionError(f"the game's folder changed: {changed}")

    @staticmethod
    def snapshot(folder):
        root = Path(folder)
        return {str(path.relative_to(root)): path.read_bytes() for path in root.rglob("*") if path.is_file()}

    def stale(self, *names):
        """Copies an earlier start left in dos/."""
        for name in names:
            _mark(os.path.join(self.dos, name), "stale")

    def there(self, name):
        path = os.path.join(self.dos, name)
        if not os.path.exists(path):
            return None
        with open(path) as f:
            return f.read()

    def locked_override(self, name):
        locked = os.path.join(self.dos, name)
        remove = os.remove

        def deny_remove(path):
            if path == locked:
                raise PermissionError("file in use")
            remove(path)

        return mock.patch.object(os, "remove", side_effect=deny_remove)

    def prepare(self, **settings):
        return launch.prepare_patched_game(self.game, settings)

    def region_names(self, skip_pens=True):
        return [worldgear.region_file(r) for r in REGIONS if not (skip_pens and r == kalzith.REGION)]

    def test_day_and_night_off_reaches_the_scripts(self):
        for on in (True, False):
            self.assertIsNone(self.prepare(night_tint=on))
            self.assertEqual(self.calls["night"], on)

    def test_all_on(self):
        self.assertIsNone(self.prepare())
        for name in (launch.PATCHED_EXE, OBJECTS, SCRIPTS, PENS, RESOURCES):
            self.assertEqual(self.there(name), "new", name)
        for name in self.region_names():
            self.assertEqual(self.there(name), "new", name)
        self.assertNotIn(kalzith.REGION, self.calls["regions"])  # (the pens: in Kalzith's copy)
        pens = [g.clone[1] for g in worldgear.GIFTS + worldgear.MAGIC if g.clone and g.region == kalzith.REGION]
        self.assertTrue(pens)
        self.assertEqual(self.calls["pens"], pens)
        self.assertEqual(launch.LEFT_OUT, [])
        self.assertIsNone(launch.left_out_line())

    def test_objects_fail(self):
        """No objects copy: no earlier one left, no region copies, scripts without Kalzith, no RGN29."""
        self.stale(OBJECTS, PENS, *self.region_names())
        self.fail.add("objects")
        self.assertIsNone(self.prepare())
        self.assertIsNone(self.there(OBJECTS))
        for name in self.region_names(skip_pens=False):
            self.assertIsNone(self.there(name), name)
        self.assertEqual(self.calls["regions"], {})
        self.assertIsNone(self.calls["pens"])
        self.assertIs(self.calls["scripts"][0], False)  # (Kalzith)
        self.assertEqual(self.there(SCRIPTS), "new")
        self.assertEqual(len(launch.LEFT_OUT), 1)
        self.assertIn(OBJECTS, launch.LEFT_OUT[0])
        self.assertIn(OBJECTS, launch.left_out_line())

    def test_objects_not_in_the_game(self):
        os.remove(os.path.join(self.game, OBJECTS))
        self.stale(OBJECTS)
        self.prepare()
        self.assertIsNone(self.there(OBJECTS))
        self.assertTrue(any("not in the game's folder" in line for line in launch.LEFT_OUT))

    def test_clone_not_in_the_objects(self):
        """A region's copy only for clones the objects copy has."""
        missing = next(g for g in worldgear.GIFTS + worldgear.MAGIC if g.clone and g.region != kalzith.REGION)
        self.new_objects = tuple(n for n in ALL_NEW if n != missing.clone[1])
        self.stale(worldgear.region_file(missing.region))
        self.prepare()
        mine = [g for g in worldgear.GIFTS + worldgear.MAGIC if g.region == missing.region and g.clone]
        if len(mine) == 1:
            self.assertIsNone(self.there(worldgear.region_file(missing.region)))
        self.assertNotIn(missing.clone[1], self.calls["regions"].get(missing.region, []))

    def test_new_items_off(self):
        """The gifts off: every earlier region copy taken away; Kalzith's RGN29 without clones."""
        self.stale(*self.region_names())
        self.prepare(new_items=False)
        for name in self.region_names():
            self.assertIsNone(self.there(name), name)
        self.assertEqual(self.calls["regions"], {})
        self.assertEqual(self.calls["pens"], [])
        self.assertEqual(self.there(PENS), "new")

    def test_kalzith_off_pens_clones_in_their_own_copy(self):
        """Kalzith off: the pens' clones in RGN29's copy all the same (the region's own), kept."""
        self.prepare(kalzith=False)
        self.assertIsNone(self.calls["pens"])
        self.assertTrue(self.calls["regions"].get(kalzith.REGION))
        self.assertEqual(self.there(PENS), "new")

    def test_kalzith_off_no_clones(self):
        """Kalzith off and no gifts: no RGN29 copy, an earlier one taken away."""
        self.stale(PENS)
        self.prepare(kalzith=False, new_items=False)
        self.assertIsNone(self.there(PENS))

    def test_scripts_fail(self):
        """All or nothing: neither the scripts copy nor RGN29 (Kalzith's, written first) is left."""
        self.stale(SCRIPTS, PENS)
        self.fail.add("scripts")
        self.assertIsNone(self.prepare())
        self.assertIsNone(self.there(SCRIPTS))
        self.assertIsNone(self.there(PENS))
        self.assertEqual(self.there(OBJECTS), "new")
        self.assertTrue(any(SCRIPTS in line for line in launch.LEFT_OUT))

    def test_scripts_fail_kalzith_off(self):
        """Kalzith off and the scripts copy failing: RGN29's copy (the pens' gifts alone) goes with
        it, and the line says so, not only the scripts."""
        self.fail.add("scripts")
        self.prepare(kalzith=False)
        self.assertIsNone(self.there(PENS))
        line, = [line for line in launch.LEFT_OUT if SCRIPTS in line]
        self.assertIn(f"with it the gifts placed in {PENS}", line)

    def test_region_fail(self):
        """A region copy that can't be written: none of it left, and said."""
        self.stale(*self.region_names())
        self.fail.add("region")
        self.prepare()
        for name in self.region_names():
            self.assertIsNone(self.there(name), name)
        self.assertTrue(launch.LEFT_OUT)

    def test_resources_fail(self):
        self.stale(RESOURCES)
        self.fail.add("resources")
        self.assertIsNone(self.prepare())
        self.assertIsNone(self.there(RESOURCES))
        self.assertTrue(any(RESOURCES in line for line in launch.LEFT_OUT))

    def test_locked_overrides_abort_preparation(self):
        region = self.region_names()[0]
        cases = (
            ("objects", OBJECTS, {}),
            ("region", region, {}),
            (None, region, {"new_items": False}),
            ("scripts", SCRIPTS, {}),
            ("scripts", PENS, {}),
            ("pens", PENS, {}),
            (None, PENS, {"kalzith": False, "new_items": False}),
            ("resources", RESOURCES, {}),
            (None, POINTER, {}),
        )
        for writer, name, settings in cases:
            with self.subTest(writer=writer, name=name, settings=settings):
                self.fail = {writer} if writer else set()
                self.stale(name)
                with self.locked_override(name), self.assertRaises(launch.LaunchError) as raised:
                    self.prepare(**settings)
                self.assertIn(os.path.join(self.dos, name), str(raised.exception))
                self.assertIn("file in use", str(raised.exception))
                self.assertEqual(self.there(name), "stale")

    def test_can_retry_launch_after_locked_override_is_released(self):
        self.fail.add("objects")
        lock = os.path.join(self.dos, "game.lock")
        signals = {name: os.path.join(self.dos, name) for name in ("GAME_OK", "GAME_END", "GAME_MESSAGE")}
        with mock.patch.multiple(launch, GAME_LOCK=lock, STARTED=None, LAST_SETTINGS=None), \
                mock.patch.multiple(gamereports, **signals), \
                mock.patch.object(launch, "load_settings", return_value={}), \
                mock.patch.object(launch, "write_conf", return_value="generated.conf") as write_conf, \
                mock.patch.object(launch.subprocess, "Popen") as start:
            self.addCleanup(launch.release_game)
            start.return_value.pid = 0
            start.return_value.args = []
            for program in (None, os.path.join(self.dos, "recompiled.exe")):
                with self.subTest(program=program), mock.patch.object(launch, "recompiled_program", return_value=program):
                    self.stale(OBJECTS)
                    with self.locked_override(OBJECTS), self.assertRaises(launch.LaunchError):
                        launch.launch(self.game)
                    start.assert_not_called()
                    write_conf.assert_not_called()
                    self.assertFalse(launch.holds_game())

                    process, problem = launch.launch(self.game)
                    self.assertIs(process, start.return_value)
                    self.assertIsNone(problem)
                    start.assert_called_once()
                    self.assertIsNone(self.there(OBJECTS))
                    self.assertIn(OBJECTS, launch.left_out_line())
                    launch.release_game()
                    start.reset_mock()
                    write_conf.reset_mock()

    def test_patch_refused(self):
        """A DSUN.EXE that can't be patched: the reason returned, no copy made."""
        self.fail.add("patch")
        self.assertIn("GOG", self.prepare())
        self.assertEqual(os.listdir(self.dos), [])

    def roster(self, level):
        """The game's roster with the LEVEL (sfxvolume: the music volume, the sound effect volume), as a
        start finds it; its path."""
        path = os.path.join(self.game, sfxvolume.ROSTER)
        with open(path, "wb") as f:
            f.write(build_gff({("PREF", sfxvolume.PREF_ID): bytes([1, 0, *level, 100, 1, 0, 1, 0, 1, 0])}))
        self.game_files = self.snapshot(self.game)  # (the game's folder as this start finds it)
        return path

    def test_a_start_that_fails_leaves_the_roster(self):
        """The roster's sound effect volume follows the engine (a notch up for DOSBox-X, the game's back
        for GOG's DOSBox) only at a start whose patched program is made. One that fails (DSUN.EXE gone, a
        program that can't be patched at either write, an old copy that can't be taken away) leaves the
        game's folder as it was: the roster used to be written first, whatever came after."""
        def no_program():
            os.remove(os.path.join(self.game, "DSUN.EXE"))
            self.assertIn("has no DSUN.EXE", self.prepare(**engine))

        def patch_refused():
            self.fail = {"patch"}
            self.assertIn("GOG", self.prepare(**engine))

        def second_patch_refused():  # (the copy made again for the lantern's slot: its write refused)
            writes = []

            def write_patched(source, dest, skip=frozenset()):
                writes.append(dest)
                if len(writes) == 2:
                    raise gamepatch.PatchError("the second write")
                _mark(dest)
            with mock.patch.object(gamepatch, "write_patched", write_patched):
                self.assertEqual(self.prepare(**engine), "the second write")
            self.assertEqual(len(writes), 2)

        def copy_held():
            self.fail = {"objects"}
            self.stale(OBJECTS)
            with self.locked_override(OBJECTS), self.assertRaises(launch.LaunchError):
                self.prepare(**engine)

        for name, before in ((dosboxx.DOSBOX_X, sfxvolume.GAME), (dosboxx.GOG, sfxvolume.SL_DOSBOX_X)):
            engine = {dosboxx.SETTING: name}
            for fails in (patch_refused, second_patch_refused, copy_held, no_program):
                with self.subTest(engine=name, fails=fails.__name__):
                    for left in os.listdir(self.dos):  # (an earlier case's copies and their records)
                        os.remove(os.path.join(self.dos, left))
                    _mark(os.path.join(self.game, "DSUN.EXE"), "game")  # (back, where a case took it away)
                    self.fail = set()
                    path = self.roster(before)
                    fails()
                    with open(path, "rb") as f:
                        now = sfxvolume.level(f.read())
                    # (assertTrue: this class's `fail` is its set of writers to fail, not TestCase's)
                    self.assertTrue(now == before, f"the roster's level was {before}, is {now}")

    def test_no_kalzith_object_keeps_the_copy(self):
        """A copy of the game where Kalzith's object can't be made (a number of his taken): the
        objects copy is kept (icons, items, the region copies and gifts), the scripts are written
        without him, no RGN29 of his, and the player is told."""
        self.stale(PENS)
        self.kalzith_object = False
        self.prepare(new_items=False)
        self.assertEqual(self.there(OBJECTS), "new")
        self.assertIs(self.calls["scripts"][0], False)  # (Kalzith)
        self.assertIsNone(self.calls["pens"])
        self.assertIsNone(self.there(PENS))
        self.assertEqual(len(launch.LEFT_OUT), 1)
        self.assertIn("Celgor", launch.LEFT_OUT[0])
        self.kalzith_object = True
        self.prepare()
        self.assertEqual(launch.LEFT_OUT, [])

    def test_no_kalzith_object_with_him_off_says_nothing(self):
        self.kalzith_object = False
        self.prepare(kalzith=False)
        self.assertEqual(self.there(OBJECTS), "new")
        self.assertEqual(launch.LEFT_OUT, [])

    def test_objects_not_written_is_said(self):
        self.stale(OBJECTS)
        with mock.patch.object(icons, "write_objects", lambda source, dest, on: (False, (), False)):
            self.prepare()
        self.assertIsNone(self.there(OBJECTS))
        self.assertTrue(any(OBJECTS in line for line in launch.LEFT_OUT))

    def test_stale_alagorn_line_not_repeated(self):
        """An earlier start's Alagorn line (a menu too long) isn't said at a start whose scripts
        didn't make one."""
        from dsloader import alagorn
        self.addCleanup(lambda: alagorn.LEFT_OUT.clear())
        alagorn.LEFT_OUT.append("Alagorn's arms menu (too long)")
        self.prepare(new_items=False)
        self.assertEqual(launch.LEFT_OUT, [])

    def test_left_out_cleared(self):
        self.fail.add("resources")
        self.prepare()
        self.assertTrue(launch.LEFT_OUT)
        self.fail.clear()
        self.prepare()
        self.assertEqual(launch.LEFT_OUT, [])

    def test_the_new_spells_box_changes_no_copy(self):
        """Shattered Lands' copies do not wait for the New spells box, as the sequel's do (ravspells.SKIP, one
        of ravager.skipped's with the box unticked): it is none of launch.CONTENT, so a start with it unticked
        keeps the objects' and resources' copies a start with it ticked made (their keys the same: neither
        writer runs again), tells the other writers and the program's patches exactly the same, and leaves the
        same files. The new spells' icons and texts are in the resources' copy either way (icons.write_resources)
        and their records are DSCLOG's own, made in the game's memory while the rule is on (NS_SETUP:
        test_dsclog's test_rule_set_in_play). So the box ticked in play works at once there, with nothing for a
        guard like the sequel's (ravlog.rules_over_copy) to hold back (played 2026-12-14)."""
        from dsloader import ravager, ravspells
        box = ravspells.SKIP  # (the Options tab's key, the same in both games: "new_spells")
        # (assertTrue throughout: this class's `fail` is its set of writers to fail, not TestCase's)
        self.assertTrue(box in ravager.skipped({box: False}), "the sequel's copy no longer follows the box")
        self.assertTrue(box not in launch.CONTENT and launch.content({box: False}) == launch.content({box: True}),
                        "the New spells box is one of the switches Shattered Lands' copies are made with")
        told = []

        def recording(target, name):
            inner = getattr(target, name)

            def writer(source, dest, *args, **kwargs):
                told.append((target.__name__, name, os.path.basename(dest), args, kwargs))
                return inner(source, dest, *args, **kwargs)
            return mock.patch.object(target, name, writer)

        def start(**settings):
            del told[:]
            problem = self.prepare(**settings)
            self.assertTrue(problem is None and not launch.LEFT_OUT, f"{settings}: {problem}, {launch.LEFT_OUT}")
            return list(told), self.snapshot(self.dos)

        def made(calls):  # (which of the two kept copies' writers ran)
            return {call[:2] for call in calls} & {(icons.__name__, "write_objects"), (icons.__name__, "write_resources")}

        with contextlib.ExitStack() as stack:
            for target, name in ((icons, "write_objects"), (icons, "write_resources"), (gamepatch, "write_patched"),
                                 (worldgear, "write_region"), (kalzith, "write_scripts"), (kalzith, "write_region")):
                stack.enter_context(recording(target, name))
            first, _ = start(**{box: True})
            self.assertTrue(len(made(first)) == 2, f"the first start made {made(first)}")
            again = start(**{box: True})  # (a start with nothing changed: both kept)
            self.assertTrue(not made(again[0]), f"a start with nothing changed made {made(again[0])} again")
            for settings in ({box: False}, {}):  # (unticked; never set, which is ticked)
                told_now, files = start(**settings)
                other = [call for call in told_now + again[0] if call not in told_now or call not in again[0]]
                self.assertTrue(told_now == again[0], f"{settings}: the writers were told otherwise: {other}")
                self.assertTrue(files == again[1], f"{settings}: other files in the dos folder")
            # (a box that is one of CONTENT does have the objects' copy made again: the test can tell one)
            other, _ = start(new_items=False)
            self.assertTrue((icons.__name__, "write_objects") in made(other), "New items unticked: the objects' copy kept")


if __name__ == "__main__":
    unittest.main()
