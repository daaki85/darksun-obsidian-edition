"""--ravager given an empty folder starts nothing, in launch and play (Codex's #832); the sequel's window layout
leaves a field with no offset out, takes a base's record from its field, and a reload that can't be made the
sequel's keeps the working layout (#835)."""

import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dsloader import __main__ as cli, launch, ravager, ravlog, unblock  # noqa: E402
from dsloader.layout import Layout  # noqa: E402

LAYOUT = Path(__file__).resolve().parents[1] / "layouts" / "shattered_lands.json"

try:
    import tkinter  # noqa: F401
except ImportError:
    viewer = None
else:
    from dsloader import viewer


class EmptyRavagerFolderTests(unittest.TestCase):
    def test_empty_folder_starts_nothing(self):
        for argv in (["launch", "--ravager", ""], ["launch", "--ravager="], ["play", "--ravager", " "],
                     ["play", "--ravager="]):
            with self.subTest(argv=argv), mock.patch.object(unblock, "unblock"), \
                    mock.patch.object(launch, "load_settings", return_value={"game_dir": "sl"}), \
                    mock.patch.object(launch, "find_game_dir", return_value="sl"), \
                    mock.patch.object(ravager, "find_dir", return_value=None), \
                    mock.patch.object(cli, "_remember"), \
                    mock.patch.object(launch, "launch", side_effect=launch.LaunchError("unexpected")) as start, \
                    redirect_stderr(io.StringIO()) as err, redirect_stdout(io.StringIO()) as out:
                if argv[0] == "play":
                    with mock.patch("tkinter.Tk", side_effect=RuntimeError("no window")):
                        status = cli.main(argv)
                else:
                    status = cli.main(argv)
                start.assert_not_called()
                self.assertNotEqual(status, 0)
                self.assertIn("empty folder", err.getvalue() + out.getvalue())


class WindowLayoutTests(unittest.TestCase):
    def raw(self, *extra):
        raw = json.loads(LAYOUT.read_text(encoding="utf-8"))
        raw["fields"] = raw["fields"] + list(extra)
        return raw

    def labels(self, raw):
        return {f["label"]: f for f in ravlog.window_layout(raw)["fields"]}

    def test_a_field_with_no_offset_is_left_out(self):
        for field in ({"label": "Unknown", "record": "creature", "offset": None}, {"label": "Unknown"}):
            with self.subTest(field=field):
                made = self.labels(self.raw(field))
                self.assertNotIn("Unknown", made)
                Layout(ravlog.window_layout(self.raw(field)))  # (and it loads)

    def test_offset_zero_stays_zero(self):
        made = self.labels(self.raw({"label": "Zero", "record": "creature", "offset": 0}))
        self.assertEqual(int(made["Zero"]["offset"], 16), 0)

    def test_a_base_takes_its_fields_record(self):
        made = self.labels(self.raw({"label": "Base AC", "record": "creature", "offset": "0x1a",
                                     "base": {"offset": "0x1a"}}))
        self.assertEqual(int(made["Base AC"]["base"]["offset"], 16), 0x12)


@unittest.skipIf(viewer is None, "needs tkinter")
class ReloadForTheSequelTests(unittest.TestCase):
    def view(self, path):
        view = viewer.Viewer.__new__(viewer.Viewer)
        view.root = None
        view.dice = ravlog.RavDiceLog.__new__(ravlog.RavDiceLog)
        sl = Layout.load(path)
        view.layout = Layout(ravlog.window_layout(sl.raw), path)
        view.layout.sequel = True
        view._sl_layout, view.ds = sl, None
        return view

    def test_reload_with_unmapped_fields_and_a_bad_base(self):
        good = {"label": "Base AC", "record": "creature", "offset": "0x1a", "base": {"offset": "0x1a"}}
        for extra in ({"label": "Unknown", "record": "creature", "offset": None}, {"label": "Unknown"}, good):
            with self.subTest(extra=extra), tempfile.TemporaryDirectory() as d:
                path = os.path.join(d, "layout.json")
                Path(path).write_text(LAYOUT.read_text(encoding="utf-8"), encoding="utf-8")
                view = self.view(path)
                raw = json.loads(Path(path).read_text(encoding="utf-8"))
                raw["fields"].append(extra)
                Path(path).write_text(json.dumps(raw), encoding="utf-8")
                with mock.patch.object(viewer.messagebox, "showerror") as error, \
                        mock.patch.object(view, "_apply_layout", create=True):
                    view.reload_layout()
                error.assert_not_called()
                self.assertTrue(getattr(view.layout, "sequel", False))
                self.assertEqual(view.layout.records["creature"].stride, ravager.CREATURE_SIZE)
                self.assertNotIn("Unknown", [f.label for f in view.layout.fields])

    def test_a_file_that_cant_be_made_the_sequels_keeps_the_working_layout(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "layout.json")
            Path(path).write_text(LAYOUT.read_text(encoding="utf-8"), encoding="utf-8")
            view = self.view(path)
            working = view.layout
            raw = json.loads(Path(path).read_text(encoding="utf-8"))
            raw["fields"].append({"label": "Odd", "record": "creature", "offset": "0x1a", "base": {"offset": "zz"}})
            Path(path).write_text(json.dumps(raw), encoding="utf-8")
            with mock.patch.object(viewer.messagebox, "showerror") as error, \
                    mock.patch.object(view, "_apply_layout", create=True) as apply:
                view.reload_layout()
            error.assert_called_once()
            apply.assert_not_called()
            self.assertIs(view.layout, working)


if __name__ == "__main__":
    unittest.main()
