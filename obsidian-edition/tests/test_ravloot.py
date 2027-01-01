"""Looting with T, selling with S and the M, U and I keys in Wake of the Ravager (DSCLOG2's LOOT_KEY, SELL_KEY,
MAP_KEY and SHOP_LOOP, site 82; loot.py and sell.py on the sequel's words through ravlog's layout): the
layout's names, the read-only view's item gate, the status names, DSCLOG2's routines run in an emulated CPU
(needs nasm and unicorn, else skipped), and with DSUN_WOTR the sequel's own bytes at every address used."""

import os
import shutil
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import game, icons, itemgate, loot, psiblast, ravager, ravlog, ring, sell  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:
    Uc = None

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASM = os.path.join(HERE, "dos", "dsclog2.asm")
WOTR = os.environ.get("DSUN_WOTR")


class LayoutTests(unittest.TestCase):
    def tearDown(self):
        ravlog.restore_layout()

    def test_the_sequels_words(self):
        sl = (ring.FREE_THINGS, itemgate.FREE_ITEMS, loot.OPEN, loot.STATUS_GONE, game.MONEY_SEG, game.POWER_BYTES,
              dict(game.STATUS_NAMES), icons.fit)
        ravlog.apply_layout()
        for module in (ring, itemgate):
            self.assertEqual((module.FREE_THINGS, module.THINGS_USED, module.FREE_ITEMS),
                             (0x56EF, 0x55C6, 0x5AF3), module.__name__)
        self.assertEqual(game.REGION, 0x140C)  # (both read it through game)
        self.assertEqual((loot.OPEN, loot.STATUS_GONE, game.MONEY_SEG, game.POWER_BYTES), (0x05D6, (4, 7, 8), 0x3C13, 2))
        self.assertEqual((game.STATUS_NAMES[5], game.STATUS_NAMES[7]), ("Animated", "Dead"))
        self.assertIsNone(icons.fit(None, 0))  # (no Shattered Lands icons put on the sequel's items)
        ravlog.restore_layout()
        self.assertEqual((ring.FREE_THINGS, itemgate.FREE_ITEMS, loot.OPEN, loot.STATUS_GONE, game.MONEY_SEG,
                          game.POWER_BYTES, game.STATUS_NAMES, icons.fit), sl)
        self.assertEqual(game.STATUS_NAMES[5], "Dead")

    def test_a_power_past_255(self):
        """The sequel's power a word: a power 256 (its low byte 0) is no plain weapon's, nor plain gear."""
        rec = bytearray(ravager.ITEM_SIZE)
        struct.pack_into("<H", rec, 0x10, 0x100)
        self.assertEqual(game.item_power(bytes(rec)), 0)  # (SL's byte)
        ravlog.apply_layout()
        self.assertEqual(game.item_power(bytes(rec)), 0x100)

    def test_blast_names_the_sequels_status(self):
        """psiblast's line for one who can't get them back names the sequel's status (7 Dead, not Petrified)."""
        ravlog.apply_layout()
        self.assertEqual(game.STATUS_NAMES.get(7, "down").lower(), "dead")
        self.assertIn("STATUS_NAMES", open(psiblast.__file__).read())


class GateTests(unittest.TestCase):
    """ReadOnlyGuest's writes inside the writable ranges go through its item gate (as GuestMemory's)."""

    class Gate:
        def __init__(self):
            self.opened = 0

        def covers(self, addr, size):
            return addr == 0x100

        def open(self):
            self.opened += 1

    def test_gate(self):
        from test_ravlog import FakeGuest
        view = ravlog.ReadOnlyGuest(FakeGuest())
        view.item_gate = gate = self.Gate()
        view.writable = [(0x100, 2), (0x200, 2)]
        view.write(0x100, b"\1\2")
        view.write(0x200, b"\3\4")
        view.write(0x300, b"\5\6")
        self.assertEqual((gate.opened, view.guest.writes, view.dropped), (1, 2, 1))


