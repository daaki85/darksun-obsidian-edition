"""DSCLOG2's STATS in Wake of the Ravager (run in an emulated CPU): the inventory panel and View Character show
THAC0, the saves and a thief's skills as they stand, the Loader's numbers (RS_CHAR, RS_VIEW, RS_THIEF, and a
ranger's move silently and hide in shadows, RS_RANGER), as Shattered Lands' DSCLOG has them from its STATS;
asked for fresh as a screen is drawn (RS_SYNC, the header's +166 and +168), and the sheet's own while the Loader
is silent. And the Loader's side: ravlog.RavDiceLog writes them where the helper reads them. Needs nasm and
unicorn, else skipped."""

import os
import shutil
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import dicelog  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_CODE, UC_HOOK_INSN, UC_HOOK_MEM_READ
    from unicorn import x86_const as r
except ImportError:
    Uc = None

ASM = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos", "dsclog2.asm")
TSR, GAME_DS, SS = 0x1000, 0x5000, 0x4000
STUB, DRAW = 0xFF00, 0xFE00  # (in the segment's last bytes: a TAIL_CALL to the routine and a HLT; the text routine)
NOW = 1000  # (the BIOS timer)
SIZE = dicelog.STATS_HEAD


def entry(thac0, saves, kind=0, skills=(0,) * 6):
    out = struct.pack("<Bb5Bx", 1, thac0, *saves) + bytes(9)
    return out + bytes([kind]) + bytes(skills)


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class StatsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from test_dsclog_drawing import build
        exe, cls.sym = build(ASM)
        cls.image = exe[struct.unpack_from("<H", exe, 8)[0] * 16:]
        cls.hdr = cls.image.find(b"DSCLOGR1")

    def machine(self, stamp=NOW - 5, synced=True, answer=True):
        """A CPU with the helper at TSR, the Loader's stamp STAMP; SYNCED: STATS asked for this screen already
        (RS_SYNC skips); ANSWER: the Loader answers a request at once (else never)."""
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, self.image)
        mu.mem_write(0x46C, struct.pack("<H", NOW))
        mu.mem_write(TSR * 16 + self.hdr + 164, struct.pack("<H", stamp & 0xFFFF))
        mu.mem_write(self.tail("rs_sync_at"), struct.pack("<H", NOW if synced else 0))
        mu.mem_write(TSR * 16 + self.sym["c_draw"], struct.pack("<HH", DRAW, TSR))
        mu.mem_write(TSR * 16 + DRAW, bytes((0xCB,)))  # (retf)
        self.drawn = []
        mu.hook_add(UC_HOOK_CODE, lambda uc, a, s, d: self.drawn.append(self.text(uc)), None,
                    TSR * 16 + DRAW, TSR * 16 + DRAW)
        self.seconds = 0
        def rtc(uc, port, size, data):  # (the real-time clock's second: a new one each read)
            self.seconds += 1
            return self.seconds & 0x3F
        mu.hook_add(UC_HOOK_INSN, rtc, None, 1, 0, r.UC_X86_INS_IN)
        req, reply = TSR * 16 + self.hdr + 166, TSR * 16 + self.hdr + 168
        def loader(uc, access, address, size, value, data):
            if answer:
                uc.mem_write(reply, bytes(uc.mem_read(req, 2)))
        mu.hook_add(UC_HOOK_MEM_READ, loader, None, reply, reply + 1)
        return mu

    def tail(self, name):
        return TSR * 16 + self.sym[name]

    def text(self, uc):
        """The text the game's routine was asked to draw (c_draw_line's far pointer, under the window)."""
        sp = uc.reg_read(r.UC_X86_REG_SP)
        off, seg = struct.unpack("<HH", uc.mem_read(SS * 16 + sp + 28, 4))
        raw = bytes(uc.mem_read(seg * 16 + off, 12))
        return raw.split(b"\0")[0].decode()

    def call_tail(self, mu, routine, **regs):
        """ROUTINE (the tail's) through TAIL_CALL, as PROBE_CHAR and PROBE_VIEW call it."""
        tail_call = self.sym["tail_call"]
        rel = (tail_call - (STUB + 6)) & 0xFFFF
        code = b"\x68" + struct.pack("<H", self.sym[routine] - self.sym["TAIL_PARAS"] * 16) + b"\xE8" \
            + struct.pack("<H", rel) + b"\xF4"
        mu.mem_write(TSR * 16 + STUB, code)
        values = dict(cs=TSR, ds=GAME_DS, ss=SS, esp=0x7FC, eflags=0x202, ebx=0x1111, esi=0x2222, edi=0x3333)
        values.update(regs)
        for name, value in values.items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(TSR * 16 + STUB, TSR * 16 + STUB + 6, count=500000)

    def put(self, mu, who, data, vals=b"\x14\x0d\x0e\x0f\x10\x11\0\0"):
        mu.mem_write(TSR * 16 + self.sym["c_who"], struct.pack("<H", who))
        mu.mem_write(TSR * 16 + self.sym["c_vals"], vals)
        mu.mem_write(self.tail("rstats") + who * SIZE, data)

    def vals(self, mu, n=6):
        return list(struct.unpack(f"{n}b", mu.mem_read(TSR * 16 + self.sym["c_vals"], n)))

    def test_header(self):
        """STATS' offset at +162 (the tail's), the request and the reply at +166, +168 where dicelog has them."""
        hdr = self.image[self.hdr:]
        self.assertEqual(struct.unpack_from("<H", hdr, dicelog.TSR_STATS_OFF)[0],
                         self.sym["rstats"] - self.sym["TAIL_PARAS"] * 16)
        self.assertEqual((dicelog.TSR_STATS_REQ, dicelog.TSR_STATS_REPLY), (166, 168))
        self.assertEqual(self.sym["stats_req"], self.hdr + 166)
        self.assertEqual(self.sym["stats_reply"], self.hdr + 168)

    def test_panel(self):
        """RS_CHAR: the Loader's THAC0 and saves in C_VALS for the character on show; the sheet's (as left) with
        the Loader silent for 5 seconds or the entry not in use; registers kept."""
        mu = self.machine()
        self.put(mu, 2, entry(-3, (5, 6, 7, 8, 9)))
        self.call_tail(mu, "rs_char")
        self.assertEqual(self.vals(mu), [-3, 5, 6, 7, 8, 9])
        self.assertEqual([mu.reg_read(getattr(r, "UC_X86_REG_" + n)) for n in ("BX", "SI", "DI")], [0x1111, 0x2222, 0x3333])
        for mu, data in ((self.machine(stamp=NOW - 91), entry(-3, (5, 6, 7, 8, 9))), (self.machine(), bytes(SIZE))):
            self.put(mu, 1, data)
            self.call_tail(mu, "rs_char")
            self.assertEqual(self.vals(mu), [20, 13, 14, 15, 16, 17])

    def test_view(self):
        """RS_VIEW: AL the Loader's THAC0 and C_VALS its five saves; AL as given without them."""
        mu = self.machine()
        self.put(mu, 0, entry(4, (2, 3, 4, 5, 6)), vals=bytes(range(10, 18)))
        self.call_tail(mu, "rs_view", eax=0x7714)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_AX), 0x7704)
        self.assertEqual(self.vals(mu, 5), [2, 3, 4, 5, 6])
        mu = self.machine(stamp=NOW - 200)
        self.put(mu, 0, entry(4, (2, 3, 4, 5, 6)), vals=bytes(range(10, 18)))
        self.call_tail(mu, "rs_view", eax=0x7714)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_AX), 0x7714)
        self.assertEqual(self.vals(mu, 5), [10, 11, 12, 13, 14])

    def test_thief(self):
        """RS_THIEF: the six skills the Loader's for a thief's entry, the panel's own for any other."""
        mu = self.machine()
        self.put(mu, 3, entry(10, (1,) * 5, 1, (45, 50, 35, 60, 70, 88)), vals=bytes((1, 2, 3, 4, 5, 6, 7, 8)))
        self.call_tail(mu, "rs_thief")
        self.assertEqual(self.vals(mu), [45, 50, 35, 60, 70, 88])
        mu = self.machine()
        self.put(mu, 3, entry(10, (1,) * 5, 0, (45, 50, 35, 60, 70, 88)), vals=bytes((1, 2, 3, 4, 5, 6, 7, 8)))
        self.call_tail(mu, "rs_thief")
        self.assertEqual(self.vals(mu), [1, 2, 3, 4, 5, 6])

    def test_ranger(self):
        """RS_RANGER: a ranger's move silently and hide in shadows drawn in the thief's places (each its label and
        its number); nothing for anyone else."""
        mu = self.machine()
        self.put(mu, 1, entry(10, (1,) * 5, dicelog.STATS_RANGER, (0, 0, 0, 33, 41, 0)))
        self.call_tail(mu, "rs_ranger")
        self.assertEqual(self.vals(mu, 2), [33, 41])
        self.assertEqual(len(self.drawn), 4)
        self.assertEqual(self.drawn[1::2], ["33", "41"])
        mu = self.machine()
        self.put(mu, 1, entry(10, (1,) * 5, 1, (0, 0, 0, 33, 41, 0)))
        self.call_tail(mu, "rs_ranger")
        self.assertEqual(self.drawn, [])

    def test_sync(self):
        """RS_SYNC: the screen's first lines ask the Loader (+166 counted up) and wait for its answer (+168 the
        same), once for the screen; with no answer the wait ends (the real-time clock's second twice changed)."""
        hdr = TSR * 16 + self.hdr
        mu = self.machine(synced=False)
        self.put(mu, 0, entry(-1, (5, 6, 7, 8, 9)))
        self.call_tail(mu, "rs_char")
        req, reply = struct.unpack("<HH", mu.mem_read(hdr + 166, 4))
        self.assertEqual((req, reply), (1, 1))
        self.assertEqual(struct.unpack("<H", mu.mem_read(self.tail("rs_sync_at"), 2))[0], NOW)
        self.call_tail(mu, "rs_view")
        self.assertEqual(struct.unpack("<H", mu.mem_read(hdr + 166, 2))[0], 1)  # (not again for the screen)
        mu = self.machine(synced=False, answer=False)
        self.put(mu, 0, entry(-1, (5, 6, 7, 8, 9)))
        self.call_tail(mu, "rs_char")
        self.assertEqual(struct.unpack("<HH", mu.mem_read(hdr + 166, 4)), (1, 0))
        self.assertEqual(self.vals(mu), [-1, 5, 6, 7, 8, 9])  # (the numbers it has)
        mu = self.machine(stamp=NOW - 91, synced=False)
        self.put(mu, 0, entry(-1, (5, 6, 7, 8, 9)))
        self.call_tail(mu, "rs_char")
        self.assertEqual(struct.unpack("<H", mu.mem_read(hdr + 166, 2))[0], 0)  # (the Loader silent: not asked)

    def weapon(self, mu, member, item, lines=2, stats=None):
        """RS_WEAPON (site 104) as the game reaches it after a weapon's lines: AX LINES, creature MEMBER, the list's
        entry's item ITEM; (what was drawn, AX after, SP after)."""
        game, back, bp, sp = 0x7000, 0x100, 0x600, 0x500
        mu.mem_write(game * 16 + back, b"\xF4")
        mu.mem_write(game * 16 + back - 3 + 0x7AF80 - 0x7AE9B, struct.pack("<HH", DRAW, TSR))
        mu.mem_write(SS * 16 + sp, struct.pack("<HHH", back, game, 0x202))
        frame = {0x0A: member, 0x0E: 0x50, 0x10: 0x11, 0x12: 0x22}
        for off, value in frame.items():
            mu.mem_write(SS * 16 + bp + off, struct.pack("<H", value))
        mu.mem_write(SS * 16 + bp + 6, struct.pack("<HH", 0x1234, 0x5678))
        mu.mem_write(SS * 16 + bp - 2, struct.pack("<H", 3))
        mu.mem_write(SS * 16 + bp + 3 * 10 - 0x330, struct.pack("<H", item))
        self.calls = []
        def drawn(uc, a, s, d):  # (the line routine's arguments: the window, the text, x, y, the colours)
            args = struct.unpack("<8H", uc.mem_read(SS * 16 + uc.reg_read(r.UC_X86_REG_SP) + 4, 16))
            text = bytes(uc.mem_read(args[3] * 16 + args[2], 8)).split(b"\0")[0].decode()
            self.calls.append((text,) + args[:2] + args[4:])
        mu.hook_add(UC_HOOK_CODE, drawn, None, TSR * 16 + DRAW, TSR * 16 + DRAW)
        for name, value in dict(cs=TSR, ds=GAME_DS, ss=SS, esp=sp, ebp=bp, eflags=0x2, eax=lines).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(TSR * 16 + self.sym["rs_weapon_s"], game * 16 + back, count=500000)
        return [c[0] for c in self.calls], mu.reg_read(r.UC_X86_REG_AX), mu.reg_read(r.UC_X86_REG_SP)

    def test_weapon(self):
        """RS_WEAPON: a weapon's THAC0 at the right of its last line ("T12", x 12Ah), for arrows the missile
        weapon's; nothing for an item not in STATS (carried), no lines, a monster, or the Loader silent; the add done, AX kept."""
        items = 0x9000
        def machine(stamp=NOW - 5):
            mu = self.machine(stamp=stamp)
            mu.mem_write(GAME_DS * 16 + 0x19C1, struct.pack("<HH", 0, items))
            for item, slot in ((5, 3), (7, 1), (8, 2), (6, 255)):
                mu.mem_write(items * 16 + item * 0x17 + 0x13, bytes((slot,)))
            data = bytearray(entry(15, (1,) * 5))
            struct.pack_into("<3H3b", data, 8, 5, 9999, 8, 12, 0, -2)
            self.put(mu, 1, bytes(data))
            return mu
        drawn, ax, sp = self.weapon(machine(), 1, 5)
        self.assertEqual((drawn, ax, sp), (["T12"], 2, 0x500 + 6 + 0x12))
        self.assertEqual(self.calls[0][1:], (0x1234, 0x5678, 0x12A, 0x50 + 7, 0x11, 0x22))  # (y: the last of two lines)
        self.assertEqual(self.weapon(machine(), 1, 7, lines=1)[0], ["T-2"])  # (arrows: the bow's)
        for mu, member, item, lines in ((machine(), 1, 6, 1), (machine(), 1, 5, 0), (machine(), 5, 5, 1),
                                        (machine(stamp=NOW - 300), 1, 5, 1)):
            with self.subTest(member=member, item=item, lines=lines):
                drawn, ax, sp = self.weapon(mu, member, item, lines)
                self.assertEqual((drawn, ax, sp), ([], lines, 0x500 + 6 + 0x12))


