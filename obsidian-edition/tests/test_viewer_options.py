"""The Options tab's switches (viewer.Viewer._options_changed, restore_defaults) on a real Loader
window: every switch the Loader reads (launch.CONTENT, game.RULE_SETTINGS, launch.SWITCH_DEFAULTS)
saved when one changes, and set back by Restore defaults; the picture and the music device; and the Help button, which opens the
player's guide; and Play Wake of the Ravager, beside Play Shattered Lands. And what the window remembers from one
opening to the next that is no switch of the game's: the dice log's layout and the Options tab's open sections
(RememberedTests). Needs tkinter and a display (else skipped: run under xvfb-run for it)."""

import json
import os
import sys
import tempfile
import unittest
import unittest.mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, launch  # noqa: E402

try:
    import tkinter as tk
    import tkinter.ttk  # noqa: F401
    from dsloader import viewer
    from dsloader.layout import Layout
except ImportError:  # no tkinter in this Python
    viewer = None

LAYOUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "layouts", "shattered_lands.json")


@unittest.skipIf(viewer is None, "needs tkinter")
class OptionsTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError:
            self.skipTest("needs a display")
        self.root.withdraw()
        self.addCleanup(self.root.destroy)
        d = tempfile.mkdtemp()
        self.addCleanup(lambda: __import__("shutil").rmtree(d, ignore_errors=True))
        saved = launch.SETTINGS, launch.find_game_dir
        self.addCleanup(lambda: (setattr(launch, "SETTINGS", saved[0]), setattr(launch, "find_game_dir", saved[1])))
        launch.SETTINGS = os.path.join(d, "settings.json")
        launch.find_game_dir = lambda *given: None
        both = unittest.mock.patch.object(viewer.bothgames, "missing", return_value=None)  # (its question: test_bothgames)
        both.start()
        self.addCleanup(both.stop)
        # (the music devices as where they can't be read, a field to type in, whatever this
        # computer has: on Windows the real list has "Microsoft GS Wavetable Synth")
        devices = viewer.midiout.devices
        self.addCleanup(lambda: setattr(viewer.midiout, "devices", devices))
        viewer.midiout.devices = lambda: None
        bundled = viewer.dosboxx.BUNDLED_DIR  # (the Loader's own may hold a DOSBox-X a release brought)
        self.addCleanup(lambda: (setattr(viewer.dosboxx, "BUNDLED_DIR", bundled), viewer.dosboxx._USABLE.clear()))
        viewer.dosboxx.BUNDLED_DIR = os.path.join(d, "mod-dosbox-x")

        def no_game():
            raise OSError("no game in a test")
        self.viewer = viewer.Viewer(self.root, Layout.load(LAYOUT), no_game)
        self.root.update_idletasks()

    def saved(self):
        with open(launch.SETTINGS) as f:
            return json.load(f)

    def booleans(self):
        """Every switch box of the window (its BooleanVars), the content's and the rules' among them."""
        v = self.viewer
        out = [var for var in vars(v).values() if isinstance(var, tk.BooleanVar)]
        return out + list(v.content_vars.values()) + list(v.rule_vars.values())

    def test_every_switch_saved_and_restored(self):
        v = self.viewer
        for var in self.booleans():
            var.set(False)
        v.combat_log_level.set("detail")
        v.ring_mode.set("off")
        v.floating_text.set("off")
        v.picture.set("tv")
        v.engine.set("dosbox-x")
        v._show_midi(2)
        v.recompiled_fps.set(True)
        v.recompiled_hd2d.set(True)
        v.recompiled_full_log.set(True)  # (Dark Sun Recompiled's section: off by default)
        v.recompiled_zoom.set("3x")
        v.recompiled_rim.set("15 times a second")
        v._options_changed()
        settings = self.saved()
        self.assertEqual(settings["engine"], "dosbox-x")
        self.assertEqual((settings["recompiled_zoom"], settings["recompiled_rim_hz"], settings["recompiled_full_log"]),
                         ("3", "15", True))
        # (every switch off; the game changes with no switch, game.ALWAYS_ON, none of theirs written)
        self.assertEqual(launch.content(settings), {key: False for key in launch.CONTENT})
        self.assertFalse(set(settings) & game.ALWAYS_ON)
        for key, _ in game.RULE_SETTINGS:
            self.assertIs(settings.get(key), False, key)
        for key, default in launch.SWITCH_DEFAULTS.items():
            if key == "cycles":  # (the game's speed: saved by its own box, _speed_chosen)
                continue
            self.assertIn(key, settings, key)
            if default is True:
                self.assertIs(settings[key], False, key)
        self.assertEqual((settings["combat_log_level"], settings["rings"], settings["floating_text"]), ("detail", "off", "off"))
        self.assertEqual((settings["picture"], settings["midi_device"]), ("tv", 2))
        asked = viewer.messagebox.askyesno
        viewer.messagebox.askyesno = lambda *a, **k: True
        try:
            v.game_speed.set("20000")
            v.restore_defaults()
        finally:
            viewer.messagebox.askyesno = asked
        settings = self.saved()
        self.assertEqual(launch.content(settings), {key: True for key in launch.CONTENT})
        for key, _ in game.RULE_SETTINGS:
            self.assertIs(settings.get(key), True, key)
        for key, default in launch.SWITCH_DEFAULTS.items():
            self.assertEqual(settings.get(key), default, key)
        self.assertEqual(launch.effective_switches(settings), launch.effective_switches({}))

    def test_every_switch_in_the_crash_report(self):
        """Every switch the tab saves is among the crash report's (launch.effective_switches), as set: Day
        and night's was not, so a report never said whether the night's rules and tint were on."""
        self.assertEqual(set(self.viewer._option_values()) - set(launch.effective_switches({})), set())
        self.assertIs(launch.effective_switches({})["night_tint"], True)
        self.assertIs(launch.effective_switches({"night_tint": False})["night_tint"], False)

    def test_engine(self):
        """The engine (What runs the game, from the next start): GOG's DOSBox with no DOSBox-X found and none
        chosen; the DOSBox-X program asked for, its version said, one too old for the memory file
        refused and not kept; the soundfont file; Restore defaults back to no engine chosen (so
        DOSBox-X, one being remembered) with the program remembered; the mod's own DOSBox-X."""
        v = self.viewer
        dosboxx = viewer.dosboxx
        self.assertEqual(v.engine.get(), "gog")
        self.assertEqual(list(v.sections)[0], "runs")  # (the choice comes first)
        d = os.path.dirname(launch.SETTINGS)
        old, new = os.path.join(d, "old-dosbox-x"), os.path.join(d, "dosbox-x")
        with open(old, "wb") as f:
            f.write(b"dosbox-x-2024.03.01.conf")
        with open(new, "wb") as f:
            f.write(b"dosbox-x-2026.10.01.conf")
        saved = viewer.filedialog.askopenfilename, viewer.messagebox.showerror, viewer.messagebox.askyesno
        self.addCleanup(lambda: (setattr(viewer.filedialog, "askopenfilename", saved[0]),
                                 setattr(viewer.messagebox, "showerror", saved[1]),
                                 setattr(viewer.messagebox, "askyesno", saved[2])))
        errors = []
        viewer.messagebox.showerror = lambda title, text, **k: errors.append(text)
        # DOSBox-X chosen with no program yet: remembered, and the status says it can't start
        v.engine.set("dosbox-x")
        v._engine_chosen()
        self.assertEqual(self.saved()["engine"], "dosbox-x")
        self.assertIn("can't start yet", v.status.get())
        self.assertIsNotNone(dosboxx.problem(self.saved()))
        # one too old: said, and not kept
        viewer.filedialog.askopenfilename = lambda **k: old
        v.choose_dosbox_x()
        self.assertEqual(len(errors), 1)
        self.assertIn("too old", errors[0])
        self.assertNotIn("dosbox_x_path", self.saved())
        # a new one: kept, its version shown
        viewer.filedialog.askopenfilename = lambda **k: new
        v.choose_dosbox_x()
        self.assertEqual(self.saved()["dosbox_x_path"], new)
        self.assertIn("2026.10.01", v.dosbox_x_status.get())
        self.assertIn("new enough", v.dosbox_x_status.get())
        self.assertIsNone(dosboxx.problem(self.saved()))
        self.assertEqual(launch.effective_switches(self.saved())["engine"], "dosbox-x")
        # nothing chosen in the dialog: nothing changed
        viewer.filedialog.askopenfilename = lambda **k: ""
        v.choose_dosbox_x()
        self.assertEqual(self.saved()["dosbox_x_path"], new)
        # the full screen keys named for the engine
        v.window_choice.set("Double (640x480)")
        v._window_chosen()
        self.assertIn("F12 with F", v.status.get())
        # Dark Sun Recompiled as the next start's engine: its wide view's 16:9 sizes, both games
        found = launch.recompiled_program
        self.addCleanup(lambda: setattr(launch, "recompiled_program", found))
        launch.recompiled_program = lambda settings=None: "/somewhere/dsun"
        v._save_settings({"engine": "gog"})  # (an engine chosen outright: still DOSBox's 4:3 list)
        v._refresh_window_choices()
        self.assertIn("Quadruple (1280x960)", v.window_box.cget("values"))
        v._save_settings({"engine": None})
        v._refresh_window_choices()
        values = v.window_box.cget("values")
        self.assertIn("Wide (960x540)", values)
        self.assertNotIn("Triple (960x720)", values)
        self.assertEqual(values[-1], "Full screen")
        v.window_choice.set("Wide (960x540)")
        v._window_chosen()
        self.assertEqual(self.saved()["wide_window"], "960x540")
        self.assertEqual(launch.recompiled_env(self.saved())["DS_WINDOW"], "960x540")
        self.assertIn("F11", v.status.get())
        v._refresh_window_choices()
        self.assertEqual(v.window_choice.get(), "Wide (960x540)")
        # the Dark Sun Recompiled section: its wide view off brings the 4:3 sizes back, and its
        # switches reach the program (launch.recompiled_switches_env)
        self.assertIn("next start is on Dark Sun Recompiled", v._recompiled_line(self.saved()))
        v.recompiled_wide.set(False)
        v._recompiled_wide_chosen()
        self.assertIn("Triple (960x720)", v.window_box.cget("values"))
        v.recompiled_glide.set(False)
        v.recompiled_light.set(False)
        v.recompiled_lift.set(False)
        v.recompiled_rich.set(False)
        v.recompiled_sun.set(False)
        v.recompiled_relief.set(False)
        v.recompiled_hd2d.set(True)
        v.recompiled_stereo.set(False)
        v.recompiled_echo.set(False)
        v.recompiled_zoom.set("4x")
        v.recompiled_rim.set("20 times a second")
        v.recompiled_fps.set(True)
        v.recompiled_full_log.set(True)
        v._options_changed()
        env = launch.recompiled_env(self.saved())
        self.assertEqual([env.get(k) for k in ("DS_WIDE", "DS_WIDE_GLIDE", "DS_WIDE_LIGHT", "DS_WIDE_LIFT", "DS_WIDE_RICH", "DS_WIDE_SUN", "DS_WIDE_RELIEF", "DS_HD2D", "DS_SOUND_STEREO", "DS_SOUND_ECHO", "DS_WIDE_ZOOM", "DS_RAV_RIM_HZ", "DS_FPS", "DS_LOG")],
                         ["0", "0", "0", "0", "0", "0", "0", "2", "0", "0", "4", "20", f"1 since {self.saved()[launch.FPS_SINCE]}", "full"])
        with unittest.mock.patch.object(viewer.time, "time", lambda: 5.0):
            v.recompiled_glide.set(True)
            v._options_changed()
            self.assertNotEqual(self.saved()[launch.FPS_SINCE], 5)  # (another box's click is none of this one's)
            v.recompiled_fps.set(False)
            v._options_changed()
        self.assertEqual(launch.recompiled_env(self.saved()).get("DS_FPS"), "0 since 5")
        v.recompiled_wide.set(True)
        v._recompiled_wide_chosen()
        self.assertIn("Wide (960x540)", v.window_box.cget("values"))
        launch.recompiled_program = found
        v._save_settings({"engine": "dosbox-x"})  # (as the Options tab shows it)
        v._refresh_window_choices()
        self.assertEqual(v.window_choice.get(), "Double (640x480)")  # (DOSBox's own choice kept)
        # the soundfont file
        font = os.path.join(d, "gm.sf2")
        open(font, "wb").close()
        viewer.filedialog.askopenfilename = lambda **k: font
        v.choose_soundfont()
        self.assertEqual(self.saved()["soundfont"], font)
        self.assertIn("gm.sf2", v.soundfont_status.get())
        self.assertIn(f"midiconfig={font}", dosboxx.midi_lines(self.saved()))
        v.no_soundfont()
        self.assertEqual(self.saved()["soundfont"], "")
        self.assertIn("mididevice=default", dosboxx.midi_lines(self.saved()))
        # Dark Sun Recompiled's GUS patches: a folder, a .cfg, none
        asked = viewer.filedialog.askdirectory
        self.addCleanup(lambda: setattr(viewer.filedialog, "askdirectory", asked))
        viewer.filedialog.askdirectory = lambda **k: d
        v.choose_gus_folder()
        self.assertEqual(self.saved()["gus_patches"], d)
        self.assertEqual(launch.recompiled_env(self.saved())["DS_GUS_PATCHES"], d)
        self.assertIn("Gravis UltraSound", v.gus_status.get())
        cfg = os.path.join(d, "freepats.cfg")
        open(cfg, "w").close()
        viewer.filedialog.askopenfilename = lambda **k: cfg
        v.choose_gus_cfg()
        self.assertEqual(self.saved()["gus_patches"], cfg)
        v.no_gus()
        self.assertEqual(self.saved()["gus_patches"], "")
        self.assertNotIn("DS_GUS_PATCHES", launch.recompiled_env(self.saved()))
        # back to GOG's
        v.engine.set("gog")
        v._engine_chosen()
        self.assertEqual(self.saved()["engine"], "gog")
        self.assertIn("DOSBox 0.74", v.status.get())
        v._window_chosen()
        self.assertIn("Alt+Enter", v.status.get())
        v.engine.set("dosbox-x")
        v._engine_chosen()
        viewer.messagebox.askyesno = lambda *a, **k: True
        v.restore_defaults()
        self.assertEqual(v.engine.get(), "dosbox-x")  # (none chosen, and one is remembered)
        self.assertNotIn("engine", self.saved())
        self.assertEqual(self.saved()["dosbox_x_path"], new)  # (the program stays remembered)
        self.assertEqual(launch.effective_switches(self.saved())["engine"], "dosbox-x")
        # the mod's own DOSBox-X (a release's dosbox-x folder): said as the one that runs the game
        v.dosbox_x_path = ""
        os.makedirs(dosboxx.BUNDLED_DIR, exist_ok=True)
        with open(os.path.join(dosboxx.BUNDLED_DIR, dosboxx.BUNDLED_NAMES[0]), "wb") as f:
            f.write(b"dosbox-x-2026.10.01.conf")
        self.assertIn("comes with the mod", v._dosbox_x_line())
        self.assertEqual(dosboxx.engine({}), "dosbox-x")

    def test_engine_shown_is_the_one_that_starts(self):
        """With no engine chosen and Dark Sun Recompiled found, Recompiled is the one shown, as it is the one that
        starts (DOSBox-X looked chosen before); a click on any of them, the one shown too, is saved and is what
        starts; Recompiled chosen again takes the DOSBox choice away."""
        found = launch.recompiled_program
        self.addCleanup(lambda: setattr(launch, "recompiled_program", found))
        v = self.viewer
        v._engine_chosen()  # (a click on the one shown)
        self.assertEqual(self.saved()["engine"], "gog")
        launch.recompiled_program = lambda settings=None: "/somewhere/dsun"
        self.assertEqual(v._engine_shown({}), viewer.RECOMPILED_ENGINE)
        self.assertEqual(v._engine_shown({"engine": "gog"}), "gog")
        v.engine.set(viewer.RECOMPILED_ENGINE)
        v._engine_chosen()
        self.assertNotIn("engine", self.saved())
        self.assertEqual(launch.recompiled_now(self.saved()), "/somewhere/dsun")
        self.assertIn("Dark Sun Recompiled", v.status.get())
        v.autosave.set(not v.autosave.get())
        v._options_changed()
        self.assertNotIn("engine", self.saved())  # (another switch writes no engine)
        v.engine.set("dosbox-x")
        v._engine_chosen()
        self.assertEqual(self.saved()["engine"], "dosbox-x")
        self.assertIsNone(launch.recompiled_now(self.saved()))

    def test_engine_fixed_in_a_window_recompiled_opened(self):
        """Opened from Dark Sun Recompiled's picker (launch.RECOMPILED_NOW: both games start on it): the whole DOSBox
        section greyed (the engine's choices, the DOSBox-X button, the speeds, the pictures, the music device and the
        soundfont's buttons: Recompiled reads none of them), and a line says why; a window opened on its own has them."""
        def widgets(frame):
            out = []
            for w in frame.winfo_children():
                out += [w] + widgets(w)
            return out

        def engine_part(v):
            body = [w for key in ("runs", "engine") for w in widgets(v.sections[key].body)]  # (not a header, which opens it)
            return ([w for w in body if isinstance(w, (tk.ttk.Radiobutton, tk.ttk.Button, tk.ttk.Entry))],
                    [w.cget("text") for w in body if isinstance(w, tk.ttk.Label)])
        controls, texts = engine_part(self.viewer)
        self.assertTrue(controls)
        self.assertFalse(any(w.instate(["disabled"]) for w in controls))
        self.assertNotIn(viewer.RECOMPILED_ENGINE_NOTE, texts)
        saved = launch.RECOMPILED_NOW
        self.addCleanup(lambda: setattr(launch, "RECOMPILED_NOW", saved))
        launch.RECOMPILED_NOW = os.path.join(os.path.dirname(launch.SETTINGS), "dsun")

        def no_game():
            raise OSError("no game in a test")
        other = tk.Toplevel(self.root)
        self.addCleanup(other.destroy)
        controls, texts = engine_part(viewer.Viewer(other, Layout.load(LAYOUT), no_game))
        self.assertTrue(controls)
        self.assertTrue(all(w.instate(["disabled"]) for w in controls))
        self.assertIn(viewer.RECOMPILED_ENGINE_NOTE, texts)

    def test_wide_views_own_controls_greyed_with_it_off(self):
        """Smooth scrolling, the full color light, the lighter map, the richer colors, the moving shadows, the lifelike light, the HD-2D
        view, the zoom and the map edge do nothing without the wide view: greyed while it is off, back once it is on again."""
        v = self.viewer
        self.assertEqual(len(v.wide_controls), 9)
        self.assertFalse(any(w.instate(["disabled"]) for w in v.wide_controls))
        v.recompiled_wide.set(False)
        v._recompiled_wide_chosen()
        self.assertTrue(all(w.instate(["disabled"]) for w in v.wide_controls))
        v.recompiled_wide.set(True)
        v._recompiled_wide_chosen()
        self.assertFalse(any(w.instate(["disabled"]) for w in v.wide_controls))
        v.recompiled_wide.set(False)  # (Restore defaults puts the wide view back on: its controls come back too)
        v._recompiled_wide_chosen()
        from unittest import mock
        with mock.patch.object(viewer.messagebox, "askyesno", return_value=True):
            v.restore_defaults()
        self.assertTrue(v.recompiled_wide.get())
        self.assertFalse(any(w.instate(["disabled"]) for w in v.wide_controls))

    def test_a_stored_engine_the_loader_doesnt_know_is_gogs(self):
        with open(launch.SETTINGS, "w") as f:
            json.dump({"engine": "dosbox-y", "dosbox_x_path": 7, "soundfont": ["x"]}, f)
        v = viewer.Viewer(self.root, Layout.load(LAYOUT), lambda: (_ for _ in ()).throw(OSError("no game")))
        self.assertEqual(v.engine.get(), "gog")
        self.assertEqual((v.dosbox_x_path, v.soundfont), ("", ""))

    def test_reselect_ravager_after_installation_returns(self):
        """An explicit choice must replace a cached fallback when the same drive returns."""
        from pathlib import Path
        from unittest.mock import patch

        from dsloader import ravager, wotrart
        from test_core import build_gff

        def install(folder):
            number, name = wotrart.HEAL_SPIN
            (folder / "RESOURCE.GFF").write_bytes(build_gff({("SPIN", number): name + b"  Cures..."}))
            with (folder / "DSUN.EXE").open("wb") as exe:
                exe.truncate(ravager.WOTR_SIZE)

        root = Path(launch.SETTINGS).parent
        gog = root / "gog"
        gog.mkdir()
        install(gog)
        v = self.viewer
        for fallback in (True, False):
            with self.subTest(fallback=fallback):
                chosen = root / ("external" if fallback else "only")
                self.assertTrue(v._save_settings({wotrart.SETTING: str(chosen)}))
                with patch.object(wotrart, "_FOUND", {}), patch.object(launch, "find_game_dir", return_value=None), \
                        patch.object(wotrart, "_gog_folders", return_value=[str(gog)] if fallback else []), \
                        patch.object(viewer.filedialog, "askdirectory", return_value=str(chosen)), \
                        patch.object(viewer.messagebox, "showinfo"), patch.object(v, "_start") as start:
                    self.assertEqual(ravager.find_dir(), str(gog) if fallback else None)
                    chosen.mkdir()
                    install(chosen)
                    v.choose_wotr()
                    v.start_ravager()
                    start.assert_called_once_with(str(chosen), "Play Wake of the Ravager")
                    self.assertIn(str(chosen), v.wotr_status.get())

    def test_ravager_folder_validation_stays_local(self):
        """Automatic GOG discovery must not validate an empty directory chosen in Options."""
        from pathlib import Path
        from unittest.mock import patch

        from dsloader import ravager, wotrart
        from test_core import build_gff

        def install(folder):
            folder.mkdir(parents=True)
            number, name = wotrart.HEAL_SPIN
            (folder / "RESOURCE.GFF").write_bytes(build_gff({("SPIN", number): name + b"  Cures..."}))
            with (folder / "DSUN.EXE").open("wb") as exe:
                exe.truncate(ravager.WOTR_SIZE)

        root = Path(launch.SETTINGS).parent
        custom, gog, empty = root / "custom", root / "gog", root / "empty"
        install(custom / "game")
        install(gog)
        empty.mkdir()
        v = self.viewer
        with patch.object(wotrart, "_FOUND", {}), patch.object(launch, "find_game_dir", return_value=None), \
                patch.object(wotrart, "_gog_folders", return_value=[str(gog)]), \
                patch.object(viewer.filedialog, "askdirectory", side_effect=[str(custom), str(empty)]), \
                patch.object(viewer.messagebox, "showerror") as error:
            v.choose_wotr()
            error.assert_not_called()
            self.assertEqual(ravager.find_dir(), str(custom / "game"))
            previous = self.saved()[wotrart.SETTING]
            v.choose_wotr()
            self.assertEqual(self.saved()[wotrart.SETTING], previous)
            error.assert_called_once()
            self.assertEqual(ravager.find_dir(), str(custom / "game"))

    def test_picture_retry_in_single_window(self):
        """A failed save must keep the retry message even when Single forces a plain picture."""
        from unittest.mock import patch

        v = self.viewer
        v.window_choice.set("Single (320x240)")
        v._window_chosen()
        v.picture.set("scanlines")
        v._picture_chosen()
        self.assertEqual(self.saved()["picture"], "scanlines")

        v.picture.set("sharp")
        with patch.object(launch, "change_settings", side_effect=PermissionError("locked")):
            v._picture_chosen()
        self.assertIn("could not be saved", v.status.get())
        self.assertEqual(self.saved()["picture"], "scanlines")

        v._picture_chosen()
        self.assertEqual(self.saved()["picture"], "sharp")
        self.assertIn("always plain", v.status.get())
        self.assertIn("scaler=none", launch.display_lines(self.saved()))
        v.window_choice.set("Full screen")
        v._window_chosen()
        self.assertIn("output=openglnb", launch.display_lines(self.saved()))

    def test_picture_and_music_device(self):
        """The picture and the music device (Picture and music): each saved as it is chosen, in
        settings.json as launch.display_lines and midiout.conf_lines read them; a music device
        typed that is none is not kept; and stored values the Loader doesn't know are shown, and
        used, as the defaults."""
        v = self.viewer
        self.assertEqual((v.picture.get(), v._midi_value()), ("plain", "default"))
        self.assertIsNone(v.midi_names)  # (not read here, setUp: a field to type in)
        v.picture.set("scanlines")
        v._picture_chosen()
        self.assertEqual(self.saved()["picture"], "scanlines")
        self.assertIn("scaler=scan3x", launch.display_lines(self.saved()))
        self.assertIn("next start", v.status.get())
        v.window_choice.set("Single (320x240)")
        v._window_chosen()
        self.assertIn("plain in a Single window", v.status.get())
        self.assertEqual(self.saved()["picture"], "scanlines")  # (kept for a larger window)
        self.assertIn("scaler=none", launch.display_lines(self.saved()))
        v.picture.set("sharp")
        v._picture_chosen()
        self.assertIn("always plain", v.status.get())
        v.window_choice.set("Full screen")
        v._window_chosen()
        self.assertEqual(launch.display_lines(self.saved()), ["[sdl]", "output=openglnb", ""])
        for typed, stored in (("3", 3), ("128:0", "128:0"), ("", "default"), (" 1 ", 1)):
            v.midi_device.set(typed)
            v._midi_chosen()
            self.assertEqual(self.saved()["midi_device"], stored, typed)
            self.assertEqual(launch.midiout.setting(self.saved()), stored)
        v.midi_device.set("the loud one")
        v._midi_chosen()
        self.assertEqual(self.saved()["midi_device"], 1)
        self.assertEqual(v.midi_device.get(), "1")  # (back to the one remembered)
        self.assertIn("a number", v.status.get())
        v.midi_device.set("nonsense")  # (still in the field as another switch is changed: not saved)
        v.monster_info.set(False)
        v._options_changed()
        self.assertEqual(self.saved()["midi_device"], 1)

    def test_music_device_not_saved_says_so(self):
        """A music device that couldn't be saved (settings.json held) keeps the line that says so and
        how to retry, as the picture does, and the file keeps the old device; tried again, it is saved (#801)."""
        v = self.viewer
        v.midi_device.set("1")
        v._midi_chosen()
        self.assertEqual(self.saved()["midi_device"], 1)
        real = launch.change_settings

        def locked(settings):
            raise PermissionError("locked")
        launch.change_settings = locked
        try:
            v.midi_device.set("2")
            v._midi_chosen()
        finally:
            launch.change_settings = real
        self.assertIn("could not be saved", v.status.get())
        self.assertNotIn("next start", v.status.get())
        self.assertEqual(self.saved()["midi_device"], 1)
        v._midi_chosen()  # (the box still shows 2: tried again, saved)
        self.assertEqual(self.saved()["midi_device"], 2)
        self.assertIn("next start", v.status.get())

    def test_window_choice_kept_when_settings_held_as_chosen(self):
        """A Game window line picked while settings.json was held for a moment (its plain read
        empty, so the next start's engine read as Dark Sun Recompiled's, whose 16:9 list has no
        Double) is the line picked, never Full screen (#805)."""
        v = self.viewer
        found = launch.recompiled_program
        self.addCleanup(lambda: setattr(launch, "recompiled_program", found))
        launch.recompiled_program = lambda settings=None: "/somewhere/dsun"
        v._save_settings({"engine": "gog", "window_scale": 3, "fullscreen": False})
        v._refresh_window_choices()
        self.assertIn("Double (640x480)", v.window_box.cget("values"))
        real = launch.load_settings

        def held(strict=False, tries=launch.SETTINGS_TRIES):  # (a plain read given up: {})
            return real(strict=True, tries=tries) if strict else {}
        launch.load_settings = held
        try:
            v.window_choice.set("Double (640x480)")
            v._window_chosen()
        finally:
            launch.load_settings = real
        settings = self.saved()
        self.assertEqual((settings["window_scale"], settings["fullscreen"], settings["engine"]), (2, False, "gog"))
        self.assertIn("Double (640x480)", v.status.get())

    def test_restore_defaults_says_when_not_saved(self):
        """Restore defaults saves the switches and the game's speed in one write, and says it did
        only when that write went in; else the line says so and how to retry, and the file keeps
        what it had (#806)."""
        v = self.viewer
        asked = viewer.messagebox.askyesno
        self.addCleanup(lambda: setattr(viewer.messagebox, "askyesno", asked))
        viewer.messagebox.askyesno = lambda *a, **k: True
        real = launch.change_settings
        self.addCleanup(lambda: setattr(launch, "change_settings", real))
        for fail in ((), (0,), (1,), (0, 1)):
            with self.subTest(failed_writes=fail):
                v.autosave.set(False)
                v._options_changed()
                v.game_speed.set("20000")
                v._speed_chosen()
                self.assertEqual((self.saved()["autosave"], self.saved()["cycles"]), (False, 20000))
                writes = [0]

                def save(settings):
                    n, writes[0] = writes[0], writes[0] + 1
                    if n in fail:
                        raise PermissionError("locked")
                    real(settings)
                launch.change_settings = save
                try:
                    v.restore_defaults()
                finally:
                    launch.change_settings = real
                settings = self.saved()
                if 0 in fail:  # (the one write of the defaults: nothing of them saved, and said)
                    self.assertEqual((settings["autosave"], settings["cycles"]), (False, 20000))
                    self.assertIn("could not be saved", v.status.get())
                    self.assertIn("Restore defaults", v.status.get())
                    self.assertNotIn("set back to their defaults", v.status.get())
                else:
                    self.assertEqual((settings["autosave"], settings["cycles"]),
                                     (True, launch.SWITCH_DEFAULTS["cycles"]))
                    self.assertIn("set back to their defaults", v.status.get())

    def test_wotr_folder_chosen_is_checked_alone(self):
        """Choose its folder... checks the folder chosen (and the folders in it), never the
        installations the Loader finds elsewhere: an empty folder is refused, and the one remembered
        kept, while GOG's usual places hold the game (#808). A folder with the sequel's pictures but
        no DSUN.EXE the Loader can start is said as such."""
        from unittest import mock
        from dsloader import ravager, wotrart
        v = self.viewer
        d = os.path.dirname(launch.SETTINGS)
        mine, gog, empty, art_only = (os.path.join(d, n) for n in ("mine", "gog", "empty", "art"))
        for folder in (mine, gog, empty, os.path.join(art_only, "DATA")):
            os.makedirs(folder)
        for folder in (mine, gog, os.path.join(art_only, "DATA")):
            open(os.path.join(folder, "RESOURCE.GFF"), "wb").close()
        for folder in (mine, gog):
            open(os.path.join(folder, "DSUN.EXE"), "wb").close()
        self.addCleanup(wotrart._FOUND.clear)
        wotrart._FOUND.clear()
        errors = []
        with mock.patch.object(wotrart, "is_wotr_resources", lambda path: True), \
                mock.patch.object(ravager, "is_wotr_dir", lambda folder, *_: folder in (mine, gog)), \
                mock.patch.object(wotrart, "_gog_folders", lambda: iter([gog])), \
                mock.patch.object(viewer.messagebox, "showerror", lambda title, text, **k: errors.append(text)):
            v._save_settings({wotrart.SETTING: mine})
            with mock.patch.object(viewer.filedialog, "askdirectory", lambda **k: empty):
                v.choose_wotr()
            self.assertEqual(len(errors), 1)
            self.assertIn("RESOURCE.GFF", errors[0])
            self.assertEqual(self.saved()[wotrart.SETTING], mine)
            wotrart._FOUND.clear()
            self.assertEqual(ravager.find_dir(), mine)
            with mock.patch.object(viewer.filedialog, "askdirectory", lambda **k: art_only):
                v.choose_wotr()  # (its pictures in a folder inside it: taken, but no game to start)
            self.assertEqual(len(errors), 1)
            self.assertEqual(self.saved()[wotrart.SETTING], art_only)
            wotrart._FOUND.clear()
            self.assertNotIn("starts it", v.wotr_status.get())
            self.assertIn("can't start", v.wotr_status.get())
            with mock.patch.object(viewer.filedialog, "askdirectory", lambda **k: mine):
                v.choose_wotr()
            self.assertEqual(self.saved()[wotrart.SETTING], mine)
            self.assertIn("starts it", v.wotr_status.get())

    def test_picture_and_music_device_as_stored(self):
        """A window opened on stored choices shows them; on ones it doesn't know, the defaults,
        and leaves the file as it is until something is chosen. With Windows' device names read,
        the music device is a list of them."""
        def window(settings, names=None):
            with open(launch.SETTINGS, "w") as f:
                json.dump(settings, f)
            real = viewer.midiout.devices
            viewer.midiout.devices = lambda: names
            try:
                root = tk.Toplevel(self.root)
                self.addCleanup(root.destroy)
                return viewer.Viewer(root, Layout.load(LAYOUT), lambda: (_ for _ in ()).throw(OSError("no game")))
            finally:
                viewer.midiout.devices = real
        v = window({"picture": "tv", "midi_device": "128:0"})
        self.assertEqual((v.picture.get(), v.midi_device.get(), v._midi_value()), ("tv", "128:0", "128:0"))
        v = window({"picture": "hologram", "midi_device": "the loud one"})
        self.assertEqual((v.picture.get(), v.midi_device.get(), v._midi_value()), ("plain", "", "default"))
        v.monster_info.set(False)
        v._options_changed()
        self.assertEqual((self.saved()["picture"], self.saved()["midi_device"]), ("hologram", "the loud one"))
        self.assertEqual(launch.effective_switches(self.saved())["picture"], "plain")
        names = ["Microsoft GS Wavetable Synth", "A soundfont synth"]
        v = window({"midi_device": 1}, names)
        self.assertEqual(v.midi_device.get(), "1: A soundfont synth")
        self.assertEqual(list(v.midi_box.cget("values")), ["Windows' default", "0: Microsoft GS Wavetable Synth",
                                                           "1: A soundfont synth"])
        v.midi_device.set("0: Microsoft GS Wavetable Synth")
        v._midi_chosen()
        self.assertEqual(self.saved()["midi_device"], 0)
        v = window({"midi_device": 4}, names)  # (a device that isn't there now)
        self.assertEqual(v.midi_device.get(), "4: (no such device now: no music)")
        self.assertEqual(v._midi_value(), 4)
        asked = viewer.messagebox.askyesno
        viewer.messagebox.askyesno = lambda *a, **k: True
        try:
            v.restore_defaults()
        finally:
            viewer.messagebox.askyesno = asked
        self.assertEqual((v.midi_device.get(), self.saved()["midi_device"], self.saved()["picture"]),
                         ("Windows' default", "default", "plain"))

    def test_help_opens_the_manual(self):
        """Help, at the top of the window, opens the manual's start page (manual/index.html, beside
        the Loader) in the browser as a file URL; where no browser opens it, the status line says
        where it is."""
        def buttons(widget):
            for child in widget.winfo_children():
                if isinstance(child, viewer.ttk.Button):
                    yield child
                yield from buttons(child)
        help_ = [b for b in buttons(self.root) if b.cget("text") == "Help"]
        self.assertEqual(len(help_), 1)
        self.assertTrue(os.path.isfile(viewer.HELP_PAGE), viewer.HELP_PAGE)
        opened = []
        real = viewer.webbrowser.open
        self.addCleanup(lambda: setattr(viewer.webbrowser, "open", real))
        viewer.webbrowser.open = lambda url: opened.append(url) or True
        help_[0].invoke()
        self.assertEqual(len(opened), 1)
        self.assertTrue(opened[0].startswith("file:") and opened[0].endswith("/manual/index.html"), opened)
        self.assertIn("index.html", self.viewer.status.get())  # (said even when it opened)
        viewer.webbrowser.open = lambda url: False
        self.viewer.open_guide()
        self.assertIn(os.path.join("manual", "index.html"), self.viewer.status.get())

    def test_marks_are_the_loader_pages(self):
        """[Now] or [Next start] before each option, as the Loader page's Takes effect has it (#1974)."""
        from test_optionstable import cells
        with open(os.path.join(viewer.manual.HERE, "LOADER.md"), encoding="utf-8") as f:
            page = f.read().split("\n## The Options tab at a glance\n", 1)[1].split("\n### Settings", 1)[0]
        waits = {}
        for row in page.splitlines():
            if row.startswith("| ") and not row.startswith("| Loader label |") and "(a button)" not in row:
                label, _default, when = cells(row)[:3]
                waits[label] = when.startswith(("next start", "first visit"))

        def every(widget):
            for child in widget.winfo_children():
                yield child
                yield from every(child)
        marked = 0
        for part in self.viewer.sections.values():
            for control in every(part.body):
                if control.winfo_class() not in ("TCheckbutton", "TRadiobutton", "TLabel"):
                    continue
                text = str(control.cget("text"))
                if text.startswith("["):
                    mark, text = text[1:].split("] ", 1)
                    rows = [label for label in waits if text in label]
                    if rows:  # (the headings Game speed, Picture and Soundfont file have no row of their name)
                        self.assertEqual(mark, viewer.NEXT_START if waits[rows[0]] else viewer.NOW, text)
                        marked += 1
                elif control.winfo_class() == "TCheckbutton":
                    self.fail(f"no mark: {text}")
        self.assertGreater(marked, 35)

    def test_help_opens_at_the_part_the_player_is_in(self):
        """From the Journal, the dice log and each open section of Options; before a game runs the Dice log's tab has
        Start here beside it, so the start page (#1974)."""
        v, opened = self.viewer, []
        self.root.deiconify()
        self.root.geometry("1100x800+0+0")

        def at(tab):
            v.tabs.select(next(t for t in v.tabs.tabs() if v.tabs.tab(t, "text") == tab))
            for _ in range(6):
                self.root.update()
            with unittest.mock.patch.object(viewer.webbrowser, "open", lambda url: opened.append(url) or True):
                v.open_guide()
            return opened[-1].rsplit("/", 1)[1]
        self.assertEqual(at("Dice log"), "index.html")
        with unittest.mock.patch.object(v, "guest", object()):
            self.assertEqual(at("Dice log"), "help-dice.html")
        self.assertEqual(at("Journal"), "help-journal.html")
        for part in v.sections.values():
            part.set_open(False)
        self.assertEqual(at("Options"), "help-options.html")
        self.assertEqual(set(v.sections) - set(viewer.manual.HELP), set())
        for key, part in v.sections.items():
            part.toggle()
            self.assertEqual(at("Options"), f"help-{key}.html")
            part.toggle()
        v.sections["in_game"].toggle()
        v.sections["developer"].toggle()  # (opened last, below the view: the one in view)
        v.options_area.canvas.yview_moveto(0)
        self.assertEqual(at("Options"), "help-in_game.html")

    def _ravager_button(self, found):
        """Play Wake of the Ravager pressed with ravager.find_dir answering FOUND: what launch.launch
        was given and the message boxes shown."""
        from dsloader import ravager
        started, shown = [], []

        class Running:
            args, pid, returncode = ["DOSBox.exe"], 1, None

            def poll(self):
                return None
        for module, name, stand_in in (
                (ravager, "find_dir", lambda sl_dir=None, given=None: found),
                (launch, "launch", lambda game_dir, *_: started.append(game_dir) or (Running(), None)),
                (launch, "LEFT_OUT", []),  # (no copies made by the stand-in: no left-out warning box)
                (viewer.messagebox, "showinfo", lambda *a, **k: shown.append(a)),
                (viewer.messagebox, "showerror", lambda *a, **k: shown.append(a))):
            real = getattr(module, name)
            self.addCleanup(setattr, module, name, real)
            setattr(module, name, stand_in)
        def every(widget):
            for child in widget.winfo_children():
                yield child
                yield from every(child)
        buttons = [b for b in every(self.root)
                   if isinstance(b, viewer.ttk.Button) and b.cget("text") == "Play Wake of the Ravager"]
        self.assertEqual(len(buttons), 1)
        self.assertFalse(buttons[0].instate(["disabled"]))
        buttons[0].invoke()
        return started, shown, buttons[0]

    def test_top_row_wraps_when_narrow(self):
        """The right-hand group of the top row (Game window, Text size, Freeze report...) goes under
        the start buttons, whole, exactly when the row is too narrow for both groups, and is beside
        them otherwise. (Measured, not by fixed widths: the fonts, and the widest window the
        screen allows, differ from one computer to another.)"""
        row, starts, top = self.viewer.top_row
        self.root.deiconify()
        need = None
        for width in (1080, 2400):
            self.root.geometry(f"{width}x700")
            self.root.update()
            self.viewer._wrap_top()
            self.root.update()
            need = starts.winfo_reqwidth() + top.winfo_reqwidth()
            wrapped = need > row.winfo_width() - 12
            self.assertEqual(int(top.grid_info()["row"]), 1 if wrapped else 0, (width, row.winfo_width(), need))
            self.assertLessEqual(top.winfo_reqwidth(), row.winfo_width(), width)
        # (so narrow that it must wrap, wherever it runs: below the Loader's least width)
        # (wide again at the end: a main window destroyed after it shrank away from under the mouse leaves Tk a pointer to
        # it, and the next Tk() of the same process crashed in update(), test_theme's. The Loader has one main window.)
        self.addCleanup(lambda: (self.root.geometry("2400x700"), self.root.update()))
        self.root.minsize(1, 1)
        self.root.geometry(f"{need // 2}x700")
        self.root.update()
        self.viewer._wrap_top()
        self.assertEqual(int(top.grid_info()["row"]), 1)

    def test_ravager_button_not_found(self):
        """Without the sequel found, the button asks for its folder and starts nothing until it has one; with
        another version of it than the Loader can start, it says so."""
        with unittest.mock.patch.object(viewer.bothgames, "find", return_value=None), \
                unittest.mock.patch.object(viewer.bothgames, "ask", return_value=False) as asked:
            started, shown, _ = self._ravager_button(None)
        asked.assert_called_once_with(viewer.bothgames.WOTR, self.root)
        self.assertEqual((started, shown), ([], []))
        with unittest.mock.patch.object(viewer.bothgames, "find", return_value="/disc/RAVAGER"):
            started, shown, _ = self._ravager_button(None)
        self.assertEqual(started, [])
        self.assertEqual(len(shown), 1)
        self.assertIn("Choose its folder...", shown[0][1])
        self.assertIsNone(self.viewer.dosbox)

    def test_ravager_button_starts_the_sequel(self):
        """Found, the button starts the game in the sequel's folder (launch._launch runs it as Wake of
        the Ravager), says what isn't ported yet, and both start buttons wait for the game to close."""
        folder = os.path.join(os.sep, "games", "Dark Sun 2")
        started, shown, button = self._ravager_button(folder)
        self.assertEqual((started, shown), ([folder], []))
        self.assertEqual(self.viewer._game_dir, folder)
        self.assertIn(launch.RAVAGER_NO_LOG[1:], self.viewer.dice_text.get("1.0", "end"))
        self.assertTrue(button.instate(["disabled"]))
        self.assertTrue(self.viewer.start_button.instate(["disabled"]))


    def test_take_the_party_across(self):
        """Take the party to Wake of the Ravager (Options, Wake of the Ravager): the save picked, asked,
        ravtransfer.transfer run with the folders, its report shown in a window of its own; nothing run
        without the sequel's folder or when the player says no. A roster character of a member's name
        is named and asked about: Yes replaces it, No puts the party in free places, Cancel stops."""
        from unittest import mock
        from dsloader import ravager, ravtransfer, wotrart
        mod = viewer
        calls, told, asked, same, lost = [], [], [], [], []
        patches = [mock.patch.object(launch, "find_game_dir", lambda *_: "/sl"),
                   mock.patch.object(wotrart, "find_resources", lambda sl, given=None: "/wotr/RESOURCE.GFF"),
                   mock.patch.object(ravager, "is_wotr_dir", lambda folder, *_: folder == "/wotr"),
                   mock.patch.object(mod.filedialog, "askopenfilename", lambda **kw: "/sl/SAVE03.SAV"),
                   mock.patch.object(mod.messagebox, "showinfo", lambda *a, **kw: told.append(a)),
                   mock.patch.object(mod.messagebox, "showerror", lambda *a, **kw: told.append(a)),
                   mock.patch.object(ravtransfer, "same_named_in", lambda save, folder: list(same)),
                   mock.patch.object(ravtransfer, "without_items", lambda wotr, sl, dos: list(lost)),
                   mock.patch.object(ravtransfer, "transfer",
                                     lambda *a, **kw: calls.append((a, kw)) or "Lex: place 4 of the roster\n")]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        args = ("/sl/SAVE03.SAV", "/wotr", "/sl", launch.DOS_DIR)
        with mock.patch.object(mod.messagebox, "askyesno", lambda *a, **kw: False):
            self.viewer.take_party_to_wotr()
        self.assertEqual(calls, [])  # (said no)
        with mock.patch.object(mod.messagebox, "askyesno", lambda *a, **kw: True):
            self.viewer.take_party_to_wotr()
        self.assertEqual(calls, [(args, {"replace": False, "agreed": [], "without": False})])
        texts = [w for w in self.root.winfo_children() if isinstance(w, tk.Toplevel)]
        self.assertTrue(any("Lex: place 4" in c.get("1.0", "end") for t in texts for c in t.winfo_children()
                            if isinstance(c, tk.Text)))
        same.append(("Jenna", 7))  # (a character of a member's name in the roster)
        for answer, want in ((True, {"replace": True}), (False, {"replace": False}), (None, None)):
            calls.clear()
            with mock.patch.object(mod.messagebox, "askyesnocancel",
                                   lambda *a, **kw: asked.append(a[1]) or answer):
                self.viewer.take_party_to_wotr()
            self.assertEqual(calls, [] if want is None else [(args, {**want, "agreed": same, "without": False})])
            self.assertIn("names:\n  Jenna\n", asked[-1])
        same.clear()
        lost.append("Jenna")  # (the file of an earlier transfer's items is gone: asked first)
        for answers, want in (([False], []), ([True, False], []),
                              ([True, True], [(args, {"replace": False, "agreed": [], "without": True})])):
            calls.clear()
            with mock.patch.object(mod.messagebox, "askyesno", lambda *a, **kw: asked.append(a[1]) or answers.pop(0)):
                self.viewer.take_party_to_wotr()
            self.assertEqual((calls, answers), (want, []))
        self.assertTrue(any("RAVITEMS.GFF. These characters and saves need it: Jenna." in text for text in asked))
        lost.clear()
        with mock.patch.object(ravtransfer, "same_named_in", side_effect=OSError(2, "No such file")):
            calls.clear()
            self.viewer.take_party_to_wotr()
        self.assertEqual(calls, [])
        self.assertIn("the roster wasn't changed", told[-1][1])
        with mock.patch.object(ravager, "is_wotr_dir", lambda folder, *_: False):
            self.viewer.take_party_to_wotr()
        self.assertEqual(calls, [])
        self.assertIn("hasn't found Wake of the Ravager", told[-1][1])

    def test_take_the_party_across_alone(self):
        """`dsloader transfer` (Dark Sun Recompiled's picker's party transfer with the mod): the same
        questions and ravtransfer.transfer, with the folders given or the Loader's own, and no window of
        the Loader's; True once the report is closed, False when nothing was taken across, and the
        command's status 0 either way (Recompiled's picker takes another for a Loader that couldn't start)."""
        from unittest import mock
        from dsloader import __main__ as cli, ravager, ravtransfer, wotrart
        mod = viewer
        calls, told = [], []
        patches = [mock.patch.object(launch, "find_game_dir", lambda *_: "/sl"),
                   mock.patch.object(wotrart, "find_resources", lambda sl, given=None: "/wotr/RESOURCE.GFF"),
                   mock.patch.object(ravager, "is_wotr_dir", lambda folder, *_: folder in ("/wotr", "/rav")),
                   mock.patch.object(mod.filedialog, "askopenfilename", lambda **kw: "/sl/SAVE03.SAV"),
                   mock.patch.object(mod.messagebox, "showinfo", lambda *a, **kw: told.append(a)),
                   mock.patch.object(mod.messagebox, "askyesno", lambda *a, **kw: True),
                   mock.patch.object(ravtransfer, "same_named_in", lambda save, folder: []),
                   mock.patch.object(ravtransfer, "without_items", lambda wotr, sl, dos: []),
                   mock.patch.object(ravtransfer, "transfer",
                                     lambda *a, **kw: calls.append(a) or "Lex: place 4 of the roster\n")]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        real_tk = tk.Tk

        def closing_tk():  # (the report closed as soon as it is up, not the small windows that say what goes on before it)
            root = real_tk()

            def close():
                if any(isinstance(part, tk.Text) for window in root.winfo_children() for part in window.winfo_children()):
                    root.destroy()
                else:
                    root.after(50, close)
            root.after(50, close)
            return root
        with mock.patch.object(mod.tk, "Tk", closing_tk):
            self.assertEqual(cli.main(["transfer"]), 0)
            self.assertEqual(calls[-1], ("/sl/SAVE03.SAV", "/wotr", "/sl", launch.DOS_DIR))
            self.assertTrue(mod.take_party_alone("/sl2", "/rav"))
            self.assertEqual(calls[-1], ("/sl/SAVE03.SAV", "/rav", "/sl2", launch.DOS_DIR))
            with mock.patch.object(mod.messagebox, "askyesno", lambda *a, **kw: False):
                self.assertFalse(mod.take_party_alone(None, None))  # (said no)
                self.assertEqual(cli.main(["transfer"]), 0)
            self.assertEqual(len(calls), 2)  # (nothing taken across after a no)
            with mock.patch.object(launch, "find_game_dir", lambda *_: None):
                self.assertFalse(mod.take_party_alone(None, None))
            self.assertIn("hasn't found Shattered Lands", told[-1][1])