class SellBoxTests(unittest.TestCase):
    """RavDiceLog._sell_pass: Shattered Lands' pass (S's offer and sale, dicelog.DiceLog._sell_pass) with DSCLOG2's
    SELL_BOX (found from the header's +1914, DSCLOG2_SAVE_OFF) and the purse's sound writable while it runs."""

    def setUp(self):
        from contextlib import contextmanager
        from unittest import mock
        from test_ravlog import FakeGuest
        self.log = log = ravlog.RavDiceLog(FakeGuest())
        log.tsr_hdr, log.game = 0x9000, object()

        @contextmanager
        def writable(header=()):  # (as the real one: the header's words HEADER writable meanwhile)
            before = log.guest.writable
            log.guest.writable = before + [(log.tsr_hdr + at, 2) for at in header]
            try:
                yield
            finally:
                log.guest.writable = before
        log._items_writable = writable
        self.save_offs = []
        box_at = mock.patch("dsloader.sell.box_at", side_effect=lambda gd, hdr, off: self.save_offs.append(off) or 0x9100)
        box_at.start()
        self.addCleanup(box_at.stop)
        patch = mock.patch("dsloader.dicelog.DiceLog._sell_pass", autospec=True, side_effect=self.pass_)
        patch.start()
        self.addCleanup(patch.stop)
        self.addCleanup(ravlog.restore_layout)  # (RavDiceLog() applies the sequel's layout: SL's back for the rest)

    def pass_(self, log):
        log.guest.write(0x9100 + sell.SB_DONE, struct.pack("<H", 3))
        log.guest.write(0x9100 + sell.SB_TEXT, b"I'll give you 9$\0")
        return ["sold"]

    def word(self, at):
        return struct.unpack("<H", self.log.guest.read(at, 2))[0]

    def test_the_box_writable_while_the_pass_runs(self):
        self.assertEqual(self.log._sell_pass(), ["sold"])
        self.assertEqual(self.save_offs, [ravlog.DSCLOG2_SAVE_OFF])
        self.assertEqual((self.word(0x9100 + sell.SB_DONE), self.log.guest.read(0x9100 + sell.SB_TEXT, 4)), (3, b"I'll"))
        self.log.guest.write(0x9100 + sell.SB_DONE, struct.pack("<H", 4))  # (read only again after it)
        self.assertEqual(self.word(0x9100 + sell.SB_DONE), 3)

    def test_save_off(self):
        """The header word the box is found from: DSCLOG2's save_off (+1914), DSCLOG's at +1888."""
        src = open(ASM).read()
        self.assertRegex(src, r"\+%d\b[^\n]*SAVE_TEXT|save_off[^\n]*\+%d" % (ravlog.DSCLOG2_SAVE_OFF, ravlog.DSCLOG2_SAVE_OFF))


def window_list(mu, at):
    """A writer of the game's open windows at AT (the top one's far address, their count in the word before): the
    ids given, top first, each 156 by 112 at (82, 43)."""
    def write(*ids):
        mu.mem_write(at - 2, struct.pack("<HHH", len(ids), 0x10, 0x7000 if ids else 0))
        for n, i in enumerate(ids):
            window = 0x70010 + n * 0x1000
            mu.mem_write(window + 0x08, struct.pack("<H", i))
            mu.mem_write(window + 0x96, struct.pack("<HH", 82, 43))
            mu.mem_write(window + 0xBE, struct.pack("<HH", 156, 112))
            last = n + 1 == len(ids)
            mu.mem_write(window + 0xEE, struct.pack("<HH", 0 if last else 0x10, 0 if last else 0x7100 + n * 0x100))
    return write