class LoaderTests(unittest.TestCase):
    """ravlog.RavDiceLog._write_stats_now: stats_head's four entries into the tail at the header's +162, and the
    stamp, through the read-only view's ranges; nothing without the field (an older helper)."""

    def log(self, off):
        from dsloader import ravlog
        ravlog.apply_layout()
        self.addCleanup(ravlog.restore_layout)
        mem = bytearray(0x30000)

        class Guest:
            def read(self, addr, size):
                return bytes(mem[addr:addr + size])

            def write(self, addr, data):
                mem[addr:addr + len(data)] = data

        log = object.__new__(ravlog.RavDiceLog)
        log.guest = ravlog.ReadOnlyGuest(Guest())
        log.tsr_hdr = 0x10000
        log.game = object()
        log._rav_stats_written = None
        log.stats_head = lambda member: bytes([1, member]) + bytes(SIZE - 2)
        struct.pack_into("<H", mem, 0x10000 + 1834, 0x2000)  # (the tail's segment)
        struct.pack_into("<H", mem, 0x10000 + dicelog.TSR_STATS_OFF, off)
        struct.pack_into("<H", mem, dicelog.BIOS_TIMER, 4321)
        return log, mem

    def test_written(self):
        log, mem = self.log(0x100)
        log._write_stats_now()
        self.assertEqual(bytes(mem[0x20100:0x20100 + 4 * SIZE]),
                         b"".join(bytes([1, m]) + bytes(SIZE - 2) for m in range(4)))
        self.assertEqual(struct.unpack_from("<H", mem, 0x10000 + dicelog.TSR_STATS_STAMP)[0], 4321)
        self.assertEqual(log.guest.dropped, 0)

    def test_older_helper(self):
        log, mem = self.log(0)
        log._write_stats_now()
        self.assertEqual(struct.unpack_from("<H", mem, 0x10000 + dicelog.TSR_STATS_STAMP)[0], 0)
        self.assertEqual(bytes(mem[0x20000:0x20200]), bytes(0x200))


if __name__ == "__main__":
    unittest.main()
