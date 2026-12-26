"""The party's pictures changed while the game runs (Codex's issue #1710): gff.CopyIndex, which puts a new picture beside
the old one in the Loader's copy and then has the index name it, and loadgate.LoadGate, which lets it do so only while the
game isn't loading that picture.

A reader that took a picture's place and length at any moment, and reads the picture at any later one, gets one whole
picture, the old or the new. The games' own loader reads them twice for one picture (loadgate's docstring): it is run here
as it is in both DSUN.EXE files, on real party pictures, with the Loader's write tried at every stage of it."""
import os
import struct
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from dsloader import gff, icons, itemgate, loadgate, ravdress, sprites
from dsloader.files import find_file
from test_icons import ranged_gff

try:
    from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_HOOK_INTR, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:  # optional dependency
    Uc = None

SL, WAKE = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")
KEY = ("BMP ", 2)


class Reader:
    """A reader of the chunk KEY that takes its place and length now, and the chunk whenever READ is called."""

    def __init__(self, index, key=KEY):
        self.path = index.path
        with open(self.path, "rb") as f:
            f.seek(index.places[key][0])
            self.offset, self.length = struct.unpack("<II", f.read(8))

    def read(self):
        with open(self.path, "rb") as f:
            f.seek(self.offset)
            return f.read(self.length)


class PlaceTests(unittest.TestCase):
    """CopyIndex.write, with nobody to ask whether the game is loading."""
    PLAIN, LONG, SHORT = b"\x02" * 40, b"\xee" * 60, b"\xdd" * 20

    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.path = os.path.join(d.name, "OBJEX2.GFF")
        gff.write_atomic(self.path, ranged_gff({"BMP ": {n: bytes([n]) * 40 + bytes(30) for n in (1, 2, 3)},
                                                "OJFF": {9: b"object"}}))
        self.index = self.reopened()

    def reopened(self):
        """The copy as a Loader started again finds it."""
        index = gff.CopyIndex(self.path)
        self.assertTrue(index.refresh()[0])
        return index

    def chunks(self):
        with open(self.path, "rb") as f:
            return gff.read_gff(f.read())

    def test_a_reader_from_before_gets_the_old_one_whole(self):
        chunks = self.PLAIN, self.LONG, self.SHORT, self.PLAIN, b"\3" * 40
        for old, new in zip(chunks, chunks[1:]):  # (longer, shorter, longer, as long)
            with self.subTest(old=len(old), new=len(new)):
                self.assertTrue(self.index.write({KEY: old}))
                before = Reader(self.index)
                self.assertTrue(self.index.write({KEY: new}))
                self.assertEqual(before.read(), old)
                self.assertEqual(Reader(self.index).read(), new)
                self.assertEqual(self.index.read(*KEY), new)
                self.assertTrue(self.index.holds({KEY: new}))
                self.assertEqual(self.chunks()[KEY], new)

    def test_changes_in_quick_succession(self):
        """Each reader still finds the chunk it was told of, however many have come since in that moment."""
        readers = []
        for n in range(12):
            chunk = bytes([n]) * (70 - 5 * (n % 4))
            self.assertTrue(self.index.write({KEY: chunk}))
            readers.append((Reader(self.index), chunk))
        for reader, chunk in readers:
            self.assertEqual(reader.read(), chunk)
        self.assertEqual({k: v[:40] for k, v in self.chunks().items() if k != KEY and k[0] != "GFFI"},
                         {("BMP ", 1): b"\1" * 40, ("BMP ", 3): b"\3" * 40, ("OJFF", 9): b"object"})

    def test_a_place_is_used_again_once_it_has_rested(self):
        now = [100.0]
        with mock.patch.object(gff.time, "monotonic", lambda: now[0]):
            last = Reader(self.index).read()
            for n in range(20):
                before, chunk = Reader(self.index), bytes([n]) * 50
                self.assertTrue(self.index.write({KEY: chunk}))
                self.assertEqual(before.read(), last)
                last, now[0] = chunk, now[0] + gff.REST
                if n == 2:
                    size = os.path.getsize(self.path)
            self.assertEqual(os.path.getsize(self.path), size)  # (three places, and no more)

    def test_a_loader_started_again_reads_the_same_rooms(self):
        """The rooms are what the copy was made with, though chunks have left their first places: neither the chunk
        before one that has left nor one in an added place has more."""
        rooms = dict(self.index.rooms)
        for key in (KEY, ("BMP ", 3), KEY):
            self.assertTrue(self.index.write({key: self.LONG}))
        again = self.reopened()
        self.assertEqual(again.rooms, rooms)
        before = Reader(again)
        self.assertTrue(again.write({KEY: self.SHORT, ("BMP ", 1): self.SHORT}))
        self.assertEqual(before.read(), self.LONG)
        self.assertEqual(self.reopened().rooms, rooms)
        self.assertFalse(again.write({KEY: bytes(rooms[KEY] + 1)}))

    def test_nothing_changes_while_the_gate_says_no(self):
        asked = []

        def shut(lengths, change):
            asked.append(lengths)
            return False
        self.index.gate = shut
        before = self.chunks()
        for _ in range(3):
            self.assertFalse(self.index.write({KEY: self.LONG}))
        size = os.path.getsize(self.path)
        self.assertEqual(asked, [{KEY: 70}] * 3)  # (the length the index gives it now)
        self.assertEqual(self.chunks(), before)
        self.assertEqual(self.index.refresh(), (True, None))  # (its own write: not read again)
        self.index.gate = lambda lengths, change: change() is None
        self.assertTrue(self.index.write({KEY: self.LONG}))
        self.assertEqual(os.path.getsize(self.path), size)  # (the place chosen at first, no other)
        self.assertEqual(self.chunks()[KEY], self.LONG)

    def test_the_chunk_is_there_before_the_index_names_it(self):
        def look(lengths, change):
            place = next(iter(self.index._next.values()))
            with open(self.path, "rb") as f:
                f.seek(place)
                self.assertEqual(f.read(60), self.LONG)
            change()
            self.assertEqual(self.chunks()[KEY], self.LONG)  # (and named before the game goes on)
            return True
        self.index.gate = look
        self.assertTrue(self.index.write({KEY: self.LONG}))