def purged_queue(mu, tail, purge, ds, queue):
    """PICK_PURGE run at TAIL:PURGE over a queue at DS:QUEUE holding, across the end of its bytes, a press the
    game has seen let go, a move, a second click of the left button and a key: the events after it."""
    size, start, at = 80, 60, 0x70000
    mouse = lambda flags: struct.pack("<7H", 2, 14, 0, 294, 183, ds, flags)
    events = [mouse(4), mouse(1), mouse(2), mouse(4), struct.pack("<5H", 1, 10, 0, 0x011B, 0)]
    waiting = b"".join(events)
    ring = bytearray(b"\xEE" * size)
    for n, byte in enumerate(waiting):
        ring[(start + n) % size] = byte
    mu.mem_write(at, bytes(ring))
    mu.mem_write(ds * 16 + queue, struct.pack("<7H", size, size - len(waiting), start, (start + len(waiting)) % size,
                                              0, at >> 4, 1))
    mu.mem_write(0x4000 * 16 + 0x7F0, struct.pack("<H", 0xFFF0))
    for name, value in dict(cs=tail, ds=ds, ss=0x4000, esp=0x7F0, eflags=0x2).items():
        mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
    mu.emu_start(tail * 16 + purge, tail * 16 + 0xFFF0, count=100000)
    ring = mu.mem_read(at, size)
    left = bytes(ring[(start + n) % size] for n in range(len(waiting)))
    return [struct.unpack_from("<H", left, n * 14 + 12)[0] for n in range(4)] + [struct.unpack_from("<H", left, 62)[0]]


