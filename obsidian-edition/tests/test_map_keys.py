"""The keys of the map (the helpers' MAP_KEYS, 2026-12-31): J, C, O and K open the Journal, the calendar, the world map
and the Keys page through the game menu's word; W, A, S and D are the arrow keys. Each helper's code is run."""
import os
import struct
import unittest

import test_dsclog_drawing as drawing
import test_ravloot as rav
from dsloader import gamepatch, ravager

NONE = 0xFFFF
PAGES = {0x246A: 0x8001, 0x244A: 0x8001, 0x2E63: 0x8002, 0x186F: 0x8004, 0x184F: 0x8004, 0x256B: 0x8005}
WALKS = {0x1177: 0x4800, 0x1157: 0x4800, 0x1E61: 0x4B00, 0x1F73: 0x5000, 0x2064: 0x4D00}


class AnimationKeys(unittest.TestCase):
    """F6 switches the animations in both games, and A no more (Daaki, 2027-01-01). A table: its keys' place, how many it has,
    and what a place in the code is less."""
    A, SMALL_A, F6, F10, W = 0x1E41, 0x1E61, 0x4000, 0x4400, 0x1157

    def leads(self, data, table, key):
        at, count, base = table
        keys = struct.unpack_from(f"<{count}H", data, at)
        return base + struct.unpack_from("<H", data, at + 2 * (count + keys.index(key)))[0] if key in keys else None

    def both(self, name, patches):
        if not os.environ.get(name):
            self.skipTest(f"requires {name}")
        with open(os.path.join(os.environ[name], "DSUN.EXE"), "rb") as f:
            stock = f.read()
        ours = bytearray(stock)
        for patch in patches:
            if patch.name.startswith("animation_key"):
                self.assertEqual(stock[patch.offset:patch.offset + len(patch.original)], patch.original, patch.name)
                ours[patch.offset:patch.offset + len(patch.replacement)] = patch.replacement
        return stock, bytes(ours)

    def on_the_map(self, name, patches, table, toggle, end):
        stock, ours = self.both(name, patches)
        for key in (self.A, self.SMALL_A, self.F6):
            self.assertEqual(self.leads(stock, table, key), toggle, hex(key))
            self.assertEqual(self.leads(ours, table, key), toggle if key == self.F6 else end, hex(key))
        self.assertEqual(self.leads(ours, table, self.W), self.leads(stock, table, self.W))
        return stock, ours

    def test_shattered_lands(self):
        stock, ours = self.on_the_map("DSUN_SL", gamepatch.PATCHES, (0x71C1B, 33, 0x6FDD0), 0x715CD, 0x71BA0)
        first = (0x1BC5B, 26, 0x1AC70)  # (asked first: F6 drew the view again there, and the map's table never had it)
        self.assertEqual(self.leads(stock, first, self.F6), 0x1B81E)
        self.assertEqual(self.leads(ours, first, self.F6), 0x1BB92)  # (as a key it hasn't got)
        self.assertEqual(self.leads(ours, first, self.F10), self.leads(stock, first, self.F10))

    def test_wake_of_the_ravager(self):
        self.on_the_map("DSUN_WOTR", ravager.PATCHES, (0x7A284, 33, 0x78340), 0x79BD4, 0x7A209)


class Keys(rav.KeyRig):
    def setUp(self):
        super().setUp()
        self.map_up(1)
        self.game(self.screen_is, 1)
        self.fight(0)

    def map_up(self, is_up):
        self.game(self.loop_on, is_up)

    def fight(self, on):
        self.mu.mem_write((self.GAME_DS - self.fight_gap) * 16 + 0x19, struct.pack("<H", on))

    def press(self, key, read=1):
        """What the game gets for KEY (NONE: the helper takes it), and the menu's word after."""
        self.game(self.menu_word, 0)
        self.mu.mem_write(self.TSR * 16 + self.sym["mk_read"], bytes((read,)))
        made = self.go("map_key", eax=key)
        return made, struct.unpack("<H", self.mu.mem_read(self.GAME_DS * 16 + self.menu_word, 2))[0]

    def test_pages(self):
        for key, number in PAGES.items():
            for read in (0, 1):
                self.assertEqual(self.press(key, read), (NONE, number), hex(key))
        self.fight(1)  # (as the menu's buttons, in a fight too)
        self.assertEqual(self.press(0x246A), (NONE, 0x8001))

    def test_walking(self):
        for key, arrow in WALKS.items():
            self.assertEqual(self.press(key), (arrow, 0), hex(key))
            self.fight(1)  # (W is Wait, A nothing: animation_key_a)
            self.assertEqual(self.press(key), (key, 0), hex(key))
            self.fight(0)

    def test_over_a_screen_or_a_typed_name(self):
        self.map_up(0)
        for key in (*PAGES, *WALKS):
            self.assertEqual(self.press(key), (key, 0), hex(key))

    def test_no_loader(self):
        """The pages are the Loader's: with it gone their keys are the game's, and the walk goes on."""
        self.mu.mem_write(0x46C, struct.pack("<H", 5000))
        for key in PAGES:
            self.assertEqual(self.press(key), (key, 0), hex(key))
        self.assertEqual(self.press(0x1177), (0x4800, 0))

    def test_other_keys(self):
        for key in (0x1E01, 0x2E03, 0x1117, 0x1100, 0x2400, 0x3062, 0x4800, 0x1C0D):  # (with Ctrl, with Alt, B, an arrow, Enter)
            self.assertEqual(self.press(key), (key, 0), hex(key))


class Lands(Keys, unittest.TestCase):
    asm, fight_gap = drawing.ASM, 0x4356 - 0x377E
    screen_is, loop_on, menu_word = 0x0BC9, 0x0BB6, 0x1CF3


class Ravager(Keys, unittest.TestCase):
    asm, fight_gap = rav.ASM, 0x47E0 - 0x3C10
    screen_is, loop_on, menu_word = 0x0DAB, 0x0D9C, 0x1F7E


if __name__ == "__main__":
    unittest.main()
