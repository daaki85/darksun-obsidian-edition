"""Three of the original games' faults that ElWardoLoco's Preserver decompile found, mended in both games (gamepatch's and
ravager's use_sign_own_plus, spell_queue_full, timed_events_full): the spell sign on an item's box read another
item's plus, a seventh spell waiting for a blow's end called itself for ever, and a timed event past the
list's 100 was dropped, so that spell never ended. The routines run in an emulated CPU (needs unicorn); the game's
own bytes come from DSUN_SL and DSUN_WOTR, each game skipped without its folder."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dsloader import gamepatch, ravager  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:  # pragma: no cover
    Uc = None

NAMES = ("use_sign_own_plus", "spell_queue_full", "timed_events_full")
CS, DS, SS, LIST, OUT = 0x1000, 0x5000, 0x4000, 0x7000, 0xFFF0


class Game:
    """One game's places: the routines' file offsets and their data's DS offsets."""

    def __init__(self, name, folder, patches, **at):
        self.name, self.folder, self.patches = name, folder, {p.name: p for p in patches}
        self.__dict__.update(at)

    def exe(self):
        path = os.path.join(os.environ.get(self.folder, ""), "DSUN.EXE")
        return bytearray(open(path, "rb").read()) if os.environ.get(self.folder) else None


GAMES = (
    Game("Shattered Lands", "DSUN_SL", gamepatch.PATCHES, sign=0x8B13A, queue=0x790D2, queue_end=0x7911C, waiting=0x1E74,
         add=0x27C7D, add_end=0x27DB5, place=0x27D4A, move=0x27D2E, copy=0x27DA4, remove=0x27A7C,
         lists=0x2FBE, counts=0x2FC6, most=0x2FCA),
    Game("Wake of the Ravager", "DSUN_WOTR", ravager.PATCHES, sign=0x9943F, queue=0x65591, queue_end=0x655E2, waiting=0x0915,
         add=0x2C5C9, add_end=0x2C701, place=0x2C696, move=0x2C67A, copy=0x2C6F0, remove=0x2C3D2,
         lists=0x2A63, counts=0x2A6B, most=0x2A6F),
)


def relative(code, at, start):
    """Where the near jump or call at AT in CODE (its first byte at START) goes; its offset is the last two bytes of
    a 3-byte E8h or E9h or a 4-byte 0Fh 8xh."""
    skip = 2 if code[at] == 0x0F else 1
    return start + at + skip + 2 + struct.unpack_from("<h", code, at + skip)[0]


class Patches(unittest.TestCase):
    def test_places_and_lengths(self):
        for game in GAMES:
            with self.subTest(game.name):
                sign, queue, events = (game.patches[n] for n in NAMES)
                for p in (sign, queue, events):
                    self.assertEqual(len(p.original), len(p.replacement), p.name)
                self.assertEqual(sign.offset, game.sign)
                self.assertEqual(sign.replacement[:2], bytes.fromhex("8bc6"))  # mov ax,si: the item, not its type
                self.assertEqual(sign.replacement[2:], sign.original[2:])
                self.assertEqual(queue.replacement[0], 0xEB)
                self.assertEqual(queue.offset + 2 + queue.replacement[1], game.queue_end)
                self.assertEqual(events.offset, game.add + 4)
                # up to the far call that moves the later events: its segment word is fixed up at the start
                self.assertEqual(events.offset + len(events.replacement), game.move)

    def test_the_new_code_goes_where_it_should(self):
        for game in GAMES:
            with self.subTest(game.name):
                p = game.patches["timed_events_full"]
                code = p.replacement
                calls = [relative(code, i, p.offset) for i in range(len(code) - 2) if code[i - 1:i + 1] == b"\x0e\xe8"]
                self.assertEqual(calls, [game.remove])
                out = [relative(code, i, p.offset) for i in range(len(code) - 3)
                       if code[i] == 0x0F and code[i + 1] in (0x8D, 0x8F)]
                self.assertEqual(out, [game.add_end] * 3)

    def test_the_games_bytes(self):
        for game in GAMES:
            exe = game.exe()
            if exe is None:
                continue
            for name in NAMES:
                p = game.patches[name]
                self.assertEqual(bytes(exe[p.offset:p.offset + len(p.original)]), p.original, (game.name, name))