class KeyRig:
    """Run the installed helper's key handlers and window loop."""
    asm = ASM
    TSR, GAME_DS, SS = 0x1000, 0x5000, 0x4000

    @classmethod
    def setUpClass(cls):
        from test_dsclog_drawing import build
        exe, cls.sym = build(cls.asm)
        cls.image = exe[struct.unpack_from("<H", exe, 8)[0] * 16:]

    def setUp(self):
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(self.TSR * 16, self.image)
        mu.mem_write(self.TSR * 16 + 0xFFF0, bytes((0xF4,)))
        mu.mem_write(0x46C, struct.pack("<H", 500))
        self.word("pointer_ds", self.GAME_DS)
        self.word("tail_seg", self.TSR + self.sym["TAIL_PARAS"])  # (as installed: OUR_KEY asks PICK_KEY there)
        self.word("map_tick", 500)
        self.word("stats_stamp", 500)  # (the Loader passing)
        self.game(0x05D6, 9999)
        self.game(0x0DAB, 1)  # (on the map)

    def word(self, name, value=None):
        at = self.TSR * 16 + self.sym[name]
        if value is not None:
            self.mu.mem_write(at, struct.pack("<H", value))
        return struct.unpack("<H", self.mu.mem_read(at, 2))[0]

    def game(self, at, value, size=2):
        self.mu.mem_write(self.GAME_DS * 16 + at, value.to_bytes(size, "little"))

    def go(self, routine, frame=b"", **regs):
        mu = self.mu
        mu.mem_write(self.SS * 16 + 0x7F0, struct.pack("<H", 0xFFF0) + frame)
        for name, value in dict(cs=self.TSR, ds=self.GAME_DS, ss=self.SS, esp=0x7F0, eflags=0x2, **regs).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(self.TSR * 16 + self.sym[routine], self.TSR * 16 + 0xFFF0, count=100000)
        return mu.reg_read(r.UC_X86_REG_AX)

    def key(self, key, read=1):
        self.mu.mem_write(self.TSR * 16 + self.sym["mk_read"], bytes((read,)))
        return self.go("our_key", eax=key)

    def tick(self, n):
        self.mu.mem_write(0x46C, struct.pack("<H", struct.unpack("<H", self.mu.mem_read(0x46C, 2))[0] + n))


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class HelperTests(KeyRig, unittest.TestCase):
    """DSCLOG2's LOOT_KEY, SELL_KEY, SHOP_LOOP and MAP_KEY."""

    def test_header(self):
        """DSCLOG's offsets (loot.py's and sell.py's TSR_ fields)."""
        hdr = self.sym["hdr"]
        for name, field in (("loot_seq", loot.TSR_LOOT_SEQ), ("loot_thing", loot.TSR_LOOT_THING),
                            ("loot_mode", loot.TSR_LOOT_MODE), ("sell_seq", sell.TSR_SELL_SEQ),
                            ("sell_member", sell.TSR_SELL_MEMBER), ("sell_merchant", sell.TSR_SELL_MERCHANT),
                            ("shop_at", sell.TSR_SHOP_AT)):
            self.assertEqual(self.sym[name] - hdr, field, name)
        self.assertEqual(struct.unpack_from("<H", self.image, hdr + loot.TSR_LOOT_THING)[0], 0xFFFF)
        for name in ("loot_key", "sell_key", "shop_loop", "map_key", "mk_read", "overhead", "panel_tick", "panel_seg", "sell_asked"):
            self.assertLess(self.sym[name], self.sym["resident_end"], name)
        # (SELL_BOX right after SAVE_TEXT in the tail: sell.box_at finds it there)
        self.assertEqual(self.sym["sell_box"] - self.sym["save_text"], sell.SAVE_TEXT_BYTES)
        self.assertEqual([self.sym[n] - self.sym["sell_box"] for n in ("sb_offer", "sb_kind", "sb_take", "sb_done", "sb_text")],
                         [sell.SB_OFFER, sell.SB_KIND, sell.SB_TAKE, sell.SB_DONE, sell.SB_TEXT])

    def test_loot_key(self):
        self.assertEqual(self.key(0x1474), 0x1474)  # (no window: the game's T)
        self.game(0x05D6, 300)
        self.assertEqual((self.key(0x1474, read=0), self.word("loot_seq")), (0x011B, 0))  # (a peek: not counted)
        self.assertEqual((self.key(0x1474), self.word("loot_seq"), self.word("loot_thing"), self.word("loot_mode")),
                         (0x011B, 1, 300, 0))
        self.assertEqual((self.key(0x1454), self.word("loot_seq")), (0x1454, 1))  # (one pending: the game's key)
        self.word("loot_thing", 0xFFFF)
        self.mu.mem_write(0x417, bytes((2,)))  # (left Shift)
        self.assertEqual((self.key(0x1474), self.word("loot_seq"), self.word("loot_mode")), (0x011B, 2, 1))
        self.word("loot_thing", 0xFFFF)
        self.word("stats_stamp", 100)  # (no Loader: the game's T, the window kept)
        self.assertEqual((self.key(0x1474), self.word("loot_seq")), (0x1474, 2))

    def test_all_keys_taken_while_spells_are_picked(self):
        """The mod's CHOOSE A SPELL at DONE (CR_CAP set): Escape lost the new character, E spoilt the window."""
        for cap in (1, 4, 0):
            self.mu.mem_write(self.TSR * 16 + self.sym["cr_cap"], bytes((cap,)))
            for key in (0x011B, 0x1265, 0x1E61, 0x1474):  # Escape, e, a, t
                self.key(key)
                self.assertEqual(self.mu.reg_read(r.UC_X86_REG_EFLAGS) & 1, 1 if cap else 0, (cap, hex(key)))

    def test_a_pick_window_keeps_keys_and_clicks(self):
        """PICK_KEY, PICK_MOUSE: with a pick window in the game's list (a question over it too) no key and no press
        beside it is the game's."""
        listed = window_list(self.mu, self.GAME_DS * 16 + 0xA105)
        def pressed(x, y, events=2):
            return self.go("pick_mouse", eax=events, ecx=x, edx=y)
        for ids, up in (((), 0), ((3011,), 0), ((17500, 3011), 1), ((9, 17501, 3011), 1), ((3021,), 1), ((3090,), 1), ((17503,), 0)):
            listed(*ids)
            self.key(0x011B)
            self.assertEqual(self.mu.reg_read(r.UC_X86_REG_EFLAGS) & 1, up, ids)
            self.assertEqual([pressed(294, 183), pressed(294, 161, 8), pressed(82, 42), pressed(238, 100)],
                             [0, 0, 0, 0] if up else [2, 8, 2, 2], ids)
            self.assertEqual([pressed(294, 183, 5), pressed(294, 183, 5)], [1 if up else 5, 5], ids)  # (its release)
            self.assertEqual([pressed(82, 43), pressed(237, 154, 8), pressed(294, 183, 0x14)], [2, 8, 0x14], ids)

    def test_a_click_waiting_before_the_picks_is_dropped(self):
        """PICK_PURGE: a quick second click on DONE, waiting in the game's queue, and a key made nothing."""
        self.assertEqual(purged_queue(self.mu, self.TSR + self.sym["TAIL_PARAS"], self.sym["pick_purge"] - self.sym["TAIL_PARAS"] * 16,
                                      self.GAME_DS, 0x33C0), [4, 1, 0, 0, 0])

    def test_shop_loop_and_sell_key(self):
        window_list(self.mu, self.GAME_DS * 16 + 0xA105)(13500)
        self.game(0x143D, 1, 1)
        self.game(0x1A30, 33)
        self.mu.mem_write((self.GAME_DS + 0x3E71 - 0x47E0) * 16 + 0x0B44, struct.pack("<H", 2))
        self.assertEqual(self.key(0x1F73), 0x1F73)  # (no shop's loop yet: the game's S)
        self.go("shop_loop", frame=struct.pack("<HH", self.TSR, 0x0202))
        self.assertEqual((self.word("shop_at"), self.word("shop_passes")), (500, 1))
        flags = struct.unpack("<H", self.mu.mem_read(self.SS * 16 + 0x7F4, 2))[0]
        self.assertEqual(flags & 0x40, 0x40)  # (ZF: the loop goes on, byte [143Dh] 1)
        self.word("stats_stamp", 100)  # (no Loader: the game's S, the shop kept)
        self.assertEqual((self.key(0x1F73), self.word("sell_seq")), (0x1F73, 0))
        self.word("stats_stamp", 500)
        self.assertEqual((self.key(0x1F73, read=0), self.word("sell_seq")), (0x1F73, 0))  # (a peek: not counted)
        self.assertEqual((self.key(0x1F53), self.word("sell_seq"), self.word("sell_member"), self.word("sell_merchant"),
                          self.word("shop_at")), (0x1F53, 1, 2, 33, 0))  # (the key the shop's: it stays open)
        self.assertEqual((self.key(0x1F73), self.word("sell_seq")), (0x1F73, 1))  # (till the loop's next pass: once)
        self.word("sell_asked", 1)  # (its offer shown: SELL_ASK, the game's own code, not run here)
        self.go("shop_loop", frame=struct.pack("<HH", self.TSR, 0x0202))
        flags = struct.unpack("<H", self.mu.mem_read(self.SS * 16 + 0x7F4, 2))[0]
        self.assertEqual((flags & 0x40, self.word("shop_at")), (0x40, 500))
        self.assertEqual((self.key(0x1F73), self.word("sell_seq")), (0x1F73, 2))  # (counted again)
        self.game(0x143D, 0, 1)  # (Escape: the shop shut)
        self.word("shop_at", 0)
        self.go("shop_loop", frame=struct.pack("<HH", self.TSR, 0x0242))
        flags = struct.unpack("<H", self.mu.mem_read(self.SS * 16 + 0x7F4, 2))[0]
        self.assertEqual((flags & 0x40, self.word("shop_at")), (0, 0))  # (ZF clear: the loop ends; no stamp)
        self.mu.mem_write(0x46C, struct.pack("<H", 503))
        self.word("shop_at", 500)
        self.assertEqual((self.key(0x1F73), self.word("sell_seq")), (0x1F73, 2))  # (not run for 3 ticks: no shop)

    def hold(self, on_hlt):
        """SHOP_LOOP run with the shop shut (143Dh 0), each HLT in the routine handed to ON_HLT(n) and
        stepped over: the HLTs counted, and ZF of the flags given back."""
        from unicorn import UC_HOOK_CODE
        start, end = self.TSR * 16 + self.sym["shop_loop"], self.TSR * 16 + self.sym["shop_passes"]
        hlts = []

        def code(mu, addr, size, _):
            if bytes(mu.mem_read(addr, 1)) == b"\xf4":
                hlts.append(addr)
                on_hlt(len(hlts))
                mu.reg_write(r.UC_X86_REG_IP, addr + 1 - self.TSR * 16)
        self.mu.hook_add(UC_HOOK_CODE, code, begin=start, end=end)
        self.game(0x143D, 0, 1)
        self.go("shop_loop", frame=struct.pack("<HH", self.TSR, 0x0242))
        return len(hlts), struct.unpack("<H", self.mu.mem_read(self.SS * 16 + 0x7F4, 2))[0] & 0x40

    def test_the_way_out_is_never_held(self):
        """The shop shut (Escape, after S or not): its loop's way out never held (S shut it, held till the
        Loader had sold, before 2026-12-06)."""
        window_list(self.mu, self.GAME_DS * 16 + 0xA105)(13500)
        self.game(0x143D, 1, 1)
        self.go("shop_loop", frame=struct.pack("<HH", self.TSR, 0x0202))
        self.key(0x1F73)
        self.assertEqual(self.key(0x011B), 0x011B)
        self.assertEqual(self.hold(lambda n: self.tick(10)), (0, 0))

    def test_map_key(self):
        def mk(key, read=1):
            self.mu.mem_write(self.TSR * 16 + self.sym["mk_read"], bytes((read,)))
            return self.go("map_key", eax=key)
        self.game(0x0D9C, 1)  # (LOOP_ON: nothing over the map, however long ago its loop ran: #1946)
        self.mu.mem_write(0x46C, struct.pack("<H", 540))
        self.assertEqual(mk(0x326D, read=0), 0x186F)  # (M on the map: O, the overhead map)
        self.assertEqual(self.mu.mem_read(self.TSR * 16 + self.sym["overhead"], 1), b"\0")
        self.assertEqual(mk(0x326D), 0x186F)
        self.assertEqual(self.mu.mem_read(self.TSR * 16 + self.sym["overhead"], 1), b"m")
        self.game(0x0D9C, 0)  # (LOOP_ON: the map up)
        self.assertEqual(mk(0x324D), 0x011B)  # (M again: Escape)
        self.assertEqual(mk(0x1675), 0x1675)  # (U on the overhead map: the game's)
        self.game(0x0D9C, 1)
        self.assertEqual(mk(0x1769), 0x1769)  # (I on the map: the game's, OVERHEAD 'i')
        self.game(0x0D9C, 0)
        self.assertEqual(mk(0x1769), 0x011B)  # (I on the inventory: Escape)
        self.assertEqual(mk(0x1675), 0x1675)  # (U there: the game switches; OVERHEAD 'u')
        self.assertEqual(mk(0x1675), 0x011B)
        self.game(0x0D9C, 1)  # (the map again)
        self.assertEqual(mk(0x186F, read=0), 0xFFFF)  # (O on the map: the world map's key, OUR_KEY takes it; M is the area map's)
        self.assertEqual((mk(0x184F), self.mu.mem_read(self.TSR * 16 + self.sym["overhead"], 1)), (0xFFFF, b"u"))
        self.assertEqual(mk(0x1769), 0x1769)
        self.game(0x0D9C, 0)  # (O over the inventory: the game's, OVERHEAD kept)
        self.assertEqual((mk(0x186F), self.mu.mem_read(self.TSR * 16 + self.sym["overhead"], 1)), (0x186F, b"i"))
        for key in (0x011B, 0x0332, 0x3920, 0x1C0D, 0x0F09):  # (Escape shut an item's box, 2 picked a member, Tab: I still closes, #1975, #1985)
            self.assertEqual(mk(key), key)
            self.assertEqual(mk(0x1769), 0x011B)
        self.assertEqual(mk(0x2F76), 0x2F76)  # (V: another screen may be up)
        self.assertEqual(mk(0x1769), 0x1769)
        # the loop runs once more before the screen comes up (a busy computer): its key still closes it (#1946's play)
        self.mu.mem_write(self.TSR * 16 + self.sym["panel_seg"], b"\0\0")
        for passes, answer in ((1, 0x011B), (2, 0x324D)):
            self.game(0x0D9C, 1)
            mk(0x326D)
            for _ in range(passes):
                self.go("panel_tick")
            self.game(0x0D9C, 0)
            self.assertEqual(mk(0x324D), answer)
        # I or U pressed while a map loads (#2010): the game keeps the key and opens the screen once the map is there; the
        # same key then closes it, by the window in front. A shop has the inventory's window too: I there stays the game's
        front = window_list(self.mu, self.GAME_DS * 16 + 0xA105)
        self.assertEqual(mk(0x2F76), 0x2F76)
        for key, other, window in ((0x1769, 0x1675, 13500), (0x1675, 0x1769, 11500)):
            front(19501)  # (the map's window: loading)
            self.assertEqual((mk(key), mk(key)), (key, key))
            front(window)
            self.assertEqual((mk(0x2F76), mk(key, read=0), mk(key), mk(other)), (0x2F76, 0x011B, 0x011B, other))
        front(13500)
        self.game(0x143D, 1, 1)
        self.assertEqual((mk(0x2F76), mk(0x1769)), (0x2F76, 0x1769))


