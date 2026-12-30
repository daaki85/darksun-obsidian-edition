"""The Loader's window at every text size and by the keyboard: no control cut off (#1972), the control Tab reaches in
view (#1971), and the two map colors greyed with the light they need (#1973)."""

import json
import unittest
from unittest import mock

import test_viewer_options as options
from test_viewer_options import launch, tk, viewer

if viewer is not None:
    from tkinter import font as tkfont
    from dsloader import theme

CONTROLS = ("TButton", "TCheckbutton", "TRadiobutton", "TLabel", "TCombobox", "TEntry")


def every(widget):
    yield widget
    for child in widget.winfo_children():
        yield from every(child)


@unittest.skipIf(viewer is None, "needs tkinter")
class LargeTextTests(unittest.TestCase):
    setUp_window = options.OptionsTests.setUp

    def setUp(self):
        self.setUp_window()
        self.addCleanup(setattr, theme, "_scale", 1.0)  # (kept for the next window of the process)
        self.root.deiconify()
        self.size(1280, 632)

    def size(self, width, height):
        self.root.minsize(1, 1)
        self.root.geometry(f"{width}x{height}+0+0")
        self.settle()

    def settle(self):
        for _ in range(6):
            self.root.update()
        self.viewer._fit_party()  # (the window's own wait for its first layout is 200 ms)
        for _ in range(6):
            self.root.update()

    def bigger(self, presses):
        for _ in range(presses):
            self.viewer.zoom(1.15)
        self.settle()

    def show(self, name):
        tabs = self.viewer.tabs
        tabs.select(next(t for t in tabs.tabs() if tabs.tab(t, "text") == name))
        self.settle()
        return self.root.nametowidget(tabs.select())

    def cut(self, inside, edge):
        """The controls in INSIDE narrower than they need or past EDGE's right side."""
        right = edge.winfo_rootx() + edge.winfo_width()
        out = []
        for w in every(inside):
            if w.winfo_class() in CONTROLS and w.winfo_ismapped():
                end = w.winfo_rootx() + w.winfo_width()
                mother = w.master.winfo_rootx() + w.master.winfo_width()
                if w.winfo_width() < w.winfo_reqwidth() - 1 or end > min(right, mother):
                    out.append((str(w), w.winfo_width(), w.winfo_reqwidth()))
        return out

    def test_no_control_cut_off_at_any_size(self):
        for width, height, presses in ((1080, 640, 0), (1320, 780, 5), (1280, 632, 7)):
            with self.subTest(width=width, presses=presses):
                self.viewer.zoom(None)
                self.size(width, height)
                self.bigger(presses)
                row = self.viewer.top_row[0]
                self.assertEqual(self.cut(row, row), [])
                for name in ("Dice log", "Journal"):
                    page = self.show(name)
                    head = self.viewer.dice_head if name == "Dice log" else self.viewer.journal_head
                    if head.short:
                        head.toggle()
                        self.settle()
                    self.assertEqual(self.cut(page, page), [], name)
                area = self.show("Options")
                for part in self.viewer.sections.values():
                    part.set_open(True)
                self.settle()
                self.assertEqual(self.cut(area.inner, area.canvas), [])

    def test_the_logs_controls_fold_where_the_window_is_low(self):
        v = self.viewer
        head, line = v.dice_head, tkfont.nametofont("TkFixedFont", root=self.root)
        self.show("Dice log")
        self.assertFalse(head.short)
        self.assertTrue(v.dice_boxes.winfo_ismapped())
        self.bigger(7)
        self.assertTrue(head.short)
        self.assertFalse(v.dice_boxes.winfo_ismapped())
        self.assertGreaterEqual(v.dice_text.winfo_height(), 3 * line.metrics("linespace"))
        v._focus_find(v.tabs)  # (Ctrl+F: its row alone)
        self.settle()
        self.assertTrue(self.root.nametowidget(v._finds[self.root.nametowidget(v.tabs.select())]).winfo_ismapped())
        self.assertFalse(v.dice_boxes.winfo_ismapped())
        head.toggle()
        head.toggle()  # (all of them, in a view of their own that scrolls to the last)
        self.settle()
        last = v.dice_boxes.winfo_children()[-1]
        head.area.see(last)
        self.settle()
        self.assertTrue(self.whole(last, head.area.canvas))
        v.zoom(None)
        self.settle()
        self.assertFalse(head.short)
        self.assertTrue(v.dice_boxes.winfo_ismapped())
        self.assertFalse(head.button.winfo_ismapped())

    @staticmethod
    def whole(widget, canvas):
        top = widget.winfo_rooty() - canvas.winfo_rooty()
        return top >= 0 and (top + widget.winfo_height() <= canvas.winfo_height()
                             or widget.winfo_height() > canvas.winfo_height() - 8)

    def test_tab_brings_each_control_into_view(self):
        area = self.show("Options")
        self.viewer.sections["recompiled"].set_open(True)
        self.viewer.sections["rules"].set_open(True)
        for presses in (0, 7):
            self.bigger(presses)
            for key in ("<Tab>", "<<PrevWindow>>"):
                here = area.canvas
                area.canvas.yview_moveto(0 if key == "<Tab>" else 1)
                if key != "<Tab>":
                    here = [w for w in every(area.inner) if w.winfo_class() == "TButton"][-1]
                here.focus_force()
                self.root.update()
                reached = 0
                for _ in range(80):
                    here.event_generate(key)
                    self.root.update()
                    here = self.root.focus_get()
                    if not area._holds(here):
                        break
                    reached += 1
                    self.assertTrue(self.whole(here, area.canvas), (presses, key, str(here)))
                self.assertGreater(reached, 20)

    def test_page_keys_scroll_from_a_control(self):
        area = self.show("Options")
        self.viewer.sections["rules"].set_open(True)
        self.settle()
        header = self.viewer.sections["runs"].header
        header.focus_force()
        self.root.update()
        header.event_generate("<Next>")
        self.root.update()
        self.assertGreater(area.canvas.yview()[0], 0.05)
        header.event_generate("<Prior>")
        self.root.update()
        self.assertLess(area.canvas.yview()[0], 0.05)

    def test_a_click_leaves_the_view_where_it_is(self):
        area = self.show("Options")
        self.viewer.sections["rules"].set_open(True)
        self.settle()
        area.canvas.yview_moveto(0.2)
        self.root.update()
        before = area.canvas.yview()
        self.viewer.sections["developer"].header.focus_force()  # (what a click on a list or a field does)
        self.root.update()
        self.assertEqual(area.canvas.yview(), before)

    def test_map_colors_greyed_without_the_light(self):
        v = self.viewer
        greyed = lambda: [w.instate(["disabled"]) for w in v.light_controls]  # noqa: E731
        self.assertEqual(greyed(), [False, False])
        v.recompiled_light.set(False)
        v._recompiled_light_chosen()
        self.assertEqual(greyed(), [True, True])
        self.assertEqual(sum(w.instate(["disabled"]) for w in v.wide_controls), 2)
        self.assertTrue(v.recompiled_lift.get() and v.recompiled_rich.get())  # (the choices stay)
        v.recompiled_wide.set(False)
        v._recompiled_wide_chosen()
        v.recompiled_wide.set(True)
        v._recompiled_wide_chosen()
        self.assertEqual(greyed(), [True, True])  # (the wide view back, the light still off)
        with open(launch.SETTINGS, encoding="utf-8") as f:
            self.assertIs(json.load(f)[launch.LIGHT_SETTING], False)
        other = tk.Toplevel(self.root)  # (a window opened with the light off)
        self.addCleanup(other.destroy)

        def no_game():
            raise OSError("no game in a test")
        w = viewer.Viewer(other, options.Layout.load(options.LAYOUT), no_game)
        self.assertTrue(all(c.instate(["disabled"]) for c in w.light_controls))
        with mock.patch.object(viewer.messagebox, "askyesno", return_value=True):
            v.restore_defaults()
        self.assertEqual(greyed(), [False, False])


if __name__ == "__main__":
    unittest.main()
