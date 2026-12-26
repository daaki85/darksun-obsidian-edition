"""Codex's #979 and #980.

#979: the Options tab went blank when a tall section closed while the tab was scrolled to its bottom: the
inner frame shrank wholly above the view, the canvas unmapped it with no <Configure>, and the scrolled
region stayed at the old height. ScrollArea now fits again when the frame is unmapped.

#980: the dice log kept a combatant slot's old monster name when, within one area, the slot changed to
another creature, so the new one's death was said by the old name. The name now follows the creature.
Both games' layouts."""

import os
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, ravlog  # noqa: E402

try:
    import tkinter as tk
    from dsloader import theme
except ImportError:  # (a Python without tkinter)
    tk = None


class CollapseAtTheBottomTests(unittest.TestCase):
    """#979."""

    def setUp(self):
        if tk is None:
            self.skipTest("no tkinter")
        try:
            self.root = tk.Tk()
        except tk.TclError:
            self.skipTest("no display")
        self.addCleanup(self.root.destroy)
        theme.apply(self.root)
        self.root.geometry("400x300")

    def settle(self):
        for _ in range(5):
            self.root.update()

    def test_closing_a_tall_section_at_the_bottom_shows_the_rest(self):
        area = theme.ScrollArea(self.root)
        self.assertEqual(area.canvas.cget("background"), theme.DARK)  # (the empty end the same as the text above it)
        area.pack(fill="both", expand=True)
        for n in range(3):
            tk.Label(area.inner, text=f"short option {n}").pack(fill="x")
        part = theme.Section(area.inner, "In the game", open_=True)
        part.pack(fill="x")
        for n in range(60):
            tk.Label(part.body, text=f"tall option {n}").pack(fill="x")
        self.settle()
        area.canvas.yview_moveto(1)
        self.settle()
        self.assertGreater(area.canvas.yview()[0], 0.5)
        part.toggle()
        self.settle()
        self.assertTrue(area.inner.winfo_ismapped(), "the options vanished")
        region = [int(float(v)) for v in str(area.canvas.cget("scrollregion")).split()]
        self.assertEqual(region[3], max(area.inner.winfo_reqheight(), area.canvas.winfo_height()))
        top = area.canvas.canvasy(0)
        self.assertLess(top, area.inner.winfo_reqheight(), "scrolled past the options' end")


class SlotChangesCreatureTests(unittest.TestCase):
    """#980."""

    def check(self, sequel):
        ravlog.restore_layout()
        if sequel:
            ravlog.apply_layout()
        self.addCleanup(ravlog.restore_layout)
        import test_dicelog as fixture  # (after the layout: its addresses follow it)
        log = fixture.make_game()
        tracker, m = log.tracker, log.guest.mem
        stalker, defiler = fixture.STALKER, fixture.STALKER + 1
        size = game.CREATURE_SIZE
        struct.pack_into("<h", m, fixture.CREATURES + stalker * size, 20)
        struct.pack_into("<h", m, fixture.CREATURES + defiler * size, 10)
        names = {stalker: "Mountain Stalker", defiler: "Defiler"}
        with mock.patch.object(log.game, "creature_name", side_effect=lambda i: names.get(i, "?")):
            combatants = {0: 0, 1: 1, 2: 2, 0x29: stalker}
            with mock.patch.object(log.game, "combatants", side_effect=lambda: dict(combatants)):
                self.assertEqual(tracker.check(1.0), [])
                combatants[0x29] = defiler  # (the same area: the slot now holds the Defiler; the stalker lives)
                self.assertEqual(tracker.check(2.0), [])
                struct.pack_into("<h", m, fixture.CREATURES + defiler * size, -1)
                self.assertEqual(tracker.check(3.0), ["Defiler is killed"])

    def test_shattered_lands(self):
        self.check(False)

    def test_wake_of_the_ravager(self):
        self.check(True)


if __name__ == "__main__":
    unittest.main()