class PatchTests(unittest.TestCase):
    def test_site(self):
        p = next(p for p in ravager.PATCHES if p.name == "shop_loop")
        self.assertEqual((p.offset, p.original.hex(), p.replacement),
                         (0x88D99, "803e3d1401", bytes((0xCD, ravager.VEC_SITE, 82, 0x90, 0x90))))
        src = open(ASM).read()
        self.assertRegex(src, r"\n        dw shop_loop +; 82 SITE_SHOP_LOOP")
        int16 = src[src.index("\nint16:"):]
        self.assertEqual(int16[:int16.index("\nour_key:")].count("call map_key"), 2)  # (a peek and a read)
        ours = src[src.index("\nour_key:"):]
        self.assertIn("cmp ax, KEY_NONE", ours[:ours.index("call loot_key")])  # (MAP_KEY's pages' keys, taken first)
        self.assertLess(ours.index("call loot_key"), ours.index("call qs_key"))
        tick = src[src.index("\npanel_tick:"):]
        self.assertIn("shr word [cs:overhead], 8", tick[:300])

    @unittest.skipUnless(WOTR, "DSUN_WOTR (the sequel's folder) not given")
    def test_the_games_bytes(self):
        """The sequel's program where the port reads and writes: the shop's loop and its flag, the container's
        window, the allocator's free lists, the item table's size, the money, the status names."""
        with open(os.path.join(WOTR, "DSUN.EXE"), "rb") as f:
            exe = f.read()
        self.assertEqual(exe[0x88D52:0x88D58], bytes.fromhex("558bec83ec18"))  # (the shop's loop)
        self.assertEqual(exe[0x88D99:0x88DA0], bytes.fromhex("803e3d140174ba"))  # (its test, je back)
        self.assertEqual(exe[0x7BCA6:0x7BCAB], bytes.fromhex("c6063d1401"))  # (a merchant's shop: 143Dh 1)
        self.assertEqual(exe[0x7BCAD:0x7BCB3], bytes.fromhex("c706301a0f27"))  # (none: 1A30h 9999)
        self.assertEqual(exe[0x607E8:0x607EE], bytes.fromhex("c706d6050f27"))  # (the container's window shut)
        self.assertEqual(exe[0x23234:0x23237], bytes.fromhex("68ef56"))  # (the free things' list)
        self.assertEqual(exe[0x23252:0x23256], bytes.fromhex("ff06c655"))  # (... and the count out)
        self.assertEqual(exe[0x2349C:0x2349F], bytes.fromhex("a3f35a"))  # (the free item records)
        self.assertEqual(exe[0x72FF7:0x72FFD], bytes.fromhex("6668f0230000"))  # (400 item records of 17h bytes)
        self.assertEqual(exe[0x91021:0x91026], bytes.fromhex("6626a15703"))  # (the money, 2E8h:357h)
        self.assertEqual(struct.unpack_from("<H", exe, 0x4B080 + 0x2E8)[0], 0x3C13)
        data = 0x5200 + ravager.DGROUP * 16
        names = []
        for n in range(9):
            off, = struct.unpack_from("<H", exe, data + 0x1463 + 4 * n)
            names.append(exe[data + off:data + off + 12].split(b"\0")[0].decode())
        ravlog.apply_layout()
        try:
            self.assertEqual(names, [game.STATUS_NAMES[n] for n in range(9)])
        finally:
            ravlog.restore_layout()


if __name__ == "__main__":
    unittest.main()