class _Proc:
    """The game's program, held still or running: RUN() is called when it is let go."""
    held, can = 0, True

    def suspend(self):
        self.held += self.can
        return self.can

    def resume(self):
        self.held -= 1


class GateTests(unittest.TestCase):
    TABLE, COUNT, CLOCK, LENGTHS = 0x20000, 0x100, 0x104, {("BMP ", 25): 9693, ("CBMP", 25): 5874}

    def setUp(self):
        mem = self.mem = bytearray(0x40000)
        self.proc = _Proc()
        guest = SimpleNamespace(proc=self.proc, read=lambda at, n: bytes(mem[at:at + n]),
                                write=lambda at, data: mem.__setitem__(slice(at, at + len(data)), data))
        self.gate = loadgate.LoadGate(SimpleNamespace(guest=guest, ds=0x1000, load_seg=0x1000), 0x1000, 0, self.COUNT,
                                      self.CLOCK)
        self.slots([(7, 100, 3), (25, 9693, 1), (25, 5874, 5)])

    def slots(self, slots, count=None, after=(0, 0, 0)):
        """The game's table: SLOTS (number, length, flags), then the free one AFTER."""
        struct.pack_into("<H", self.mem, 0x10000 + self.COUNT, len(slots) if count is None else count)
        for k, (number, length, flags) in enumerate([*slots, after]):
            struct.pack_into("<HI8xB", self.mem, self.TABLE + 16 * k, number, length, flags)

    def tick(self, bios=0, clock=0):
        """The game runs on for that much of the BIOS timer's and its own clock's."""
        for at, n in ((loadgate.BIOS_TIMER, bios), (0x10000 + self.CLOCK, clock)):
            struct.pack_into("<I", self.mem, at, struct.unpack_from("<I", self.mem, at)[0] + n)

    def ask(self, lengths=None):
        """Whether the change was made; the game held still for it, and let go."""
        made = []
        ok = self.gate(lengths or self.LENGTHS, lambda: made.append(self.proc.held))
        self.assertEqual(self.proc.held, 0)
        self.assertEqual(made, [1] if ok else [])
        return ok

    def test_pictures_the_game_has(self):
        self.assertTrue(self.ask())  # (it doesn't load them, whatever it loads)

    def test_a_slot_with_another_length(self):
        """The fighting picture is not in the table (the walking one of its number is): it might be loading, but for the
        free slot's length, an old one of another picture."""
        self.slots([(7, 100, 3), (25, 9693, 3)], after=(9, 4321, 0))
        self.assertTrue(self.ask())
        self.slots([(7, 100, 3), (25, 9693, 3)], after=(9, 9693, 0))  # (the walking one's, which it has)
        self.assertTrue(self.ask())

    def test_a_slot_never_used(self):
        self.slots([(7, 100, 3)])
        self.assertFalse(self.ask())
        self.assertEqual(self.mem[self.TABLE + 16:self.TABLE + 32], struct.pack("<HI10x", 0, loadgate.MARK))
        self.assertFalse(self.ask())  # (the game not seen to run on since)
        self.tick(3, 19)
        self.assertFalse(self.ask())
        self.tick(1)
        self.assertTrue(self.ask())
        self.assertTrue(self.ask())
        self.slots([(7, 100, 3)])  # (a load begun: its first step makes the length 0)
        self.assertFalse(self.ask())
        self.slots([(7, 100, 3)], after=(0, 5874, 0))  # (... and then the picture's)
        self.tick(9)
        self.assertFalse(self.ask())
        self.slots([(7, 100, 3), (25, 5874, 7)])  # (done; the walking one may be next)
        self.assertFalse(self.ask())
        self.tick(4)
        self.assertTrue(self.ask())

    def test_one_timer_standing_still(self):
        """The BIOS timer can in a fight, and the game's own clock does till its map is first made: the other says enough."""
        for running in ("bios", "clock"):
            with self.subTest(running=running):
                self.slots([(7, 100, 3)])
                self.assertFalse(self.ask())
                self.tick(**{running: 20})
                self.assertTrue(self.ask())
        self.slots([(7, 100, 3)])
        struct.pack_into("<I", self.mem, loadgate.BIOS_TIMER, 0x1800AF)
        self.assertFalse(self.ask())
        struct.pack_into("<I", self.mem, loadgate.BIOS_TIMER, 0)  # (midnight: no time passed)
        self.assertFalse(self.ask())

    def test_an_old_length_like_the_pictures(self):
        """Left in the free slot since the last area: taken for a load only till the game has run on with it there."""
        self.slots([(7, 100, 3)], after=(25, 9693, 1))
        self.assertFalse(self.ask())
        self.tick(4)
        self.assertTrue(self.ask())
        self.assertEqual(struct.unpack_from("<I", self.mem, self.TABLE + 18)[0], 9693)  # (left be: it may be a load's)

    def test_a_full_table(self):
        """All 300 slots taken: DSCLOG's PIC_REUSE fills one out of memory again, and the slot past them is no slot."""
        slots = [(k + 1000, 500, 1) for k in range(300)]
        past = (1, 0, 0)
        self.slots(slots, after=past)
        self.assertTrue(self.ask())
        for filling in ((loadgate.STALE, 0, 1), (loadgate.STALE, 9693, 1), (25, 9693, 1)):
            with self.subTest(filling=filling):
                self.slots([*slots[:-1], filling], after=past)
                self.assertFalse(self.ask())
                self.tick(4)
                self.assertTrue(self.ask())
        self.slots([*slots[:-2], (25, 9693, 3), (25, 5874, 7)], after=past)
        self.assertTrue(self.ask())
        self.assertEqual(struct.unpack_from("<HI", self.mem, self.TABLE + 4800), past[:2])

    def test_held_by_the_item_gate_already(self):
        """Then it is left held, for the item gate to let go."""
        self.proc.held = 1
        itemgate._HELD.add(self.proc)
        self.addCleanup(itemgate._HELD.discard, self.proc)
        made = []
        self.assertTrue(self.gate(self.LENGTHS, lambda: made.append(1)))
        self.assertEqual((made, self.proc.held), ([1], 1))

    def test_a_game_that_cannot_be_held(self):
        self.slots([(7, 100, 3)])
        self.proc.can = False
        made = []
        self.assertTrue(self.gate(self.LENGTHS, lambda: made.append(1)))
        self.assertEqual((made, self.proc.held), ([1], 0))

    def test_let_go_after_a_failed_change(self):
        with self.assertRaises(OSError):
            self.gate(self.LENGTHS, mock.Mock(side_effect=OSError))
        self.assertEqual(self.proc.held, 0)
        self.assertNotIn(self.proc, itemgate._HELD)

    def test_let_go_if_the_loader_exits_meanwhile(self):
        self.gate(self.LENGTHS, lambda: self.assertIn(self.proc, itemgate._HELD))  # (itemgate._let_go, as Python ends)


