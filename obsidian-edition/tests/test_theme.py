"""Accessibility checks on the window's colours (AODA: WCAG 2.0 level AA)."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import palette

try:
    import tkinter as tk
    from dsloader import theme
except ImportError:  # (a Python without tkinter)
    tk = None


def _root():
    """A hidden window, or None without tkinter or a display."""
    if tk is None:
        return None
    try:
        root = tk.Tk()
    except tk.TclError:
        return None
    root.withdraw()
    return root


class ContrastTests(unittest.TestCase):
    def test_contrast_formula(self):
        self.assertAlmostEqual(palette.contrast("#000000", "#FFFFFF"), 21.0, places=3)
        self.assertAlmostEqual(palette.contrast("#777777", "#FFFFFF"), 4.48, places=2)

    def test_every_text_colour_meets_aa(self):
        for use, (text, background) in palette.TEXT_PAIRS.items():
            with self.subTest(use):
                self.assertGreaterEqual(palette.contrast(text, background), 4.5,
                                        f"{use}: {text} on {background}")

class SectionTests(unittest.TestCase):
    """The Options tab's sections that open and close."""

    def setUp(self):
        self.root = _root()
        if self.root is None:
            self.skipTest("no tkinter or no display")
        theme.apply(self.root)
        self.addCleanup(self.root.destroy)

    def test_rims_have_flat_centres_and_survive_reapplying_the_theme(self):
        theme.apply(self.root)
        stone, silver = self.root.party_rims
        for image, inset, top, face in ((stone, 10, 10, theme.SLATE), (silver, 12, 6, theme.SILVER_INSET)):
            for x in range(inset, image.width() - inset):
                for y in range(top, image.height() - top):
                    self.assertEqual(image.get(x, y), theme._rgb(face))
            self.assertNotEqual(image.get(1, 1), image.get(10, 10))

    def test_title_and_controls_use_their_own_art_without_covering_labels(self):
        banner = theme.Banner(self.root)
        banner.pack(fill="x")
        self.root.geometry("1320x320")
        self.root.deiconify()
        self.root.update()
        self.assertIsNone(banner._title_image)
        self.assertEqual(banner.winfo_height(), 50)
        self.assertIn(palette.NAME.upper(), [banner.itemcget(i, "text") for i in banner.find_all()
                                             if banner.type(i) == "text"])
        for widget, element in (("TButton", "Carved.button"), ("TNotebook.Tab", "Carved.tab")):
            name, layout = theme.ttk.Style(self.root).layout(widget)[0]
            self.assertEqual(name, element)
            self.assertNotIn("border", layout)
            self.assertIn(".focus", str(layout))
            self.assertIn(".label", str(layout))

    def test_wide_cards_return_to_compact_layout_with_details_open(self):
        from dsloader.partyview import Card
        card = Card(self.root, 0)
        card.detail_button.invoke()
        card.show("Kara", {"HP": "18", "Max HP": "20"}, "Okay", 3, None)
        for width, column, side in ((260, 0, 0), (490, 1, 1), (350, 1, 0), (240, 0, 0)):
            card._arrange(width)
            self.assertEqual(card.scores.grid_info()["column"], column)
            self.assertEqual(card.identity.grid_info()["column"], side)
            self.assertEqual(card.sheet.winfo_manager(), "grid")
            self.assertEqual(card.vars["hp"].get(), "HP: 18/20")
            self.assertIsNone(card.name.lettering)

    def test_party_details_survive_refresh_and_return_to_summary(self):
        from dsloader.partyview import Card
        card = Card(self.root, 0)
        fields = {"HP": "8", "Max HP": "15", "Base AC": "7", "XP": "1200"}
        card.show("Kara", fields, "Okay", None, None, equipment=[("chest", "Leather"), ("finger", "Ring")], armour=["Leather"])
        self.assertEqual(card.vars["armour"].get(), "Armour: Leather")
        self.assertIn("Ring", card.vars["equipment"].get())
        for key in ("who", "alignment", "age", "classes", "move", "armour"):
            self.assertIsNot(card.rows[key].master, card.sheet)
        self.assertFalse(card.sheet.winfo_manager())
        self.assertEqual(card.vars["defence"].get(), "Base AC: 7")
        card.detail_button.invoke()
        card.show("Kara", fields, "Okay", 4, None)
        self.assertEqual(card.sheet.winfo_manager(), "grid")
        self.assertEqual(card.vars["defence"].get(), "AC: 4")
        self.assertEqual(card.vars["xp"].get(), "EXP: 1200")
        card.detail_button.invoke()
        self.assertFalse(card.sheet.winfo_manager())
        self.assertEqual(card.vars["hp"].get(), "HP: 8/15")

    def test_opens_and_closes(self):
        seen = []
        part = theme.Section(self.root, "Rule changes", on_toggle=seen.append)
        part.pack()
        self.assertFalse(part.is_open)
        self.assertEqual(part.header.cget("text"), "\u25b8  Rule changes")
        self.assertFalse(part.body.winfo_manager())
        part.header.invoke()
        self.assertTrue(part.is_open)
        self.assertEqual(part.header.cget("text"), "\u25be  Rule changes")
        self.assertEqual(part.body.winfo_manager(), "pack")
        self.root.deiconify()  # (keys go to a shown window's focus)
        part.header.focus_force()
        self.root.update()
        part.header.event_generate("<Return>")
        self.assertFalse(part.is_open)
        self.assertEqual(seen, [True, False])

    def test_starts_open(self):
        part = theme.Section(self.root, "Dice log", open_=True)
        self.assertTrue(part.is_open)
        self.assertEqual(part.body.winfo_manager(), "pack")


if __name__ == "__main__":
    unittest.main()
