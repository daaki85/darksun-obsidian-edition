"""Tests for savepages.py: the save/load window's PAGE 1 to PAGE 4 and QUICK buttons."""

import os
import shutil
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import test_dsclog_drawing as drawing
from dsloader import art, gamepatch, savepages


def fake_window(items=14):
    """A window chunk as the game's: 'WIND', its length, its id, ..., its item count at 243, its
    items (30 bytes each) from 261, each its type 4 bytes in."""
    head = bytearray(261)
    head[0:4] = b"WIND"
    struct.pack_into("<I", head, 8, savepages.WINDOW)
    struct.pack_into("<H", head, savepages.WIND_COUNT, items)
    body = b"".join(bytes(4) + b"BUTN" + struct.pack("<IHH", 0x700 + i, 10, 10 * i) + bytes(14)
                    for i in range(items))
    out = bytearray(head + body)
    struct.pack_into("<I", out, 4, len(out))
    return bytes(out)


def fake_font():
    """A font chunk: height 9, every glyph 6 wide, all ink (254) on its third row."""
    height, width = 9, 6
    glyph = bytes([width, 0]) + bytes(width * 2) + bytes([art.FONT_INK] * width) + bytes(width * (height - 3))
    chunk = bytearray(0x308)
    chunk[2] = height
    for code in range(256):
        struct.pack_into("<H", chunk, 0x108 + 2 * code, len(chunk))
    return bytes(chunk + glyph)


# Shattered Lands' EXIT's colours (stone, a letter's ink, its shadow) in each of its four pictures, where
# savepages.SAMPLES reads them
LOOKS = ((24, 28, 20), (27, 31, 24), (24, 27, 22), (24, 28, 20))


def exit_frames(looks=LOOKS):
    """EXIT's four 44x15 pictures, each its stone colour all over, its ink and shadow where SAMPLES reads
    them (as LOOKS has them)."""
    frames = []
    for (stone, ink, shadow), points in zip(looks, savepages.SAMPLES):
        rows = [[stone] * 44 for _ in range(15)]
        for (y, x), c in zip(points[1:], (ink, shadow)):
            rows[y][x] = c
        frames.append(rows)
    return frames


def fake_exit_icon():
    return savepages.encode_frames(exit_frames())


class WindowTests(unittest.TestCase):
    def test_buttons_put_in(self):
        window = savepages.window_with_buttons(fake_window())
        self.assertEqual(struct.unpack_from("<I", window, 4)[0], len(window))
        self.assertEqual(struct.unpack_from("<H", window, savepages.WIND_COUNT)[0], 14 + len(savepages.PAGES))
        for i, (cid, _, y) in enumerate(savepages.PAGES):
            item = window[261 + 30 * (14 + i):261 + 30 * (15 + i)]
            self.assertEqual(item[:4], bytes(4))  # (the game's: the chunk's address)
            self.assertEqual(item[4:16], b"BUTN" + struct.pack("<IHH", cid, savepages.BUTTON_X, y))
        self.assertEqual(savepages.window_with_buttons(window), window)  # (once)

    def test_a_four_page_window_gets_quick_alone(self):
        """#1133: a window an older Loader gave the four PAGE buttons gets QUICK, once."""
        four = savepages.window_with_buttons(fake_window(), savepages.SHATTERED._replace(pages=savepages.SHATTERED.pages[:4]))
        self.assertEqual(struct.unpack_from("<H", four, savepages.WIND_COUNT)[0], 18)
        five = savepages.window_with_buttons(four)
        self.assertEqual(five, savepages.window_with_buttons(fake_window()))
        self.assertEqual(savepages.window_with_buttons(five), five)

    def test_the_quick_page_has_its_button(self):
        """The fifth page (quicksave.py's SAVQ files): QUICK, button 819h (DSCLOG's PAGE1_ID + 4),
        under PAGE 4."""
        self.assertEqual(savepages.PAGES[-1], (0x819, "QUICK", 150))
        self.assertEqual([cid for cid, _, _ in savepages.PAGES], list(range(0x815, 0x81A)))
        ys = [y for _, _, y in savepages.PAGES]
        self.assertEqual([b - a for a, b in zip(ys, ys[1:])], [20] * 4)

    def test_button_chunk(self):
        exit_button = b"BUTN" + struct.pack("<I", 110) + struct.pack("<I", savepages.EXIT) + bytes(78) \
            + struct.pack("<H", savepages.EXIT) + bytes(8) + struct.pack("<I", savepages.EXIT) + bytes(6)
        mine = savepages._button(exit_button, 0x815)
        self.assertNotIn(struct.pack("<I", savepages.EXIT), mine)
        self.assertEqual(mine.count(struct.pack("<H", 0x815)), 3)