class DresserTests(unittest.TestCase):
    def test_dressed_when_the_game_is_done_loading(self):
        """An outfit changed while the game may be loading the figure's pictures: the copy and the game's table as they were,
        and the next passes try again."""
        from test_sprites import METAL, SWORD, SpriteTests
        outfit = {"right": (SWORD, METAL)}, ()
        with mock.patch.object(sprites, "worn", lambda gd, member, chunks=None: outfit), \
                tempfile.TemporaryDirectory() as d:
            dresser, path = SpriteTests("test_rooms").dressed_copy(d)
            gd = dresser.gd
            gd.guest.proc = _Proc()
            walk, fight = sprites.picture_ids(300)
            gd.entry(0, walk, 7)
            gd.loaded([1234, walk])  # (the fighting one may be loading)
            dresser.copy.gate = loadgate.LoadGate(gd, sprites.PICTURE_TABLE_SEG, 0, sprites.PICTURE_COUNT, loadgate.SL_CLOCK)
            with open(path, "rb") as f:
                before = gff.read_gff(f.read())
            for now in (1.0, 2.0):
                self.assertEqual(dresser.update(True, now), [])
                with open(path, "rb") as f:
                    self.assertEqual(gff.read_gff(f.read()), before)
                self.assertEqual((gd.loaded_numbers(), dresser.shown), ([1234, walk], {}))
            gd.guest.write(loadgate.BIOS_TIMER, struct.pack("<H", 5))
            self.assertEqual(dresser.update(True, 3.0), [300])
            self.assertEqual(gd.loaded_numbers(), [1234, sprites.STALE])
            with open(path, "rb") as f:
                self.assertEqual(gff.read_gff(f.read())["BMP ", fight], dresser.pics.build(300, True, *outfit))

    def test_a_druids_changes_wait_too(self):
        """Its changes into the beasts are written after its own pictures: kept for the next pass while they can't be."""
        from dsloader import shapeanim
        from test_sprites import SpriteTests
        done = [None, None, [8610]]
        with mock.patch.object(sprites, "worn", lambda gd, member, chunks=None: ({}, ())), \
                mock.patch.object(shapeanim, "dress", lambda copy, figure, walk: done.pop(0)), \
                mock.patch.object(sprites.classoutfits, "for_sheet", lambda *_: shapeanim.ROLE), \
                tempfile.TemporaryDirectory() as d:
            dresser, _ = SpriteTests("test_rooms").dressed_copy(d)
            dresser.pics.supports_outfits = lambda *_: True
            dresser.pics.build = lambda *_: b"picture"
            dresser.gd.sheet = lambda member: b""
            dresser.gd.loaded([8610, 5])
            for now in (1.0, 2.0, 3.0, 4.0):
                dresser.update(True, now)
                self.assertEqual(dresser.gd.loaded_numbers(), [8610 if now < 3 else sprites.STALE, 5])
            self.assertEqual(done, [])