@unittest.skipIf(Uc is None, "needs unicorn")
class Emulated(unittest.TestCase):
    """The routines run with the game's far calls (the block move, the copy) and the routine that ends an event
    done here in Python."""

    def machine(self, game, patched):
        exe = game.exe()
        if exe is None:
            self.skipTest(game.folder + " names no game folder")
        if patched:
            for name in NAMES:
                p = game.patches[name]
                exe[p.offset:p.offset + len(p.original)] = p.replacement
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        return mu, exe

    def call(self, mu, start, args, steps=200000):
        """The far routine at START (in CS) called with ARGS (words, the first pushed last); True if it came back."""
        sp = 0xF000
        frame = struct.pack("<HH", OUT, CS) + b"".join(struct.pack("<H", a & 0xFFFF) for a in args)
        mu.mem_write(SS * 16 + sp, frame)
        for reg, value in ((r.UC_X86_REG_CS, CS), (r.UC_X86_REG_DS, DS), (r.UC_X86_REG_SS, SS), (r.UC_X86_REG_SP, sp),
                           (r.UC_X86_REG_BP, 0x1234), (r.UC_X86_REG_SI, 0x5678), (r.UC_X86_REG_DI, 0x9ABC)):
            mu.reg_write(reg, value)
        mu.emu_start(CS * 16 + start, CS * 16 + OUT, count=steps)
        back = mu.reg_read(r.UC_X86_REG_IP) == OUT
        if back:
            self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_BP, r.UC_X86_REG_SI, r.UC_X86_REG_DI)],
                             [0x1234, 0x5678, 0x9ABC])
            self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), sp + 4)
        return back

    # -- the spells waiting for a blow's end

    def queue(self, game, patched, waiting):
        mu, exe = self.machine(game, patched)
        base = game.queue - 0x100
        mu.mem_write(CS * 16, bytes(exe[base:base + 0x3000]))
        mu.mem_write(DS * 16 + game.waiting, struct.pack("b", waiting))
        back = self.call(mu, game.queue - base, (17, 0, 78, 6), 20000)
        return back, struct.unpack("b", mu.mem_read(DS * 16 + game.waiting, 1))[0]

    def test_a_seventh_spell_is_left_out(self):
        for game in GAMES:
            with self.subTest(game.name):
                self.assertEqual(self.queue(game, True, -1), (True, 0))
                self.assertEqual(self.queue(game, True, 4), (True, 5))  # the sixth goes in
                self.assertEqual(self.queue(game, True, 5), (True, 5))  # the seventh doesn't
                self.assertFalse(self.queue(game, False, 5)[0])  # the game's own never comes back

    # -- the timed events

    def add_event(self, game, patched, events, new, which=0):
        """The first list holding EVENTS ((time, kind, owner, handle)), NEW added: the list after, and those ended."""
        mu, exe = self.machine(game, patched)
        base = game.remove - 0x100
        mu.mem_write(CS * 16, bytes(exe[base:base + 0x1000]))
        pack = lambda e: struct.pack("<iBhB", *e) + bytes(9)  # noqa: E731
        lists = {0: list(events), 1: []}
        mu.mem_write(DS * 16 + game.lists, struct.pack("<HHHH", 0x352, LIST, 0, LIST))
        mu.mem_write(DS * 16 + game.most, struct.pack("<HH", 100, 50))
        ended, guard = [], b"\xA5" * 64
        at = {0: LIST * 16 + 0x352, 1: LIST * 16}
        mu.mem_write(at[0], b"".join(map(pack, events)))
        mu.mem_write(at[0] + 100 * 17, guard)
        mu.mem_write(DS * 16 + game.counts, struct.pack("<HH", len(lists[0]), 0))
        mu.mem_write(SS * 16 + 0x100, struct.pack("<hB", *new[2:]) + bytes(9))

        def stack(n):
            sp = mu.reg_read(r.UC_X86_REG_SP)
            return struct.unpack("<%dH" % n, mu.mem_read(SS * 16 + sp, 2 * n))

        def jump(ip, sp_up):
            mu.reg_write(r.UC_X86_REG_SP, mu.reg_read(r.UC_X86_REG_SP) + sp_up)
            mu.reg_write(r.UC_X86_REG_CX, 0xDEAD)  # (what a routine may leave)
            mu.reg_write(r.UC_X86_REG_DX, 0xDEAD)
            mu.reg_write(r.UC_X86_REG_IP, ip)

        def hook(_mu, address, _size, _data):
            ip = address - CS * 16
            if ip == game.move - base:  # memmove(to, from, long size), the caller drops the arguments
                to, to_seg, frm, frm_seg, size, high = stack(6)
                self.assertEqual(high, 0)
                mu.mem_write(to_seg * 16 + to, bytes(mu.mem_read(frm_seg * 16 + frm, size)))
                jump(ip + 5, 0)
            elif ip == game.copy - base:  # the copy of CX bytes from a far pointer to one, which drops both
                frm, frm_seg, to, to_seg = stack(4)
                mu.mem_write(to_seg * 16 + to, bytes(mu.mem_read(frm_seg * 16 + frm, mu.reg_read(r.UC_X86_REG_CX))))
                jump(ip + 5, 8)
            elif ip == game.remove - base:  # the routine that ends an event early: owner, kind, its data, 0
                back, _cs, owner, kind, off, seg, last = stack(7)
                handle = mu.mem_read(seg * 16 + off + 2, 1)[0]
                self.assertEqual((kind, last), (7, 0))
                n = struct.unpack("<H", mu.mem_read(DS * 16 + game.counts, 2))[0]
                now = [struct.unpack("<iBhB", mu.mem_read(at[0] + i * 17, 8)) for i in range(n)]
                hit = next(i for i, e in enumerate(now) if e[1:] == (7, struct.unpack("<h", struct.pack("<H", owner))[0], handle))
                ended.append(now.pop(hit))
                mu.mem_write(at[0], b"".join(map(pack, now)))
                mu.mem_write(DS * 16 + game.counts, struct.pack("<H", len(now)))
                jump(back, 4)

        mu.hook_add(UC_HOOK_CODE, hook)
        time = struct.unpack("<HH", struct.pack("<i", new[0]))
        self.assertTrue(self.call(mu, game.add - base, (which, *time, new[1], 0x100, SS)))
        self.assertEqual(bytes(mu.mem_read(at[0] + 100 * 17, 64)), guard)
        counts = struct.unpack("<HH", mu.mem_read(DS * 16 + game.counts, 4))
        return [struct.unpack("<iBhB", mu.mem_read(at[which] + i * 17, 8)) for i in range(counts[which])], ended

    def full(self, first_kind=7):
        return [(1000 + 10 * i, 3 if i < 2 and first_kind == 3 else 7, i % 9, 100 + i % 100) for i in range(100)]

    def test_events_go_in_by_time_as_before(self):
        some = [(10, 7, 1, 1), (20, 3, 2, 2), (20, 7, 3, 3), (70000, 7, 4, 4)]
        for game in GAMES:
            for events in ([], some):
                for time in (5, 10, 20, 25, 70000, 70001, -3):
                    with self.subTest(game.name, time=time, held=len(events)):
                        new = (time, 7, 0, 9)
                        want = sorted(events + [new], key=lambda e: e[0])
                        for patched in (False, True):
                            self.assertEqual(self.add_event(game, patched, events, new), (want, []))
                        self.assertEqual(self.add_event(game, True, events, new, which=1), ([new], []))

    def test_what_the_game_refuses_is_still_refused(self):
        for game in GAMES:
            with self.subTest(game.name):
                self.assertEqual(self.add_event(game, True, [], (5, 10, 0, 1)), ([], []))  # (a kind past 9)

    def test_a_full_list_ends_the_soonest_effect(self):
        for game in GAMES:
            for time in (500, 1005, 1500, 9999):
                with self.subTest(game.name, time=time):
                    new, held = (time, 7, 3, 250), self.full()
                    self.assertEqual(self.add_event(game, False, held, new), (held, []))  # the game's own: dropped
                    after, ended = self.add_event(game, True, held, new)
                    self.assertEqual(ended, held[:1])
                    self.assertEqual(after, sorted(held[1:] + [new], key=lambda e: e[0]))

    def test_a_spell_on_the_whole_party_stays_on_all(self):
        for game in GAMES:
            with self.subTest(game.name):
                held, gone = self.full(), []
                for member in range(4):  # a short spell on each member in turn, all four to end together
                    held, ended = self.add_event(game, True, held, (900, 7, member, 7))
                    gone += ended
                self.assertEqual(gone, self.full()[:4])
                self.assertEqual([e[2] for e in held if e[0] == 900], [0, 1, 2, 3])

    def test_only_an_effects_end_makes_room(self):
        for game in GAMES:
            with self.subTest(game.name):
                held, new = self.full(first_kind=3), (1500, 7, 3, 250)
                after, ended = self.add_event(game, True, held, new)
                self.assertEqual(ended, [held[2]])  # the two before it are another kind
                self.assertEqual(len(after), 100)
                none = [(1000 + i, 3, 1, 1) for i in range(100)]
                self.assertEqual(self.add_event(game, True, none, new), (none, []))

    def test_a_list_all_ending_with_the_new_one_drops_it(self):
        """The one case left as the game has it: ending one of those could end the same spell on the member before."""
        for game in GAMES:
            with self.subTest(game.name):
                tied, new = [(1000, 7, i % 4, i) for i in range(100)], (1000, 7, 3, 250)
                self.assertEqual(self.add_event(game, True, tied, new), (tied, []))
                one = tied[:99] + [(2000, 7, 3, 99)]
                self.assertEqual(self.add_event(game, True, one, new), (tied[:99] + [new], one[99:]))


if __name__ == "__main__":
    unittest.main()
