"""Codex's #1284: a layout with a text length that is no number ("8") or a negative one was accepted by Reload
layout, replacing the working one; the next read of a character then raised, or cut the name from the wrong end.
Now values.type_size refuses it (ValueError) and Layout checks the name's as well as the fields', so
reload_layout keeps the working layout and says why. Both games: the sequel's layout is made from the same file."""
import copy
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from dsloader import ravlog, values
from dsloader.layout import Layout
try:
    from dsloader import viewer
except ImportError:  # no tkinter
    viewer = None

LAYOUT = Path(__file__).parent.parent / "layouts" / "shattered_lands.json"
BAD = ("8", -1, True, None, 8.0)


def with_bad_length(raw, where, length):
    raw = copy.deepcopy(raw)
    text = {"offset": "0x28", "type": "str", "length": length}
    if where == "name":
        raw["name"]["length"] = length
    elif where == "field":
        raw["fields"].append({"label": "Code", "record": "creature", **text})
    else:
        raw["fields"].append({"label": "Code", "record": "creature", "offset": "0x28", "type": "str", "base": text})
    return raw


class TextLengthTests(unittest.TestCase):
    def setUp(self):
        self.raw = json.loads(LAYOUT.read_text(encoding="utf-8"))

    def test_bad_lengths_refused(self):
        for where in ("name", "field", "base"):
            for length in BAD:
                with self.subTest(where=where, length=length), self.assertRaisesRegex(ValueError, "length must be"):
                    Layout(with_bad_length(self.raw, where, length))

    def test_good_lengths_kept(self):
        self.assertEqual([values.type_size("str", n) for n in (0, 8)], [0, 8])
        self.assertEqual(values.decode(b"ABCDEFGZ", 0, "str", 8), "ABCDEFGZ")
        self.assertEqual(Layout(with_bad_length(self.raw, "name", 8)).name.size, 8)

    @unittest.skipIf(viewer is None, "needs tkinter")
    def test_reload_keeps_the_working_layout_in_both_games(self):
        for sequel in (False, True):
            for length in ("8", -1):
                with self.subTest(sequel=sequel, length=length), tempfile.TemporaryDirectory() as d:
                    path = os.path.join(d, "layout.json")
                    Path(path).write_text(json.dumps(with_bad_length(self.raw, "name", length)), encoding="utf-8")
                    view = viewer.Viewer.__new__(viewer.Viewer)
                    view.root = None
                    view.dice = ravlog.RavDiceLog.__new__(ravlog.RavDiceLog) if sequel else None
                    raw = copy.deepcopy(self.raw)
                    working = view.layout = Layout(ravlog.window_layout(raw) if sequel else raw, path)
                    with mock.patch.object(viewer.messagebox, "showerror") as error, \
                            mock.patch.object(view, "_apply_layout", create=True) as apply:
                        view.reload_layout()
                    error.assert_called_once()
                    apply.assert_not_called()
                    self.assertIs(view.layout, working)


if __name__ == "__main__":
    unittest.main()