class _SL:
    EXE_DIR, DS, INIT, OPEN, LOAD, MALLOC, STORE = SL, 0x4356, 0x29A0B, 0x29A64, 0x25FA6, 0x34EB2, 0x18C25
    CLOCK, TABLE, COUNT, POOL = loadgate.SL_CLOCK, (0x3E60, 0), 0x1F84, 0x8E94
    WORDS, RETURNS = {0x1F74: 0, 0x1F80: 1, 0x1F82: 1}, ()


class _Wake:
    EXE_DIR, DS, INIT, OPEN, LOAD, MALLOC, STORE = WAKE, 0x4982, 0x2E1FE, 0x2E256, 0x2A568, 0x396C8, 0xAF5B
    CLOCK, TABLE, COUNT, POOL = loadgate.WR_CLOCK, (0x42A2, 0xCA8), 0x265D, 0x95FB
    WORDS, RETURNS = {0x2650: 0, 0x265B: 0x0101}, (0x4C1C9,)


class Loading:
    """The picture loader of a DSUN.EXE (G: _SL or _Wake) run as it is, with the file PATH open: its own reading of the
    file and making of room, DOS answered here. Left out: the C library's memory and the picture store (its paged XMS)."""
    SEG, ROOM, BUFFER, STACK, FAR = 0x1000, 0x90000, 0x88000, 0x7000, 0x500

    def __init__(self, g, path):
        self.g, self.path = g, path
        with open(find_file(g.EXE_DIR, "DSUN.EXE"), "rb") as f:
            exe = f.read()
        last, pages, relocations, header = struct.unpack_from("<4H", exe, 2)
        self.header = header * 16
        image = bytearray(exe[self.header:(pages - bool(last)) * 512 + last])
        for off, seg in struct.iter_unpack("<HH", exe[struct.unpack_from("<H", exe, 0x18)[0]:][:4 * relocations]):
            word, = struct.unpack_from("<H", image, seg * 16 + off)
            struct.pack_into("<H", image, seg * 16 + off, word + self.SEG & 0xFFFF)
        self.mu = Uc(UC_ARCH_X86, UC_MODE_16)
        self.mu.mem_map(0, 0x110000)
        self.write(self.SEG * 16, image)
        self.ds, self.proc = self.SEG + g.DS, _Proc()
        self.gd = SimpleNamespace(guest=self, ds=self.ds, load_seg=self.SEG)
        self.table = (self.SEG + g.TABLE[0]) * 16 + g.TABLE[1]
        self.write(self.at(g.MALLOC), b"\x31\xc0\xba" + struct.pack("<H", self.BUFFER // 16) + b"\xcb")  # xor ax,ax/mov dx
        for routine in (g.STORE, *g.RETURNS):
            self.write(self.at(routine), b"\x31\xc0\xcb")  # xor ax,ax / retf
        for at, word in {0x9C: 0, **g.WORDS}.items():
            self.write(self.ds * 16 + at, struct.pack("<H", word))
        self.file = open(path, "rb", buffering=0)
        self.each = None  # (called before each instruction: one hook from the start on, as code run before a hook was there
        # never calls it)
        self.mu.hook_add(UC_HOOK_CODE, lambda *_: self.each and self.each())
        self.mu.hook_add(UC_HOOK_INTR, self.dos)
        self.call(g.INIT)
        self.call(g.OPEN, struct.pack("<HHIHHH", 0, 0, 0, 0, 0x100, self.STACK))

    def at(self, routine):
        return self.SEG * 16 + routine - self.header

    def read(self, at, n):
        return bytes(self.mu.mem_read(at, n))

    def write(self, at, data):
        self.mu.mem_write(at, bytes(data))

    def dos(self, mu, number, _):
        ax, bx, cx, dx, ds = (mu.reg_read(reg) for reg in (r.UC_X86_REG_AX, r.UC_X86_REG_BX, r.UC_X86_REG_CX,
                                                          r.UC_X86_REG_DX, r.UC_X86_REG_DS))
        if ax >> 8 == 0x3D:
            ax = 5
        elif ax >> 8 == 0x42:
            at = self.file.seek(cx << 16 | dx, ax & 0xFF)
            ax, dx = at & 0xFFFF, at >> 16
        elif ax >> 8 == 0x3F:
            got = self.file.read(cx)
            self.write(ds * 16 + dx, got)
            ax = len(got)
        elif ax >> 8 == 0x44:
            ax = dx = 0
        else:
            raise AssertionError(f"INT {number:02X}h {ax:04X}h")
        mu.reg_write(r.UC_X86_REG_AX, ax)
        mu.reg_write(r.UC_X86_REG_DX, dx)
        mu.reg_write(r.UC_X86_REG_EFLAGS, mu.reg_read(r.UC_X86_REG_EFLAGS) & ~1)

    def call(self, routine, args=b"", each=None):
        """ROUTINE called with ARGS pushed; EACH() before every instruction of it."""
        mu, at, sp = self.mu, self.at(routine), 0xF000 - len(args) - 4
        self.write(self.STACK * 16 + sp, struct.pack("<HH", 0, self.FAR // 16) + args)
        cs = (at >> 4) - 0x800
        for reg, value in ((r.UC_X86_REG_SS, self.STACK), (r.UC_X86_REG_SP, sp), (r.UC_X86_REG_DS, self.ds),
                           (r.UC_X86_REG_CS, cs)):
            mu.reg_write(reg, value)
        self.each = each
        mu.emu_start(at, self.FAR, count=1000000)
        self.each = None
        return mu.reg_read(r.UC_X86_REG_AX)

    def load(self, number, each=None):
        """Picture NUMBER loaded into slot 1, slot 0 another's: (the slot's length, the memory from its room on)."""
        g = self.g
        self.write(self.ds * 16 + g.COUNT, struct.pack("<H", 1))
        self.write(self.table, struct.pack("<HI8xBx", 7, 100, 3) + self.read(self.table + 16, 16))
        self.write(self.ds * 16 + g.POOL, struct.pack("<IHH", 60000, 0, self.ROOM // 16))
        self.write(self.ROOM, b"\xCC" * 0xC000)
        slot = self.call(g.LOAD, struct.pack("<HH", number, 0), each)
        assert slot == 1, slot
        return struct.unpack("<I", self.read(self.table + 18, 4))[0], self.read(self.ROOM, 0xC000)


@unittest.skipUnless(Uc and SL, "needs unicorn and DSUN_SL, Shattered Lands' folder")
class GamesOwnLoaderTests(unittest.TestCase):
    GEAR, ARMOUR = {"right": (63, 4), "cloak": (65, 5), "boots": (68, 5)}, (57,)  # (#1710's)
    EVERY = 23  # (instructions between two tries; some 2,000 to a load)

    def pictures(self, wake):
        """(the game, a copy of its objects with room for the dressed picture, the number, the picture plain and dressed)."""
        folder, name = (WAKE, "OBJEX.GFF") if wake else (SL, "SEGOBJEX.GFF")
        with open(find_file(folder, name), "rb") as f:
            data = f.read()
        if wake:
            sources = ravdress.Sources.from_files(SL, WAKE)
            sources.pics.breath = sprites.BREATH
            number, plain = 25, sources.pictures(300)[0]
            dressed = sources.pictures(300, None, self.GEAR, self.ARMOUR)[0]
        else:
            pics = sprites.Pictures(gff.read_gff(data), sprites.BREATH)
            number, plain, dressed = 2450, pics.build(300, False, {}, ()), pics.build(300, False, self.GEAR, self.ARMOUR)
        self.assertGreater(len(dressed), len(plain) + 1000)
        self.assertEqual([struct.unpack_from("<I", p)[0] for p in (plain, dressed)], [len(plain), len(dressed)])
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        path = os.path.join(d.name, name)
        gff.write_atomic(path, icons.with_chunks(data, {("BMP ", number): plain}, {("BMP ", number): len(plain)}))
        return _Wake if wake else _SL, path, number, plain, dressed

    def tried(self, game, index, number, old, new, gate):
        """NEW written over OLD at one moment after another of the game's load of it: (loads spoilt, writes made, writes
        refused)."""
        key, steps, spoilt, made = ("BMP ", number), [0], 0, []

        def count():
            steps[0] += 1
        game.load(number, count)
        self.assertGreater(steps[0], 1000)
        for when in range(0, steps[0], self.EVERY):
            index.gate = None
            self.assertTrue(index.write({key: old}))
            index.gate = gate
            game.write(game.table + 16, bytes(16))
            if gate:  # (the slot marked in an earlier pass)
                game.write(self.table_count(game), struct.pack("<H", 1))
                self.assertFalse(index.write({key: new}))
                clock = game.ds * 16 + game.g.CLOCK
                game.write(clock, struct.pack("<I", struct.unpack("<I", game.read(clock, 4))[0] + loadgate.RAN[1]))
            left = [when]

            def write():
                left[0] -= 1
                if left[0] == -1:
                    made.append(index.write({key: new}))
            length, memory = game.load(number, write)
            self.assertLess(left[0], 0)  # (tried)
            spoilt += memory[:length] not in (old, new) or memory[length:].strip(b"\xCC") != b""
            if gate:
                self.assertTrue(index.write({key: new}))  # (loaded: nothing stands in the way)
                self.assertEqual(index.read(*key), new)
        return spoilt, made.count(True), made.count(False)

    @staticmethod
    def table_count(game):
        return game.ds * 16 + game.g.COUNT

    def both_games(self):
        for wake in (False, True) if WAKE else (False,):
            with self.subTest(wake=wake):
                g, path, number, plain, dressed = self.pictures(wake)
                game, index = Loading(g, path), gff.CopyIndex(path)
                self.addCleanup(game.file.close)
                self.assertTrue(index.refresh()[0])
                yield game, index, number, plain, dressed

    def test_it_looks_the_picture_up_twice(self):
        """The place and length in one read of 8 bytes, once for the length and once more for the picture; so it is spoilt
        when a longer one comes between, whatever the order of the writes."""
        for game, index, number, plain, dressed in self.both_games():
            reads, read = [], game.file
            game.file = SimpleNamespace(seek=read.seek, read=lambda n: reads.append((read.tell(), n)) or read.read(n))
            game.load(number)
            game.file = read
            entry, offset, length = index.places["BMP ", number]
            self.assertEqual(reads, [(entry, 8), (entry, 8), (offset, length)])
            spoilt, made, _ = self.tried(game, index, number, plain, dressed, None)
            self.assertGreater(spoilt, 0)
            self.assertLess(spoilt, made)

    def test_never_spoilt_behind_the_gate(self):
        for game, index, number, plain, dressed in self.both_games():
            gate = loadgate.LoadGate(game.gd, *game.g.TABLE, game.g.COUNT, game.g.CLOCK)
            for old, new in ((plain, dressed), (dressed, plain)):
                spoilt, made, refused = self.tried(game, index, number, old, new, gate)
                self.assertEqual(spoilt, 0)
                self.assertGreater(made, 0)  # (before the load's first step)
                self.assertGreater(refused, made)


if __name__ == "__main__":
    unittest.main()
