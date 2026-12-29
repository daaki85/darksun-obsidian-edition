"""Run the two helpers' actual key, loop and offer code. Only the game's menu and redraw are stubs."""
import struct
import unittest

from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ, x86_const as r

import test_dsclog_drawing as drawing
import test_ravloot as rav

SHOP, TALK, BOX = 13500, 3007, 10500
S, SHIFT_S = 0x1F73, 0x1F53


class Shop(rav.KeyRig):
    GAME_DS = 0x7000  # (the redraw's stubs are 2DCFh paragraphs before it: past the helper's end)

    def setUp(self):
        super().setUp()
        if self.asm == drawing.ASM:
            self.word("game_ds", self.GAME_DS)
        self.windows = rav.window_list(self.mu, self.GAME_DS * 16 + self.head)
        self.windows(SHOP)
        self.screen(1)
        self.menus = 0
        self.on_choice = lambda: None
        # A far menu returning TAKE IT. The Loader has acknowledged payment for valid presses.
        menu = (self.GAME_DS + self.menu_segment) * 16 + 0x25
        self.mu.mem_write(menu, b"\xb8\x01\x00\xcb")
        self.mu.hook_add(UC_HOOK_CODE, self.choice, begin=menu, end=menu)
        for seg, off in self.redraw:
            self.mu.mem_write((self.GAME_DS + seg) * 16 + off, b"\xcb")

    def choice(self, mu, addr, size, data):
        self.menus += 1
        self.on_choice()

    def screen(self, value):
        self.game(self.flag, value, self.width)

    def loop(self):
        self.go("shop_loop", frame=struct.pack("<HH", self.TSR, 0x202))
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_IP), 0xFFF0)

    def press(self, key=S):
        self.assertEqual(self.key(key), key)
        n = self.word("sell_seq")
        self.word("sb_offer", n)
        self.word("sb_kind", 1)
        self.word("sb_done", n)

    def test_talk_with_a_fresh_map_tick(self):
        self.windows(TALK)
        self.game(0xBC9 if self.asm == drawing.ASM else 0xDAB, 2)
        self.mu.mem_write(self.TSR * 16 + self.sym["qs_keys"], struct.pack("<HH", 0x3F00, 0x4300))
        self.assertEqual(self.go("map_key", eax=0x326D), 0x326D)
        for key in (0x3F00, 0x4300):
            self.key(key)
        self.assertEqual(self.mu.mem_read(self.TSR * 16 + self.sym["qs_seq"], 4), bytes(4))

    def test_before_first_shop(self):
        self.press()
        self.loop()
        self.assertEqual((self.word("sell_seq"), self.menus), (0, 0))

    def test_closed(self):
        self.loop()
        self.screen(0)
        self.loop()
        self.press()
        self.assertEqual((self.word("shop_at"), self.word("sell_seq")), (0, 0))

    def test_covered(self):
        self.loop()
        for top in (TALK, BOX, 12501):
            with self.subTest(top=top):
                self.windows(top, SHOP)
                self.press()
                self.assertEqual(self.word("sell_seq"), 0)
                self.loop()
                self.assertEqual(self.menus, 0)

    def test_repeated(self):
        self.loop()
        for n, key in enumerate((S, SHIFT_S, S), 1):
            self.press(key)
            self.key(S)  # same loop, already counted
            self.loop()
            self.assertEqual((self.word("sell_seq"), self.menus, self.word("sb_take")), (n, n, n))

    def test_closed_before_offer_then_another_shop(self):
        self.loop()
        self.press()
        self.screen(0)
        self.loop()
        self.screen(1)
        self.loop()
        self.assertEqual((self.menus, self.word("sb_take")), (0, 0))

    def test_talk_before_offer(self):
        self.loop()
        self.press()
        self.windows(TALK, SHOP)
        self.loop()
        self.windows(SHOP)
        self.loop()
        self.assertEqual((self.menus, self.word("sb_take")), (0, 0))

    def run_clock(self):
        self.mu.hook_add(UC_HOOK_MEM_READ, lambda *_: self.tick(1), begin=0x46C, end=0x46D)

    def test_missing_offer(self):
        self.loop()
        self.key(S)
        self.run_clock()
        self.loop()  # no Loader reply
        self.word("sb_offer", 1)
        self.word("sb_kind", 1)
        self.screen(0)
        self.loop()
        self.screen(1)
        self.loop()
        self.assertEqual((self.menus, self.word("sb_take")), (0, 0))

    def test_missing_payment_acknowledgement(self):
        self.loop()
        self.press()
        self.word("sb_done", 0)
        self.run_clock()
        self.loop()
        self.assertEqual(self.menus, 1)
        self.assertNotEqual(self.word("sb_take"), self.word("sell_seq"))

    def test_expired_before_loop(self):
        self.loop()
        self.press()
        self.tick(200)
        self.loop()
        self.assertEqual((self.menus, self.word("sb_take")), (0, 0))

    def test_close_during_choice(self):
        self.on_choice = lambda: self.screen(0)
        self.cancel_choice()

    def test_talk_during_choice(self):
        self.on_choice = lambda: self.windows(TALK, SHOP)
        self.cancel_choice()

    def cancel_choice(self):
        self.loop()
        self.press()
        self.loop()
        self.assertEqual((self.menus, self.word("sb_take")), (1, 0))


class Lands(Shop, unittest.TestCase):
    asm, head, flag, width = drawing.ASM, 0xA12F, 0x11B2, 2
    menu_segment = 0x41B4 - 0x4356
    redraw = [(s - 0x4356, o) for s, o in ((0x4265, 0x25), (0x4265, 0x6B), (0x4265, 0x70), (0x1587, 0x2C8D))]


class Ravager(Shop, unittest.TestCase):
    asm, head, flag, width = rav.ASM, 0xA105, 0x143D, 1
    menu_segment = 0x466A - 0x47E0
    redraw = [(s - 0x47E0, o) for s, o in ((0x4713, 0x20), (0x47A0, 0x2F), (0x4713, 0x61), (0x18C9, 0x2A81))]
