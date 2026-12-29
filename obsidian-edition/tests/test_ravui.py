"""Shattered Lands' interface in the sequel (ravmaps, ravui): the pictures and icons wanted, the colour table's targets, a
chunk put in only where the Loader's copy still has the game's own, the MORE and scroll buttons kept; with
DSUN_SL and DSUN_WOTR the player's files: every picture and icon made, each decoding, in the colours every
region keeps, and the Loader's RESOURC2.GFF holding them after the mod's own chunks."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import art, gff, icons, menuwindow, owncolors, ravager, ravmaps, ravui, savepages, sequelicons  # noqa: E402
from dsloader.files import find_file

SL = os.environ.get("DSUN_SL")
WOTR = os.environ.get("DSUN_WOTR")


def palette(colours):
    """A PAL chunk (6 bits a channel) of COLOURS (256 RGB, 0-63 each)."""
    return bytes(v for rgb in colours for v in rgb)


class TableTests(unittest.TestCase):
    def test_the_pictures_and_icons_wanted(self):
        wanted = ravui.wanted()
        self.assertEqual(len(ravui.PICTURES), 45)
        self.assertEqual(len(ravui.ICONS), 221)
        self.assertEqual(sum(w != s for w, s in ravui.ICONS.items()), 130)
        self.assertEqual(len(wanted), 266)
        self.assertFalse(set(ravui.ICON_KEEP) & set(ravui.ICONS))

    def test_the_colour_table_never_takes_a_cycled_or_system_colour(self):
        stable = [(c, (c, c, c)) for c in range(1, 256)]
        table = ravui.colour_table([(c, c, c) for c in range(256)], stable)
        self.assertEqual(len(table), 256)
        self.assertFalse(set(table.values()) & ravui.KEPT)
        self.assertEqual(table[100], 100)
        self.assertEqual(table[5], 32)  # (the nearest that isn't cycled)
        with self.assertRaises(ValueError):
            ravui.colour_table([(0, 0, 0)] * 256, [(c, (0, 0, 0)) for c in range(1, 32)])


class DitherTests(unittest.TestCase):
    def test_a_shade_between_two_kept_colours_is_a_mix_of_both(self):
        sl_palette = [(0, 0, 0)] * 256
        sl_palette[5] = (100, 100, 120)  # (half way between the sequel's two below)
        stable = [(235, (120, 120, 140)), (236, (80, 80, 100)), (100, (200, 0, 0))]
        rows = icons.decode(ravui.dithered(icons.encode([[5] * 8 for _ in range(8)]), sl_palette, stable))
        used = [p for r in rows for p in r]
        self.assertEqual(set(used), {235, 236})
        self.assertLessEqual(abs(used.count(235) - 32), 2)  # (half and half, as the shade between)

    def test_a_colour_with_none_near_is_the_nearest(self):
        sl_palette = [(0, 0, 0)] * 256
        sl_palette[5] = (0, 0, 250)
        stable = [(235, (120, 120, 140)), (236, (80, 80, 100))]
        rows = icons.decode(ravui.dithered(icons.encode([[5, 0, 5]]), sl_palette, stable))
        self.assertEqual(rows[0], [236, 0, 236])


class SwitchTests(unittest.TestCase):
    def test_the_options_box_leaves_it_out_only_when_unticked(self):
        self.assertNotIn(ravui.SKIP, ravager.skipped({}))
        self.assertNotIn(ravui.SKIP, ravager.skipped({ravui.SETTING: True}))
        self.assertIn(ravui.SKIP, ravager.skipped({ravui.SETTING: False}))


class MadeTests(unittest.TestCase):
    def setUp(self):
        grey = [(c // 4, c // 4, c // 4) for c in range(256)]
        self.region = palette(grey)
        sl_pal = list(grey)
        sl_pal[7] = (0, 0, 63)  # (Shattered Lands' colour 7 a blue the sequel has at 200)
        seq_pal = list(grey)
        seq_pal[200] = (0, 0, 63)
        self.sequel = {ravui.PALETTE: palette(seq_pal), ("BMP ", 10000): icons.encode([[1, 2]]),
                       ("ICON", 18101): icons.encode([[3]]), ("ICON", 12100): icons.encode([[4]]),
                       ("ICON", 2002): icons.encode([[5]])}
        self.sl = {ravui.PALETTE: palette(sl_pal), ("BMP ", 10000): icons.encode([[7, 7]]),
                   ("ICON", 6030): icons.encode([[7]]), ("ICON", 12100): icons.encode([[7]])}
        regions = [palette(seq_pal)] * 2
        self.made = ravui.made(self.sequel, self.sl, regions)

    def test_pictures_and_icons_by_their_pairs_recoloured(self):
        self.assertEqual(set(self.made), {("BMP ", 10000), ("ICON", 18101)})
        self.assertEqual(art.decode_frame(self.made[("BMP ", 10000)], 0)[2], [[200, 200]])
        self.assertEqual(art.decode_frame(self.made[("ICON", 18101)], 0)[2], [[200]])

    def test_the_buttons_kept_and_an_icon_shattered_lands_lacks_left(self):
        self.assertNotIn(("ICON", 12100), self.made)
        self.assertNotIn(("ICON", 2002), self.made)

    def test_a_chunk_the_loader_changed_stays_the_mods(self):
        stock = dict(self.sequel)
        changed = {**self.sequel, ("ICON", 18101): icons.encode([[9]])}
        made = ravui.made(changed, self.sl, [self.region], stock)
        self.assertNotIn(("ICON", 18101), made)
        self.assertIn(("BMP ", 10000), made)

    def test_the_pictures_keep_shattered_lands_own_colors_for_recompiled(self):
        with owncolors.kept():
            ravui.made(self.sequel, self.sl, [self.sequel[ravui.PALETTE]])
            self.assertEqual([[p.own for p in row] for row in owncolors.restored([[200, 200]])], [[7, 7]])

    def test_the_sequels_own_stone_gets_shattered_lands_colors_dot_by_dot(self):
        # (0 is clear in either; 85 is one its areas change)
        ours, theirs = icons.encode([[1, 2, 0], [3, 4, 5]]), icons.encode([[7, 9, 9], [0, 85, 8]])
        for key in ravui.AGAIN:
            with owncolors.kept():
                ravui.made({**self.sequel, ("BMP ", key[0]): ours}, {**self.sl, ("BMP ", key[1]): theirs}, [self.region])
                rows = owncolors.restored([[1, 2, None], [3, 4, 5]])
                self.assertEqual([[getattr(p, "own", 0) for p in row] for row in rows], [[7, 9, 0], [0, 0, 8]], key)

    def test_no_files_no_chunks(self):
        self.assertEqual(ravui.chunks(self.sequel, None, "/nowhere"), {})
        self.assertEqual(ravui.chunks(self.sequel, "/nowhere", None), {})
        self.assertEqual(ravui.chunks(self.sequel, "/nowhere", "/nowhere"), {})


@unittest.skipUnless(SL and WOTR, "DSUN_SL and DSUN_WOTR: the player's two games' folders")
class GameFileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(find_file(WOTR, ravager.RESOURCE_FILE), "rb") as f:
            cls.data = f.read()
        cls.stock = gff.read_gff(cls.data)
        cls.made = ravui.chunks(cls.stock, SL, WOTR)

    def test_every_picture_and_icon_made_and_decoding(self):
        self.assertEqual(len(self.made), 266)
        for key, chunk in self.made.items():
            for i in range(struct.unpack_from("<H", chunk, 4)[0]):
                w, h, rows = art.decode_frame(chunk, i)
                self.assertEqual(len(rows), h, key)

    def test_in_the_colours_every_region_keeps(self):
        from dsloader import ravitems
        stable = {c for c, _ in ravitems.stable_colours(self.stock, ravitems.region_palettes(WOTR))} - ravui.KEPT
        for key, chunk in self.made.items():
            for i in range(struct.unpack_from("<H", chunk, 4)[0]):
                used = {p for row in art.decode_frame(chunk, i)[2] for p in row if p is not None}
                self.assertLessEqual(used, stable, key)

    def test_the_loaders_copy_holds_them_after_the_mods_own(self):
        out, done = ravager.resources_fixed(self.data, frozenset(), None, SL, WOTR)
        self.assertEqual(done[-7:], [ravui.SKIP, savepages.SKIP, menuwindow.SKIP, "light_slot", "add_list_card", ravmaps.SKIP,
                                     ravager.PICK_POINTER])  # (the pick pointer
        # from the face ravui put in: Shattered Lands' 6007, the purse in its window)
        look = icons.decode(gff.read_gff(out)[("ICON", icons.RAV_LOOK_POINTER)])
        self.assertEqual(icons.decode(gff.read_gff(out)[("ICON", icons.RAV_PICK_POINTER)]),
                         icons.pick_pointer(look, icons.RAV_PURSE_POINTER_COLOURS))
        copy = gff.read_gff(out)
        for key, chunk in self.made.items():
            if key == ("BMP ", 13007):
                self.assertEqual(struct.unpack_from("<H", copy[key], 4)[0], 24)
                for index in range(23):
                    self.assertEqual(sequelicons.decode(chunk, index), sequelicons.decode(copy[key], index))
                self.assertNotEqual(sequelicons.decode(copy[key], 23), sequelicons.decode(chunk, 2))
            else:
                self.assertEqual(copy[key], chunk, key)  # (the stone, BMP 13001, too: creation shows it)
        # (the save window's page buttons, after ravui: from Shattered Lands' EXIT as ravui put it in, run-length)
        exit_rows = art.decode_frame(copy[("ICON", savepages.RAVAGER.exit_icon)], 0)[2]
        page_rows = art.decode_frame(copy[("ICON", savepages.RAVAGER.pages[0])], 0)[2]
        self.assertEqual(page_rows[2][2], exit_rows[2][2])
        off, done_off = ravager.resources_fixed(self.data, frozenset({ravui.SKIP}), None, SL, WOTR)
        self.assertNotIn(ravui.SKIP, done_off)
        self.assertEqual(gff.read_gff(off)[("BMP ", 10000)], self.stock[("BMP ", 10000)])


if __name__ == "__main__":
    unittest.main()