@unittest.skipIf(viewer is None, "needs tkinter")
class RememberedTests(unittest.TestCase):
    """The Loader closed and opened again (both games' window): the dice tab's "Readable layout" box
    (settings.json's dice_layout) and which of the Options tab's sections are open (options_open) are as they
    were left."""

    # an attack as the dice log writes it: the roll, what its THAC0 was made of, the damage, the hit points
    ATTACK = ["Mira attacks Draxan with Bone Long Sword (1d8): d20 = 15, needs 10+ (55%), hits AC -1, target AC 4 -> HIT",
              "    THAC0 14 = 14",
              "  Mira hits Draxan for 6: 1d8 = [6]",
              "  Draxan now 16/22 HP (-6)"]

    def setUp(self):
        from unittest import mock
        d = tempfile.mkdtemp()
        self.addCleanup(lambda: __import__("shutil").rmtree(d, ignore_errors=True))
        self.addCleanup(viewer.dosboxx._USABLE.clear)
        # (as OptionsTests': the settings in a folder of the test's own, no game folder found, no list of music
        # devices and no DOSBox-X of the Loader's own)
        for owner, name, value in ((launch, "SETTINGS", os.path.join(d, "settings.json")),
                                   (launch, "find_game_dir", lambda *given: None),
                                   (viewer.midiout, "devices", lambda: None),
                                   (viewer.dosboxx, "BUNDLED_DIR", os.path.join(d, "mod-dosbox-x"))):
            patcher = mock.patch.object(owner, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.root = None
        self.addCleanup(self.close)

    def close(self):
        if self.root is not None:
            self.root.destroy()
            self.root = None

    def open(self):
        """The Loader's window opened, the one before it closed first: it reads settings.json as it stands."""
        self.close()
        try:
            self.root = tk.Tk()
        except tk.TclError:
            self.skipTest("needs a display")
        self.root.withdraw()

        def no_game():
            raise OSError("no game in a test")
        v = viewer.Viewer(self.root, Layout.load(LAYOUT), no_game)
        self.root.update_idletasks()
        return v

    def saved(self):
        with open(launch.SETTINGS) as f:
            return json.load(f)

    def box(self, text):
        """The window's tick box labelled TEXT."""
        def widgets(w):
            yield w
            for child in w.winfo_children():
                yield from widgets(child)
        found = [w for w in widgets(self.root) if w.winfo_class() == "TCheckbutton" and w.cget("text") == text]
        self.assertEqual(len(found), 1, text)
        return found[0]

    def shown(self, v):
        """The Options tab's sections whose parts are on the window (the rest show their headings alone)."""
        return [key for key, part in v.sections.items() if part.body.winfo_manager()]

    def arrows(self, v):
        """Each section's heading's arrow, as its button shows it: open or closed."""
        return {key: part.header.cget("text")[0] for key, part in v.sections.items()}

    def test_the_dice_logs_layout(self):
        """The dice tab's "Readable layout" box comes ticked: an attack is one row, its outcome first. Unticked,
        the log shows its own lines again and the choice is saved; the next window opens with the box unticked
        and shows them so; ticked there, the rows are back, and the window after that has it ticked."""
        own = "\n".join(self.ATTACK) + "\n"
        v = self.open()
        box = self.box("Readable layout")
        self.assertTrue(box.instate(["selected"]))
        v._append_dice(self.ATTACK)
        readable = v.dice_text.get("1.0", "end-1c")
        self.assertIn("Mira hits Draxan for 6", readable.splitlines()[0])  # (the outcome, then the roll and the HP)
        self.assertIn("16/22", readable.splitlines()[0])
        self.assertNotIn("Mira attacks Draxan", readable)
        box.invoke()
        self.assertEqual(v.dice_text.get("1.0", "end-1c"), own)
        self.assertEqual(self.saved()["dice_layout"], "classic")
        v = self.open()
        box = self.box("Readable layout")
        self.assertFalse(box.instate(["selected"]))
        v._append_dice(self.ATTACK)
        self.assertEqual(v.dice_text.get("1.0", "end-1c"), own)
        box.invoke()
        self.assertEqual(v.dice_text.get("1.0", "end-1c"), readable)
        self.assertEqual(self.saved()["dice_layout"], "readable")
        v = self.open()
        self.assertTrue(self.box("Readable layout").instate(["selected"]))
        v._append_dice(self.ATTACK)
        self.assertEqual(v.dice_text.get("1.0", "end-1c"), readable)

    def test_the_options_tabs_open_sections(self):
        """The Options tab's sections come closed, headings alone. Two opened (their headings pressed) show
        their parts and are saved; the next window has those two open and the rest closed; one closed there is
        closed in the window after."""
        closed, opened = viewer.theme.Section.CLOSED, viewer.theme.Section.OPEN
        v = self.open()
        self.assertEqual(self.shown(v), [])
        self.assertGreater(len(v.sections), 2)
        self.assertEqual(set(self.arrows(v).values()), {closed})
        v.sections["rules"].header.invoke()
        v.sections["saves"].header.invoke()
        self.assertEqual(self.shown(v), ["rules", "saves"])
        self.assertEqual(self.saved()["options_open"], ["rules", "saves"])
        v = self.open()
        self.assertEqual(self.shown(v), ["rules", "saves"])
        self.assertEqual(self.arrows(v), {key: opened if key in ("rules", "saves") else closed for key in v.sections})
        v.sections["rules"].header.invoke()
        self.assertEqual(self.shown(v), ["saves"])
        self.assertEqual(self.saved()["options_open"], ["saves"])
        v = self.open()
        self.assertEqual(self.shown(v), ["saves"])
        self.assertEqual(self.arrows(v)["rules"], closed)

    def test_open_sections_saved_by_another_version(self):
        """A list naming a section this Loader has no more opens the ones it has; anything but a list (a file
        changed by hand) opens none, and the window still comes up."""
        launch.save_settings({"options_open": ["saves", "a section since gone"]})
        self.assertEqual(self.shown(self.open()), ["saves"])
        launch.save_settings({"options_open": "picture"})
        self.assertEqual(self.shown(self.open()), [])

    def test_merged_sections_open_the_one_they_went_into(self):
        """Game speed and Picture and music went into DOSBox (key "engine"), More character customization into
        Rules and characters (key "rules"): one remembered open opens the section it is in now."""
        launch.save_settings({"options_open": ["picture", "custom"]})
        self.assertEqual(sorted(self.shown(self.open())), ["engine", "rules"])


if __name__ == "__main__":
    unittest.main()