class PictureTests(unittest.TestCase):
    def test_four_pictures_with_the_text(self):
        font = art.Font(fake_font())
        chunk = savepages.encode_frames(savepages.button_pictures(fake_exit_icon(), font, "PAGE 1"))
        self.assertEqual(struct.unpack_from("<IH", chunk, 0), (len(chunk), 4))
        for f, ((stone, ink, _), ((top, _), (left, right), push)) in enumerate(zip(LOOKS, savepages.FRAMES)):
            width, height, rows = art.decode_frame(chunk, f)
            self.assertEqual((width, height), (44, 15))
            row = rows[savepages.TEXT_TOP + push + 2]
            inked = [x for x in range(width) if row[x] == ink]
            self.assertEqual(len(inked), 36)  # (6 letters, 6 wide each)
            self.assertEqual(inked[0], left + (right - left + 1 - 36) // 2)  # (centred)
            self.assertEqual(rows[0][0], stone)

    def test_the_sequels_packed_exit(self):
        """Wake of the Ravager's EXIT in its packed form, in its own colours: the pictures packed too, in
        those colours (read where SAMPLES says)."""
        looks = ((248, 234, 237), (246, 233, 248), (248, 246, 236), (248, 234, 237))
        icon = art.packed_frames(exit_frames(looks))
        frames = savepages.button_pictures(icon, art.Font(fake_font()), "QUICK")
        for (stone, ink, _), (_, _, push), rows in zip(looks, savepages.FRAMES, frames):
            self.assertEqual(rows[2][2], stone)
            self.assertIn(ink, rows[savepages.TEXT_TOP + push + 2])
        chunk = savepages.chunks({("FONT", 100): fake_font(), ("ICON", 18109): icon,
                                  ("BUTN", 18302): b"BUTN" + struct.pack("<II", 110, 18302) + bytes(78)
                                  + struct.pack("<I", 18302) + bytes(6) + struct.pack("<I", 18109) + bytes(6),
                                  ("WIND", 18500): fake_window()}, savepages.RAVAGER)
        self.assertEqual(sorted(k for k in chunk if k[0] != "WIND"),
                         [(t, i) for t in ("BUTN", "ICON") for i in range(0x478A, 0x478F)])
        self.assertEqual([art.decode_packed(chunk[("ICON", 0x478E)], f)[2] for f in range(4)], frames)
        button = chunk[("BUTN", 0x478E)]
        self.assertNotIn(struct.pack("<I", 18302), button)
        self.assertNotIn(struct.pack("<I", 18109), button)
        self.assertEqual(button.count(struct.pack("<I", 0x478E)), 3)

    def test_shattered_lands_colours_read_back(self):
        """SAMPLES on a picture in LOOKS' colours gives LOOKS (Shattered Lands' buttons as they were)."""
        frames = savepages.button_pictures(fake_exit_icon(), art.Font(fake_font()), "PAGE 1")
        for (stone, ink, shadow), (_, _, push), rows in zip(LOOKS, savepages.FRAMES, frames):
            self.assertEqual(rows[2][2], stone)
            self.assertEqual({p for p in rows[savepages.TEXT_TOP + push + 2]}, {stone, ink})


@unittest.skipIf(drawing.Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class RowChosenTests(unittest.TestCase):
    """DSCLOG's LOAD_PICK, in place of "mov si,[bp+6]" where the window shows a row as chosen, run in an emulator
    with the game's routine for a button's state stubbed (Wake of the Ravager's: test_ravquicksave)."""

    def pick(self, row, load):
        exe, sym = drawing.build()
        image = exe[struct.unpack_from("<H", exe, 8)[0] * 16:]
        r, tsr, ds, ss = drawing.r, drawing.TSR, drawing.GAME_DS, drawing.SS
        mu = drawing.Uc(drawing.UC_ARCH_X86, drawing.UC_MODE_16)
        mu.mem_map(0, 0x110000)
        mu.mem_write(tsr * 16, image)
        saves = (ds + 0x3BA7 - 0x4356) * 16
        for n in range(10):
            mu.mem_write(saves + n * 0x7D + 2, b"x" if n == 1 else b"\0")
        mu.mem_write(saves + 0x4E4, struct.pack("<HIH", row, 0x7E290004, int(load)))
        mu.mem_write(ss * 16 + 0x706, struct.pack("<H", row))  # (the routine's [BP+6])
        mu.mem_write(ss * 16 + 0x7F0, struct.pack("<HHH", 0x10, 0x6000, 0x2))
        button, calls = (ds + 0x2A1D - 0x4356) * 16 + 0x71A, []

        def called(uc, *_):
            sp = ss * 16 + uc.reg_read(r.UC_X86_REG_SP)
            calls.append(struct.unpack("<IIH", uc.mem_read(sp + 4, 10)))
            uc.reg_write(r.UC_X86_REG_BX, 0xDEAD)
            uc.reg_write(r.UC_X86_REG_ES, 0xBEEF)
        mu.mem_write(button, b"\xcb")
        mu.hook_add(drawing.UC_HOOK_CODE, called, begin=button, end=button)
        for name, value in dict(CS=tsr, DS=ds, SS=ss, ES=0x3000, ESP=0x7F0, EBP=0x700, ESI=0x5555, EDI=0x6666).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name), value)
        mu.emu_start(tsr * 16 + sym["load_pick"], 0x60010, count=100000)
        self.assertEqual([mu.reg_read(getattr(r, "UC_X86_REG_" + n)) for n in ("SP", "BP", "SI", "DI", "DS", "ES", "CS")],
                         [0x7F6, 0x700, row, 0x6666, ds, 0x3000, 0x6000])
        return calls

    def test_a_row_chosen_sets_load(self):
        """A save in the second row alone (2026-12-26: LOAD stayed out of use): in use once that row is chosen, out
        of use again on an empty one; the save window's button left alone."""
        window, load = 0x7E290004, 0x809
        self.assertEqual(self.pick(1, True), [(window, load, 0)])
        self.assertEqual(self.pick(2, True), [(window, load, 1)])
        self.assertEqual(self.pick(2, False), [])

    def test_the_patch(self):
        patch = next(p for p in gamepatch.PATCHES if p.name == "load_pick")
        self.assertEqual((patch.offset, patch.original.hex()), (0x74ED1, "8b7606"))
        self.assertEqual(patch.replacement, bytes((0xCD, gamepatch.VEC_CR_SPELLS, gamepatch.LOAD_SITE)))


if __name__ == "__main__":
    unittest.main()
