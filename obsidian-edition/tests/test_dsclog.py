"""Runs DSCLOG's interrupt handlers in a CPU emulator (needs `pip install unicorn`).

Checks its rand() returns what Borland's rand() returns, keeps the registers
the game relies on, and records the entries the Loader decodes; and that
the probes do the game instructions they replace.
"""

import os
import re
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader.dicelog import FILTERS, HDR_SIG, INITIATIVE_TIE, Entry
from dsloader.textlog import TextBuffer
from dsloader.gamepatch import (VEC_WORN, VEC_MC_CON, VEC_MC_UNCON, VEC_NO_CAST, VEC_CAN_USE, VEC_VIEW_DAM, VEC_DAM_LINE, VEC_SPEC_DAMAGE, VEC_ATTACKS, VEC_XP_NEXT, VEC_SCRIPT_RAND, VEC_ITEM_ARMOUR, VEC_ITEM_SKIP, VEC_ITEM_WEAPON, VEC_AC, VEC_DOUBLE, VEC_MSG, VEC_RAND, VEC_RING_AC, VEC_USE_ITEM,
                                  VEC_RING_SAVE, VEC_SAVE, VEC_TEXT, VEC_TWO, VEC_GRACE_CAST, VEC_GRACE_EFFECT,
                                  VEC_GRACE_ABILITY, VEC_NAMES_FILL, VEC_STEALTH, VEC_TYPES_FILL,
                                  VEC_LEVEL, VEC_HD_ROLL, VEC_HD_CON, VEC_THIEF_SKILL, VEC_TWO_HANDED,
                                  VEC_SPELL_TEXT, VEC_CHUNK_ID, VEC_CR_SPELLS, ROUND_SITE)
from dsloader import game, npcitems, restrict, specialize
from dsloader import names as item_names

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_restrict  # noqa: E402 (its item types and sheets)

try:
    from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_HOOK_INTR, UC_HOOK_MEM_WRITE, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:  # optional dependency
    Uc = None

EXE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos", "DSCLOG.EXE")
TSR, GAME_DS, SS, CALLER, PARENT, RAND = 0x0C00, 0x3000, 0x4000, 0x5000, 0x6000, 0x7000
SEG_MOVED = 306  # the header's: SEG_MOVE has made the new spells' records' room
RING_SEG = 0xC000  # where the tests put the far block, the ring in it (DSCLOG's install: the HMA)
IF = 0x200  # the interrupt flag
DF = 0x400  # the direction flag
# CHOOSE A SPELL as the tests' stand-in (at its stub, DS + 430Ah - 4356h : 5Ch): the call counted at
# DS:F000h, the spell levels on offer (preserver level 9, through PROBE_PICK_LEVEL) kept from DS:F002h,
# and a spell (20h on) learnt by member 3, unless DS:F010h is set (EXIT: nothing learnt, not counted)
PICK_STUB = "5350068b1e00f0b009cd%02x888702f0803e10f0007511ff0600f08cd82d560b8ec026c68726030107585bcb"
KNOWN_3 = 0x168 + 3 * 0x8A  # member 3's known spells, from DS less 0B56h (DSCLOG's KNOWN_OFF)
BP, PARENT_BP = 0x1000, 0x1100


def borland_rand(seed):
    seed = (seed * 0x015A4E35 + 1) & 0xFFFFFFFF
    high = seed >> 16
    return seed, high & 0x7FFF, 0xFFFF if high & 0x8000 else 0


def load_image():
    with open(EXE, "rb") as f:
        exe = f.read()
    image = bytearray(exe[struct.unpack_from("<H", exe, 8)[0] * 16:])
    image[268:270] = struct.pack("<H", RING_SEG)  # (the ring's segment, as DSCLOG's install sets it,
    image[138:140] = struct.pack("<H", RING_SEG)  # and the far block's: the text buffer's and the
    image[142:144] = struct.pack("<H", RING_SEG)  # other buffers', FAR_SEG)
    image[1834:1836] = struct.pack("<H", TSR + struct.unpack_from("<H", image, 1836)[0])  # (the tail's
    return bytes(image)                           #   segment, TAIL_SEG: past the image, as loaded)


def vector_table(image):
    """DSCLOG's ALL_VECTORS, as its install sets them: {vector: (where its entry is, the handler)};
    the table is at the header's +144 in the image (its +174, once FAR_DATA's count before it, is
    BOARD_OFF now)."""
    hdr = struct.unpack_from("<H", image, 20)[0]
    src, = struct.unpack_from("<H", image, hdr + 144)
    table, at = {}, src
    while at + 3 <= len(image) and image[at]:
        assert image[at] not in table, hex(image[at])  # (each vector once: its own probe's)
        table[image[at]] = (at, struct.unpack_from("<H", image, at + 1)[0])
        at += 3
    return table


def install_at(image, vector):
    """Where VECTOR's handler is named in the install's table, less 4 (as "mov ax,25xxh / mov dx,"
    named it before the table: the handler is the word at the result + 4); -1 if none."""
    found = vector_table(image).get(vector)
    return found[0] - 3 if found else -1


def fill_probes(image):
    """PROBE_NAMES_FILL and PROBE_TYPES_FILL, in that order: their handlers, from ALL_VECTORS."""
    from dsloader.gamepatch import VEC_NAMES_FILL, VEC_TYPES_FILL
    table = vector_table(image)
    return [table[VEC_NAMES_FILL][1], table[VEC_TYPES_FILL][1]]


def if_framed(image, rest):
    """The handler that starts with "call if_frame" (E8h and its distance) then REST, once in the
    image: its offset, or -1 if none (the handlers that set interrupts as their caller had them)."""
    import re
    found = [m.start() for m in re.finditer(b"\xe8..(?=" + re.escape(rest) + b")", image, re.S)]
    return found[0] if len(found) == 1 else -1


def real_mode_interrupt(mu, intno, _):
    """Unicorn stops at INT; do what a real-mode CPU does: push FLAGS, CS, IP and jump via the IVT."""
    sp, ss = mu.reg_read(r.UC_X86_REG_SP), mu.reg_read(r.UC_X86_REG_SS)
    flags = mu.reg_read(r.UC_X86_REG_EFLAGS) & 0xFFFF
    frame = struct.pack("<HHH", mu.reg_read(r.UC_X86_REG_IP), mu.reg_read(r.UC_X86_REG_CS), flags)
    mu.mem_write(ss * 16 + sp - 6, frame)
    mu.reg_write(r.UC_X86_REG_SP, sp - 6)
    mu.reg_write(r.UC_X86_REG_EFLAGS, flags & ~(IF | 0x100))
    off, seg = struct.unpack("<HH", mu.mem_read(intno * 4, 4))
    mu.reg_write(r.UC_X86_REG_CS, seg)
    mu.reg_write(r.UC_X86_REG_IP, off)



def first_kit(sheet: bytes) -> int:
    """The sheet's first kit that counts (kitpages.kit_ids), or 0: a one-kit sheet's kit."""
    from dsloader import kitpages
    ids = kitpages.kit_ids(sheet)
    return ids[0] if ids else 0


def any_kit(sheet: bytes) -> int:
    """The sheet's first kit, asleep or not, or 0."""
    from dsloader import kitpages
    found = kitpages.kits_of(sheet)
    return found[0][0] if found else 0

class HeaderTests(unittest.TestCase):
    def test_built_in_filters_match_the_companion(self):
        image = load_image()
        hdr = struct.unpack_from("<H", image, 20)[0]
        self.assertEqual(image[hdr:hdr + 8], HDR_SIG)
        n = struct.unpack_from("<H", image, hdr + 32)[0]
        built_in = tuple(image[hdr + 34 + i * 9 + 1:hdr + 34 + i * 9 + 1 + image[hdr + 34 + i * 9]]
                         for i in range(n))
        self.assertEqual(built_in, FILTERS)
        self.assertEqual(tuple(image[hdr + 112:hdr + 117]), (VEC_RAND, VEC_SAVE, VEC_AC, VEC_TEXT, VEC_MSG))

    def test_fits_upper_memory(self):
        """What DSCLOG puts in upper memory (UMB_NEED, the header's +372: itself as loaded and
        the overlay buffer, with their MCBs) fits the room DOSBox gives it from
        its MCB at D00Ah to F000h, or the game's overlay buffer goes back into its heap."""
        from dsloader import heapcheck
        image = load_image()
        hdr = struct.unpack_from("<H", image, 20)[0]
        need, = struct.unpack_from("<H", image, hdr + heapcheck.TSR_UMB_NEED)
        self.assertGreater(need, heapcheck.OVR_PARAS)
        self.assertLessEqual(need, heapcheck.UMB_PLAIN)
        # (DSCLOG as loaded is the whole image, its tail too, past the header's +1836 paragraphs)
        tail_paras, = struct.unpack_from("<H", image, hdr + 1836)
        self.assertGreater(len(image), tail_paras * 16)
        self.assertGreaterEqual((need - heapcheck.OVR_PARAS - 2 - 0x10) * 16, len(image) + 256)


@unittest.skipIf(Uc is None, "unicorn is not installed")
class StubTests(unittest.TestCase):
    def test_initiative_records_the_combatant_fight_and_round(self):
        image = load_image()
        hdr = TSR * 16 + struct.unpack_from("<H", image, 20)[0]
        ring = RING_SEG * 16 + struct.unpack_from("<H", image, 16)[0]
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        for vector in (VEC_CR_SPELLS, VEC_RAND):
            _, handler = vector_table(image)[vector]
            mu.mem_write(vector * 4, struct.pack("<HH", handler, TSR))
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        mu.mem_write(RAND * 16 + 0x822, bytes((0xCD, VEC_RAND, 0x90, 0x90, 0x90)))
        instructions = bytes((0xCD, VEC_CR_SPELLS, ROUND_SITE, 0x90, 0x90))
        instructions += b"\x9a" + struct.pack("<HH", 0x822, RAND)
        start = CALLER * 16 + 0x10
        mu.mem_write(start, instructions + INITIATIVE_TIE)

        for slot, (first, combatant, fight, number) in enumerate(
                ((1, 12, 1, 1), (0, 43, 1, 2), (1, 29, 2, 1))):
            mu.mem_write(GAME_DS * 16 + 0x55A, struct.pack("<H", first))
            for register, value in ((r.UC_X86_REG_CS, CALLER), (r.UC_X86_REG_DS, GAME_DS),
                                    (r.UC_X86_REG_SS, SS), (r.UC_X86_REG_SP, 0x800),
                                    (r.UC_X86_REG_BP, BP), (r.UC_X86_REG_DI, combatant)):
                mu.reg_write(register, value)
            mu.emu_start(start, start + len(instructions), count=100000)  # (AOO_MARK looks at every thing as a round starts)
            self.assertEqual(mu.reg_read(r.UC_X86_REG_IP), 0x10 + len(instructions))
            self.assertEqual(mu.reg_read(r.UC_X86_REG_DI), combatant)
            e = Entry.parse(bytes(mu.mem_read(ring + slot * Entry.SIZE, Entry.SIZE)))
            self.assertEqual(e.code, INITIATIVE_TIE)
            self.assertEqual((e.extra, e.target_state, e.initiative_round), (combatant, fight, number))
        self.assertEqual(bytes(mu.mem_read(hdr + 8, 2)), b"\x03\x00")

        # A later non-initiative record can reuse a slot that had a round number.
        mu.mem_write(hdr + 10, b"\x00\x00")
        mu.mem_write(hdr + 32, b"\x00\x00")  # record every call
        mu.mem_write(start + len(instructions), b"\x90" * len(INITIATIVE_TIE))
        mu.emu_start(start + 5, start + len(instructions), count=10000)
        e = Entry.parse(bytes(mu.mem_read(ring, Entry.SIZE)))
        self.assertEqual((e.seq, e.initiative_round), (4, 0))

    def test_matches_borland_rand_and_logs_entries(self):
        image = load_image()
        hdr_off = struct.unpack_from("<H", image, 20)[0]
        ring = struct.unpack_from("<H", image, 16)[0]
        probe_save, probe_ac = struct.unpack_from("<HH", image, hdr_off + 108)
        int_rand = struct.unpack_from("<H", image, hdr_off + 118)[0]

        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        mu.mem_write(TSR * 16 + hdr_off + 32, struct.pack("<H", 0))  # no filters: record every call
        for vec, off in ((VEC_RAND, int_rand), (VEC_SAVE, probe_save), (VEC_AC, probe_ac)):
            mu.mem_write(vec * 4, struct.pack("<HH", off, TSR))
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        mu.mem_write(TSR * 16 + hdr_off + 24, struct.pack("<4H", 0x494A, 0, 0, 0))
        seed = 0x12345678
        mu.mem_write(GAME_DS * 16 + 0x4122, struct.pack("<I", seed))
        mu.mem_write(GAME_DS * 16 + 0x494A, struct.pack("<H", 0xBEEF))
        # the caller's frame: saved BP, return address into PARENT, arguments; its locals below BP
        mu.mem_write(SS * 16 + BP, struct.pack("<HHH", PARENT_BP, 0x40, PARENT) + bytes(range(1, 29)))
        mu.mem_write(SS * 16 + BP - 16, bytes(range(200, 216)))
        mu.mem_write(SS * 16 + PARENT_BP + 2, bytes(range(100, 132)))
        mu.mem_write(SS * 16 + PARENT_BP - 0x28, bytes(range(150, 190)))
        mu.mem_write(PARENT * 16 + 0x40, bytes(range(50, 66)))
        # the patched rand(): INT VEC_RAND; the caller: CALL FAR rand; then code the log copies
        mu.mem_write(RAND * 16 + 0x822, bytes((0xCD, VEC_RAND, 0x90, 0x90, 0x90)))
        call = b"\x9a" + struct.pack("<HH", 0x822, RAND)
        after = bytes(range(0x80, 0x98))
        mu.mem_write(CALLER * 16 + 0x10, call + after)

        for n in range(70):  # more than the ring holds
            mu.reg_write(r.UC_X86_REG_CS, CALLER)
            mu.reg_write(r.UC_X86_REG_DS, GAME_DS)
            mu.reg_write(r.UC_X86_REG_SS, SS)
            mu.reg_write(r.UC_X86_REG_ES, 0x1234)
            mu.reg_write(r.UC_X86_REG_ESP, 0x800)
            mu.reg_write(r.UC_X86_REG_EBP, BP)
            mu.reg_write(r.UC_X86_REG_EAX, 0xAAAA0000 | n)
            mu.reg_write(r.UC_X86_REG_ESI, 0x5151)
            mu.reg_write(r.UC_X86_REG_EDI, 0x7171)
            mu.reg_write(r.UC_X86_REG_EFLAGS, IF | 2 | (DF if n % 2 else 0))  # (the copies go up either way)
            mu.emu_start(CALLER * 16 + 0x10, CALLER * 16 + 0x10 + len(call))
            self.assertTrue(mu.reg_read(r.UC_X86_REG_EFLAGS) & IF)  # interrupts are back on

            seed, value, dx = borland_rand(seed)
            self.assertEqual(mu.reg_read(r.UC_X86_REG_EAX), 0xAAAA0000 | value)
            self.assertEqual(mu.reg_read(r.UC_X86_REG_DX), dx)
            self.assertEqual(struct.unpack("<I", mu.mem_read(GAME_DS * 16 + 0x4122, 4))[0], seed)
            for reg, want in ((r.UC_X86_REG_SI, 0x5151), (r.UC_X86_REG_DI, 0x7171),
                              (r.UC_X86_REG_ES, 0x1234), (r.UC_X86_REG_DS, GAME_DS),
                              (r.UC_X86_REG_BP, BP), (r.UC_X86_REG_SP, 0x800)):
                self.assertEqual(mu.reg_read(reg), want)

            nent = struct.unpack("<H", mu.mem_read(TSR * 16 + hdr_off + 12, 2))[0]
            e = Entry.parse(bytes(mu.mem_read(RING_SEG * 16 + ring + (n % nent) * Entry.SIZE, Entry.SIZE)))
            self.assertEqual((e.seq, e.ip, e.cs, e.raw, e.bp, e.ss, e.ds, e.parent_bp),
                             (n + 1, 0x15, CALLER, value, BP, SS, GAME_DS, PARENT_BP))
            self.assertEqual(e.arg(2), 0x40)
            self.assertEqual(e.frame[4:], bytes(range(1, 29)))
            self.assertEqual(e.parent, bytes(range(100, 132)))
            self.assertEqual(e.glob, (0xBEEF, 0, 0, 0))
            self.assertEqual(e.locals, bytes(range(200, 216)))
            self.assertEqual(e.code, after)
            self.assertEqual(e.parent_code, bytes(range(50, 66)))
            self.assertEqual(e.parent_locals, bytes(range(150, 190)))
            self.assertTrue(e.target_state & Entry.HELD_MARK)  # (a roll: the target's state marked, +188)

        seq, widx, nent = struct.unpack("<HHH", mu.mem_read(TSR * 16 + hdr_off + 8, 6))
        self.assertEqual((seq, widx), (70, 70 % nent))

        def call_with_filters(*filters):
            packed = b"".join(bytes([len(f)]) + f.ljust(8, b"\0") for f in filters)
            mu.mem_write(TSR * 16 + hdr_off + 32, struct.pack("<H", len(filters)) + packed)
            mu.reg_write(r.UC_X86_REG_CS, CALLER)
            mu.reg_write(r.UC_X86_REG_DS, GAME_DS)
            mu.reg_write(r.UC_X86_REG_SS, SS)
            mu.reg_write(r.UC_X86_REG_ESP, 0x800)
            mu.reg_write(r.UC_X86_REG_EBP, BP)
            mu.emu_start(CALLER * 16 + 0x10, CALLER * 16 + 0x10 + len(call))
            self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x800)
            self.assertEqual(mu.reg_read(r.UC_X86_REG_DS), GAME_DS)
            return struct.unpack("<H", mu.mem_read(TSR * 16 + hdr_off + 8, 2))[0], \
                struct.unpack("<H", mu.mem_read(TSR * 16 + hdr_off + 106, 2))[0]

        # no filter matches: the call is counted as skipped, not recorded, and rand() still works
        self.assertEqual(call_with_filters(b"\x11" * 8, after[:7] + b"\x00"), (70, 1))
        seed, value, _ = borland_rand(seed)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_AX), value)
        # the second filter matches: recorded
        self.assertEqual(call_with_filters(b"\x11" * 8, after[:8]), (71, 1))
        # a shorter filter matches on its own length
        self.assertEqual(call_with_filters(after[:3]), (72, 1))
        self.assertEqual(call_with_filters(after[:2] + b"\x00"), (72, 2))
        # the fifth (random(low, high)): recorded only for the psionic callers, whose code after the
        # call has 88h, 8Ah or 5Ah after its "add sp,4" (the parent's return, PARENT:0040h), not the
        # points of spells' pictures, whose bursts filled the ring
        five = (b"\x11" * 8,) * 4 + (after[:8],)
        self.assertEqual(call_with_filters(*five), (72, 3))  # (53: a picture's)
        for byte, seq in ((0x88, 73), (0x8A, 74), (0x5A, 75), (0x89, 75), (0x8B, 75), (0x50, 75)):
            mu.mem_write(PARENT * 16 + 0x43, bytes((byte,)))
            with self.subTest(byte=hex(byte)):
                self.assertEqual(call_with_filters(*five)[0], seq)
        mu.mem_write(PARENT * 16 + 0x43, bytes((53,)))

        call_at = [0x400]

        def run_probe(vector, bp_bytes, si, rest=b"\x90\x90\x90\x90\xf4"):
            mu.mem_write(SS * 16 + BP - 8, bp_bytes)
            code = bytes((0xCD, vector)) + rest
            call_at[0] += 0x10  # fresh code each time: the emulator caches translated code
            at = call_at[0]
            mu.mem_write(CALLER * 16 + at, code)
            # the saving throw's "mov ax, <spell table segment>", where DSUN.EXE has it
            mu.mem_write(CALLER * 16 + at - (0x79BB7 - 0x79A85), struct.pack("<H", 0x3E56))
            mu.reg_write(r.UC_X86_REG_CS, CALLER)
            mu.reg_write(r.UC_X86_REG_DS, GAME_DS)
            mu.reg_write(r.UC_X86_REG_SS, SS)
            mu.reg_write(r.UC_X86_REG_ESP, 0x800)
            mu.reg_write(r.UC_X86_REG_EBP, BP)
            mu.reg_write(r.UC_X86_REG_ESI, si)
            mu.reg_write(r.UC_X86_REG_EBX, 0xB0B0)
            mu.reg_write(r.UC_X86_REG_EAX, 0x12340000)
            mu.reg_write(r.UC_X86_REG_EFLAGS, IF | 2)
            mu.emu_start(CALLER * 16 + at, CALLER * 16 + at + len(code) - 1)
            seq = struct.unpack("<H", mu.mem_read(TSR * 16 + hdr_off + 8, 2))[0]
            nent = struct.unpack("<H", mu.mem_read(TSR * 16 + hdr_off + 12, 2))[0]
            e = Entry.parse(bytes(mu.mem_read(RING_SEG * 16 + ring + ((seq - 1) % nent) * Entry.SIZE, Entry.SIZE)))
            return e

        # the save probe: [bp-2] = total 15, [bp-1] = needs 12 -> CMP leaves carry clear (JAE taken)
        e = run_probe(VEC_SAVE, bytes([0] * 6 + [15, 12]), 0x5151)
        self.assertEqual((e.kind, e.raw & 0xFF, e.raw >> 8, e.bp, e.extra), (1, 15, 12, BP, 0x3E56))
        self.assertTrue(mu.reg_read(r.UC_X86_REG_EFLAGS) & IF)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_AL), 15)
        self.assertFalse(mu.reg_read(r.UC_X86_REG_EFLAGS) & 1)
        self.assertEqual((mu.reg_read(r.UC_X86_REG_SI), mu.reg_read(r.UC_X86_REG_BX)), (0x5151, 0xB0B0))
        self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x800)
        e = run_probe(VEC_SAVE, bytes([0] * 6 + [9, 12]), 0x5151)
        self.assertTrue(mu.reg_read(r.UC_X86_REG_EFLAGS) & 1)  # 9 < 12: carry set, JAE not taken
        # the AC probe: [bp-6] = 7 and SI = -3 -> AX = 4
        e = run_probe(VEC_AC, bytes([0, 0, 7, 0, 0, 0, 0, 0]), 0xFFFD, rest=b"\x90\x90\x90\xf4")
        self.assertEqual((e.kind, e.raw, e.extra), (2, 4, 0))
        self.assertEqual(mu.reg_read(r.UC_X86_REG_AX), 4)
        self.assertEqual((mu.reg_read(r.UC_X86_REG_SI), mu.reg_read(r.UC_X86_REG_BX)), (0xFFFD, 0xB0B0))
        self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x800)


    def test_text_probes_copy_the_text_and_do_the_routines_prologue(self):
        image = load_image()
        hdr_off = struct.unpack_from("<H", image, 20)[0]
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        probe_text, probe_msg = struct.unpack_from("<HH", image, hdr_off + 132)
        for vec, off in ((VEC_TEXT, probe_text), (VEC_MSG, probe_msg)):
            mu.mem_write(vec * 4, struct.pack("<HH", off, TSR))
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        mu.mem_write(GAME_DS * 16 + 0x100, b"Do not worry, \0")
        mu.mem_write(GAME_DS * 16 + 0x200, b"Long Sword is broken !\0")
        buf = TextBuffer(lambda a, n: bytes(mu.mem_read(a, n)), TSR * 16 + hdr_off)

        def call(vector, args, at):
            # the routine starts with INT (was PUSH BP / MOV BP,SP) then a NOP; its caller's
            # return address and arguments are on the stack
            mu.mem_write(CALLER * 16 + at, bytes((0xCD, vector, 0x90, 0xF4)))
            mu.mem_write(SS * 16 + 0x800, struct.pack("<HH", 0x1234, 0x5678) + args)
            for reg, value in ((r.UC_X86_REG_CS, CALLER), (r.UC_X86_REG_SS, SS), (r.UC_X86_REG_DS, GAME_DS),
                               (r.UC_X86_REG_ESP, 0x800), (r.UC_X86_REG_EBP, BP), (r.UC_X86_REG_ESI, 0x5151),
                               (r.UC_X86_REG_EAX, 0xAAAA), (r.UC_X86_REG_EFLAGS, IF | 2)):
                mu.reg_write(reg, value)
            mu.emu_start(CALLER * 16 + at, CALLER * 16 + at + 3)
            # as if PUSH BP / MOV BP,SP had run
            self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x7FE)
            self.assertEqual(mu.reg_read(r.UC_X86_REG_BP), 0x7FE)
            self.assertEqual(struct.unpack("<H", mu.mem_read(SS * 16 + 0x7FE, 2))[0], BP)
            for reg, want in ((r.UC_X86_REG_SI, 0x5151), (r.UC_X86_REG_AX, 0xAAAA), (r.UC_X86_REG_DS, GAME_DS)):
                self.assertEqual(mu.reg_read(reg), want)
            self.assertTrue(mu.reg_read(r.UC_X86_REG_EFLAGS) & IF)
            return buf.poll()

        recs = call(VEC_TEXT, struct.pack("<HHHH", 1, 0, 0, 119), 0x100)  # a portrait
        self.assertEqual([(x.kind, x.value, x.text) for x in recs], [(1, 119, "")])
        recs = call(VEC_TEXT, struct.pack("<HHHH", 2, 0x100, GAME_DS, 115), 0x110)
        self.assertEqual([(x.kind, x.value, x.text) for x in recs], [(2, 115, "Do not worry, ")])
        recs = call(VEC_MSG, struct.pack("<HH", 0x200, GAME_DS), 0x120)
        self.assertEqual([(x.kind, x.text) for x in recs], [(16, "Long Sword is broken !")])
        # "show the replies" passes no pointer: whatever lies above its arguments is not text
        recs = call(VEC_TEXT, struct.pack("<HHHH", 3, 0x100, GAME_DS, 0), 0x130)
        self.assertEqual([(x.kind, x.text) for x in recs], [(3, "")])


@unittest.skipIf(Uc is None, "unicorn is not installed")
class GameMessageTests(unittest.TestCase):
    """DOS_WRITE and DOS_QUIT (PROBE_DOS_OPEN's AH=40h and 4Ch): the text written to the screen
    kept in the far block's FAR_MSG, and on an exit with a code other than 0 GAMEMSG.BIN written:
    the header from DSCLOG, the stack and the text from the far block (gamereports.game_message)."""
    DOS, PSP = 0x8000, 0x2000

    def test_crash_report(self):
        from dsloader import gamereports
        image = load_image()
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        # (CMP AH,40h / JE DOS_WRITE / CMP AH,4Ch / JE DOS_QUIT, each JE short or near)
        found = re.search(rb"\x80\xfc\x40(?:\x0f\x84..|\x74.)\x80\xfc\x4c(?:\x0f\x84(?P<near>..)|\x74(?P<short>.))", image, re.S)
        self.assertIsNotNone(found)
        probe = found.start()
        quit_at = found.end() + int.from_bytes(found["near"] or found["short"], "little", signed=True)
        flag = image.find(bytes.fromhex("2e803e"), quit_at, quit_at + 12)
        self.assertGreater(flag, 0)
        image_flag, = struct.unpack_from("<H", image, flag + 3)
        self.assertEqual(image[image_flag], 1)  # (no file before FAR_INIT)
        mu.mem_write(TSR * 16 + image_flag, b"\0")
        old21 = image.find(bytes.fromhex("2eff2e"), quit_at)  # (the chain: jmp far [cs:old21])
        old21, = struct.unpack_from("<H", image, old21 + 3)
        mu.mem_write(TSR * 16 + old21, struct.pack("<HH", 0, self.DOS))
        mu.mem_write(self.DOS * 16, bytes((0xCD, 0xF0, 0xCF)))  # INT F0h (DOS, below), IRET
        written = []

        def interrupt(uc, intno, _):
            if intno != 0xF0:
                return real_mode_interrupt(uc, intno, _)
            ah, flags = uc.reg_read(r.UC_X86_REG_AH), uc.reg_read(r.UC_X86_REG_EFLAGS)
            if ah == 0x62:
                uc.reg_write(r.UC_X86_REG_BX, self.PSP)
            elif ah == 0x3C:
                uc.reg_write(r.UC_X86_REG_AX, 5)
            elif ah == 0x40 and uc.reg_read(r.UC_X86_REG_BX) == 5:
                at = uc.reg_read(r.UC_X86_REG_DS) * 16 + uc.reg_read(r.UC_X86_REG_DX)
                count = uc.reg_read(r.UC_X86_REG_CX)
                written.append(bytes(uc.mem_read(at, count)))
                uc.reg_write(r.UC_X86_REG_AX, count)
            uc.reg_write(r.UC_X86_REG_EFLAGS, flags & ~1)

        mu.hook_add(UC_HOOK_INTR, interrupt)
        mu.mem_write(0x21 * 4, struct.pack("<HH", probe, TSR))
        stack = bytes(range(256))
        mu.mem_write(SS * 16 + 0x800 - 20, b"\0" * 20 + stack)  # (PUSHA, DS and ES go below SP)

        def dos(ax, bx=0, cx=0, dx=0):
            mu.mem_write(CALLER * 16, bytes((0xCD, 0x21, 0xF4)))
            for reg, value in ((r.UC_X86_REG_CS, CALLER), (r.UC_X86_REG_SS, SS), (r.UC_X86_REG_DS, GAME_DS),
                               (r.UC_X86_REG_ESP, 0x800), (r.UC_X86_REG_EAX, ax), (r.UC_X86_REG_EBX, bx),
                               (r.UC_X86_REG_ECX, cx), (r.UC_X86_REG_EDX, dx), (r.UC_X86_REG_EFLAGS, IF | 2)):
                mu.reg_write(reg, value)
            mu.emu_start(CALLER * 16, CALLER * 16 + 2, count=200000)

        text = b"ABEND: VMDelHeap() " * 20  # (380 bytes: the ring keeps the last 256)
        mu.mem_write(GAME_DS * 16 + 0x100, text)
        dos(0x4000, 1, len(text), 0x100)
        self.assertEqual(written, [])
        dos(0x4C01)
        data = b"".join(written)
        self.assertEqual(data[:5], b"GMSG\1")
        self.assertEqual(struct.unpack_from("<HHH", data, 5), (self.PSP + 0x10, SS, 0x800 - 6))
        self.assertEqual(data[11:17], struct.pack("<HHH", 2, CALLER, IF | 2))  # (the INT's way back)
        self.assertEqual(data[17:11 + 256], stack[:250])
        self.assertEqual(struct.unpack_from("<H", data, 267)[0], 256)
        self.assertEqual(data[269:], text[-256:])
        message = gamereports.game_message(data)
        self.assertIn("The game quit with code 1", message)
        self.assertIn("VMDelHeap()", message)
        dos(0x4C01)  # (the first time only)
        self.assertEqual(len(b"".join(written)), len(data))


@unittest.skipIf(Uc is None, "unicorn is not installed")
class UseItemTests(unittest.TestCase):
    """PROBE_USE_ITEM, where the game uses the item on the pointer on what's under it: on as the
    compare and JNE it replaces would go, or, for an item the Loader answers (the cooked vulture),
    to the routine's end (DSUN.EXE: 7361Ah, 7361Dh and 7371Dh, less the address after the INT)."""
    NONE, SOME, DONE = 0x605, 0x608, 0x602 + 0x106

    def setUp(self):
        image = load_image()
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        self.hdr = TSR * 16 + image.find(HDR_SIG)
        # sti, pushad, push es, mov bx,sp, mov word cs:[use_done],106h, mov dx,3
        found = re.search(re.escape(bytes.fromhex("fb66600689e32ec706")) + b"..\x06\x01\xba\x03\x00", image, re.S)
        handler = found.start() if found else -1
        self.assertGreater(handler, 0)
        mu.mem_write(VEC_USE_ITEM * 4, struct.pack("<HH", handler, TSR))
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        self.taken = 0

        def companion(uc, access, address, size, value, _):  # answers as soon as it's asked
            if address == self.hdr + 180:
                uc.mem_write(self.hdr + 182, struct.pack("<H", value))
                uc.mem_write(self.hdr + 186, struct.pack("<H", self.taken))
        mu.hook_add(UC_HOOK_MEM_WRITE, companion, begin=self.hdr + 180, end=self.hdr + 181)

    def run_use(self, si, until, on=1):
        mu = self.mu
        mu.mem_write(CALLER * 16 + 0x600, bytes((0xCD, VEC_USE_ITEM, 0x90, 0x90, 0x90)))
        mu.mem_write(self.hdr + 178, struct.pack("<H", on))
        mu.mem_write(TSR * 16 + struct.unpack("<H", mu.mem_read(self.hdr + 176, 2))[0], b"\0")
        for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, esi=si).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + until, count=100000)
        self.assertEqual((mu.reg_read(r.UC_X86_REG_IP), mu.reg_read(r.UC_X86_REG_SP), mu.reg_read(r.UC_X86_REG_SI)),
                         (until, 0x800, si))

    def test_nothing_there(self):
        self.run_use(0xFFFF, self.NONE)

    def test_not_ours(self):
        """The Loader is told what was used on what: the pointer's item 1, item 231 in the
        segment the routine's "mov dx,<segment>" (3FEh past the INT) loads."""
        mu = self.mu
        mu.mem_write(GAME_DS * 16 + 0x17A0, struct.pack("<h", 1))
        mu.mem_write(CALLER * 16 + 0x602 + 0x3FE, struct.pack("<H", 0x9000))
        mu.mem_write(0x9000 * 16 + 1 * 10 + 0x44, struct.pack("<H", 231))
        self.run_use(300, self.SOME, on=0)
        self.run_use(300, self.SOME)  # the Loader says it's not its to answer
        self.assertEqual(struct.unpack("<HH", mu.mem_read(self.hdr + 184, 2) + mu.mem_read(self.hdr + 188, 2)),
                         (300, 231))

    def test_answered(self):
        self.taken = 1
        self.run_use(300, self.DONE)

    def test_vga_busy(self):
        """VGA_SAVE sets VGA_BUSY and VGA_RESTORE clears it, and the timer's LABEL_STAMP, which
        keeps the registers in the same slots, tests it before its own VGA_SAVE (a strike in a
        shadow pass once left the game's registers as the pass had them)."""
        mu = self.mu
        image = load_image()
        found = re.search(re.escape(bytes.fromhex("2ec606")) + b"(..)" + re.escape(bytes.fromhex("01bac403")), image, re.S)
        self.assertIsNotNone(found)
        busy, save = struct.unpack("<H", found.group(1))[0], found.start()
        clear = bytes.fromhex("2ec606") + struct.pack("<H", busy) + b"\x00\xc3"
        restore_end = image.find(clear)
        self.assertGreater(restore_end, save)
        self.assertEqual(image.count(bytes.fromhex("2e803e") + struct.pack("<H", busy) + b"\x00\x75"), 1)
        back = 0xE000

        def run(at):
            for name, value in dict(cs=TSR, ds=GAME_DS, ss=SS, esp=0x7FE).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.mem_write(SS * 16 + 0x7FE, struct.pack("<H", back))
            mu.emu_start(TSR * 16 + at, TSR * 16 + back, count=1000)
        run(save)
        self.assertEqual(mu.mem_read(TSR * 16 + busy, 1)[0], 1)
        restore = image.rfind(bytes.fromhex("bace03"), save, restore_end)  # (VGA_RESTORE's "mov dx,3CEh")
        run(restore)
        self.assertEqual(mu.mem_read(TSR * 16 + busy, 1)[0], 0)

    def test_unanswered_marked(self):
        """No answer in time (the Loader not reading, or held up by the game's busy item lists):
        on as the game would go, and the request marked answered (USE_REPLY = USE_SEQ), so the
        Loader doesn't pick the pocket later with no one seeing it."""
        from unicorn import UC_HOOK_MEM_READ
        mu = Uc(UC_ARCH_X86, UC_MODE_16)  # (no companion: nothing answers)
        mu.mem_map(0, 0x100000)
        image = load_image()
        mu.mem_write(TSR * 16, image)
        mu.mem_write(VEC_USE_ITEM * 4, struct.pack("<HH", struct.unpack("<HH", self.mu.mem_read(VEC_USE_ITEM * 4, 4))[0], TSR))
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)

        def tick(uc, access, address, size, value, _):  # (the BIOS clock moves on at each look)
            uc.mem_write(0x46C, struct.pack("<H", (struct.unpack("<H", uc.mem_read(0x46C, 2))[0] + 4) & 0xFFFF))
        mu.hook_add(UC_HOOK_MEM_READ, tick, begin=0x46C, end=0x46D)
        self.mu = mu
        self.run_use(300, self.SOME)  # (the game's own way: the JNE's target)
        seq, reply = struct.unpack("<HH", mu.mem_read(self.hdr + 180, 4))
        self.assertEqual((seq, reply), (1, 1))

    def test_xp(self):
        """What was lifted is worth XP (Kurzak's sword): before its text, DSCLOG's GIVE_XP calls
        the game's routine for a quest's XP (who, amount) and plays the quest's sound, once; with
        no XP, the sound the Loader asked for (PICK_SOUND: the purse's), once."""
        mu, calls = self.mu, []
        image = load_image()
        pick_sound = image.find(HDR_SIG) + 1824
        give_xp = image.find(bytes.fromhex("b8ffff2e8706") + struct.pack("<H", pick_sound))  # (its start)
        self.assertGreater(give_xp, 0)
        to_game = GAME_DS - 0x4356  # (the game's segments, from its DS)
        xp, sound = (to_game + 0x4251) * 16 + 0x005C, (to_game + 0x1A0A) * 16 + 0x0663
        for at in (xp, sound):
            mu.mem_write(at, b"\xcb")  # retf

        def called(uc, address, size, _):
            sp = uc.reg_read(r.UC_X86_REG_SS) * 16 + uc.reg_read(r.UC_X86_REG_SP)
            args = struct.unpack("<HH", uc.mem_read(sp + 4, 4))
            calls.append(("xp", args) if address == xp else ("sound", args[:1]))
        mu.hook_add(UC_HOOK_CODE, called, begin=xp, end=xp)
        mu.hook_add(UC_HOOK_CODE, called, begin=sound, end=sound)
        back = 0xE000  # (past the image: where its RET comes back to)

        def run():
            for name, value in dict(cs=TSR, ds=GAME_DS, ss=SS, esp=0x7FE, ebp=BP).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.mem_write(SS * 16 + 0x7FE, struct.pack("<H", back))
            mu.emu_start(TSR * 16 + give_xp, TSR * 16 + back, count=10000)
            self.assertEqual((mu.reg_read(r.UC_X86_REG_IP), mu.reg_read(r.UC_X86_REG_SP)), (back, 0x800))
        mu.mem_write(self.hdr + 262, struct.pack("<HH", 3, 200))  # Cilla (3), 200
        run()
        self.assertEqual(calls, [("xp", (3, 200)), ("sound", (53,))])
        self.assertEqual(struct.unpack("<H", mu.mem_read(self.hdr + 262, 2))[0], 0xFFFF)
        run()
        self.assertEqual(len(calls), 2)  # (asked for once)
        # no XP: the purse's sound the Loader asked for (PICK_SOUND, +1824), once, and the quest's
        # sound never with it
        mu.mem_write(self.hdr + 1824, struct.pack("<H", 141))
        run()
        self.assertEqual(calls[2:], [("sound", (132,))])  # (the mod's 141, as the lent entry 132)
        self.assertEqual(struct.unpack("<H", mu.mem_read(self.hdr + 1824, 2))[0], 0xFFFF)
        run()
        self.assertEqual(len(calls), 3)
        # XP and a purse's sound both asked for: the quest's sound only, and the other forgotten
        mu.mem_write(self.hdr + 262, struct.pack("<HH", 3, 200))
        mu.mem_write(self.hdr + 1824, struct.pack("<H", 141))
        run()
        self.assertEqual(calls[3:], [("xp", (3, 200)), ("sound", (53,))])
        self.assertEqual(struct.unpack("<H", mu.mem_read(self.hdr + 1824, 2))[0], 0xFFFF)


    def test_sound_tick(self):
        """SOUND_TICK, from the map's main loop: the sound the Loader asked for (SOUND_REQ, +1822:
        the hiding's), by the game's routine, once; nothing with none asked for; registers kept.
        The mod's own (140, 141) through the game's entries 131 and 132, lent for the call as
        digital ones whose descriptor names the BVOC, and put back."""
        mu, calls = self.mu, []
        image = load_image()
        req = image.find(HDR_SIG) + 1822
        tick = image.find(bytes.fromhex("2e833e") + struct.pack("<H", req) + bytes.fromhex("ff74"))
        self.assertGreater(tick, 0)
        sound = (GAME_DS - 0x4356 + 0x1A0A) * 16 + 0x0663
        mu.mem_write(sound, b"\xcb")  # retf

        table = (GAME_DS - 0x4356 + 0x3A98) * 16 + 0x08A2  # (the game's sounds: 6 bytes each)
        game_entries = bytes(range(1, 13))
        mu.mem_write(table + 131 * 6, game_entries)
        seen = []

        def called(uc, address, size, _):
            sp = uc.reg_read(r.UC_X86_REG_SS) * 16 + uc.reg_read(r.UC_X86_REG_SP)
            n = struct.unpack("<H", uc.mem_read(sp + 4, 2))[0]
            calls.append(n)
            if n in (131, 132):  # (the entry lent: a digital one, its descriptor naming the BVOC)
                entry = uc.mem_read(table + n * 6, 6)
                off, seg = struct.unpack_from("<HH", entry, 2)
                seen.append((entry[1], uc.mem_read(seg * 16 + off + 7, 1)[0]))
        mu.hook_add(UC_HOOK_CODE, called, begin=sound, end=sound)
        back = 0xE000

        def run():
            for name, value in dict(cs=TSR, ds=GAME_DS, ss=SS, esp=0x7FE, ebp=BP, eax=0x1111, ebx=0x2222,
                                    ecx=0x3333, edx=0x4444, es=0x5555).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.mem_write(SS * 16 + 0x7FE, struct.pack("<H", back))
            mu.emu_start(TSR * 16 + tick, TSR * 16 + back, count=10000)
            self.assertEqual([mu.reg_read(getattr(r, "UC_X86_REG_" + x)) for x in ("IP", "SP", "AX", "BX", "CX", "DX", "ES")],
                             [back, 0x800, 0x1111, 0x2222, 0x3333, 0x4444, 0x5555])
        run()
        self.assertEqual(calls, [])
        mu.mem_write(self.hdr + 1822, struct.pack("<H", 140))
        run()
        self.assertEqual(calls, [131])  # (the mod's 140, played as the lent entry 131)
        self.assertEqual(seen, [(5, 140)])
        self.assertEqual(struct.unpack("<H", mu.mem_read(self.hdr + 1822, 2))[0], 0xFFFF)
        self.assertEqual(bytes(mu.mem_read(table + 131 * 6, 12)), game_entries)  # (put back)
        run()
        self.assertEqual(calls, [131])  # (once)
        for n, slot in ((141, 132), (53, 53)):  # (the next of the mod's; one of the game's as it is)
            mu.mem_write(self.hdr + 1822, struct.pack("<H", n))
            run()
            self.assertEqual(calls[-1], slot)
        self.assertEqual(seen, [(5, 140), (5, 141)])
        self.assertEqual(bytes(mu.mem_read(table + 131 * 6, 12)), game_entries)

    def test_ghost_dispatch(self):
        """PROBE_GHOST, over the game's "call far 1A0A:3180" drawing a thing (DI): with GHOST_ON 0,
        or a thing neither hidden (STEALTH, for 0-3) nor marked in GHOST_TAB, the game's routine is
        called with the call's arguments as they were, and the way on is past the call's segment;
        a see-through one isn't given to the game's routine (DSCLOG draws it: here a frame the
        picture doesn't have, so nothing)."""
        from dsloader import ghost
        from dsloader.gamepatch import VEC_GHOST
        mu, calls = self.mu, []
        image = load_image()
        at = install_at(image, VEC_GHOST)  # (the install's table: once, its vector no other probe's,
        self.assertGreater(at, 0)          #   as VECTOR_TABLE checks)
        handler = struct.unpack_from("<H", image, at + 4)[0]
        draw = (GAME_DS - 0x4356 + 0x1A0A) * 16 + 0x3180
        mu.mem_write(draw, b"\xcb")  # retf
        seg = 0x8800
        mu.mem_write(self.hdr + ghost.TSR_GHOST_SEG, struct.pack("<H", seg))
        mu.mem_write(seg * 16 + ghost.GH_TAB, bytes(65))
        picture = 0x8000
        mu.mem_write(picture * 16, bytes(16))  # (a picture of no frames)

        def called(uc, address, size, _):
            sp = uc.reg_read(r.UC_X86_REG_SS) * 16 + uc.reg_read(r.UC_X86_REG_SP)
            calls.append(struct.unpack("<7H", uc.mem_read(sp + 4, 14)))
        mu.hook_add(UC_HOOK_CODE, called, begin=draw, end=draw)
        site = 0x0600
        args = (3, 100, 80, 1, 0, picture, 2)  # page, x, y, mirrored, the picture (offset, segment), frame

        def run(thing):
            sp = 0x7F0 - 14
            mu.mem_write(SS * 16 + sp, struct.pack("<7H", *args))
            sp -= 6
            mu.mem_write(SS * 16 + sp, struct.pack("<3H", site + 2, CALLER, 0x0202))  # (the INT's frame)
            for name, value in dict(cs=TSR, ds=GAME_DS, ss=SS, esp=sp, ebp=BP, edi=thing, esi=0x4444).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(TSR * 16 + handler, CALLER * 16 + site + 5, count=20000)
            self.assertEqual((mu.reg_read(r.UC_X86_REG_SP), mu.reg_read(r.UC_X86_REG_DI), mu.reg_read(r.UC_X86_REG_SI)),
                             (0x7F0 - 14, thing, 0x4444))
        mu.mem_write(self.hdr + ghost.TSR_GHOST_ON, struct.pack("<H", 0))
        mu.mem_write(self.hdr + 204, struct.pack("<H", 1))  # (party member 0 hidden)
        run(0)
        self.assertEqual(calls, [args])  # (GHOST_ON 0: as ever)
        mu.mem_write(self.hdr + ghost.TSR_GHOST_ON, struct.pack("<H", 1))
        for thing in (0xFFFF, 1, 5):  # (a wall; a party member not hidden; a creature not marked)
            run(thing)
        self.assertEqual(calls, [args] * 4)
        run(0)  # (hidden: DSCLOG's)
        mu.mem_write(seg * 16 + ghost.GH_TAB, bytes((0x20,)))  # (thing 5 invisible)
        run(5)
        self.assertEqual(len(calls), 4)

    def test_solid_at_turn_end(self):
        """A party member drawn see-through while hidden (PROBE_GHOST) and hidden no longer has the
        next redrawing of what moved (PROBE_REDRAW_ALL) take in the whole view, once: so it is drawn
        solid within the enemies' turns, when the main loop (VIEW_REDRAW) doesn't run."""
        from dsloader import ghost
        from dsloader.gamepatch import VEC_GHOST, VEC_REDRAW_ALL
        mu = self.mu
        image = load_image()

        def handler(vector):
            at = install_at(image, vector)
            self.assertGreater(at, 0)
            return struct.unpack_from("<H", image, at + 4)[0]
        ghost_at, redraw_at = handler(VEC_GHOST), handler(VEC_REDRAW_ALL)
        seg, picture, site = 0x8800, 0x8000, 0x0600
        mu.mem_write(seg * 16 + ghost.GH_TAB, bytes(65))
        mu.mem_write(picture * 16, bytes(16))  # (a picture of no frames: nothing drawn)
        mu.mem_write(self.hdr + ghost.TSR_GHOST_SEG, struct.pack("<H", seg))
        mu.mem_write(self.hdr + ghost.TSR_GHOST_ON, struct.pack("<H", 1))

        def run(at, sp, bp=BP, thing=0):
            sp -= 6
            mu.mem_write(SS * 16 + sp, struct.pack("<3H", site + 2, CALLER, 0x0202))  # (the INT's frame)
            for name, value in dict(cs=TSR, ds=GAME_DS, ss=SS, esp=sp, ebp=bp, edi=thing).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(TSR * 16 + at, CALLER * 16 + site + 2, count=20000)

        def drawn(hidden):
            mu.mem_write(self.hdr + 204, struct.pack("<H", hidden))
            sp = 0x7F0 - 14
            mu.mem_write(SS * 16 + sp, struct.pack("<7H", 3, 100, 80, 0, 0, picture, 2))
            run(ghost_at, sp)

        def redrawn(hidden):  # the rectangle round what moved: x0, x1, y0, y1 at [BP-8] down
            mu.mem_write(self.hdr + 204, struct.pack("<H", hidden))
            mu.mem_write(SS * 16 + BP - 0x0E, struct.pack("<4H", 120, 60, 151, 40))  # y1, y0, x1, x0
            mu.mem_write(SS * 16 + BP + 6, struct.pack("<2H", 0, 0))
            run(redraw_at, BP - 0x20)
            y1, y0, x1, x0 = struct.unpack("<4H", mu.mem_read(SS * 16 + BP - 0x0E, 8))
            return x0, x1, y0, y1
        moved, whole = (40, 151, 60, 120), (0, 0x13F, 0, 0xC7)
        self.assertEqual(redrawn(0), moved)  # (no one drawn see-through)
        drawn(1)  # (party member 0 hidden: see-through)
        self.assertEqual(redrawn(1), moved)  # (still hidden)
        self.assertEqual(redrawn(0), whole)  # (the turn passed)
        self.assertEqual(redrawn(0), moved)  # (once)
        drawn(1)
        self.assertEqual(redrawn(2), whole)  # (another hidden: still member 0's)

    def test_whole_view_when_the_table_changes(self):
        """The Loader having written GHOST_TAB anew (GH_CHANGED: an invisibility ended in the
        enemies' turns), the next redrawing of what moved takes in the whole view, once, and
        clears the mark; with see-through figures off, nothing."""
        from dsloader import ghost
        from dsloader.gamepatch import VEC_REDRAW_ALL
        mu = self.mu
        image = load_image()
        at = install_at(image, VEC_REDRAW_ALL)
        self.assertGreater(at, 0)
        redraw_at = struct.unpack_from("<H", image, at + 4)[0]
        seg, site = 0x8800, 0x0600
        mu.mem_write(seg * 16 + ghost.GH_TAB, bytes(80))
        mu.mem_write(self.hdr + ghost.TSR_GHOST_SEG, struct.pack("<H", seg))
        mu.mem_write(self.hdr + 204, struct.pack("<H", 0))  # (no one hidden)

        def redrawn():
            sp = BP - 0x20 - 6
            mu.mem_write(SS * 16 + sp, struct.pack("<3H", site + 2, CALLER, 0x0202))
            mu.mem_write(SS * 16 + BP - 0x0E, struct.pack("<4H", 120, 60, 151, 40))
            mu.mem_write(SS * 16 + BP + 6, struct.pack("<2H", 0, 0))
            for name, value in dict(cs=TSR, ds=GAME_DS, ss=SS, esp=sp, ebp=BP, edi=0).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(TSR * 16 + redraw_at, CALLER * 16 + site + 2, count=20000)
            y1, y0, x1, x0 = struct.unpack("<4H", mu.mem_read(SS * 16 + BP - 0x0E, 8))
            return x0, x1, y0, y1
        moved, whole = (40, 151, 60, 120), (0, 0x13F, 0, 0xC7)
        mu.mem_write(self.hdr + ghost.TSR_GHOST_ON, struct.pack("<H", 1))
        self.assertEqual(redrawn(), moved)
        mu.mem_write(seg * 16 + ghost.GH_CHANGED, b"\x01")
        self.assertEqual(redrawn(), whole)
        self.assertEqual(mu.mem_read(seg * 16 + ghost.GH_CHANGED, 1), b"\x00")
        self.assertEqual(redrawn(), moved)  # (once)
        mu.mem_write(self.hdr + ghost.TSR_GHOST_ON, struct.pack("<H", 0))
        mu.mem_write(seg * 16 + ghost.GH_CHANGED, b"\x01")
        self.assertEqual(redrawn(), moved)  # (see-through figures off)

    def test_ghost_draw_many_runs(self):
        """GHOST_DRAW over a frame of more runs than its spans hold (300: two one-pixel runs on each
        of 150 rows; some of the game's pictures have up to 563): the figure drawn as far as they
        go (BLEND's colour, 0 here, over the page), and nothing written past GHOST's block."""
        from dsloader import ghost
        from dsloader.gamepatch import VEC_GHOST
        mu = self.mu
        image = load_image()
        at = install_at(image, VEC_GHOST)
        handler = struct.unpack_from("<H", image, at + 4)[0]
        seg = 0x8800
        end = ghost.GH_TAB + 80 + 4096 + 192 * 8  # (GH_SPANS past GH_PIX's 4096, then 192 spans)
        mu.mem_write(seg * 16, bytes(end))  # (BLEND all 0)
        mu.mem_write(seg * 16 + end, b"\xAA" * 4096)
        mu.mem_write(self.hdr + ghost.TSR_GHOST_SEG, struct.pack("<H", seg))
        mu.mem_write(self.hdr + ghost.TSR_GHOST_ON, struct.pack("<H", 1))
        mu.mem_write(self.hdr + 204, struct.pack("<H", 1))  # (party member 0 hidden)
        # page 3: the whole screen at A000h (the page table at the load segment + 980h)
        pages = ((GAME_DS - 0x4356 + 0x0980) & 0xFFFF) * 16  # (segments wrap, as in real mode)
        for field, value in ((4, 0xA000), (0x404, 0), (0x604, 0), (0x804, 319), (0xA04, 199), (0xC04, 0)):
            mu.mem_write(pages + 6 + field, struct.pack("<H", value))
        mu.mem_write(0xA0000, b"\x55" * 16000)
        rows = b"".join(bytes((y, 10, 0, 1, 2, 0, 7, 30, 0x80, 1, 2, 0, 7)) for y in range(150))
        frame = struct.pack("<HH", 40, 150) + rows + b"\xFF"
        picture = 0x8000
        mu.mem_write(picture * 16, struct.pack("<HHHI", 0, 0, 1, 10) + frame)
        sp = 0x7F0 - 14
        mu.mem_write(SS * 16 + sp, struct.pack("<7H", 3, 100, 10, 0, 0, picture, 0))
        sp -= 6
        mu.mem_write(SS * 16 + sp, struct.pack("<3H", 0x602, CALLER, 0x0202))
        for name, value in dict(cs=TSR, ds=GAME_DS, ss=SS, esp=sp, ebp=BP, edi=0, esi=0x4444).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(TSR * 16 + handler, CALLER * 16 + 0x605, count=200000)
        self.assertEqual((mu.reg_read(r.UC_X86_REG_SP), mu.reg_read(r.UC_X86_REG_SI)), (0x7F0 - 14, 0x4444))
        self.assertEqual(bytes(mu.mem_read(seg * 16 + end, 4096)), b"\xAA" * 4096)
        screen = bytes(mu.mem_read(0xA0000, 16000))
        self.assertEqual(screen[10 * 80 + 110 // 4], 0)  # (the first row's first pixel: drawn)
        self.assertEqual(screen[10 * 80 + 120 // 4], 0x55)  # (between its two runs: not)

    def test_ghost_draw_no_picture(self):
        """A see-through figure whose picture isn't loaded yet (its far pointer 0:0): nothing
        drawn, as the game's own routine skips it (GHOST_DRAW read the interrupt table as one)."""
        from dsloader import ghost
        from dsloader.gamepatch import VEC_GHOST
        mu = self.mu
        image = load_image()
        at = install_at(image, VEC_GHOST)
        handler = struct.unpack_from("<H", image, at + 4)[0]
        seg = 0x8800
        mu.mem_write(seg * 16, bytes(ghost.GH_TAB + 80))
        mu.mem_write(self.hdr + ghost.TSR_GHOST_SEG, struct.pack("<H", seg))
        mu.mem_write(self.hdr + ghost.TSR_GHOST_ON, struct.pack("<H", 1))
        mu.mem_write(self.hdr + 204, struct.pack("<H", 1))  # (party member 0 hidden)
        pages = ((GAME_DS - 0x4356 + 0x0980) & 0xFFFF) * 16
        for field, value in ((4, 0xA000), (0x404, 0), (0x604, 0), (0x804, 319), (0xA04, 199), (0xC04, 0)):
            mu.mem_write(pages + 6 + field, struct.pack("<H", value))
        mu.mem_write(0xA0000, b"\x55" * 16000)
        mu.mem_write(0, bytes(range(256)) * 4)  # (the interrupt table: what a 0:0 picture would read)
        sp = 0x7F0 - 14
        mu.mem_write(SS * 16 + sp, struct.pack("<5HIH", 3, 100, 10, 0, 0, 0, 0)[:14])
        sp -= 6
        mu.mem_write(SS * 16 + sp, struct.pack("<3H", 0x602, CALLER, 0x0202))
        for name, value in dict(cs=TSR, ds=GAME_DS, ss=SS, esp=sp, ebp=BP, edi=0, esi=0x4444).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(TSR * 16 + handler, CALLER * 16 + 0x605, count=200000)
        self.assertEqual((mu.reg_read(r.UC_X86_REG_SP), mu.reg_read(r.UC_X86_REG_SI)), (0x7F0 - 14, 0x4444))
        self.assertEqual(bytes(mu.mem_read(0xA0000, 16000)), b"\x55" * 16000)


@unittest.skipIf(Uc is None, "unicorn is not installed")
class BeltTests(unittest.TestCase):
    """PROBE_BELT, at the end of the game's thief skill routine (where "mov ax,si" was): a thief
    wearing a belt gets 5 more to pick pockets and open locks, with SKILLS_ON's belt bit."""
    CREATURES, ITEMS = 0x9000, 0xA000
    DS = 0x8000  # (the game's DS: its things table, 9E4h paragraphs below, clear of DSCLOG's image)

    def setUp(self):
        from dsloader.gamepatch import VEC_BELT
        image = load_image()
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        self.hdr = TSR * 16 + image.find(HDR_SIG)
        handler = image.find(bytes.fromhex("fb89f0837e0a00"))
        self.assertGreater(handler, 0)
        mu.mem_write(VEC_BELT * 4, struct.pack("<HH", handler, TSR))
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        mu.mem_write(self.DS * 16 + 0x1665, struct.pack("<HH", 0, self.CREATURES))
        mu.mem_write(self.DS * 16 + 0x165D, struct.pack("<HH", 0, self.ITEMS))
        things = (self.DS + 0x3972 - 0x4356) * 16 + 0xC36  # (the things table, from the game's DS)
        # object 3: creature 1, whose first list is object 10: item 4
        for thing, kind, index in ((3, 2, 1), (10, 1, 4)):
            mu.mem_write(things + thing * 3, struct.pack("<BH", kind, index))
        mu.mem_write(self.CREATURES * 16 + 0x3A + 8, struct.pack("<HHH", 10, 9999, 9999))
        mu.mem_write(self.CREATURES * 16 + 0x3A + 0x25, bytes((12,)))  # (INT 12: nothing to read languages)
        self.wear(5)

    def wear(self, slot):
        rec = bytearray(21)
        struct.pack_into("<H", rec, 4, 9999)
        rec[0x11] = slot
        self.mu.mem_write(self.ITEMS * 16 + 4 * 21, bytes(rec))

    def chance(self, skill, on=2, si=40):
        mu = self.mu
        mu.mem_write(self.hdr + 266, struct.pack("<H", on))
        mu.mem_write(SS * 16 + BP + 8, struct.pack("<I", skill))
        mu.mem_write(CALLER * 16 + 0x600, bytes((0xCD, 0xD9)))
        for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2,
                                esi=si, edi=3, ebx=0x1234, ecx=0x5678, edx=0x9ABC, es=0x4444).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + 0x602, count=10000)
        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_SI, r.UC_X86_REG_DI, r.UC_X86_REG_BX,
                                                   r.UC_X86_REG_CX, r.UC_X86_REG_DX, r.UC_X86_REG_ES)],
                         [0x800, si, 3, 0x1234, 0x5678, 0x9ABC, 0x4444])
        return mu.reg_read(r.UC_X86_REG_AX)

    def test_pockets_and_locks(self):
        self.assertEqual([self.chance(skill) for skill in range(4)], [45, 45, 40, 40])

    def test_off(self):
        self.assertEqual(self.chance(0, on=1), 40)  # (the stealth bit alone)
        self.assertEqual(self.chance(0, on=0), 40)

    def test_no_belt(self):
        self.wear(20)  # (in the pack)
        self.assertEqual(self.chance(1), 40)

    def test_read_languages(self):
        """Read languages in the game's own rolls (the story's writing: scriptfixes' slime book) gets INT's
        adjustment too (RL_INT, game.INT_READ_ADJUST), as the Loader's READ_LANG; the other skills not."""
        from dsloader import game
        for intelligence in (3, 8, 9, 10, 12, 17, 18, 20, 22, 25):
            self.mu.mem_write(self.CREATURES * 16 + 0x3A + 0x25, bytes((intelligence,)))
            with self.subTest(intelligence=intelligence):
                self.assertEqual(self.chance(7), max(0, 40 + game.int_read_adjustment(intelligence)))
                self.assertEqual(self.chance(7, si=90), min(95, 90 + game.int_read_adjustment(intelligence)))
                self.assertEqual(self.chance(5), 40)

    def test_assassin(self):
        """An Assassin (kits on): 15 less to pick pockets and open locks (kits.thief_skill), the
        belt's 5 still added, never below 0."""
        from dsloader import kits
        sheets = 0xB000
        self.mu.mem_write(self.DS * 16 + 0x1661, struct.pack("<HH", 0, sheets))
        self.mu.mem_write(self.CREATURES * 16 + 0x3A + 4, struct.pack("<H", 2))  # (creature 1: sheet 2)
        sheet = bytearray(game.SHEET_SIZE)
        sheet[0x21], sheet[0x43] = 17, 2
        self.mu.mem_write(sheets * 16 + 2 * 0x47, bytes(sheet))
        self.mu.mem_write(self.hdr + 270, struct.pack("<H", 1))
        self.assertEqual([self.chance(skill) for skill in range(4)], [30, 30, 40, 40])
        self.assertEqual(self.chance(0, si=5), 0)
        self.assertEqual(self.chance(0, on=0), 25)
        self.assertEqual([kits.thief_skill(kits.ASSASSIN, k) for k in range(4)], [-15, -15, 0, 0])

    def test_swashbuckler(self):
        """A Swashbuckler (kits on): its bad luck, a d26 less 1 (0 to kits.BAD_LUCK) off each roll
        from the game's seed, kept in the header (TSR_BAD_LUCK: the amount, then whose creature),
        the belt's 5 still added to pick pockets and open locks, never below 0; kits off, none."""
        from dsloader import kits
        sheets = 0xB000
        self.mu.mem_write(self.DS * 16 + 0x1661, struct.pack("<HH", 0, sheets))
        self.mu.mem_write(self.CREATURES * 16 + 0x3A + 4, struct.pack("<H", 2))
        sheet = bytearray(game.SHEET_SIZE)
        sheet[0x21], sheet[0x43] = 17, 1
        self.mu.mem_write(sheets * 16 + 2 * 0x47, bytes(sheet))
        self.mu.mem_write(self.hdr + 270, struct.pack("<H", 1))
        luck = lambda seed: ((((seed * 0x015A4E35 + 1) & 0xFFFFFFFF) >> 16) & 0x7FFF) * 26 // 32768
        for seed in (0x12345678, 0x0BADF00D, 7, 0xFFFFFFFF):
            for skill in range(8):
                with self.subTest(seed=seed, skill=skill):
                    self.mu.mem_write(self.DS * 16 + 0x4122, struct.pack("<I", seed))
                    self.assertEqual(self.chance(skill), max(0, (45 if skill < 2 else 40) - luck(seed)))
                    self.assertEqual(struct.unpack("<BH", self.mu.mem_read(self.hdr + kits.TSR_BAD_LUCK, 3)),
                                     (luck(seed), 1))  # (creature 1)
        self.mu.mem_write(self.DS * 16 + 0x4122, struct.pack("<I", 0x0BADF00D))
        self.assertGreater(luck(0x0BADF00D), 5)
        self.assertEqual(self.chance(4, si=5), 0)  # (never below 0)
        self.mu.mem_write(self.hdr + 270, struct.pack("<H", 0))
        self.assertEqual([self.chance(skill) for skill in range(5)], [45, 45, 40, 40, 40])
        self.assertEqual({kits.thief_skill(kits.SWASHBUCKLER, k) for k in range(8)}, {0})
        self.assertEqual([kits.bad_luck([kits.SWASHBUCKLER], lambda a, b: b), kits.bad_luck([kits.ASSASSIN], lambda a, b: b)],
                         [kits.BAD_LUCK, 0])

    def test_multiclass_kits(self):
        """The fighter/thieves' kits (creature 1, a party member): their KIT_SKILLS rows as
        kits.thief_skill, the belt's 5 too, no less than 0; a Military Scout's by the sky (the
        header's +350, KIT_OUTDOORS: bit 1)."""
        from dsloader import kits
        sheets = 0xB000
        self.mu.mem_write(self.DS * 16 + 0x1661, struct.pack("<HH", 0, sheets))
        self.mu.mem_write(self.CREATURES * 16 + 0x3A + 4, struct.pack("<H", 2))
        self.mu.mem_write(self.hdr + 270, struct.pack("<H", 1))
        belt = (5, 5, 0, 0, 0, 0, 0, 0)
        try:
            for race, kit, kid in ((4, 1, kits.SHADOWBLADE), (4, 2, kits.SCOUT), (2, 1, kits.GHETTO),
                                   (2, 2, kits.WAYFINDER), (4, 0, 0), (3, 1, 0)):
                sheet = bytearray(game.SHEET_SIZE)
                sheet[0x18], sheet[0x21], sheet[0x22], sheet[0x43] = race, 9, 17, kit
                self.mu.mem_write(sheets * 16 + 2 * 0x47, bytes(sheet))
                for outdoors in (True, False):
                    self.mu.mem_write(self.hdr + 350, bytes((2 if outdoors else 0,)))
                    with self.subTest(race=race, kit=kit, outdoors=outdoors):
                        self.assertEqual([self.chance(skill) for skill in range(8)],
                                         [max(0, 40 + belt[s] + kits.thief_skill(kid, s, outdoors)) for s in range(8)])
                        self.assertEqual(self.chance(0, si=5, on=0), max(0, 5 + kits.thief_skill(kid, 0, outdoors)))
        finally:
            self.mu.mem_write(self.hdr + 270, struct.pack("<H", 0))
            self.mu.mem_write(self.hdr + 350, bytes(1))
        self.assertEqual([kits.thief_skill(kits.SCOUT, s, True) for s in range(8)], [0, 0, 10, 10, 10, 0, 10, 0])
        self.assertEqual([kits.thief_skill(kits.SCOUT, s, False) for s in range(8)], [0, 0, -5, -5, -5, 0, -5, 0])


@unittest.skipIf(Uc is None, "unicorn is not installed")
class WornTests(unittest.TestCase):
    """PROBE_WORN: an ability item counts only worn; a gladiator's armour optimisation only in armour."""
    CREATURES, ITEMS, TYPES = 0x9000, 0xA000, 0xB000
    AC_AT = 0x22C6  # (the AC routine's INT: its return address tells the two places apart)

    def setUp(self):
        image = load_image()
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        at = if_framed(image, bytes.fromhex("5589e5817e02c822"))
        self.assertGreater(at, 0)
        mu.mem_write(VEC_WORN * 4, struct.pack("<HH", at, TSR))
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        mu.mem_write(GAME_DS * 16 + 0x1665, struct.pack("<HH", 0, self.CREATURES))
        mu.mem_write(GAME_DS * 16 + 0x165D, struct.pack("<HH", 0, self.ITEMS))
        mu.mem_write(GAME_DS * 16 + 0x1669, struct.pack("<HH", 0, self.TYPES))
        things = (GAME_DS - 0x9E4) * 16 + 0xC36  # (THINGS_SEG: the game's DS less 9E4h paragraphs)
        # thing 3: creature 1, its first list thing 10 (item 4)
        for thing, kind, index in ((3, 2, 1), (10, 1, 4)):
            mu.mem_write(things + thing * 3, struct.pack("<BH", kind, index))
        mu.mem_write(self.CREATURES * 16 + 0x3A + 8, struct.pack("<HHH", 10, 9999, 9999))
        mu.mem_write(self.TYPES * 16 + 6 * 0x14 + 0x0F, bytes([0x80]))  # type 6: armour
        mu.mem_write(self.TYPES * 16 + 7 * 0x14, bytes([4]))  # type 7: a shield
        mu.mem_write(self.TYPES * 16 + 7 * 0x14 + 0x0F, bytes([0x80]))

    def item(self, typ, slot, ability=0):
        rec = bytearray(21)
        struct.pack_into("<H", rec, 4, 9999)
        struct.pack_into("<H", rec, 0x0A, typ)
        rec[0x0F], rec[0x11] = ability, slot
        self.mu.mem_write(self.ITEMS * 16 + 4 * 21, bytes(rec))

    def run_at(self, at, **regs):
        mu = self.mu
        mu.mem_write(CALLER * 16 + at, bytes((0xCD, VEC_WORN)))
        for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, **regs).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(CALLER * 16 + at, CALLER * 16 + at + 2)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x800)

    def test_ability_byte_only_worn(self):
        """AL: the item's +0Fh in a worn slot (0-13), 0 in the backpack (14-25) or none."""
        for slot, want in ((3, 0xFA), (0, 0xFA), (13, 0xFA), (14, 0), (25, 0), (0xFF, 0)):
            with self.subTest(slot=slot):
                self.item(6, slot, 0xFA)
                self.run_at(0x600, es=self.ITEMS, ebx=4 * 21, eax=0x1234)
                self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AL), want)

    def gladiator(self, flags):
        """The AC routine's test for thing 3, its sheet's +12h FLAGS: (ZF, CF) as the game's jbe sees them."""
        mu = self.mu
        mu.mem_write(self.CREATURES * 16 + 0x400 + 0x12, struct.pack("<H", flags))
        self.run_at(self.AC_AT, es=self.CREATURES, ebx=0x400, edi=3, edx=0x4444)
        f = mu.reg_read(r.UC_X86_REG_EFLAGS)
        self.assertEqual((mu.reg_read(r.UC_X86_REG_DX), mu.reg_read(r.UC_X86_REG_ES), mu.reg_read(r.UC_X86_REG_BX)),
                         (0x4444, self.CREATURES, 0x400))
        return bool(f & 0x40), bool(f & 1)

    def test_gladiator_bonus_needs_armour(self):
        for typ, slot, want_bonus in ((6, 9, True), (6, 6, True), (6, 14, False), (7, 3, False)):
            with self.subTest(typ=typ, slot=slot):
                self.item(typ, slot)
                self.assertEqual(self.gladiator(0x40), (not want_bonus, False))
        self.item(6, 9)
        self.assertEqual(self.gladiator(0x01), (True, False))  # not a gladiator: no bonus, armour or not

    def test_blast_knocks_out(self):
        """The damage routine's death test (612E:194Bh, "cmp ax,dx" then jg): its own flags,
        except for a party member (DI 0-3) with Psionic Blast's hit points still in BLAST_HP and
        damage under 10000, whose flags say "greater" (knocked out, not killed)."""
        mu, image = self.mu, load_image()
        hdr = TSR * 16 + struct.unpack_from("<H", image, 20)[0]
        def greater(di, ax, dx, kept):
            mu.mem_write(hdr + 1814, struct.pack("<4h", 0, kept, 0, 0))
            self.run_at(0x194B, edi=di, eax=ax, edx=dx, ebx=0x1234)
            f = mu.reg_read(r.UC_X86_REG_EFLAGS)
            zf, sf, of = bool(f & 0x40), bool(f & 0x80), bool(f & 0x800)
            self.assertEqual((mu.reg_read(r.UC_X86_REG_AX), mu.reg_read(r.UC_X86_REG_DX), mu.reg_read(r.UC_X86_REG_BX)),
                             (ax, dx, 0x1234))
            return not zf and sf == of
        self.assertFalse(greater(1, 20, 25, 0))   # (nothing kept: killed, as the game)
        self.assertTrue(greater(1, 20, 25, 7))    # (kept: knocked out)
        self.assertTrue(greater(1, 30, 25, 0))    # (not enough to kill: the game's own)
        self.assertFalse(greater(1, 20, 10000, 7))  # (Disintegrate still kills)
        self.assertFalse(greater(5, 20, 25, 7))   # (not a party member)

    def test_champion_body(self):
        """Where the game makes a Dead Body (612E:2752h, its INT returning to 2754h): AX the body's
        object, 1101, the rubble of a golem (4231, champions.RUBBLE: monster kind 23, its creature record's +16h, and base INT 3: a psurlon, of the same kind, leaves a Dead Body), a braxat's body (5796,
        champions.BRAXAT_BODY: kind 18, acidbreath.KIND, and INT 14), or a
        dead thri-kreen's (2666, champions.BODY) when the dying creature ([BP+6],
        a map object: its creature's sheet, +18h the race) is a thri-kreen (8), any (the champions'
        Tohr-kreen only till 2026-11-11, when the arena's died as a human's body), and the game has
        the Loader's objects (OBJECTS_ON, header +218: 0, the game's own, which has no 2666)."""
        mu, image = self.mu, load_image()
        hdr = TSR * 16 + struct.unpack_from("<H", image, 20)[0]
        things = (GAME_DS - 0x9E4) * 16 + 0xC36
        SHEETS = 0xC000
        mu.mem_write(GAME_DS * 16 + 0x1661, struct.pack("<HH", 0, SHEETS))
        for thing, creature, sheet, race, kind, mind in ((7, 2, 5, 8, 0, 9), (40, 3, 6, 1, 0, 9), (41, 4, 7, 14, 23, 3),
                                                       (42, 5, 8, 14, 23, 12), (43, 6, 9, 12, 18, 14),
                                                       (44, 7, 10, 12, 18, 3), (45, 8, 11, 12, 23, 14),
                                                       (46, 9, 12, 1, 0, 14)):
            mu.mem_write(things + thing * 3, struct.pack("<BH", 2, creature))
            mu.mem_write(self.CREATURES * 16 + creature * 0x3A + 4, struct.pack("<H", sheet))
            mu.mem_write(self.CREATURES * 16 + creature * 0x3A + 0x16, bytes([kind]))
            mu.mem_write(SHEETS * 16 + sheet * 0x47 + 0x16, bytes([0, 0, race, 0, 0, 0, 0, 0, mind]))
        for on, thing, want in ((1, 7, 2666), (1, 40, 1101), (1, 41, 4231), (1, 42, 1101), (0, 7, 1101), (0, 41, 1101),
                                (1, 43, 5796), (1, 44, 1101), (1, 45, 1101), (1, 46, 1101), (0, 43, 1101)):
            with self.subTest(objects_on=on, thing=thing):
                mu.mem_write(hdr + 218, struct.pack("<H", on))
                mu.mem_write(SS * 16 + BP + 6, struct.pack("<H", thing))
                self.run_at(0x2752, eax=0x1234, ebx=0x5555, edx=0x6666)
                self.assertEqual((mu.reg_read(r.UC_X86_REG_AX), mu.reg_read(r.UC_X86_REG_BX), mu.reg_read(r.UC_X86_REG_DX)),
                                 (want, 0x5555, 0x6666))

    def test_psionic_blast_kept(self):
        """Psionic Blast's "or byte [si],1" (80F5:0B67h): the OR done, and the loss ([BP-18h]) added
        to BLAST_HP (header +1814) for party member DI (0-3); a monster's (DI 4 up) not kept."""
        mu, image = self.mu, load_image()
        hdr = TSR * 16 + struct.unpack_from("<H", image, 20)[0]
        mu.mem_write(hdr + 1814, bytes(8))
        for di, lost, want in ((1, 23, [0, 23, 0, 0]), (1, 4, [0, 27, 0, 0]), (3, 9, [0, 27, 0, 9]),
                               (4, 50, [0, 27, 0, 9]), (200, 50, [0, 27, 0, 9])):
            with self.subTest(di=di):
                mu.mem_write(GAME_DS * 16 + 0x700, bytes([0x80]))
                mu.mem_write(SS * 16 + BP - 0x18, struct.pack("<h", lost))
                self.run_at(0x0B67, edi=di, esi=0x700, ebx=0x1111, eax=0x2222)
                self.assertEqual(bytes(mu.mem_read(GAME_DS * 16 + 0x700, 1)), bytes([0x81]))
                self.assertEqual((mu.reg_read(r.UC_X86_REG_BX), mu.reg_read(r.UC_X86_REG_AX), mu.reg_read(r.UC_X86_REG_DI)),
                                 (0x1111, 0x2222, di))
                self.assertEqual(list(struct.unpack("<4h", mu.mem_read(hdr + 1814, 8))), want)


@unittest.skipIf(Uc is None, "unicorn is not installed")
class RingTests(unittest.TestCase):
    """The ring probes: a worn ring's plus counts for AC and (all worn rings) on saves."""
    THINGS_SEG, CREATURES, ITEMS, TYPES = 0x8000, 0x9000, 0xA000, 0xB000

    def setUp(self):
        image = load_image()
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        # the handlers aren't in the header: find them by their first instructions
        ac = image.find(bytes.fromhex("268a470f98" "83f966"))
        save = image.find(bytes.fromhex("5589e5505351520631f6c45e02"))
        self.assertGreater(min(ac, save), 0)
        mu.mem_write(VEC_RING_AC * 4, struct.pack("<HH", ac, TSR))
        mu.mem_write(VEC_RING_SAVE * 4, struct.pack("<HH", save, TSR))
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        mu.mem_write(GAME_DS * 16 + 0x1665, struct.pack("<HH", 0, self.CREATURES))
        mu.mem_write(GAME_DS * 16 + 0x165D, struct.pack("<HH", 0, self.ITEMS))
        things = self.THINGS_SEG * 16 + 0xC36
        # object 3: creature 1, whose lists start at objects 10 (item 4, then 5) and 11 (item 7)
        for thing, kind, index in ((3, 2, 1), (10, 1, 4), (11, 1, 7), (12, 1, 5)):
            mu.mem_write(things + thing * 3, struct.pack("<BH", kind, index))
        mu.mem_write(self.CREATURES * 16 + 0x3A + 8, struct.pack("<HHH", 10, 9999, 11))
        # items: type, slot, plus, next
        for item, typ, slot, plus, nxt in ((4, 102, 4, 1, 5), (5, 102, 0xFF, 2, 9999), (7, 102, 4, 2, 9999)):
            rec = bytearray(21)
            struct.pack_into("<H", rec, 4, nxt)
            struct.pack_into("<H", rec, 0x0A, typ)
            rec[0x11], rec[0x14] = slot, plus
            mu.mem_write(self.ITEMS * 16 + item * 21, bytes(rec))
        self.at = 0x600

    def run_at(self, code, **regs):
        mu = self.mu
        self.at += 0x20
        mu.mem_write(CALLER * 16 + self.at, code)
        for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, **regs).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(CALLER * 16 + self.at, CALLER * 16 + self.at + 2)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x800)

    def save(self, thing):
        """INT VEC_RING_SAVE where "xor si,si" was, then the code after it in the game."""
        code = bytes((0xCD, VEC_RING_SAVE)) + bytes.fromhex("8bdf6bdb03b8") + struct.pack("<H", self.THINGS_SEG)
        self.run_at(code, edi=thing, esi=0x5555, eax=0x1111, ebx=0x2222, ecx=0x3333, edx=0x4444, es=0x6666)
        mu = self.mu
        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_AX, r.UC_X86_REG_BX, r.UC_X86_REG_CX,
                                                   r.UC_X86_REG_DX, r.UC_X86_REG_ES, r.UC_X86_REG_DI,
                                                   r.UC_X86_REG_BP, r.UC_X86_REG_DS)],
                         [0x1111, 0x2222, 0x3333, 0x4444, 0x6666, thing, BP, GAME_DS])
        return mu.reg_read(r.UC_X86_REG_SI)

    def test_saves_count_worn_rings(self):
        self.assertEqual(self.save(3), 2)  # items 4 and 7 (+1, +2): AD&D's, the better only; item 5 is only carried

    def test_saves_not_a_creature(self):
        self.assertEqual(self.save(10), 0)

    def test_saves_count_a_cloak_of_protection(self):
        """Item 7 made a cloak of protection (+2, the second of DSCLOG's types) worn on the back:
        counted once the types are in (TYPES_FIRST, the header's +212), with ring 4's +1."""
        mu = self.mu
        rec = self.ITEMS * 16 + 7 * 21
        mu.mem_write(rec + 0x0A, struct.pack("<H", 116))
        mu.mem_write(rec + 0x11, bytes([12]))
        hdr = TSR * 16 + load_image().find(HDR_SIG)
        self.assertEqual(self.save(3), 1)  # no types yet: the ring alone
        mu.mem_write(hdr + 212, struct.pack("<H", 115))
        self.assertEqual(self.save(3), 3)
        mu.mem_write(rec + 0x11, bytes([0xFF]))  # only carried
        self.assertEqual(self.save(3), 1)

    def test_saves_count_a_robe(self):
        """Item 7 made a robe (robes.py: TYPES_FIRST + 25) worn on the chest: the Veiled Robe (+2)
        +1 on every save, the Ashen Robe (+1) against a wizard's or priest's spell (0-137) alone;
        with ring 4's +1. (KIT_SAVE's things table: the game's DS less 9E4h paragraphs.)"""
        mu = self.mu
        things = (GAME_DS - 0x9E4) * 16 + 0xC36
        for thing, kind, index in ((3, 2, 1), (10, 1, 4), (11, 1, 7), (12, 1, 5)):
            mu.mem_write(things + thing * 3, struct.pack("<BH", kind, index))
        rec = self.ITEMS * 16 + 7 * 21
        mu.mem_write(rec + 0x0A, struct.pack("<H", 115 + 25))
        mu.mem_write(rec + 0x11, bytes([9]))
        mu.mem_write(TSR * 16 + load_image().find(HDR_SIG) + 212, struct.pack("<H", 115))
        for plus, spell, want in ((2, 10, 2), (2, 200, 2), (1, 10, 2), (1, 200, 1), (1, 137, 2)):
            with self.subTest(plus=plus, spell=spell):
                mu.mem_write(rec + 0x14, bytes([plus]))
                mu.mem_write(SS * 16 + BP + 0x14, struct.pack("<H", spell))
                self.assertEqual(self.save(3), want)
        mu.mem_write(rec + 0x11, bytes([0xFF]))  # only carried
        self.assertEqual(self.save(3), 1)

    def test_slots_count_a_robe(self):
        """PROBE_SLOTS: the Veiled Robe's wizard slot more at spell levels 1 to 3, none from a robe with a power of its
        own (the Wyrm Silk Robe) nor the Ashen Robe."""
        from dsloader.gamepatch import VEC_SLOTS
        mu = self.mu
        at = load_image().find(bytes.fromhex("5351068b4efe"))
        self.assertGreater(at, 0)
        mu.mem_write(VEC_SLOTS * 4, struct.pack("<HH", at, TSR))
        things = (GAME_DS - 0x9E4) * 16 + 0xC36
        for thing, kind, index in ((3, 2, 1), (10, 1, 4), (11, 1, 7), (12, 1, 5)):
            mu.mem_write(things + thing * 3, struct.pack("<BH", kind, index))
        rec = self.ITEMS * 16 + 7 * 21
        mu.mem_write(rec + 0x0A, struct.pack("<H", 115 + 25))
        mu.mem_write(rec + 0x11, bytes([9]))
        mu.mem_write(TSR * 16 + load_image().find(HDR_SIG) + 212, struct.pack("<H", 115))
        for plus, power, magic, level, given, want in ((2, 0, 1, 1, 3, 4), (2, 0, 1, 4, 3, 3), (2, 88, 1, 1, 3, 3), (1, 0, 1, 1, 3, 3), (2, 0, 1, 2, 0, 0)):
            with self.subTest(plus=plus, power=power, level=level, given=given):
                mu.mem_write(rec + 0x14, bytes([plus]))
                mu.mem_write(rec + 0x0F, bytes([power]))
                mu.mem_write(SS * 16 + BP - 2, struct.pack("<H", given))
                mu.mem_write(SS * 16 + BP + 6, struct.pack("<HHH", 3, magic, level))
                self.run_at(bytes((0xCD, VEC_SLOTS)), ebx=0x2222, ecx=0x3333, es=0x6666)
                self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_AX, r.UC_X86_REG_BX, r.UC_X86_REG_CX, r.UC_X86_REG_ES)],
                                 [want, 0x2222, 0x3333, 0x6666])

    def test_ac_counts_rings(self):
        """AX gets the type's flags (sign-extended); bit 80h is set for the ring type."""
        mu = self.mu
        for typ, flags, want in ((102, 0x00, 0x0080), (6, 0x80, 0xFF80), (6, 0x00, 0), (102, 0x02, 0x0082)):
            mu.mem_write(self.TYPES * 16 + 0x0F, bytes([flags]))
            self.run_at(bytes((0xCD, VEC_RING_AC)), es=self.TYPES, ebx=0, ecx=typ, eax=0x1234)
            self.assertEqual(mu.reg_read(r.UC_X86_REG_AX), want)
            self.assertEqual((mu.reg_read(r.UC_X86_REG_CX), mu.reg_read(r.UC_X86_REG_BX)), (typ, 0))



@unittest.skipIf(Uc is None, "unicorn is not installed")
class ProtectionRuleTests(RingTests):
    """RULE_PROTECTION: the better ring only, a ring's AC lost to magical armour, a cloak of
    protection lost to magical or metal armour (helms too) or a shield."""
    RULES, TYPES_FIRST = 170, 212  # the header's words
    CLOAK = 116  # (the second of DSCLOG's types, the first being 115)
    # (RingTests' own are without the setup's armour and helms)
    test_saves_count_worn_rings = test_saves_count_a_cloak_of_protection = test_ac_counts_rings = None

    def setUp(self):
        super().setUp()
        mu = self.mu
        hdr = TSR * 16 + load_image().find(HDR_SIG)
        mu.mem_write(hdr + self.RULES, struct.pack("<H", 1024))
        mu.mem_write(hdr + self.TYPES_FIRST, struct.pack("<H", 115))
        mu.mem_write(GAME_DS * 16 + 0x1669, struct.pack("<HH", 0, self.TYPES))
        # types: flags word, material (+08h), AC flag (+0Fh)
        for typ, flags, material, ac in ((4, 4, 5, 0x80), (6, 0, 5, 0x80), (57, 0, 4, 0x80), (89, 0, 0x84, 0x84),
                                         (15, 0, 1, 0x80), (self.CLOAK, 0, 5, 0x80), (102, 0, 0x40, 0)):
            rec = bytearray(0x14)
            struct.pack_into("<H", rec, 0, flags)
            rec[0x08], rec[0x0F] = material, ac
            mu.mem_write(self.TYPES * 16 + typ * 0x14, bytes(rec))
        self.wear(7, 102, 11, 2)  # creature 1: ring 4 (+1) on the left hand's finger, ring 7 (+2) the right's

    def wear(self, item, typ, slot, plus=0):
        rec = self.ITEMS * 16 + item * 21
        self.mu.mem_write(rec + 0x0A, struct.pack("<H", typ))
        self.mu.mem_write(rec + 0x11, bytes([slot]))
        self.mu.mem_write(rec + 0x14, bytes([plus & 0xFF]))

    def counts(self, item, typ):
        """INT VEC_RING_AC for creature 1's item ITEM of type TYPE: whether bit 80h is left set
        (the things table's segment where the game's code has it, A8h bytes past the INT)."""
        self.mu.mem_write(CALLER * 16 + self.at + 0x20 + 2 + 0xA8, struct.pack("<H", self.THINGS_SEG))
        self.run_at(bytes((0xCD, VEC_RING_AC)), es=self.TYPES, ebx=typ * 0x14, ecx=typ, edx=item, edi=3,
                    eax=0x1234)
        mu = self.mu
        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_BX, r.UC_X86_REG_CX, r.UC_X86_REG_DX,
                                                   r.UC_X86_REG_DI, r.UC_X86_REG_ES)],
                         [typ * 0x14, typ, item, 3, self.TYPES])
        return bool(mu.reg_read(r.UC_X86_REG_AX) & 0x80)

    def test_the_better_ring(self):
        self.assertEqual((self.counts(4, 102), self.counts(7, 102)), (False, True))
        self.assertEqual(self.save(3), 2)
        self.wear(7, 102, 11, 1)  # equal: the left hand's
        self.assertEqual((self.counts(4, 102), self.counts(7, 102)), (True, False))
        self.assertEqual(self.save(3), 1)

    def test_rule_bit_clear(self):
        """The rule always on: its bit clear in RULES changes nothing (the better ring only)."""
        self.mu.mem_write(TSR * 16 + load_image().find(HDR_SIG) + self.RULES, struct.pack("<H", 0))
        self.assertEqual((self.counts(4, 102), self.counts(7, 102)), (False, True))
        self.assertEqual(self.save(3), 2)

    def test_ring_ac_lost_to_magical_armour(self):
        self.wear(5, 6, 9, 1)  # leather chest armour +1 worn
        self.assertEqual((self.counts(4, 102), self.counts(7, 102)), (False, False))
        self.assertEqual(self.save(3), 2)  # (the saves stay)

    def test_cloak(self):
        self.wear(7, self.CLOAK, 12, 1)
        self.wear(5, 15, 9)  # bone scale: natural
        self.assertTrue(self.counts(7, self.CLOAK))
        self.assertEqual(self.save(3), 2)  # ring 4 and the cloak
        for typ, slot, plus in ((57, 9, 0), (6, 9, 1), (4, 10, 0), (4, 3, 0), (89, 7, 0), (6, 7, 1)):
            self.wear(5, typ, slot, plus)  # metal, magical leather, a shield in either hand, metal or magic helm
            self.assertFalse(self.counts(7, self.CLOAK), (typ, slot, plus))
            self.assertEqual(self.save(3), 1, (typ, slot, plus))
        self.wear(5, 57, 0xFF)  # only carried
        self.assertTrue(self.counts(7, self.CLOAK))


@unittest.skipIf(Uc is None, "unicorn is not installed")
class BracersTests(ProtectionRuleTests):
    """Bracers of defense (the ninth of DSCLOG's types, worn in the arm armour's slot): their plus
    counts for AC without armour on the arms, legs, head or chest, with or without RULE_PROTECTION,
    and they aren't armour to a ring's or cloak's rule."""
    BRACERS = 123
    test_the_better_ring = test_rule_bit_clear = test_ring_ac_lost_to_magical_armour = test_cloak = None

    def setUp(self):
        super().setUp()
        rec = bytearray(0x14)
        rec[0x08], rec[0x09], rec[0x0F] = 0x40, 3, 0x80
        self.mu.mem_write(self.TYPES * 16 + self.BRACERS * 0x14, bytes(rec))
        self.wear(7, self.BRACERS, 0, 4)  # creature 1: ring 4 (+1) on a finger, the bracers on the arms

    def test_alone(self):
        self.assertTrue(self.counts(7, self.BRACERS))
        self.assertTrue(self.counts(4, 102))  # (not magical armour: the ring counts)

    def test_lost_to_armour(self):
        for typ, slot, plus in ((6, 9, 0), (15, 6, 0), (57, 9, 1), (89, 7, 0)):  # leather, bone scale
            self.wear(5, typ, slot, plus)  # legs, metal +1, a helm
            self.assertFalse(self.counts(7, self.BRACERS), (typ, slot))
        self.wear(5, 4, 10)  # a shield: they stay
        self.assertTrue(self.counts(7, self.BRACERS))
        self.wear(5, 6, 0xFF)  # armour only carried
        self.assertTrue(self.counts(7, self.BRACERS))

    def test_without_the_rule(self):
        self.mu.mem_write(TSR * 16 + load_image().find(HDR_SIG) + self.RULES, struct.pack("<H", 0))
        self.wear(5, 6, 9)
        self.assertFalse(self.counts(7, self.BRACERS))
        self.wear(5, 6, 0xFF)
        self.assertTrue(self.counts(7, self.BRACERS))

    def test_not_before_the_types(self):
        """Before DSCLOG's types are in, type 123 is nothing of its own: the game's way."""
        self.mu.mem_write(TSR * 16 + load_image().find(HDR_SIG) + self.TYPES_FIRST, struct.pack("<H", 0))
        self.wear(5, 6, 9)
        self.assertTrue(self.counts(7, self.BRACERS))


@unittest.skipIf(Uc is None, "unicorn is not installed")
class RobeTests(BracersTests):
    """The robes (robes.py: the 26th of DSCLOG's types, worn on the chest): as the bracers, their
    plus counts for AC without armour on the arms, legs or head, and they aren't armour. Unlike
    the bracers' it is a bonus on top (taken off the AC function's SI, the 80h bit cleared), not
    the armour's value: the Armor spell's AC 6, taking that's place, doesn't swallow it."""
    BRACERS = 140

    def counts(self, item, typ):
        """For the robe: whether its plus came off SI (and never as armour, bit 80h)."""
        if typ != self.BRACERS:
            return super().counts(item, typ)
        self.mu.mem_write(CALLER * 16 + self.at + 0x20 + 2 + 0xA8, struct.pack("<H", self.THINGS_SEG))
        self.run_at(bytes((0xCD, VEC_RING_AC)), es=self.TYPES, ebx=typ * 0x14, ecx=typ, edx=item, edi=3,
                    eax=0x1234, esi=0x100)
        mu = self.mu
        self.assertFalse(mu.reg_read(r.UC_X86_REG_AX) & 0x80)
        plus = struct.unpack("b", bytes(mu.mem_read(self.ITEMS * 16 + item * 21 + 0x14, 1)))[0]
        taken = 0x100 - (mu.reg_read(r.UC_X86_REG_SI) & 0xFFFF)
        self.assertIn(taken, (0, plus))
        return taken == plus != 0

    def test_not_before_the_types(self):
        """Before DSCLOG's types are in, type 140 is nothing of its own: the game's way (armour)."""
        self.mu.mem_write(TSR * 16 + load_image().find(HDR_SIG) + self.TYPES_FIRST, struct.pack("<H", 0))
        self.wear(5, 6, 9)
        self.assertTrue(BracersTests.counts(self, 7, self.BRACERS))

    def setUp(self):
        ProtectionRuleTests.setUp(self)
        rec = bytearray(0x14)
        rec[0x08], rec[0x09], rec[0x0F] = 0x40, 1, 0x80
        self.mu.mem_write(self.TYPES * 16 + self.BRACERS * 0x14, bytes(rec))
        self.wear(7, self.BRACERS, 9, 4)  # creature 1: ring 4 (+1) on a finger, the robe on the chest


@unittest.skipIf(Uc is None, "unicorn is not installed")
class ScriptRandTests(unittest.TestCase):
    """The scripts' random command (PROBE_SCRIPT_RAND): EAX and EDX N + 1, as the replaced code
    leaves them, and the command recorded with its result, N, the script's position and the
    searches' counts."""
    COUNTS = 0xA000

    DS = 0x9000  # (the game's DS: its data well clear of DSCLOG's image, at TSR)

    def setUp(self):
        image = load_image()
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        self.hdr_off = struct.unpack_from("<H", image, 20)[0]
        self.ring = struct.unpack_from("<H", image, 16)[0]
        at = image.find(bytes.fromhex("fb66406689c25589e5"))
        self.assertGreater(at, 0)
        mu.mem_write(VEC_SCRIPT_RAND * 4, struct.pack("<HH", at, TSR))
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        data = (self.DS + 0x3781 - 0x4356) * 16
        mu.mem_write(data + 0x192, b"\x01")  # the running script's slot: 1, at 2116
        mu.mem_write(data + 0x295 + 2, struct.pack("<H", 2116))
        mu.mem_write(data + 0x347, struct.pack("<HH", 0, self.COUNTS))  # (the live numbers' pointer: game.LIVE_NUMBERS)
        mu.mem_write(self.COUNTS * 16 + 21 * 2, struct.pack("<3H", 4, 3, 2))  # junk, hay, wardrobe

    def test_recorded(self):
        mu = self.mu
        mu.mem_write(SS * 16 + 0x7FC, struct.pack("<I", 0x7000))  # rand(), pushed
        mu.mem_write(CALLER * 16 + 0x600, bytes((0xCD, VEC_SCRIPT_RAND)))
        for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7FC, ebp=BP, eflags=IF | 2, eax=10,
                                ebx=0x2222, ecx=0x3333, edx=0x4444, esi=0x1111, edi=0x5555, es=0x6666).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + 0x602)
        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_EAX, r.UC_X86_REG_EDX, r.UC_X86_REG_BX,
                                                   r.UC_X86_REG_CX, r.UC_X86_REG_SI, r.UC_X86_REG_DI, r.UC_X86_REG_BP,
                                                   r.UC_X86_REG_DS, r.UC_X86_REG_ES)],
                         [0x7FC, 11, 11, 0x2222, 0x3333, 0x1111, 0x5555, BP, self.DS, 0x6666])
        seq, _, nent = struct.unpack("<HHH", mu.mem_read(TSR * 16 + self.hdr_off + 8, 6))
        e = Entry.parse(bytes(mu.mem_read(RING_SEG * 16 + self.ring + ((seq - 1) % nent) * Entry.SIZE, Entry.SIZE)))
        self.assertEqual((e.kind, e.raw & 0xFF, e.raw >> 8 & 0xFF, e.extra), (5, 0x7000 * 11 >> 15, 10, 2116))
        self.assertEqual((e.arg(2), e.arg(4), e.arg(6)), (4, 3, 2))
        self.assertEqual((e.ip, e.cs), (0x602, CALLER))  # (the code after the INT)
        # the attack's target as the entry was made (HELPLESS_OF, HELD's tests cover its Paralyzed and
        # Out Cold) only for a roll, a save or an AC (kinds 0-2): a script's roll has none, unmarked
        self.assertEqual(e.target_state, 0)


@unittest.skipIf(Uc is None, "needs unicorn")
class OverlayBufferTests(unittest.TestCase):
    """PROBE_OVR_BUF in place of the overlay manager's "call far farmalloc": the block KEEP kept in
    upper memory (once, and only if the buffer fits it), else the game's farmalloc as the call was."""
    OVR_GIVEN, OVR_SEG = 368, 370  # (the header's)

    def setUp(self):
        from dsloader.gamepatch import VEC_OVR_BUF
        image = load_image()
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        self.hdr = TSR * 16 + struct.unpack_from("<H", image, 20)[0]
        at = image.find(bytes.fromhex("5589e58b460c40"))
        self.assertGreater(at, 0)
        mu.mem_write(VEC_OVR_BUF * 4, struct.pack("<HH", at, TSR))
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        # the game's farmalloc (load:1231h, the caller at load + 3653h): DX:AX = the size it was asked for
        mu.mem_write((CALLER - 0x3653) * 16 + 0x1231, bytes.fromhex("5589e58b46068b5608" "5dcb"))
        mu.mem_write(CALLER * 16 + 0xD5C, bytes((0xCD, VEC_OVR_BUF)) + bytes.fromhex("a90000"))

    def call(self, paras, size):
        mu = self.mu
        mu.mem_write(SS * 16 + 0x7FA, struct.pack("<HHH", size & 0xFFFF, size >> 16, paras))
        for name, value in dict(cs=CALLER, ss=SS, esp=0x7FA, ebp=BP, eflags=IF | 2).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(CALLER * 16 + 0xD5C, CALLER * 16 + 0xD61)
        self.assertEqual((mu.reg_read(r.UC_X86_REG_SP), mu.reg_read(r.UC_X86_REG_BP)), (0x7FA, BP))
        return mu.reg_read(r.UC_X86_REG_DX), mu.reg_read(r.UC_X86_REG_AX)

    def words(self):
        return struct.unpack("<HH", self.mu.mem_read(self.hdr + self.OVR_GIVEN, 4))

    def test_kept_block_once(self):
        self.mu.mem_write(self.hdr + self.OVR_SEG, struct.pack("<H", 0xD100))
        self.assertEqual(self.call(0x80D, 0x80D0), (0xD100, 4))  # (the block's segment, offset 4)
        self.assertEqual(self.words(), (0xD100, 0))
        self.assertEqual(self.call(0x80D, 0x80D0), (0, 0x80D0))  # a second ask: the heap's

    def test_heap_without_one(self):
        self.assertEqual(self.call(0x80D, 0x80D0), (0, 0x80D0))
        self.assertEqual(self.words(), (0, 0))

    def test_heap_when_too_big(self):
        self.mu.mem_write(self.hdr + self.OVR_SEG, struct.pack("<H", 0xD100))
        self.assertEqual(self.call(0x80E, 0x80E0), (0, 0x80E0))
        self.assertEqual(self.words(), (0, 0xD100))  # (kept for the buffer it fits)


@unittest.skipIf(Uc is None, "unicorn is not installed")
class SteadyPaceTests(unittest.TestCase):
    """STEADY PACE (PROBE_PACE_PASS, PROBE_PACE_DRAW) in place of the map's frame's two far calls:
    the steps lost since the last frame (the clock's ticks less the steps run, a step running when
    the timer's flag DS:1F7Eh is set) counted against an allowance of 1.5 ticks a frame; while more
    are lost, a frame left undrawn, its list of what moved kept for the next frame drawn; a fight's
    frames all drawn."""
    GAME = 0x6000  # (the game's code segment, as relocated: the routines' stand-ins at 26DCh and 15EAh)
    CLOCK, LIST, DUE = 0x11D6, 0x57D0, 0x1F7E
    FIGHT = (GAME_DS - (0x4356 - 0x377E)) * 16 + 0x19  # (the fight's state's +19h: not 0 in a fight)

    def setUp(self):
        import re
        from dsloader.gamepatch import VEC_PACE_PASS, VEC_PACE_DRAW
        image = load_image()
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        start = re.compile(rb"\x2e\x8f\x06..\x2e\x8f\x06..\x9d", re.S)
        for vec, routine in ((VEC_PACE_PASS, b"\xdc\x26"), (VEC_PACE_DRAW, b"\xea\x15")):
            at = re.search(rb"\x2e\xc7\x06.." + routine, image, re.S).start()
            probe = [m.start() for m in start.finditer(image, 0, at)][-1]
            mu.mem_write(vec * 4, struct.pack("<HH", probe, TSR))
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        # the step: "something moved" (its near pointer, [bp+0Ch]) set to DS:F010h, AX DS:F012h
        mu.mem_write(self.GAME * 16 + 0x26DC, bytes.fromhex("5589e58b5e0ca110f08907a112f05dcb"))
        # the drawing: how many moved ([bp+0Ch]) to DS:F000h, counted at DS:F002h, AX 1
        mu.mem_write(self.GAME * 16 + 0x15EA, bytes.fromhex("5589e58b460ca300f0ff0602f0b801005dcb"))
        seg = struct.pack("<H", self.GAME)
        mu.mem_write(CALLER * 16 + 0x100, bytes((0xCD, VEC_PACE_PASS, 0xA9)) + seg)
        mu.mem_write(CALLER * 16 + 0x200, bytes((0xCD, VEC_PACE_DRAW, 0xA9)) + seg)

    def run_at(self, at, args):
        mu = self.mu
        mu.mem_write(SS * 16 + 0x7F6, b"".join(struct.pack("<H", a) for a in args))
        for name, value in dict(cs=CALLER, ds=GAME_DS, es=0x1234, ss=SS, esp=0x7F6, ebp=BP, esi=0x5151,
                                edi=0x7171, eflags=IF | 2).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(CALLER * 16 + at, CALLER * 16 + at + 5)
        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_BP, r.UC_X86_REG_SI,
                                                   r.UC_X86_REG_DI, r.UC_X86_REG_DS, r.UC_X86_REG_ES)],
                         [0x7F6, BP, 0x5151, 0x7171, GAME_DS, 0x1234])
        self.assertTrue(mu.reg_read(r.UC_X86_REG_EFLAGS) & IF)

    def frame(self, clock, entries, combat=0):
        """The drawing called at CLOCK with ENTRIES (each a 5-word tuple) in the list: (how many it
        was drawn with, or None if left undrawn; AX back)."""
        mu = self.mu
        mu.mem_write(GAME_DS * 16 + self.CLOCK, struct.pack("<I", clock))
        mu.mem_write(self.FIGHT, struct.pack("<H", combat))
        for i, e in enumerate(entries):
            mu.mem_write(GAME_DS * 16 + self.LIST + i * 10, struct.pack("<5H", *e))
        drawn, = struct.unpack("<H", mu.mem_read(GAME_DS * 16 + 0xF002, 2))
        self.run_at(0x200, (100, 50, 1, len(entries), 1))
        count, now = struct.unpack("<HH", mu.mem_read(GAME_DS * 16 + 0xF000, 4))
        return (count if now != drawn else None), self.mu.reg_read(r.UC_X86_REG_AX)

    def listed(self, n):
        return [struct.unpack_from("<5H", self.mu.mem_read(GAME_DS * 16 + self.LIST, n * 10), i * 10)
                for i in range(n)]

    def step(self, clock, moved=0, due=0):
        """The step called at CLOCK, "something moved" MOVED before it and the timer's flag DUE:
        what "something moved" is after."""
        mu = self.mu
        mu.mem_write(GAME_DS * 16 + self.CLOCK, struct.pack("<I", clock))
        mu.mem_write(GAME_DS * 16 + self.DUE, struct.pack("<H", due))
        mu.mem_write(GAME_DS * 16 + 0xF010, struct.pack("<HH", moved, 7))
        self.run_at(0x100, (100, 50, 0, 0x0E00, 0))
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 7)
        return struct.unpack("<H", mu.mem_read(GAME_DS * 16 + 0x0E00, 2))[0]

    A, B, C = (10, 20, 16, 30, 1), (40, 20, 16, 30, 2), (80, 90, 16, 30, 3)

    def test_on_schedule(self):
        """A step every tick, a frame after each: no step lost, every frame drawn, as the game's."""
        for t in range(1000, 1020):
            self.step(t, due=1)
            self.assertEqual(self.frame(t, [self.A, self.B]), (2, 1))

    def test_within_the_allowance(self):
        """A frame that loses a step (1 tick: less than the allowance of 1.5) is always drawn."""
        for t in range(1000, 1040, 2):
            self.step(t, due=1)
            self.assertEqual(self.frame(t, [self.A]), (1, 1))

    def test_behind(self):
        """A frame that lost more than the allowance: the next left undrawn (AX 1, as drawn), its list
        kept; the next drawn with its own list and the kept one after it."""
        self.assertEqual(self.frame(1000, [self.A]), (1, 1))  # (the first: the schedule starts)
        self.step(1003, due=1)
        self.assertEqual(self.frame(1003, [self.A, self.B]), (None, 1))  # (2 of 3 ticks lost)
        self.assertEqual(self.frame(1003, [self.C]), (3, 1))  # (none lost since: drawn)
        self.assertEqual(self.listed(3), [self.C, self.A, self.B])
        self.step(1004, due=1)
        self.assertEqual(self.frame(1004, [self.C]), (1, 1))  # (nothing kept now)

    def test_fight(self):
        """In a fight (the fight's state's +19h, the game's own test) every frame drawn."""
        self.frame(1000, [self.A])
        self.assertEqual(self.frame(1003, [self.A, self.B], combat=1), (2, 1))
        self.assertEqual(self.frame(1006, [self.A, self.B], combat=1), (2, 1))

    def test_kept_drawn_alone(self):
        """With a list kept, the step sets "something moved" once it has waited PACE_HOLD ticks (2), so
        a frame is drawn for it; that frame, with nothing new, draws the kept list alone."""
        self.frame(1000, [self.A])
        self.assertEqual(self.frame(1003, [self.B]), (None, 1))
        self.assertEqual(self.step(1004), 0)
        self.assertEqual(self.step(1005), 1)
        self.assertEqual(self.frame(1005, []), (1, 1))
        self.assertEqual(self.listed(1), [self.B])
        self.assertEqual(self.step(1009), 0)  # (none kept: left as the step had it)
        self.assertEqual(self.step(1010, moved=1), 1)

    def test_pause(self):
        """After a pause (24 ticks or more: a load, a talk) the schedule starts afresh (the kept list
        drawn with the next frame); nothing to draw at all: the drawing not called (AX 1)."""
        self.frame(1000, [self.A])
        self.assertEqual(self.frame(1003, [self.B]), (None, 1))
        self.assertEqual(self.frame(1030, []), (1, 1))
        self.assertEqual(self.listed(1), [self.B])
        self.assertEqual(self.frame(1031, []), (None, 1))
        self.assertEqual(self.frame(1032, [self.C]), (1, 1))

    def test_kept_most(self):
        """At most 64 entries kept: a frame that would keep more is drawn."""
        self.frame(1000, [self.A])
        self.assertEqual(self.frame(1004, [self.A] * 40), (None, 1))
        self.assertEqual(self.frame(1006, [self.B] * 30), (70, 1))  # (behind still, but 70 > 64)
        self.assertEqual(self.listed(70)[30:], [self.A] * 40)


class KindTableTests(unittest.TestCase):
    def test_kinds_match_the_companion(self):
        """DSCLOG's weapon kinds by item type are specialize.py's."""
        from dsloader import specialize
        image = load_image()
        want = bytearray(max(specialize.KIND_OF_TYPE) + 1)
        for t, k in specialize.KIND_OF_TYPE.items():
            want[t] = k + 1
        self.assertGreater(image.find(bytes(want)), 0)


@unittest.skipIf(Uc is None, "unicorn is not installed")
class SpecializeTests(unittest.TestCase):
    """Weapon specialization in the weapon attack routine (PROBE_ATTACKS, PROBE_SPEC_DAMAGE): the
    attacks a round, the THAC0, the damage bonus and dice, by the attacker's chosen kinds."""
    DS = 0x9000  # (the game's DS: its things table 9E4h paragraphs below, its spells' 6A2h, clear of DSCLOG's image)
    SHEETS = 0x8000
    RULES = 170
    LONG_SWORD, AXE = 45, 22  # (item types: obsidian long sword, axe)
    FLAME_BLADE, SPIRITUAL_HAMMER = 29, 30  # (the spells' weapons: a long sword, a mace for specialization)
    TWO_HANDED, SHIELD, BOW = 60, 4, 13  # (item types as these tests make them)
    DAGGER = 17  # (the bone dagger's type: kind_of_type's dagger)
    CREATURES, ITEMS, ITEM_TYPES = 0x8A00, 0x8B00, 0x8C00

    def setUp(self):
        image = load_image()
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        attacks = image.find(bytes.fromhex("9850e8"))
        damage = image.find(bytes.fromhex("0146eee8"))
        self.assertGreater(attacks, 0)
        self.assertGreater(damage, 0)
        mu.mem_write(VEC_ATTACKS * 4, struct.pack("<HH", attacks, TSR))
        mu.mem_write(VEC_SPEC_DAMAGE * 4, struct.pack("<HH", damage, TSR))
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        mu.mem_write(self.DS * 16 + 0x1661, struct.pack("<HH", 0, self.SHEETS))
        mu.mem_write(self.DS * 16 + 0x1665, struct.pack("<HH", 0, self.CREATURES))
        mu.mem_write(self.DS * 16 + 0x165D, struct.pack("<HH", 0, self.ITEMS))
        mu.mem_write(self.DS * 16 + 0x1669, struct.pack("<HH", 0, self.ITEM_TYPES))
        for typ, flags, kinds in ((self.AXE, 1, 0), (self.LONG_SWORD, 1, 0), (self.TWO_HANDED, 1, 0x40),
                                  (self.SHIELD, 4, 0x80), (self.BOW, 2, 0x40), (self.DAGGER, 1, 0),
                                  (self.FLAME_BLADE, 1, 0), (self.SPIRITUAL_HAMMER, 1, 0)):
            rec = bytearray(0x14)
            rec[0], rec[0x0F] = flags, kinds
            mu.mem_write(self.ITEM_TYPES * 16 + typ * 0x14, bytes(rec))

    def attack(self, halves, weapon, chosen=(), classes=(9, 0, 0), levels=(5, 0, 0), rules=4096, missile=False, race=0,
               kit=0, shield=False, me=5, target_race=None, packed=False, sides=8, own_thac0=0):
        """(attacks in halves, THAC0, damage bonus, sides) after both probes, with THAC0 15, a
        damage bonus of 1 before the STR bonus of 2 is added, 1d8; the attacker (thing 7,
        creature 5) with a shield in its left hand or none (SHIELD)."""
        mu = self.mu
        hdr = TSR * 16 + load_image().find(HDR_SIG)
        mu.mem_write(hdr + self.RULES, struct.pack("<H", rules & 0xFFFF))
        mu.mem_write(hdr + 270, struct.pack("<H", rules >> 16))
        sheet = bytearray(0x47)
        sheet[0x43] = kit
        for i, k in enumerate(chosen):
            sheet[0x14 + i] = k + 1
        if packed:  # (the specs packed, an age with them: game.packed_specs)
            sheet[0x14:0x18] = game.packed_specs([k + 1 for k in chosen], 30)
        sheet[0x21:0x24], sheet[0x24:0x27] = bytes(classes), bytes(levels)
        sheet[0x18] = race
        mu.mem_write(self.SHEETS * 16 + 3 * 0x47, bytes(sheet))  # (sheet 3)
        rec = bytearray(0x3A)
        struct.pack_into("<HHHH", rec, 4, 3, 0, 0, 0)
        struct.pack_into("<HHH", rec, 8, 8 if shield else 0x270F, 0x270F, 0x270F)
        rec[0x1F] = own_thac0  # (its classes' THAC0, as the game keeps it: WAR_HIT's)
        mu.mem_write(self.CREATURES * 16 + me * 0x3A, bytes(rec))
        things = (self.DS + 0x3972 - 0x4356) * 16 + 0xC36
        mu.mem_write(things + 7 * 3, struct.pack("<Bh", 2, me))
        mu.mem_write(SS * 16 + BP + 0x0E, struct.pack("<H", me))  # (the attacker, its creature)
        # the target (the game's DS:494Ah): thing 9, creature 6, sheet 4 of TARGET_RACE (or none)
        mu.mem_write(self.DS * 16 + 0x494A, struct.pack("<H", 9 if target_race is not None else 0xFFFF))
        mu.mem_write(things + 9 * 3, struct.pack("<Bh", 2, 6))
        target = bytearray(0x3A)
        struct.pack_into("<H", target, 4, 4)
        mu.mem_write(self.CREATURES * 16 + 6 * 0x3A, bytes(target))
        mu.mem_write(self.SHEETS * 16 + 4 * 0x47 + 0x18, bytes((target_race or 0,)))
        mu.mem_write(things + 8 * 3, struct.pack("<Bh", 1, 3))
        item = bytearray(0x15)
        struct.pack_into("<H", item, 4, 0x270F)
        struct.pack_into("<H", item, 0x0A, self.SHIELD)
        item[0x11] = 10  # (the left hand)
        mu.mem_write(self.ITEMS * 16 + 3 * 0x15, bytes(item))
        mu.mem_write(SS * 16 + BP + 0x0A, struct.pack("<H", 15))
        mu.mem_write(SS * 16 + BP + 0x10, struct.pack("<H", 3))
        mu.mem_write(SS * 16 + BP + 0x14, struct.pack("<HHH", weapon, 2 if missile else 0, 7))
        mu.mem_write(SS * 16 + BP - 0x12, struct.pack("<HHH", 1, sides, 1))  # damage bonus, sides, count
        mu.mem_write(CALLER * 16 + 0x600, bytes((0xCD, VEC_ATTACKS, 0x90, 0x90, 0xB8, 2, 0, 0xCD, VEC_SPEC_DAMAGE, 0x90)))
        for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7FC, ebp=BP, eflags=IF | 2, eax=halves,
                                ebx=0x2222, ecx=0x3333, edx=0x4444, esi=0x5555, es=0x6666).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + 0x60A)
        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_BX, r.UC_X86_REG_CX, r.UC_X86_REG_DX,
                                                   r.UC_X86_REG_SI, r.UC_X86_REG_ES)],
                         [0x7FC, 0x2222, 0x3333, 0x4444, 0x5555, 0x6666])
        attacks, = struct.unpack("<h", mu.mem_read(SS * 16 + BP - 8, 2))
        thac0, = struct.unpack("<h", mu.mem_read(SS * 16 + BP + 0x0A, 2))
        bonus, sides = struct.unpack("<hh", mu.mem_read(SS * 16 + BP - 0x12, 4))
        return attacks, thac0, bonus, sides

    def test_rule_bit_clear(self):
        """Weapon specialization always on: its bit clear in RULES changes nothing (an axe, not the
        chosen long sword: AD&D's plain rate, half an attack less)."""
        self.assertEqual(self.attack(3, self.AXE, chosen=(0,), rules=0), (2, 15, 3, 8))
        self.assertEqual(self.attack(3, self.AXE, chosen=(0,)), (2, 15, 3, 8))

    def test_ravager(self):
        """A Ravager's +1 to hit and damage in melee, kits on (kits.melee); none with a missile,
        or with kits off; a Brute's +2 with a two-handed melee weapon only."""
        kits = game.RULE_KITS
        self.assertEqual(self.attack(3, self.AXE, rules=kits, kit=3), (3, 14, 4, 8))
        self.assertEqual(self.attack(3, self.LONG_SWORD, chosen=(0,), levels=(4, 0, 0), rules=4096 | kits, kit=3),
                         (3, 13, 6, 8))
        self.assertEqual(self.attack(2, self.AXE, rules=kits, kit=3, missile=True)[1:3], (15, 3))
        self.assertEqual(self.attack(3, self.AXE, rules=0, kit=3)[1:3], (15, 3))
        self.assertEqual(self.attack(3, self.AXE, rules=kits, kit=2, shield=True)[1:3], (15, 3))  # (a Sentinel, its shield held)
        self.assertEqual(self.attack(3, self.AXE, rules=kits, kit=2)[1:3], (16, 3))  # (a Sentinel without one: 1 worse)
        glad = dict(classes=(10, 0, 0), levels=(3, 0, 0), rules=kits, kit=3)
        self.assertEqual(self.attack(3, self.TWO_HANDED, **glad)[1:3], (13, 5))
        self.assertEqual(self.attack(3, self.AXE, **glad)[1:3], (15, 3))
        self.assertEqual(self.attack(2, self.BOW, missile=True, **glad)[1:3], (15, 3))

    def test_a_brute_with_two_weapons(self):
        """A Brute's +2 to hit and damage gone while a melee weapon is in each hand (BOTH_ARMED), there with one
        and a shield, or two in the backpack; a Ravager's +1 stays (party member 3: the sheet's number its own)."""
        glad = dict(classes=(10, 0, 0), levels=(3, 0, 0), rules=game.RULE_KITS, kit=3, me=3, shield=True)
        real = self.mu.mem_write
        things = (self.DS + 0x3972 - 0x4356) * 16 + 0xC36
        def hands(*held):
            """The list the shield heads, made HELD: (type, slot), ..."""
            def write(at, data):
                real(at, data)
                if at == self.ITEMS * 16 + 3 * 0x15:
                    real(things + 8 * 3, struct.pack("<Bh", 1, 3))
                    for n, (typ, slot) in enumerate(held):
                        rec = bytearray(0x15)
                        struct.pack_into("<H", rec, 4, 4 + n if n + 1 < len(held) else 0x270F)
                        struct.pack_into("<H", rec, 0x0A, typ)
                        rec[0x11] = slot
                        real(self.ITEMS * 16 + (3 + n) * 0x15, bytes(rec))
            return write
        two = self.TWO_HANDED
        self.mu.mem_write(self.ITEM_TYPES * 16 + two * 0x14 + 0x0A, bytes([1]))  # (its class: melee)
        for held, want in ((((two, 3), (two, 10)), (15, 3)), (((two, 3), (self.SHIELD, 10)), (13, 5)),
                           (((two, 3), (two, 14)), (13, 5)), (((two, 3),), (13, 5))):
            with self.subTest(held=held):
                self.mu.mem_write = hands(*held)
                try:
                    self.assertEqual(self.attack(3, two, **glad)[1:3], want)
                finally:
                    del self.mu.mem_write

    def test_fine_bow(self):
        """FINE_HIT (PROBE_ATTACKS): the Spellarcher's Fine Bow (the item at [BP+12h] named
        game.FINE_BOW_NAME) 1 better to hit, not magic (no damage); another item, or none, nothing."""
        bow = bytearray(0x15)
        struct.pack_into("<H", bow, 0x12, game.FINE_BOW_NAME)
        self.mu.mem_write(self.ITEMS * 16 + 4 * 0x15, bytes(bow))
        for item, rules, want in ((4, game.RULE_KITS, (14, 3)), (4, 0, (14, 3)), (3, game.RULE_KITS, (15, 3)),
                                  (0x270F, game.RULE_KITS, (15, 3))):
            with self.subTest(item=item, rules=rules):
                self.mu.mem_write(SS * 16 + BP + 0x12, struct.pack("<H", item))
                self.assertEqual(self.attack(2, self.BOW, missile=True, rules=rules)[1:3], want)
        self.mu.mem_write(SS * 16 + BP + 0x12, struct.pack("<H", 0x270F))

    def test_elf_weapons(self):
        """ELF_HIT (PROBE_ATTACKS): an elf 1 better to hit with a bow, a long sword or a short sword, every item
        type as game.elf_weapon has it, whatever the rules; another race nothing, and an elf with no weapon (the
        item [BP+12h] 270Fh) nothing."""
        from dsloader import specialize
        self.mu.mem_write(SS * 16 + BP + 0x12, struct.pack("<H", 3))
        elf = bytes(0x18) + bytes((game.ELF_RACE,))
        try:
            for typ in range(max(specialize.KIND_OF_TYPE) + 2):
                missile = specialize.kind_of(typ) == specialize.KINDS.index("bow")
                with self.subTest(item_type=typ):
                    want = 15 - game.elf_weapon(elf, typ)
                    self.assertEqual(self.attack(2, typ, rules=0, race=game.ELF_RACE, missile=missile)[1], want)
            self.assertEqual(sum(game.elf_weapon(elf, t) for t in specialize.KIND_OF_TYPE), 16)
            for race in range(1, 9):
                with self.subTest(race=race):
                    want = 14 if race == game.ELF_RACE else 15
                    self.assertEqual(self.attack(3, self.LONG_SWORD, rules=game.RULE_KITS, race=race)[1], want)
                    self.assertEqual(self.attack(2, 1, missile=True, race=race)[1], want)  # (the bow)
            self.mu.mem_write(SS * 16 + BP + 0x12, struct.pack("<H", 0x270F))
            self.assertEqual(self.attack(3, self.LONG_SWORD, race=game.ELF_RACE)[1], 15)
        finally:
            self.mu.mem_write(SS * 16 + BP + 0x12, struct.pack("<H", 0x270F))

    def test_night_hit(self):
        """NIGHT_HIT (PROBE_ATTACKS, DAY AND NIGHT): with KIT_OUTDOORS' DN_NIGHT an undead 1 better to hit, in
        melee or a shot; with DN_DARK too any attack by a race without infravision 1 worse, 3 with DN_STARLIGHT, every
        other race's as it was; by day nothing (daynight.night_to_hit)."""
        from dsloader import daynight
        hdr = TSR * 16 + load_image().find(HDR_SIG)
        try:
            for bits in (0, daynight.DN_NIGHT, daynight.DN_NIGHT | daynight.DN_DARK, daynight.DN_SUN_MAP | 0x0F,
                         daynight.DN_NIGHT | daynight.DN_DARK | daynight.DN_STARLIGHT):
                self.mu.mem_write(hdr + 350, bytes((bits,)))
                for race in (0, 1, 2, 4, 5, 6, 7, 8, 9):  # (not an elf: ELF_HIT's +1 with a long sword)
                    sheet = bytes(game.SHEET_RACE) + bytes((race,))
                    for missile, typ in ((False, self.LONG_SWORD), (True, self.BOW)):
                        with self.subTest(bits=bits, race=race, missile=missile):
                            night = daynight.night_to_hit(sheet, bits)
                            want = 15 - (night[1] if night else 0)
                            self.assertEqual(self.attack(2 if missile else 3, typ, missile=missile, race=race)[1], want)
            self.assertEqual(daynight.night_to_hit(bytes(game.SHEET_RACE) + bytes((1,)),
                                                   daynight.DN_NIGHT | daynight.DN_DARK), ("moonlight", -1))
        finally:
            self.mu.mem_write(hdr + 350, bytes(1))

    def test_night_hit_lit_target(self):
        """NIGHT_HIT: an attack in the dark at a target standing in a light (the Loader's top bit of its WORLD_PROFILES
        kind byte, worldlights.LIT) has no -1 (Daaki's, 2026-12-08); the same target unlit, -1, a shot and a melee
        blow alike, and -3 in starlight."""
        from dsloader import daynight
        from test_nighttint import tail_labels
        hdr = TSR * 16 + load_image().find(HDR_SIG)
        tail, = struct.unpack("<H", self.mu.mem_read(hdr + 1834, 2))
        bit = tail * 16 + tail_labels(None)["world_profiles"] + 2 * 9  # (the target: thing 9)
        try:
            self.mu.mem_write(hdr + 350, bytes((daynight.DN_NIGHT | daynight.DN_DARK,)))
            for lit, want in ((0, 16), (0x80, 15)):
                with self.subTest(lit=lit):
                    self.mu.mem_write(bit, bytes((lit | 1,)))
                    self.assertEqual(self.attack(2, self.BOW, missile=True, race=1, target_race=1)[1], want)
                    self.assertEqual(self.attack(3, self.LONG_SWORD, race=1, target_race=1)[1], want)
            self.mu.mem_write(hdr + 350, bytes((daynight.DN_NIGHT | daynight.DN_DARK | daynight.DN_STARLIGHT,)))
            for lit, want in ((0, 18), (0x80, 15)):
                with self.subTest(lit=lit, starlight=True):
                    self.mu.mem_write(bit, bytes((lit | 1,)))
                    self.assertEqual(self.attack(3, self.LONG_SWORD, race=1, target_race=1)[1], want)
        finally:
            self.mu.mem_write(hdr + 350, bytes(1))
            self.mu.mem_write(bit, bytes(1))

    def test_kit_shot(self):
        """PROBE_ATTACKS marks a party member's shot or throw in the header's +360 (KIT_SHOT: bit N
        for member N, set for a missile, cleared for melee) for PROBE_POISON; a monster's nothing."""
        hdr = TSR * 16 + load_image().find(HDR_SIG)
        try:
            self.mu.mem_write(hdr + 360, bytes((0x09,)))
            self.attack(2, self.BOW, missile=True, me=2)
            self.assertEqual(self.mu.mem_read(hdr + 360, 1)[0], 0x0D)
            self.attack(3, self.AXE, me=2)
            self.assertEqual(self.mu.mem_read(hdr + 360, 1)[0], 0x09)
            self.attack(3, self.AXE, me=0)
            self.assertEqual(self.mu.mem_read(hdr + 360, 1)[0], 0x08)
            self.attack(2, self.BOW, missile=True, me=5)
            self.assertEqual(self.mu.mem_read(hdr + 360, 1)[0], 0x08)
        finally:
            self.mu.mem_write(hdr + 360, bytes(1))

    def test_note_off_hand(self):
        """NOTE_SHOT (PROBE_ATTACKS): the header's +1861 bit N set for party member N's melee attack
        with its left hand's weapon (the item [BP+12h], its slot +11h 10), clear for another (the
        right hand, none, or a shot): PROBE_POISON's hand."""
        from dsloader import kits
        hdr = TSR * 16 + load_image().find(HDR_SIG)
        off = hdr + kits.TSR_POISON_USED + 1
        for item, missile, want in ((3, False, 0x04), (0xFFFF, False, 0), (3, True, 0)):
            with self.subTest(item=item, missile=missile):
                self.mu.mem_write(off, bytes((0xF0 if want else 0x04,)))
                self.mu.mem_write(SS * 16 + BP + 0x12, struct.pack("<H", item))  # (item 3: in the left hand)
                self.attack(2, self.LONG_SWORD, me=2, missile=missile)
                self.assertEqual(self.mu.mem_read(off, 1)[0] & 0x0F, want)

    def test_war_hit(self):
        """WAR_HIT (kits.war_hit): a Swashbuckler's or Battle Mage's warrior THAC0 (21 less its level)
        with its chosen weapon spec alone, where better than its own (weapon specialization's bit
        clear too: the kit's kinds no longer count); no kit, nothing."""
        from dsloader import kits
        spec = game.RULE_KITS | game.RULE_SPECIALIZE
        swash = dict(classes=(17, 0, 0), levels=(9, 0, 0), kit=1, own_thac0=16)  # (warrior 12: 4 better)
        mage = dict(classes=(11, 0, 0), levels=(9, 0, 0), kit=2, own_thac0=18)  # (warrior 12: 6 better)
        for who, kit, bonus in ((swash, kits.SWASHBUCKLER, 4), (mage, kits.BATTLE_MAGE, 6)):
            with self.subTest(kit=kit):
                self.assertEqual(self.attack(2, self.LONG_SWORD, chosen=(0,), rules=spec, **who)[1], 15 - bonus)
                self.assertEqual(self.attack(2, self.AXE, chosen=(0,), rules=spec, **who)[1], 15)  # (not chosen)
                self.assertEqual(self.attack(2, self.DAGGER, rules=game.RULE_KITS, **who)[1], 15)  # (not chosen)
                self.assertEqual(self.attack(2, self.LONG_SWORD, chosen=(0,), rules=game.RULE_KITS, **who)[1],
                                 15 - bonus)
                self.assertEqual(self.attack(2, self.LONG_SWORD, chosen=(0,), rules=spec, **dict(who, kit=0))[1], 15)
        self.assertEqual(self.attack(2, self.AXE, rules=game.RULE_KITS, **swash)[1], 15)  # (an axe: not a Swashbuckler's)
        self.assertEqual(self.attack(2, self.AXE, rules=game.RULE_KITS, **mage)[1], 15)  # (a Battle Mage's kind, not chosen)
        self.assertEqual(self.attack(2, self.LONG_SWORD, chosen=(0,), rules=spec, **dict(swash, own_thac0=11))[1], 15)
        sheet = bytearray(game.SHEET_SIZE)
        sheet[0x21], sheet[0x24], sheet[0x43] = 17, 9, 1
        sheet[0x14] = 1  # (the long sword chosen)
        self.assertEqual(kits.war_hit(bytes(sheet), 0, 16, True), (kits.SWASHBUCKLER, 4))
        self.assertEqual(kits.war_hit(bytes(sheet), 5, 16, True), (kits.SWASHBUCKLER, 0))
        self.assertEqual(kits.war_hit(bytes(sheet), 2, 16, False), (kits.SWASHBUCKLER, 4))
        self.assertEqual(kits.war_hit(bytes(sheet), 0, 16, True, kits_on=False), (0, 0))  # (the rule off)
        self.assertEqual(kits.war_hit(bytes(sheet), 5, 16, False), (kits.SWASHBUCKLER, 0))
        self.assertEqual(kits.war_hit(bytes(sheet), None, 16, True), (0, 0))

    def test_wild_fury(self):
        """Wild Fighting for a Wild Fury (a mul druid/fighter, party member 2; the header's +355,
        KIT_WILD, the Loader's): fighting wild (bit 2, whatever the check), 3 worse to hit; its check
        passed (bit 6, which the Loader sets with bit 2), 1 more attack a round in melee and 3 more
        damage, melee or missile; another member's bits nothing."""
        from dsloader import kits
        hdr = TSR * 16 + load_image().find(HDR_SIG)
        fury = dict(classes=(5, 9, 0), levels=(3, 3, 0), race=7, kit=1, rules=game.RULE_KITS, me=2)
        try:
            for bits, melee, missile in ((0, (3, 15, 3, 8), (15, 3)),
                                         (0x40, (3 + kits.WILD_HALVES, 15, 3 + kits.WILD_DAMAGE, 8), (15, 6)),
                                         (0x04, (3, 15 - kits.WILD_TO_HIT_MOD, 3, 8), (18, 3)),
                                         (0x44, (3 + kits.WILD_HALVES, 15 - kits.WILD_TO_HIT_MOD, 3 + kits.WILD_DAMAGE, 8),
                                          (18, 6)),  # (passed, as the Loader sets it)
                                         (0xBB, (3, 15, 3, 8), (15, 3))):  # (members 0, 1 and 3's)
                with self.subTest(bits=bits):
                    self.mu.mem_write(hdr + 355, bytes((bits,)))
                    self.assertEqual(self.attack(3, self.AXE, **fury), melee)
                    self.assertEqual(self.attack(2, self.BOW, missile=True, **fury)[1:3], missile)
            self.mu.mem_write(hdr + 355, bytes((0x44,)))
            self.assertEqual(self.attack(3, self.AXE, **dict(fury, me=5)), (3, 15, 3, 8))  # (not a party member)
        finally:
            self.mu.mem_write(hdr + 355, bytes(1))

    def test_kits_with_no_weapon(self):
        """KITS_NATURAL (NIGHT_NATURAL's): the kits' to hit ([BP+0Ah]) and damage ([BP-12h]) with an attack with no
        weapon, whatever type is left in the frame (a dagger's here); a druid's beast none (it has its own); the
        frame's type kept."""
        from dsloader import kits
        import test_dsclog_drawing as tdd
        _, sym = tdd.build()
        hdr = TSR * 16 + load_image().find(HDR_SIG)
        mu = self.mu
        cases = [((9, 0, 0), 1, 0, kits.MYRMIDON, {}, 0, 0), ((9, 0, 0), 1, 2, kits.SENTINEL, {}, -1, 0),
                 ((9, 0, 0), 1, 3, kits.RAVAGER, {}, 1, 1), ((10, 0, 0), 1, 1, kits.CHAMPION, {}, -1, 0),
                 ((10, 0, 0), 1, 3, kits.BRUTE, {}, 0, 0), ((6, 9, 0), 4, 1, kits.AVENGER, {}, 1, 1),
                 ((9, 17, 0), 2, 1, kits.GHETTO, {}, -1, 0),
                 ((1, 9, 0), 3, 1, kits.BATTLE_DANCER, {351 + 2: 1}, 1, 1),
                 ((1, 9, 0), 3, 1, kits.BATTLE_DANCER, {351 + 2: 0xFF}, -1, -1),
                 ((5, 9, 0), 7, 1, kits.WILD_FURY, {355: 0x04}, -3, 0),
                 ((5, 9, 0), 7, 1, kits.WILD_FURY, {355: 0x44}, -3, 3), ((5, 9, 0), 7, 1, kits.WILD_FURY, {355: 0xBB}, 0, 0)]
        cases.append(((10, 0, 0), 1, 1, "shield", {}, 1, 1))

        def bare(weapon):
            mu.mem_write(SS * 16 + BP + 0x0A, struct.pack("<H", 15))
            mu.mem_write(SS * 16 + BP - 0x12, struct.pack("<H", 0))
            mu.mem_write(SS * 16 + BP + 0x14, struct.pack("<H", weapon))
            mu.mem_write(SS * 16 + 0x7FC, struct.pack("<H", 0xFFF0))
            for name, value in dict(cs=TSR, ds=self.DS, ss=SS, esp=0x7FC, ebp=BP, eflags=2, ebx=0x2222, ecx=0x3333,
                                    edx=0x4444, esi=0x5555, edi=0x6666, es=0x7777).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(TSR * 16 + sym["kits_natural"], TSR * 16 + 0xFFF0)
            self.assertEqual([mu.reg_read(getattr(r, "UC_X86_REG_" + x)) for x in ("SP", "BX", "CX", "DX", "SI", "DI", "ES")],
                             [0x7FE, 0x2222, 0x3333, 0x4444, 0x5555, 0x6666, 0x7777])
            self.assertEqual(struct.unpack("<H", mu.mem_read(SS * 16 + BP + 0x14, 2))[0], weapon)
            return (15 - struct.unpack("<h", mu.mem_read(SS * 16 + BP + 0x0A, 2))[0],
                    struct.unpack("<h", mu.mem_read(SS * 16 + BP - 0x12, 2))[0])
        try:
            for classes, race, kit, kid, header, hit, damage in cases:
                for at, value in header.items():
                    mu.mem_write(hdr + at, bytes((value,)))
                with self.subTest(kit=kid, header=header):
                    for weapon in (self.DAGGER, self.BOW, 0x7FFF):  # (a leftover)
                        self.attack(2, self.AXE, classes=classes, levels=(3, 3 if classes[1] else 0, 0), race=race, kit=kit,
                                    rules=game.RULE_KITS, me=2, shield=kid == "shield")
                        self.assertEqual(bare(weapon), (hit, damage))
                    mu.mem_write(TSR * 16 + sym["shape_live"], struct.pack("<H", 4))
                    self.assertEqual(bare(self.DAGGER), (0, 0))
                    mu.mem_write(TSR * 16 + sym["shape_live"], bytes(2))
                for at in header:
                    mu.mem_write(hdr + at, bytes(1))
        finally:
            mu.mem_write(TSR * 16 + sym["shape_live"], bytes(2))
            mu.mem_write(hdr + 351, bytes(5))

    def test_multiclass_kits(self):
        """KIT_EXTRA and KIT_MELEE for the multiclass kits (kits on): a Battle Dancer's dance (the
        header's +351, party member 2's) to hit and damage, melee or missile; a Wilderness Avenger's
        +1 against anything, melee or missile; a Ghetto Fighter's +1 with a dagger in melee."""
        from dsloader import kits
        on = game.RULE_KITS
        hdr = TSR * 16 + load_image().find(HDR_SIG)
        dancer = dict(classes=(1, 9, 0), levels=(3, 3, 0), race=3, kit=1, rules=on, me=2)
        try:
            for dance in (1, -1, 0):
                self.mu.mem_write(hdr + 351, struct.pack("4b", 0, 0, dance, 0))
                with self.subTest(dance=dance):
                    self.assertEqual(self.attack(2, self.AXE, **dancer)[1:3], (15 - dance, 3 + dance))
                    self.assertEqual(self.attack(2, self.BOW, missile=True, **dancer)[1:3], (15 - dance, 3 + dance))
                    self.assertEqual(kits.extra(kits.BATTLE_DANCER, dance), dance)
            self.mu.mem_write(hdr + 351, struct.pack("4b", 1, 1, 0, 1))  # (the others' dances: not its)
            self.assertEqual(self.attack(2, self.AXE, **dancer)[1:3], (15, 3))
        finally:
            self.mu.mem_write(hdr + 351, bytes(4))
        avenger = dict(classes=(6, 9, 0), levels=(3, 3, 0), race=4, kit=1, rules=on)
        self.assertEqual(self.attack(2, self.AXE, target_race=9, **avenger)[1:3], (14, 4))
        self.assertEqual(self.attack(2, self.BOW, missile=True, target_race=9, **avenger)[1:3], (14, 4))
        self.assertEqual(self.attack(2, self.AXE, target_race=7, **avenger)[1:3], (14, 4))
        self.assertEqual(self.attack(2, self.AXE, **avenger)[1:3], (14, 4))
        self.assertEqual(kits.extra(kits.AVENGER), 1)
        ghetto = dict(classes=(9, 17, 0), levels=(3, 3, 0), race=2, kit=1, rules=on)
        self.assertEqual(self.attack(2, self.DAGGER, **ghetto)[1:3], (14, 4))
        self.assertEqual(self.attack(2, self.AXE, **ghetto)[1:3], (15 - kits.GHETTO_OTHER_TO_HIT, 3))  # (1 worse)
        self.assertEqual(self.attack(2, self.BOW, missile=True, **ghetto)[1:3], (16, 3))
        self.assertEqual(self.attack(2, self.DAGGER, rules=0, classes=(9, 17, 0), race=2, kit=1)[1:3], (15, 3))
        self.assertEqual([kits.melee(kits.GHETTO, False, k) for k in (2, 22)], [1, 0])

    def test_no_choices_as_the_game(self):
        """Monsters, and characters who haven't chosen yet: the game's own numbers."""
        self.assertEqual(self.attack(3, self.AXE), (3, 15, 3, 8))

    def test_specialization(self):
        self.assertEqual(self.attack(3, self.LONG_SWORD, chosen=(0,), levels=(4, 0, 0)), (3, 14, 5, 8))

    def test_specs_packed(self):
        """The same attacks with the specs packed (and an age beside them) as with a byte each."""
        kits = 4096 | game.RULE_KITS
        for packed in (False, True):
            with self.subTest(packed=packed):
                self.assertEqual(self.attack(3, self.LONG_SWORD, chosen=(0,), levels=(4, 0, 0), packed=packed),
                                 (3, 14, 5, 8))
                self.assertEqual(self.attack(3, self.AXE, chosen=(0,), packed=packed), (2, 15, 3, 8))
                self.assertEqual(self.attack(4, self.AXE, chosen=(0, 5), levels=(9, 0, 0), rules=kits, kit=1,
                                             packed=packed), (6, 12, 6, 10))
                self.assertEqual(self.attack(3, self.AXE, chosen=(0, 5), levels=(5, 0, 0), rules=kits, kit=2,
                                             packed=packed, shield=True), (3, 14, 5, 8))  # (a Sentinel with its shield)

    def test_conjured_weapons(self):
        """The weapons spells make count as their AD&D kind for specialization (SPEC_KIND): the
        Flame Blade a long sword, Spiritual Hammer a mace (not a long sword)."""
        self.assertEqual(self.attack(3, self.FLAME_BLADE, chosen=(0,), levels=(4, 0, 0)), (3, 14, 5, 8))
        self.assertEqual(self.attack(3, self.SPIRITUAL_HAMMER, chosen=(0,)), (2, 15, 3, 8))
        self.assertEqual(self.attack(3, self.SPIRITUAL_HAMMER, chosen=(4,), levels=(4, 0, 0)), (3, 14, 5, 8))

    def test_other_kind_plain_rate(self):
        self.assertEqual(self.attack(3, self.AXE, chosen=(0,)), (2, 15, 3, 8))
        self.assertEqual(self.attack(4, self.AXE, chosen=(0,), levels=(7, 0, 0)), (3, 15, 3, 8))
        self.assertEqual(self.attack(3, 9999, chosen=(0,)), (2, 15, 3, 8))  # (bare hands: no kind)

    def test_mastery(self):
        self.assertEqual(self.attack(3, self.LONG_SWORD, chosen=(0,), levels=(5, 0, 0)), (3, 12, 6, 8))

    def test_grand_mastery(self):
        self.assertEqual(self.attack(4, self.LONG_SWORD, chosen=(0,), levels=(9, 0, 0)), (6, 12, 6, 10))

    def test_grand_mastery_next_die(self):
        """Grand mastery's die is the next greater die size (NEXT_DIE, Player's Option: Combat &
        Tactics): d12 to d20, d3 to d4, d6 to d8; a d20 kept."""
        for sides, want in ((12, 20), (3, 4), (6, 8), (10, 12), (20, 20)):
            self.assertEqual(self.attack(4, self.LONG_SWORD, chosen=(0,), levels=(9, 0, 0), sides=sides)[3], want, sides)

    def test_arena_champion(self):
        """An Arena Champion in melee: with a shield in a hand +1 to hit and damage, without one -1
        to hit; nothing with a missile (kits.champion), for another kit, or with kits off."""
        from dsloader import kits
        glad = dict(classes=(10, 0, 0), levels=(3, 0, 0), rules=game.RULE_KITS, kit=1)
        self.assertEqual(self.attack(3, self.AXE, shield=True, **glad), (3, 14, 4, 8))
        self.assertEqual(self.attack(3, self.AXE, **glad), (3, 16, 3, 8))
        self.assertEqual(self.attack(2, self.BOW, missile=True, shield=True, **glad)[1:3], (15, 3))
        self.assertEqual(self.attack(2, self.BOW, missile=True, **glad)[1:3], (15, 3))
        self.assertEqual(self.attack(3, self.AXE, **dict(glad, kit=2)), (3, 15, 3, 8))
        self.assertEqual(self.attack(3, self.AXE, **dict(glad, rules=0)), (3, 15, 3, 8))
        self.assertEqual(kits.champion(kits.CHAMPION, True, True), (1, 1))

    def test_myrmidon(self):
        """A Myrmidon's second kind goes on to mastery and grand mastery as the first does (as
        specialize.skill); another fighter's second (none should have one) doesn't."""
        kits = 4096 | game.RULE_KITS
        self.assertEqual(self.attack(3, self.AXE, chosen=(0, 5), levels=(5, 0, 0), rules=kits, kit=1), (3, 12, 6, 8))
        self.assertEqual(self.attack(4, self.AXE, chosen=(0, 5), levels=(9, 0, 0), rules=kits, kit=1), (6, 12, 6, 10))
        self.assertEqual(self.attack(3, self.AXE, chosen=(0, 5), levels=(5, 0, 0), rules=kits, kit=2, shield=True), (3, 14, 5, 8))
        self.assertEqual(self.attack(3, self.AXE, chosen=(0, 5), levels=(5, 0, 0), rules=4096, kit=1), (3, 14, 5, 8))
        from dsloader import specialize
        sheet = bytearray(game.SHEET_SIZE)
        sheet[0x14:0x16], sheet[0x21], sheet[0x24], sheet[0x43] = bytes((1, 6)), 9, 9, 1
        old = game.RULES_IN_FORCE
        try:
            game.RULES_IN_FORCE = kits
            self.assertEqual(specialize.skill(bytes(sheet), self.AXE), specialize.GRAND)
            game.RULES_IN_FORCE = 4096
            self.assertEqual(specialize.skill(bytes(sheet), self.AXE), specialize.SPECIAL)
        finally:
            game.RULES_IN_FORCE = old

    def test_gladiator_weapons(self):
        """A gladiator: specialization with each chosen kind, never mastery."""
        glad = dict(classes=(10, 0, 0), levels=(9, 0, 0))
        self.assertEqual(self.attack(4, self.AXE, chosen=(0, 5), **glad), (4, 14, 5, 8))
        self.assertEqual(self.attack(4, self.LONG_SWORD, chosen=(0, 5), **glad), (4, 14, 5, 8))

    def test_battle_mage(self):
        """A Battle Mage (kits and weapon specialization on): the expertise rate with its chosen
        weapon spec, 3/2 a round, 2 from 7th level, no bonuses (weapon specialization's bit clear
        too); the game's 1 with another weapon, or with kits off (specialize.skill, expert_attacks)."""
        from dsloader import specialize
        both = 4096 | game.RULE_KITS
        mage = dict(classes=(11, 0, 0), levels=(3, 0, 0), chosen=(0,), kit=2)
        self.assertEqual(self.attack(2, self.LONG_SWORD, rules=both, **mage), (3, 15, 3, 8))
        self.assertEqual(self.attack(2, self.LONG_SWORD, rules=both, **dict(mage, levels=(7, 0, 0))), (4, 15, 3, 8))
        self.assertEqual(self.attack(2, self.AXE, rules=both, **mage), (2, 15, 3, 8))
        self.assertEqual(self.attack(2, self.LONG_SWORD, rules=4096, **mage), (2, 15, 3, 8))
        self.assertEqual(self.attack(2, self.LONG_SWORD, rules=game.RULE_KITS, **mage), (3, 15, 3, 8))
        self.assertEqual(self.attack(2, self.LONG_SWORD, rules=both, **dict(mage, kit=1)), (2, 15, 3, 8))
        sheet = bytearray(game.SHEET_SIZE)
        sheet[0x14], sheet[0x21], sheet[0x24], sheet[0x43] = 1, 11, 7, 2
        old = game.RULES_IN_FORCE
        try:
            game.RULES_IN_FORCE = both
            skill = specialize.skill(bytes(sheet), self.LONG_SWORD)
            self.assertEqual((skill, specialize.skill(bytes(sheet), self.AXE)), (specialize.EXPERT, specialize.PLAIN))
            self.assertEqual([specialize.expert_attacks(2, skill, bytes(sheet)),
                              specialize.expert_attacks(2, specialize.PLAIN, bytes(sheet))], [4, 2])
            game.RULES_IN_FORCE = 4096
            self.assertEqual(specialize.skill(bytes(sheet), self.LONG_SWORD), specialize.PLAIN)
        finally:
            game.RULES_IN_FORCE = old

    def test_war_kit_expertise(self):
        """A Crusader or Mind Warrior (kits and weapon specialization on): the expertise rate with
        its chosen melee weapon spec, 3/2 a round, 2 from 7th level; another weapon the game's 1 a
        round, at 7th level too (the kits' extra attacks are the chosen weapon's alone)
        (specialize.skill, expert_attacks)."""
        from dsloader import specialize
        both = 4096 | game.RULE_KITS
        for cls, kit in ((1, 3), (12, 2)):
            war = dict(classes=(cls, 0, 0), levels=(3, 0, 0), chosen=(0,), kit=kit, rules=both)
            seventh = dict(war, levels=(7, 0, 0))
            with self.subTest(cls=cls, kit=kit):
                self.assertEqual(self.attack(2, self.LONG_SWORD, **war)[0], 3)
                self.assertEqual(self.attack(2, self.LONG_SWORD, **seventh)[0], 4)
                self.assertEqual(self.attack(2, self.AXE, **war)[0], 2)
                self.assertEqual(self.attack(2, self.AXE, **seventh)[0], 2)
                self.assertEqual(self.attack(2, self.LONG_SWORD, **dict(war, rules=4096))[0], 2)
                self.assertEqual(self.attack(2, self.LONG_SWORD, **dict(war, kit=1))[0], 2)
                sheet = bytearray(game.SHEET_SIZE)
                sheet[0x14], sheet[0x21], sheet[0x24], sheet[0x43] = 1, cls, 3, kit
                old = game.RULES_IN_FORCE
                try:
                    game.RULES_IN_FORCE = both
                    skill = specialize.skill(bytes(sheet), self.LONG_SWORD)
                    self.assertEqual((skill, specialize.skill(bytes(sheet), self.AXE)),
                                     (specialize.EXPERT, specialize.PLAIN))
                    self.assertEqual(specialize.expert_attacks(2, skill, bytes(sheet)), 3)
                finally:
                    game.RULES_IN_FORCE = old

    def test_justifier(self):
        """A Justifier (kits on): its chosen weapon spec specialized, +1 to hit and +2 damage, where
        another ranger has expertise; the bow, not chosen, every ranger's expertise (specialized up
        to 2.17); chosen, specialized; another kind the plain rate (specialize.skill)."""
        from dsloader import specialize
        both = 4096 | game.RULE_KITS
        just = dict(classes=(13, 0, 0), levels=(4, 0, 0), chosen=(0,), kit=2, rules=both)
        self.assertEqual(self.attack(3, self.LONG_SWORD, **just), (3, 14, 5, 8))
        self.assertEqual(self.attack(2, 1, missile=True, **just)[1:3], (15, 3))  # (item type 1: a bow)
        self.assertEqual(self.attack(2, 1, missile=True, **dict(just, chosen=(13,)))[1:3], (14, 5))  # (the bow chosen)
        self.assertEqual(self.attack(3, self.AXE, **just), (2, 15, 3, 8))
        self.assertEqual(self.attack(3, self.LONG_SWORD, **dict(just, kit=3)), (3, 15, 3, 8))  # (a Seeker)
        self.assertEqual(self.attack(3, self.LONG_SWORD, **dict(just, rules=4096)), (3, 15, 3, 8))
        sheet = bytearray(game.SHEET_SIZE)
        sheet[0x14], sheet[0x21], sheet[0x24], sheet[0x43] = 1, 13, 4, 2
        old = game.RULES_IN_FORCE
        try:
            game.RULES_IN_FORCE = both
            self.assertEqual([specialize.skill(bytes(sheet), t) for t in (self.LONG_SWORD, 1, self.AXE)],
                             [specialize.SPECIAL, specialize.EXPERT, specialize.PLAIN])
            game.RULES_IN_FORCE = 4096
            self.assertEqual(specialize.skill(bytes(sheet), self.LONG_SWORD), specialize.EXPERT)
        finally:
            game.RULES_IN_FORCE = old

    def test_ranger_expertise(self):
        """A ranger: the rate with the chosen kind, no bonuses; another kind, the plain rate; the
        bow's expertise any ranger's but a Seeker's."""
        ranger = dict(classes=(13, 0, 0), levels=(4, 0, 0))
        both = 4096 | game.RULE_KITS
        # every ranger's bow expertise (2/1 at 4th level, C&T's), not chosen; a Seeker's none (its bow
        # plain), unless the bow is its chosen weapon spec (specialize.skill)
        self.assertEqual(self.attack(2, 1, missile=True, chosen=(0,), rules=both, **ranger)[0], 4)
        self.assertEqual(self.attack(2, 1, missile=True, chosen=(0,), kit=3, rules=both, **ranger)[0], 2)
        self.assertEqual(self.attack(2, 1, missile=True, chosen=(13,), kit=3, rules=both, **ranger)[0], 4)
        from dsloader import specialize
        seeker = bytearray(game.SHEET_SIZE)
        seeker[0x14], seeker[0x21], seeker[0x24], seeker[0x43] = 1, 13, 4, 3
        old = game.RULES_IN_FORCE
        try:
            game.RULES_IN_FORCE = both
            self.assertEqual(specialize.skill(bytes(seeker), 1), specialize.PLAIN)
            seeker[0x43] = 0
            self.assertEqual(specialize.skill(bytes(seeker), 1), specialize.EXPERT)
        finally:
            game.RULES_IN_FORCE = old
        self.assertEqual(self.attack(3, self.LONG_SWORD, chosen=(0,), **ranger), (3, 15, 3, 8))
        self.assertEqual(self.attack(3, self.AXE, chosen=(0,), **ranger), (2, 15, 3, 8))

    def test_missile_rate(self):
        """A missile weapon: the weapon's rate (the game's), or a specialist's when greater, by the
        fighter's or gladiator's level (1-6, 7-12, 13 on): Combat & Tactics' specialist table (the bow
        2, 3, 4, the sling and javelin 3/2, 2, 5/2, the staff sling 1, 3/2, 2, darts 4, 5, 6), the
        chatkcha Thri-Kreen of Athas' (3/2, 2, 5/2); a grand master one more; a kind not chosen the
        weapon's own rate. As specialize.missile_attacks."""
        from dsloader import specialize
        BOW, SLING, STAFF_SLING, CHATKCHA = 1, 64, 0, 48
        JAVELIN, DARTS = game.JAVELIN_TYPE, game.DARTS_TYPE
        cases = ((4, BOW, 13, (9, 0, 0), (4, 0, 0), (4, 14, 5, 8)),       # bow 2/1 at 1-6 (the bow's own)
                 (4, BOW, 13, (9, 0, 0), (7, 0, 0), (6, 12, 6, 8)),       # 3/1 at 7 (and mastery)
                 (4, BOW, 13, (9, 0, 0), (9, 0, 0), (8, 12, 6, 10)),      # grand mastery: one more
                 (4, BOW, 13, (10, 0, 0), (8, 0, 0), (6, 14, 5, 8)),      # a gladiator
                 (2, SLING, 14, (9, 0, 0), (2, 0, 0), (3, 14, 5, 8)),     # sling 3/2
                 (2, SLING, 14, (11, 9, 0), (3, 7, 0), (4, 12, 6, 8)),    # 2/1 by the fighter level
                 (2, STAFF_SLING, 15, (9, 0, 0), (4, 0, 0), (2, 14, 5, 8)),   # staff sling 1/1 at 1-6
                 (2, STAFF_SLING, 15, (9, 0, 0), (8, 0, 0), (3, 12, 6, 8)),   # 3/2 at 7-12
                 (2, CHATKCHA, 12, (9, 0, 0), (7, 0, 0), (4, 12, 6, 8)),  # chatkcha 2/1 at 7-12 (not a kreen)
                 (4, BOW, 0, (9, 0, 0), (6, 0, 0), (4, 15, 3, 8)),        # another kind: the game's
                 (4, BOW, 0, (9, 0, 0), (8, 0, 0), (4, 15, 3, 8)),        # ... from 7th too (AD&D)
                 (2, CHATKCHA, 0, (10, 0, 0), (7, 0, 0), (2, 15, 3, 8)),  # a gladiator's unchosen chatkcha
                 (4, BOW, 13, (13, 0, 0), (8, 0, 0), (6, 15, 3, 8)),      # a ranger's expertise: the rate
                 (4, BOW, 0, (13, 0, 0), (8, 0, 0), (6, 15, 3, 8)),       # every ranger's bow, chosen or not
                 (4, BOW, 0, (9, 14, 0), (8, 3, 0), (6, 15, 3, 8)),       # a fighter/ranger: the higher level
                 (2, SLING, 0, (13, 0, 0), (6, 0, 0), (2, 15, 3, 8)),     # a ranger's unchosen sling: the game's
                 (2, SLING, 0, (13, 0, 0), (8, 0, 0), (2, 15, 3, 8)),     # ... from 7th too
                 (2, SLING, 0, (11, 0, 0), (8, 0, 0), (2, 15, 3, 8)),     # not a warrior: the game's
                 (2, JAVELIN, 20, (9, 0, 0), (4, 0, 0), (3, 14, 5, 8)),   # the javelin 3/2 at 1-6
                 (2, JAVELIN, 20, (10, 0, 0), (8, 0, 0), (4, 14, 5, 8)),  # 2/1 at 7-12 (a gladiator)
                 (2, JAVELIN, 20, (9, 0, 0), (13, 0, 0), (7, 12, 6, 10)),  # 5/2 at 13, grand mastery one more
                 (4, DARTS, 21, (9, 0, 0), (4, 0, 0), (8, 14, 5, 8)),     # darts 4/1 at 1-6
                 (4, DARTS, 21, (10, 0, 0), (9, 0, 0), (10, 14, 5, 8)),   # 5/1 at 7-12 (a gladiator)
                 (4, DARTS, 21, (9, 0, 0), (9, 0, 0), (12, 12, 6, 10)),   # a fighter's grand mastery: one more
                 (4, DARTS, 0, (9, 0, 0), (6, 0, 0), (4, 15, 3, 8)),      # another kind: the weapon's
                 (4, DARTS, 0, (9, 0, 0), (8, 0, 0), (4, 15, 3, 8)),      # ... from 7th too
                 (2, JAVELIN, 20, (11, 0, 0), (8, 0, 0), (2, 15, 3, 8)))  # not a warrior: the weapon's
        for halves, weapon, kind, classes, levels, want in cases:
            with self.subTest(weapon=weapon, classes=classes, levels=levels):
                self.assertEqual(self.attack(halves, weapon, chosen=(kind,), classes=classes, levels=levels,
                                             missile=True), want)
                sheet = bytearray(0x47)
                sheet[0x14] = kind + 1
                sheet[0x21:0x24], sheet[0x24:0x27] = bytes(classes), bytes(levels)
                self.assertEqual(specialize.missile_attacks(halves, specialize.skill(bytes(sheet), weapon), weapon,
                                                            bytes(sheet)), want[0])
        # any thri-kreen one more chatkcha throw a round (AD&D's 2/1; K'ratchek's alone, kits.OWN_BIT with
        # the kits on, until 2026-11-10), with weapon specialization or without, its kind chosen or not,
        # whatever the rules; not with another missile weapon, nor anyone else
        from dsloader import kits
        both, kits_on = 4096 | game.RULE_KITS, game.RULE_KITS
        for rules, weapon, kit, chosen, race, want in (
                (both, CHATKCHA, kits.OWN_BIT, (), 8, 4), (kits_on, CHATKCHA, kits.OWN_BIT, (), 8, 4),
                (both, CHATKCHA, kits.OWN_BIT, (12,), 8, 6), (both, SLING, kits.OWN_BIT, (), 8, 2),
                (both, CHATKCHA, 0, (), 8, 4), (4096, CHATKCHA, kits.OWN_BIT, (), 8, 4), (0, CHATKCHA, 0, (), 8, 4),
                (both, CHATKCHA, 0, (), 1, 2)):
            with self.subTest(rules=rules, weapon=weapon, kit=kit, chosen=chosen, race=race):
                self.assertEqual(self.attack(2, weapon, chosen=chosen, classes=(9, 7, 12), levels=(2, 2, 2),
                                             missile=True, race=race, kit=kit, rules=rules)[0], want)
        # (a human ranger turned preserver: no bow expertise until the preserver level passes the ranger's)
        self.assertEqual(self.attack(4, BOW, chosen=(0,), classes=(11, 13, 0), levels=(6, 7, 0), missile=True,
                                     race=1), (4, 15, 3, 8))
        self.assertEqual(self.attack(4, BOW, chosen=(0,), classes=(11, 13, 0), levels=(8, 7, 0), missile=True,
                                     race=1), (6, 15, 3, 8))

    def test_dual_class(self):
        """A human fighter turned preserver: the game's numbers until its preserver level passes
        the fighter's, then mastery again (specialize.skill)."""
        human = dict(classes=(11, 9, 0), race=1)
        self.assertEqual(self.attack(2, self.LONG_SWORD, chosen=(0,), levels=(3, 5, 0), **human), (2, 15, 3, 8))
        self.assertEqual(self.attack(2, self.LONG_SWORD, chosen=(0,), levels=(6, 5, 0), **human), (2, 12, 6, 8))

    def test_not_a_warrior(self):
        self.assertEqual(self.attack(2, self.AXE, chosen=(0,), classes=(11, 0, 0)), (2, 15, 3, 8))

    def test_a_missile_at_least_one_a_round(self):
        """A missile of half a shot a round shoots once a round (MISSILE_LEAST: the game's (halves + an
        odd round) / 2 gave none in even rounds, the turn spent); one of more keeps its own; melee untouched."""
        sling = 64
        for halves, missile, want in ((1, True, 2), (0, True, 2), (2, True, 2), (3, True, 3), (1, False, 1)):
            with self.subTest(halves=halves, missile=missile):
                self.assertEqual(self.attack(halves, sling if missile else self.AXE, classes=(11, 0, 0),
                                             missile=missile)[0], want)

    def dam_line(self, halves, weapon, chosen=(), classes=(9, 0, 0), levels=(5, 0, 0), rules=4096, kit=0):
        """(attacks, bonus, sides, count) for the DAM line (PROBE_DAM_LINE): bonus 4, 1d8 pushed."""
        mu = self.mu
        at = load_image().find(bytes.fromhex("268a472a5589e5"))
        self.assertGreater(at, 0)
        mu.mem_write(VEC_DAM_LINE * 4, struct.pack("<HH", at, TSR))
        mu.mem_write(TSR * 16 + load_image().find(HDR_SIG) + self.RULES, struct.pack("<H", rules & 0xFFFF))
        mu.mem_write(TSR * 16 + load_image().find(HDR_SIG) + 270, struct.pack("<H", rules >> 16))
        sheet = bytearray(0x47)
        sheet[0x2A], sheet[0x43] = halves, kit
        for i, k in enumerate(chosen):
            sheet[0x14 + i] = k + 1
        sheet[0x21:0x24], sheet[0x24:0x27] = bytes(classes), bytes(levels)
        mu.mem_write(self.SHEETS * 16, bytes(sheet))
        mu.mem_write(SS * 16 + 0x7F6, struct.pack("<HHH", 1, 8, 4))  # pushed: count, sides, bonus
        mu.mem_write(CALLER * 16 + 0x600, bytes((0xCD, VEC_DAM_LINE, 0x90, 0x90)))
        for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7F6, ebp=BP, eflags=IF | 2, eax=0x1200,
                                ebx=0, edx=0x4444, esi=weapon, es=self.SHEETS).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + 0x604)
        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_BP, r.UC_X86_REG_DX, r.UC_X86_REG_SI)],
                         [0x7F6, BP, 0x4444, weapon])
        count, sides, bonus = struct.unpack("<HHH", mu.mem_read(SS * 16 + 0x7F6, 6))
        return mu.reg_read(r.UC_X86_REG_AX) & 0xFF, bonus, sides, count

    def test_dam_line(self):
        self.assertEqual(self.dam_line(3, self.AXE, rules=0), (3, 4, 8, 1))
        self.assertEqual(self.dam_line(3, self.AXE, chosen=(0,)), (2, 4, 8, 1))
        self.assertEqual(self.dam_line(3, self.LONG_SWORD, chosen=(0,), levels=(4, 0, 0)), (3, 6, 8, 1))
        self.assertEqual(self.dam_line(4, self.LONG_SWORD, chosen=(0,), levels=(9, 0, 0)), (6, 7, 10, 1))

    def test_item_box_rate(self):
        """An item box (the DAM line routine with no creature, [BP-6] 0) takes its rate from the item
        type's +0Bh, 1 for a melee weapon: at least one a round (2 halves), so the line shows no rate,
        not "0.5x" (PROBE_MISSILE_LINE); a missile weapon's own rate is kept."""
        from dsloader.gamepatch import VEC_MISSILE_LINE
        mu = self.mu
        at = load_image().find(bytes.fromhex("268a470b66837efa00"))
        self.assertGreater(at, 0)
        mu.mem_write(VEC_MISSILE_LINE * 4, struct.pack("<HH", at, TSR))
        for rate, want in ((1, 2), (2, 2), (4, 4)):
            with self.subTest(rate=rate):
                typ = bytearray(0x14)
                typ[0x0B] = rate
                mu.mem_write(self.SHEETS * 16, bytes(typ))
                mu.mem_write(SS * 16 + BP - 6, bytes(4))  # (no creature)
                mu.mem_write(CALLER * 16 + 0x600, bytes((0xCD, VEC_MISSILE_LINE, 0x90, 0x90)))
                for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7F6, ebp=BP, eflags=IF | 2, eax=0x1200,
                                        ebx=0, es=self.SHEETS).items():
                    mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + 0x604)
                self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x7F6)
                self.assertEqual(mu.reg_read(r.UC_X86_REG_AX) & 0xFF, want)

    def test_item_box_material(self):
        """An item box's "Hit -N" (PROBE_ITEM_BOX's IB_MATERIAL: ES:BX the type, [BP+6] the item): a
        weapon (dice at +0Dh) with no plus (the item's +14h), its type not marked 80h (clubs, staves)
        nor 40h (no material), of wood -3, bone -1, stone or obsidian -2; else none (DX 0)."""
        mu = self.mu
        image = load_image()
        at = image.find(bytes.fromhex("31d226807f0d00"))  # (xor dx,dx / cmp byte [es:bx+0Dh],0)
        self.assertGreater(at, 0)
        items = 0x3000  # (DS:165Dh's far pointer to the items, 15h bytes each)
        mu.mem_write(self.DS * 16 + 0x165D, struct.pack("<HH", 0, items))
        mu.mem_write(TSR * 16 + 0xFFF0, b"\xf4")  # (the way back: a HLT)
        for material, dice, plus, want in ((1, 1, 0, "Hit -1"), (0, 1, 0, "Hit -3"), (2, 2, 0, "Hit -2"),
                                           (3, 1, 0, "Hit -2"), (4, 1, 0, None), (5, 1, 0, None),
                                           (0x81, 1, 0, None), (0x40, 1, 0, None), (1, 0, 0, None),
                                           (1, 1, 1, None)):
            with self.subTest(material=material, dice=dice, plus=plus):
                typ = bytearray(0x14)
                typ[8], typ[0x0D] = material, dice
                mu.mem_write(self.SHEETS * 16, bytes(typ))
                item = bytearray(0x15)
                item[0x14] = plus
                mu.mem_write(items * 16 + 2 * 0x15, bytes(item))
                mu.mem_write(SS * 16 + BP + 6, struct.pack("<H", 2))
                mu.mem_write(SS * 16 + 0x7F4, struct.pack("<H", 0xFFF0))
                for name, value in dict(cs=TSR, ds=self.DS, ss=SS, esp=0x7F4, ebp=BP, eflags=IF | 2, eax=0x1234,
                                        ebx=0, es=self.SHEETS).items():
                    mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                mu.emu_start(TSR * 16 + at, 0, count=200)
                self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_IP, r.UC_X86_REG_SP, r.UC_X86_REG_AX,
                                                           r.UC_X86_REG_BX, r.UC_X86_REG_ES)],
                                 [0xFFF1, 0x7F6, 0x1234, 0, self.SHEETS])
                dx = mu.reg_read(r.UC_X86_REG_DX)
                got = bytes(mu.mem_read(TSR * 16 + dx, 8)).split(b"\0")[0].decode() if dx else None
                self.assertEqual(got, want)
        # the Spellarcher's Fine Bow (wood, no plus): "Hit +1" (FINE_HIT's), not wood's -3
        typ = bytearray(0x14)
        typ[8], typ[0x0D] = 0x80, 1
        mu.mem_write(self.SHEETS * 16, bytes(typ))
        item = bytearray(0x15)
        struct.pack_into("<H", item, 0x12, game.FINE_BOW_NAME)
        mu.mem_write(items * 16 + 2 * 0x15, bytes(item))
        mu.mem_write(SS * 16 + 0x7F4, struct.pack("<H", 0xFFF0))
        for name, value in dict(cs=TSR, ds=self.DS, ss=SS, esp=0x7F4, ebp=BP, eflags=IF | 2, eax=0x1234,
                                ebx=0, es=self.SHEETS).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(TSR * 16 + at, 0, count=200)
        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_IP, r.UC_X86_REG_SP, r.UC_X86_REG_AX,
                                                   r.UC_X86_REG_BX, r.UC_X86_REG_ES)],
                         [0xFFF1, 0x7F6, 0x1234, 0, self.SHEETS])
        dx = mu.reg_read(r.UC_X86_REG_DX)
        self.assertEqual(bytes(mu.mem_read(TSR * 16 + dx, 8)).split(b"\0")[0], b"Hit +1")

    def test_off_hand_attacks(self):
        """With the rule for two weapons (AD&D's), a weapon in the off hand (the item at [BP+12h], in
        slot 10: DSCLOG's item 3) attacks once a round, the extra attacks the main hand's; a
        missile weapon or the main hand keep theirs (OFF_HAND_HALVES); the rule's bit clear the same."""
        two = 4
        for item, rules, missile, want in ((3, two | 4096, False, 2), (0x270F, two | 4096, False, 3),
                                           (3, 4096, False, 2), (3, two, False, 2), (3, two | 4096, True, 3)):
            with self.subTest(item=item, rules=rules, missile=missile):
                self.setUp()
                self.mu.mem_write(SS * 16 + BP + 0x12, struct.pack("<H", item))
                self.assertEqual(self.attack(3, self.AXE, rules=rules, missile=missile)[0], want)
        self.setUp()
        self.mu.mem_write(SS * 16 + BP + 0x12, struct.pack("<H", 3))  # (a 7th-level Crusader: 3/2, the off hand 1)
        self.assertEqual(self.attack(2, self.AXE, rules=two | game.RULE_KITS, classes=(1, 0, 0), kit=3,
                                     levels=(7, 0, 0))[0], 2)

    def test_warrior_kits_attacks(self):
        """A Crusader (cleric) or Mind Warrior (psionicist), the rule for kits on: weapon
        specialization always on (its bit clear too), a weapon not its chosen spec's has no extra
        attacks (the chosen one's expertise is its extra attacks: the warrior's 3/2 a round from 7th
        level, 2 from 13th, were for the rule off); not with a missile weapon, nor for another kit or
        with the rule off (kits.warrior_attacks)."""
        from dsloader import kits as kit_rules
        on = game.RULE_KITS
        def fresh(probe):  # (a new emulator for each: its cached code at CALLER would be the last probe's)
            def run(*args, **kw):
                self.setUp()
                return probe(*args, **kw)
            return run
        self.attack, self.dam_line, self.view_dam = fresh(self.attack), fresh(self.dam_line), fresh(self.view_dam)
        crusader, mind = dict(classes=(1, 0, 0), kit=3), dict(classes=(12, 0, 0), kit=2)
        for who in (crusader, mind):
            for level, want in ((6, 2), (7, 3), (12, 3), (13, 4)):
                with self.subTest(who=who, level=level):
                    lv = dict(who, levels=(level, 0, 0))
                    self.assertEqual(self.attack(2, self.AXE, rules=on, **lv)[0], 2)
                    self.assertEqual(self.attack(2, self.AXE, rules=on | 4096, **lv)[0], 2)  # (not its chosen spec)
                    self.assertEqual(self.dam_line(2, self.AXE, rules=on, **lv)[0], 2)
                    self.assertEqual(self.view_dam(2, self.AXE, rules=on, **lv)[0], 2)
                    sheet = bytearray(game.SHEET_SIZE)
                    sheet[0x21], sheet[0x24], sheet[0x43] = who["classes"][0], level, who["kit"]
                    self.assertEqual(kit_rules.warrior_attacks(2, bytes(sheet)), want)
                    self.assertEqual(kit_rules.warrior_attacks(2, bytes(sheet), spec=True), 2)
        seven = dict(crusader, levels=(7, 0, 0))
        self.assertEqual(self.attack(2, 1, rules=on, missile=True, **seven)[0], 2)
        self.assertEqual(self.view_dam(2, 1, rules=on, missile=True, **seven)[0], 2)
        self.assertEqual(self.attack(2, self.AXE, rules=0, **seven)[0], 2)
        self.assertEqual(self.dam_line(2, self.AXE, rules=0, **seven)[0], 2)
        self.assertEqual(self.attack(2, self.AXE, rules=on, **dict(seven, kit=2))[0], 2)  # (a Healer)


    ITEMS, TYPES, WHO = 0x8800, 0x9000, 0x9800

    def view_dam(self, halves, weapon, chosen=(), classes=(9, 0, 0), levels=(5, 0, 0), rules=4096, missile=False,
                 kit=0, material=4, plus=0):
        """(attacks, bonus, sides) for View Character's DAM line (PROBE_VIEW_DAM): DX the bonus 4,
        1d8, character 2 on show, its weapon item 1 (of MATERIAL, metal unless said, with PLUS)."""
        mu = self.mu
        at = load_image().find(bytes.fromhex("8956f250"))
        self.assertGreater(at, 0)
        mu.mem_write(VEC_VIEW_DAM * 4, struct.pack("<HH", at, TSR))
        mu.mem_write(TSR * 16 + load_image().find(HDR_SIG) + self.RULES, struct.pack("<H", rules & 0xFFFF))
        mu.mem_write(TSR * 16 + load_image().find(HDR_SIG) + 270, struct.pack("<H", rules >> 16))
        sheet = bytearray(0x47)
        sheet[0x43] = kit
        for i, k in enumerate(chosen):
            sheet[0x14 + i] = k + 1
        sheet[0x21:0x24], sheet[0x24:0x27] = bytes(classes), bytes(levels)
        mu.mem_write(self.SHEETS * 16 + 2 * 0x47, bytes(sheet))
        mu.mem_write(self.DS * 16 + 0x165D, struct.pack("<HH", 0, self.ITEMS))
        mu.mem_write(self.DS * 16 + 0x1669, struct.pack("<HH", 0, self.TYPES))
        mu.mem_write(self.ITEMS * 16 + 0x15 + 0x0A, struct.pack("<H", weapon))
        mu.mem_write(self.DS * 16 + 0x1665, struct.pack("<HH", 0, self.CREATURES))
        mu.mem_write(self.CREATURES * 16 + 2 * 0x3A + 4, struct.pack("<H", 2))
        mu.mem_write(self.TYPES * 16 + weapon * 0x14, bytes((2 if missile else 1,)))
        mu.mem_write(self.TYPES * 16 + weapon * 0x14 + 0x0A, bytes((2 if missile else 1,)))
        mu.mem_write(self.TYPES * 16 + weapon * 0x14 + 8, bytes((material,)))
        mu.mem_write(self.ITEMS * 16 + 0x15 + 0x14, struct.pack("b", plus))
        mu.mem_write(self.WHO * 16 + 0x25B, struct.pack("<H", 2))
        mu.mem_write(CALLER * 16 + 0x602 - 0x84, struct.pack("<H", self.WHO))
        mu.mem_write(SS * 16 + BP - 0x0E, struct.pack("<HHHHHHH", 0, 0, 1, 0, halves, 8, 1))  # bonus .. count
        mu.mem_write(CALLER * 16 + 0x600, bytes((0xCD, VEC_VIEW_DAM, 0x90)))
        for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7FC, ebp=BP, eflags=IF | 2, eax=0x1111,
                                ebx=0x2222, ecx=0x3333, edx=4, esi=0x5555, edi=0x7777, es=0x6666).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + 0x603)
        self.assertEqual([mu.reg_read(getattr(r, "UC_X86_REG_" + x)) for x in ("SP", "AX", "BX", "CX", "DX", "SI", "DI", "ES")],
                         [0x7FC, 0x1111, 0x2222, 0x3333, 4, 0x5555, 0x7777, 0x6666])
        bonus, = struct.unpack("<h", mu.mem_read(SS * 16 + BP - 0x0E, 2))
        attacks, sides = struct.unpack("<hh", mu.mem_read(SS * 16 + BP - 6, 2) + mu.mem_read(SS * 16 + BP - 4, 2))
        return attacks, bonus, sides

    def test_view_dam(self):
        self.assertEqual(self.view_dam(3, self.AXE, chosen=(0,), rules=0), (2, 4, 8))  # (the rule's bit clear: as on)
        self.assertEqual(self.view_dam(3, self.AXE), (3, 4, 8))
        self.assertEqual(self.view_dam(3, self.AXE, chosen=(0,)), (2, 4, 8))
        self.assertEqual(self.view_dam(3, self.LONG_SWORD, chosen=(0,), levels=(4, 0, 0)), (3, 6, 8))
        self.assertEqual(self.view_dam(4, self.LONG_SWORD, chosen=(0,), levels=(9, 0, 0)), (6, 7, 10))
        self.assertEqual(self.view_dam(4, 1, chosen=(13,), levels=(4, 0, 0), missile=True), (4, 6, 8))
        self.assertEqual(self.view_dam(3, 1, chosen=(0,), missile=True), (3, 4, 8))
        kits = game.RULE_KITS  # (a Ravager: +1 in melee, the rule for weapon specialization on or off)
        self.assertEqual(self.view_dam(3, self.AXE, rules=kits, kit=3), (3, 5, 8))
        self.assertEqual(self.view_dam(3, self.LONG_SWORD, chosen=(0,), levels=(4, 0, 0), rules=4096 | kits, kit=3),
                         (3, 7, 8))
        self.assertEqual(self.view_dam(3, 1, rules=kits, kit=3, missile=True), (3, 4, 8))

    def test_view_dam_weak_material(self):
        """View Character's DAM line with a weak material's damage, as the game's attack and the
        inventory have it: wood 2 less, bone, stone and obsidian 1; none with a plus, for a type
        marked 80h (a club), or in metal; whatever the rules."""
        for material, plus, want in ((0, 0, 2), (1, 0, 3), (2, 0, 3), (3, 0, 3), (4, 0, 4), (1, 1, 4), (0x80, 0, 4)):
            with self.subTest(material=material, plus=plus):
                self.assertEqual(self.view_dam(3, self.AXE, rules=0, material=material, plus=plus)[1], want)



@unittest.skipIf(Uc is None, "unicorn is not installed")
class CanUseTests(unittest.TestCase):
    """PROBE_CAN_USE (class restrictions) against restrict.py, for every class pairing, race and
    item type of tests/test_restrict.py."""
    TYPES_SEG, SHEET = 0x8000, 0x9000
    RULES = 170

    def setUp(self):
        image = load_image()
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        at = image.find(bytes.fromhex("26234712"))
        self.assertGreater(at, 0)
        mu.mem_write(VEC_CAN_USE * 4, struct.pack("<HH", at, TSR))
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        mu.mem_write(GAME_DS * 16 + 0x1669, struct.pack("<HH", 0, self.TYPES_SEG))
        for t in test_restrict.TYPES:
            mu.mem_write(self.TYPES_SEG * 16 + t * 0x14, test_restrict.record(t))
        mu.mem_write(CALLER * 16 + 0x600, bytes((0xCD, VEC_CAN_USE, 0x90, 0x90)))

    def can_use(self, sheet, t, rules=8192, slot=7):
        """The equip routine putting item type T in SLOT (7 the right hand, 14 the off hand: its
        [BP+8], BP the can-use routine's [BP])."""
        mu = self.mu
        hdr = TSR * 16 + load_image().find(HDR_SIG)
        mu.mem_write(hdr + self.RULES, struct.pack("<H", rules & 0xFFFF))
        if rules >> 16:
            mu.mem_write(hdr + 270, struct.pack("<H", rules >> 16))  # (RULE_HI: kits)
        mu.mem_write(SS * 16 + BP, struct.pack("<H", PARENT_BP))
        mu.mem_write(SS * 16 + PARENT_BP + 8, struct.pack("<H", slot))
        mu.mem_write(self.SHEET * 16 + 0x100, sheet)
        for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x7FC, ebp=BP, eflags=IF | 2, eax=test_restrict.TYPES[t][3],
                                ebx=0x100, ecx=0x3333, edx=t, esi=0x5555, edi=0x7777, es=self.SHEET).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + 0x604)
        self.assertEqual([mu.reg_read(getattr(r, "UC_X86_REG_" + x)) for x in ("SP", "BX", "CX", "DX", "SI", "DI", "ES", "DS")],
                         [0x7FC, 0x100, 0x3333, t, 0x5555, 0x7777, self.SHEET, GAME_DS])
        return mu.reg_read(r.UC_X86_REG_AX)

    def test_spell_arrows_spellarchers_only(self):
        """ARROWS_FORBID: a Spellarcher's spell arrows (named 16Ch-16Fh) carried by a Spellarcher
        only, whatever the rules, in the backpack (slot 18) too; plain arrows as the game has them."""
        from dsloader import kitpages, spellarrows
        items = 0x7000
        self.mu.mem_write(GAME_DS * 16 + 0x165D, struct.pack("<HH", 0, items))
        self.mu.mem_write(SS * 16 + PARENT_BP + 6, struct.pack("<H", 3))  # (the item: number 3)
        archer = bytearray(test_restrict.sheet(9, 11, race=4))  # (a half-elf fighter/preserver)
        archer[kitpages.KIT_BYTE] = 1
        other = bytearray(archer)
        other[kitpages.KIT_BYTE] = 0
        rules = game.RULE_RESTRICT | game.RULE_KITS
        for name, ok in ((spellarrows.ARROWS[0].name, False), (spellarrows.ARROWS[3].name, False), (0x36, True)):
            rec = bytearray(0x15)
            struct.pack_into("<H", rec, 0x12, name)
            self.mu.mem_write(items * 16 + 3 * 0x15, bytes(rec))
            with self.subTest(name=name):
                self.assertTrue(self.can_use(bytes(archer), 62, rules))
                self.assertEqual(bool(self.can_use(bytes(other), 62, rules)), ok)
                self.assertEqual(bool(self.can_use(bytes(other), 62, game.RULE_KITS)), ok)  # (no restrictions)
                self.assertEqual(bool(self.can_use(bytes(other), 62, rules, slot=18)), ok)  # (carried)
                self.assertTrue(self.can_use(bytes(archer), 62, rules, slot=18))

    def test_dual_class(self):
        """A fighter turned psionicist (or cleric): its long sword back once the new level passes."""
        for new in (12, 3):
            for first in (3, 4, 5, 6):
                s = bytearray(test_restrict.sheet(new, 9, race=game.HUMAN))
                s[0x14] = 1
                s[0x24:0x26] = bytes((first, 5))
                for t in (45, 81, 22, 17):
                    with self.subTest(new=new, level=first, type=t):
                        mask = test_restrict.TYPES[t][3] & int.from_bytes(s[0x12:0x14], "little")
                        expected = mask if mask and restrict.allowed(bytes(s), t, test_restrict.record(t)) else 0
                        self.assertEqual(self.can_use(bytes(s), t), expected)

    def test_rangers_bow(self):
        """A ranger's bow, whatever a fire cleric's sphere forbids (restrict.specialized_back)."""
        cases = [(test_restrict.sheet(3, 15), None), (test_restrict.sheet(15, 3), None)]
        for first in (4, 6):
            cases.append((test_restrict.sheet(3, 15, race=game.HUMAN), (first, 5)))
        for s, levels in cases:
            s = bytearray(s)
            if levels:
                s[0x24:0x26] = bytes(levels)
            for t in (1, 22):
                with self.subTest(classes=tuple(s[0x21:0x23]), levels=levels, type=t):
                    mask = test_restrict.TYPES[t][3] & int.from_bytes(s[0x12:0x14], "little")
                    expected = mask if mask and restrict.allowed(bytes(s), t, test_restrict.record(t)) else 0
                    self.assertEqual(self.can_use(bytes(s), t), expected)
        self.assertNotEqual(self.can_use(test_restrict.sheet(3, 15), 1), 0)

    @staticmethod
    def expected(s, t, off_hand=False):
        """PROBE_CAN_USE's AX by restrict.py: the game's mask (1 for an item only the kit lets the
        character use, KIT_ALLOWS), or 0; the class restrictions with their rule in force."""
        s, rec = bytes(s), test_restrict.record(t)
        mask = test_restrict.TYPES[t][3] & int.from_bytes(s[0x12:0x14], "little")
        restricted = not game.RULES_IN_FORCE & game.RULE_RESTRICT or restrict.allowed(s, t, rec)
        ok = (mask or restrict.kit_allows(s, t, rec)) and restricted \
            and not restrict.kit_forbids(s, t, rec, off_hand=off_hand)
        return (mask or 1) if ok else 0

    def test_battle_mage(self):
        """KIT_ALLOWS: a Battle Mage its chosen weapon spec's weapons (weapon specialization's bit
        clear or set alike) and light armour, whatever a preserver's lists and restrictions (kits.allows); nothing in
        the off hand all the same."""
        from dsloader import kits
        hdr = TSR * 16 + load_image().find(HDR_SIG)
        old = game.RULES_IN_FORCE
        try:
            self.mu.mem_write(hdr + 270, struct.pack("<H", 1))
            for spec in (game.RULE_SPECIALIZE, 0):
                for restrict_rule in (game.RULE_RESTRICT, 0):
                    rules = spec | restrict_rule
                    game.RULES_IN_FORCE = rules | game.RULE_KITS | game.RULE_SPECIALIZE | game.RULE_RESTRICT  # (DSCLOG's always on)
                    for kit, chosen in ((2, 1), (2, 6), (2, 0), (1, 1)):
                        s = bytearray(test_restrict.sheet(11))
                        s[0x43], s[0x14] = kit, chosen
                        for t in test_restrict.TYPES:
                            for slot in (7, 14):
                                with self.subTest(rules=rules, kit=kit, chosen=chosen, type=t, slot=slot):
                                    self.assertEqual(self.can_use(bytes(s), t, rules=rules, slot=slot),
                                                     self.expected(s, t, off_hand=slot == 14))
            game.RULES_IN_FORCE = game.RULE_KITS | game.RULE_SPECIALIZE | game.RULE_RESTRICT
            mage = bytearray(test_restrict.sheet(11))
            mage[0x43], mage[0x14] = 2, 1  # (the long sword)
            leather = next(t for t in test_restrict.TYPES if restrict.is_armour(test_restrict.record(t))
                           and restrict.is_light(test_restrict.record(t)))
            self.assertTrue(restrict.usable(bytes(mage), 81, test_restrict.record(81)))
            self.assertTrue(restrict.usable(bytes(mage), leather, test_restrict.record(leather)))
            self.assertFalse(restrict.usable(bytes(mage), 22, test_restrict.record(22)))  # (an axe: not its own)
            self.assertNotEqual(self.can_use(bytes(mage), 81, rules=game.RULE_SPECIALIZE | game.RULE_RESTRICT), 0)
            self.assertEqual(self.can_use(bytes(mage), 81, rules=game.RULE_SPECIALIZE | game.RULE_RESTRICT, slot=14), 0)
            self.assertEqual(sorted(kits.BATTLE_MAGE_KINDS), [0, 1, 2, 3, 4, 5, 7])
        finally:
            game.RULES_IN_FORCE = old

    def test_battle_dancer(self):
        """KIT_ALLOWS: a Battle Dancer (an elf cleric/fighter) long swords and bows whatever its
        cleric's sphere (an air cleric's no long sword, a fire cleric's no bow, without the kit)."""
        from dsloader import kitpages
        hdr = TSR * 16 + load_image().find(HDR_SIG)
        old = game.RULES_IN_FORCE
        try:
            self.mu.mem_write(hdr + 270, struct.pack("<H", 1))
            rules = game.RULE_SPECIALIZE | game.RULE_RESTRICT
            game.RULES_IN_FORCE = rules | game.RULE_KITS
            for cleric in (1, 2, 3, 4):
                for kit in (1, 0):
                    s = bytearray(test_restrict.sheet(cleric, 9, race=kitpages.ELF))
                    s[0x43] = kit
                    for t in test_restrict.TYPES:
                        for slot in (7, 14):
                            with self.subTest(cleric=cleric, kit=kit, type=t, slot=slot):
                                self.assertEqual(self.can_use(bytes(s), t, rules=rules, slot=slot),
                                                 self.expected(s, t, off_hand=slot == 14))
                    if kit:
                        for t in (1, 45, 81):  # (the bow, the obsidian and bone long swords)
                            with self.subTest(cleric=cleric, type=t):
                                self.assertNotEqual(self.can_use(bytes(s), t, rules=rules), 0)
                        self.assertEqual(self.can_use(bytes(s), 18, rules=rules), 0)  # (a club: not a dancer's)
            no_kit = [self.can_use(test_restrict.sheet(c, 9, race=kitpages.ELF), t, rules=rules)
                      for c in (1, 2, 3, 4) for t in (1, 45, 81)]
            self.assertIn(0, no_kit)  # (some sphere forbids one of them without the kit)
        finally:
            game.RULES_IN_FORCE = old

    def test_no_shield_kits(self):
        """KIT_FORBIDS: a Shadowblade (a half-elf fighter/thief) and a Ghetto Fighter (a dwarf
        fighter/thief) and a Rescuer (a half-elf cleric/ranger) no shield, as kits.forbids; the
        same classes with no kit, or a Military Scout, as the game has them."""
        from dsloader import kitpages
        hdr = TSR * 16 + load_image().find(HDR_SIG)
        old = game.RULES_IN_FORCE
        try:
            self.mu.mem_write(hdr + 270, struct.pack("<H", 1))
            rules = game.RULE_RESTRICT
            game.RULES_IN_FORCE = rules | game.RULE_KITS
            for race, kit, shield in ((kitpages.HALF_ELF, 1, False), (kitpages.DWARF, 1, False),
                                      (kitpages.HALF_ELF, 2, True), (kitpages.DWARF, 0, True)):
                s = bytearray(test_restrict.sheet(9, 17, race=race))
                s[0x24:0x26] = bytes((3, 3))
                s[0x43] = kit
                for t in test_restrict.TYPES:
                    with self.subTest(race=race, kit=kit, type=t):
                        self.assertEqual(self.can_use(bytes(s), t, rules=rules), self.expected(s, t))
                with self.subTest(race=race, kit=kit):
                    self.assertEqual(self.can_use(bytes(s), 4, rules=rules) != 0, shield)  # (a leather shield)
            for kit, shield in ((1, False), (0, True)):  # (a Rescuer: a half-elf cleric/ranger)
                s = bytearray(test_restrict.sheet(4, 16, race=kitpages.HALF_ELF))
                s[0x24:0x26] = bytes((3, 3))
                s[0x43] = kit
                for t in test_restrict.TYPES:
                    with self.subTest(rescuer=kit, type=t):
                        self.assertEqual(self.can_use(bytes(s), t, rules=rules), self.expected(s, t))
                with self.subTest(rescuer=kit):
                    self.assertEqual(self.can_use(bytes(s), 4, rules=rules) != 0, shield)
        finally:
            game.RULES_IN_FORCE = old
            self.mu.mem_write(hdr + 270, struct.pack("<H", 0))

    def test_elementalist(self):
        """An Elementalist's second sphere's weapons as well as its own sphere's (CLASS_FORBIDS's
        EL_SECOND; restrict.elementalist_sphere)."""
        hdr = TSR * 16 + load_image().find(HDR_SIG)
        old = game.RULES_IN_FORCE
        try:
            self.mu.mem_write(hdr + 270, struct.pack("<H", 1))
            game.RULES_IN_FORCE = game.RULE_RESTRICT | game.RULE_KITS
            for cls in (1, 2, 3, 4):
                for kit, second in ((1, 0), (1, 1), (1, 2), (1, 3), (1, None), (2, 1)):
                    s = bytearray(test_restrict.sheet(cls))
                    s[0x43], s[0x45] = kit, 0 if second is None else second + 1
                    for t in test_restrict.TYPES:
                        with self.subTest(cls=cls, kit=kit, second=second, type=t):
                            self.assertEqual(self.can_use(bytes(s), t, rules=game.RULE_RESTRICT), self.expected(s, t))
            fire = bytearray(test_restrict.sheet(1))  # (an air cleric: the bone long sword with water)
            fire[0x43], fire[0x45] = 1, 4
            self.assertTrue(restrict.allowed(bytes(fire), 81, test_restrict.record(81)))
            fire[0x45] = 0
            self.assertFalse(restrict.allowed(bytes(fire), 81, test_restrict.record(81)))
        finally:
            game.RULES_IN_FORCE = old
            self.mu.mem_write(hdr + 270, struct.pack("<H", 0))

    def test_kits(self):
        """KIT_FORBIDS in PROBE_CAN_USE as restrict.kit_forbids (kits.forbids): the Twin-blade,
        Brute, Stalker, Grove Warden (of each sphere) and Lifebinder, a half-giant or not, the rule for half-giants'
        hands on or off, for every item type of tests/test_restrict.py."""
        hdr = TSR * 16 + load_image().find(HDR_SIG)
        old = game.RULES_IN_FORCE
        try:
            for half_rule in (game.RULE_HALF_GIANT, 0):
                rules = game.RULE_RESTRICT | half_rule
                game.RULES_IN_FORCE = rules | game.RULE_KITS
                self.mu.mem_write(hdr + 270, struct.pack("<H", 1))
                for cls, kit in ((10, 2), (10, 3), (13, 1), (5, 1), (5, 2), (17, 3), (9, 3),
                                 (13, 3), (14, 3), (15, 3), (16, 3), (13, 2), (6, 1), (7, 1), (8, 1)):
                    for race in (2, game.RACE_HALF_GIANT):
                        s = bytearray(test_restrict.sheet(cls, race=race))
                        s[0x43] = kit
                        for t in test_restrict.TYPES:
                            with self.subTest(half_rule=half_rule, cls=cls, kit=kit, race=race, type=t):
                                self.assertEqual(self.can_use(bytes(s), t, rules=rules), self.expected(s, t))
            # a Battle Dancer (an elf cleric/fighter): the long sword and the bow
            dancer = bytearray(test_restrict.sheet(1, 9, race=3))
            dancer[0x43] = 1
            for t in test_restrict.TYPES:
                with self.subTest(dancer=True, type=t):
                    self.assertEqual(self.can_use(bytes(dancer), t, rules=rules), self.expected(dancer, t))
            # the off hand: a Healer no weapon, a Battle Mage nothing (the right hand as before)
            for cls, kit in ((1, 2), (11, 2), (1, 0), (11, 1)):
                s = bytearray(test_restrict.sheet(cls))
                s[0x43] = kit
                for t in test_restrict.TYPES:
                    for slot in (7, 14):
                        with self.subTest(cls=cls, kit=kit, type=t, slot=slot):
                            self.assertEqual(self.can_use(bytes(s), t, rules=rules, slot=slot),
                                             self.expected(s, t, off_hand=slot == 14))
            # a weapon of a kind it specialized in: no kit's limit on it, but the off hand's
            for cls, kit, kind in ((17, 3, "long sword"), (5, 2, "axe"), (10, 3, "axe"), (1, 2, "long sword"),
                                   (9, 3, "bow")):
                s = bytearray(test_restrict.sheet(cls))
                s[0x43], s[0x14] = kit, specialize.KINDS.index(kind) + 1
                for t in test_restrict.TYPES:
                    for slot in (7, 14):
                        with self.subTest(cls=cls, kit=kit, kind=kind, type=t, slot=slot):
                            self.assertEqual(self.can_use(bytes(s), t, rules=rules, slot=slot),
                                             self.expected(s, t, off_hand=slot == 14))
            # a human Lifebinder (druid 2) turned fighter (7, a long sword spec), now a thief: the
            # long sword the kit's to forbid while the fighter class sleeps, its own once passed
            for thief in (6, 7, 8):
                s = bytearray(test_restrict.sheet(17, 9, 5, race=game.HUMAN))
                s[0x24:0x27], s[0x43], s[0x14] = bytes((thief, 7, 2)), 2, 1
                game.RULES_IN_FORCE = rules | game.RULE_KITS
                self.assertEqual(restrict.specs_awake(bytes(s)), thief > 7)
                self.assertEqual(restrict.kit_forbids(bytes(s), 45, test_restrict.record(45)), thief <= 7)
                for t in test_restrict.TYPES:
                    with self.subTest(thief=thief, type=t):
                        self.assertEqual(self.can_use(bytes(s), t, rules=rules), self.expected(s, t))
            game.RULES_IN_FORCE = game.RULE_KITS
            shinobi = bytearray(test_restrict.sheet(17))
            shinobi[0x43], shinobi[0x14] = 3, 1  # (a long sword spec: a thief turned ... back again)
            self.assertFalse(restrict.kit_forbids(bytes(shinobi), 45, test_restrict.record(45)))
            self.assertTrue(restrict.kit_forbids(bytes(shinobi), 45, test_restrict.record(45), spec=True))
            self.assertTrue(restrict.kit_forbids(bytes(shinobi), 22, test_restrict.record(22)))  # (an axe: not chosen)
            healer, mage = bytearray(test_restrict.sheet(1)), bytearray(test_restrict.sheet(11))
            healer[0x43], mage[0x43] = 2, 2
            self.assertTrue(restrict.kit_forbids(bytes(healer), 22, test_restrict.record(22), off_hand=True))
            self.assertFalse(restrict.kit_forbids(bytes(healer), 22, test_restrict.record(22)))
            self.assertFalse(restrict.kit_forbids(bytes(healer), 4, test_restrict.record(4), off_hand=True))  # (a shield)
            self.assertTrue(restrict.kit_forbids(bytes(mage), 4, test_restrict.record(4), off_hand=True))
            brute = bytearray(test_restrict.sheet(10))
            brute[0x43] = 3
            self.assertFalse(restrict.kit_forbids(bytes(brute), 1, test_restrict.record(1)))  # (a bow, to use ...)
            self.assertTrue(restrict.kit_forbids(bytes(brute), 1, test_restrict.record(1), spec=True))  # (... not as a spec)
            self.assertTrue(restrict.kit_forbids(bytes(brute), 22, test_restrict.record(22)))  # (an axe: one hand)
            self.assertFalse(restrict.kit_forbids(bytes(brute), 3, test_restrict.record(3)))  # (a quarterstaff)
            shinobi = bytearray(test_restrict.sheet(17))
            shinobi[0x43] = 3
            self.assertEqual([t for t in (17, 1, 3, 0, 6, 90, 22, 45, 4, 57, 48)
                              if not restrict.kit_forbids(bytes(shinobi), t, test_restrict.record(t))],
                             [17, 1, 3, 0, 6, 90, 48])  # (dagger, bow, quarterstaff, staff sling, leather, silk, chatkcha)
            # light armour only (KIT_LIGHT): an Assassin, a Poisoner (halfling fighter/thief), a
            # Shadowblade and Spellarcher (half-elf); an Assassin asleep (a human thief, now a fighter
            # of a level not past it) may wear it, its limit asleep too (since 2.18), and once awake
            # (the fighter's level past it) not; the same thief with no kit may
            game.RULES_IN_FORCE = game.RULE_RESTRICT | game.RULE_KITS
            for classes, race, kit, levels, light in (((17,), 2, 2, (1,), True), ((9, 17), 6, 1, (1, 1), True),
                                                      ((9, 17), 4, 1, (1, 1), True), ((9, 11), 4, 1, (1, 1), True),
                                                      ((9, 17), game.HUMAN, 2, (2, 5), False),
                                                      ((9, 17), game.HUMAN, 2, (6, 5), True),
                                                      ((9, 17), game.HUMAN, 0, (2, 5), False)):
                s = bytearray(test_restrict.sheet(*classes, race=race))
                s[0x43] = kit
                s[0x24:0x24 + len(levels)] = bytes(levels)
                self.assertEqual(restrict.kit_forbids(bytes(s), 57, test_restrict.record(57)), light)
                for t in test_restrict.TYPES:
                    with self.subTest(classes=classes, race=race, kit=kit, type=t):
                        self.assertEqual(self.can_use(bytes(s), t, rules=game.RULE_RESTRICT), self.expected(s, t))
        finally:
            game.RULES_IN_FORCE = old
            self.mu.mem_write(hdr + 270, struct.pack("<H", 0))

    def test_off_as_the_game(self):
        psi = test_restrict.sheet(12)
        self.assertEqual(self.can_use(psi, 57, rules=0), 0x100 & 0x126F)
        self.assertEqual(self.can_use(test_restrict.sheet(11), 57, rules=0), 0)

    def test_every_pairing(self):
        sheet, classes = test_restrict.sheet, range(18)
        for race in (game.HUMAN, 2):
            for a in range(1, 18):
                for b in classes:
                    s = sheet(a, b, race=race) if b else sheet(a, race=race)
                    for t in test_restrict.TYPES:
                        with self.subTest(race=race, classes=(a, b), type=t):
                            mask = test_restrict.TYPES[t][3] & int.from_bytes(s[0x12:0x14], "little")
                            expected = mask if mask and restrict.allowed(s, t, test_restrict.record(t)) else 0
                            self.assertEqual(self.can_use(s, t), expected)



@unittest.skipIf(Uc is None, "unicorn is not installed")
class NoCastTests(unittest.TestCase):
    """PROBE_NO_CAST: 1, no preserver spells, for a multiclass preserver in armour (restrict.no_spells); 2, no
    spell at all, for the game's own reasons."""
    SHEETS, CREATURES, ITEMS, TYPES_SEG = 0x8000, 0x8400, 0x8800, 0x9000
    THINGS_SEG = GAME_DS + 0x3972 - 0x4356
    RULES = 170
    WHO = 1

    def setUp(self):
        image = load_image()
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        at = image.find(bytes.fromhex("5589e5508b4606"), image.find(bytes.fromhex("26234712")))
        self.assertGreater(at, 0)
        mu.mem_write(VEC_NO_CAST * 4, struct.pack("<HH", at, TSR))
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        for ptr, seg in ((0x1661, self.SHEETS), (0x1665, self.CREATURES), (0x165D, self.ITEMS), (0x1669, self.TYPES_SEG)):
            mu.mem_write(GAME_DS * 16 + ptr, struct.pack("<HH", 0, seg))
        for t in test_restrict.TYPES:
            mu.mem_write(self.TYPES_SEG * 16 + t * 0x14, test_restrict.record(t))
        mu.mem_write(CALLER * 16 + 0x600, bytes((0xCD, VEC_NO_CAST, 0x90)))

    def no_cast(self, sheet, worn, ax=0, rules=8192):
        """AX after the probe, the character wearing (type, slot) pairs: list +8 one thing, the
        items chained, and list +0Ah empty."""
        mu = self.mu
        mu.mem_write(TSR * 16 + load_image().find(HDR_SIG) + self.RULES, struct.pack("<H", rules))
        mu.mem_write(self.SHEETS * 16 + self.WHO * 0x47, sheet)
        rec = bytearray(0x3A)
        rec[8:14] = struct.pack("<HHH", 4 if worn else 0x270F, 0x270F, 0x270F)
        mu.mem_write(self.CREATURES * 16 + self.WHO * 0x3A, bytes(rec))
        mu.mem_write(self.THINGS_SEG * 16 + 0xC36 + 4 * 3, struct.pack("<Bh", 1, 10))
        for n, (t, slot) in enumerate(worn):
            item = bytearray(0x15)
            item[4:6] = struct.pack("<H", 10 + n + 1 if n + 1 < len(worn) else 0x270F)
            item[0x0A:0x0C] = struct.pack("<H", t)
            item[0x11] = slot
            mu.mem_write(self.ITEMS * 16 + (10 + n) * 0x15, bytes(item))
        mu.mem_write(SS * 16 + 0x7F8, struct.pack("<HH", self.WHO, 0))
        mu.mem_write(SS * 16 + BP + 6, struct.pack("<H", self.WHO))  # (the test's own argument)
        for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x7F8, ebp=BP, eflags=IF | 2, eax=ax,
                                ebx=0x2222, ecx=0x3333, edx=0x4444, esi=0x5555, edi=0x7777, es=0x6666).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)  # (DX the test's own by now: the character on the stack)
        mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + 0x603)
        self.assertEqual([mu.reg_read(getattr(r, "UC_X86_REG_" + x)) for x in ("SP", "BP", "BX", "CX", "DX", "SI", "DI", "ES", "DS")],
                         [0x7FC, BP, 0x2222, 0x3333, 0x4444, 0x5555, 0x7777, 0x6666, GAME_DS])
        return mu.reg_read(r.UC_X86_REG_AX)

    def test_preserver_in_armour(self):
        sheet = test_restrict.sheet
        chest, head, hand, cloak = 9, 7, 3, 12
        self.assertEqual(self.no_cast(sheet(9, 11), [(65, cloak), (5, head)]), 1)
        self.assertEqual(self.no_cast(sheet(11, 17), [(6, chest)]), 1)
        self.assertEqual(self.no_cast(sheet(9, 11), [(4, hand), (65, cloak)]), 0)  # a shield
        self.assertEqual(self.no_cast(sheet(9, 11), [(6, 20)]), 0)  # (carried, not worn)
        self.assertEqual(self.no_cast(sheet(9, 11), []), 0)
        self.assertEqual(self.no_cast(sheet(11), [(6, chest)]), 0)
        self.assertEqual(self.no_cast(sheet(11, 9, race=game.HUMAN), [(6, chest)]), 1)  # (a fighter once)
        self.assertEqual(self.no_cast(sheet(9, 11, race=game.HUMAN), [(6, chest)]), 1)  # (a preserver once)
        self.assertEqual(self.no_cast(sheet(11, 1, race=game.HUMAN), [(6, chest)]), 1)  # (a cleric once)
        self.assertEqual(self.no_cast(sheet(1, 11, race=game.HUMAN), [(6, chest)]), 1)  # (a cleric now)
        self.assertEqual(self.no_cast(sheet(1, 11, race=game.HUMAN), [(4, hand)]), 0)
        self.assertEqual(self.no_cast(sheet(1, 9, race=game.HUMAN), [(6, chest)]), 0)  # (no preserver)
        self.assertEqual(self.no_cast(sheet(17, 9, 11, race=game.HUMAN), [(6, chest)]), 1)  # (two changes)
        self.assertEqual(self.no_cast(sheet(11, race=game.HUMAN), [(6, chest)]), 0)
        self.assertEqual(self.no_cast(sheet(9, 11), [(6, chest)], rules=0), 1)  # (the rule always on: its bit clear too)
        self.assertEqual(self.no_cast(sheet(9, 17), [(6, chest)], ax=1), 2)  # (the game's own reasons)
        self.assertEqual(self.no_cast(sheet(1, 11), [(6, chest)], ax=1), 2)



@unittest.skipIf(Uc is None, "unicorn is not installed")
class MultiHpTests(unittest.TestCase):
    """PROBE_MC_CON and PROBE_MC_UNCON (CON_SHARE) against game.con_share: Demihuman Deities' CON
    hit points, each die with CON's bonus, a warrior's on every die if a class is a warrior's."""
    SHEETS, CREATURES = 0x8000, 0x8800
    RULES = 170
    GROUPS = {9: 1, 11: 2, 17: 3, 7: 0}  # fighter, preserver, thief, druid
    LAST_DIE = {0: 9, 1: 9, 2: 10, 3: 10}
    CON_BONUS = {3: -2, 5: -1, 9: 0, 15: 1, 16: 2, 17: 3, 18: 4, 19: 5, 20: 5}

    def setUp(self):
        image = load_image()
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        con = image.find(bytes.fromhex("01c7cf"))  # PROBE_MC_CON: call con_share, add di,ax, iret
        uncon = image.find(bytes.fromhex("29c2cf"), con)
        self.assertGreater(con, 0)
        self.assertGreater(uncon, 0)
        mu.mem_write(VEC_MC_CON * 4, struct.pack("<HH", con - 3, TSR))
        mu.mem_write(VEC_MC_UNCON * 4, struct.pack("<HH", uncon - 3, TSR))
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        mu.mem_write(GAME_DS * 16 + 0x1661, struct.pack("<HH", 0, self.SHEETS))
        mu.mem_write(GAME_DS * 16 + 0x1665, struct.pack("<HH", 0, self.CREATURES))
        table = (GAME_DS - (0x4356 - game.LEVEL_HP_SEG)) * 16
        for group, last in self.LAST_DIE.items():
            mu.mem_write(table + group * 4 + 1, bytes([last]))
        for cls, group in self.GROUPS.items():
            mu.mem_write(table + 0x10 + cls, bytes([group]))
        for con, bonus in self.CON_BONUS.items():
            mu.mem_write(table + game.LEVEL_HP_CON_BONUS + con, struct.pack("b", bonus))

    def run_probe(self, vector, sheet, con, rules, **regs):
        mu = self.mu
        mu.mem_write(TSR * 16 + load_image().find(HDR_SIG) + self.RULES, struct.pack("<H", rules))
        mu.mem_write(self.SHEETS * 16 + 2 * 0x47, sheet)
        mu.mem_write(self.CREATURES * 16 + 2 * 0x3A + 0x24, bytes([con]))
        mu.mem_write(CALLER * 16 + 0x600, bytes((0xCD, vector)))
        values = dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x7FC, ebp=BP, eflags=IF | 2, eax=0x1111, ebx=0x2222,
                      ecx=0x3333, edx=0x4444, esi=2, edi=0x7777, es=0x5555)
        values.update(regs)
        for name, value in values.items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + 0x602)
        return {x: mu.reg_read(getattr(r, "UC_X86_REG_" + x.upper())) for x in
                ("sp", "ax", "bx", "cx", "dx", "si", "di", "bp", "es", "fs")}

    def sheets(self):
        sheet = test_restrict.sheet
        out = []
        for classes, levels, before, race in (((9,), (9,), (9,), 2), ((9, 11), (9, 10), (9, 10), 2),
                                              ((9, 11, 17), (9, 10, 10), (9, 10, 10), 2),
                                              ((9, 11, 17), (1, 1, 1), (1, 1, 1), 2),
                                              ((11, 17), (5, 6), (5, 6), 2), ((7, 11), (8, 7), (9, 8), 2),
                                              ((11, 9), (6, 3), (6, 3), game.HUMAN)):
            for base in (3, 47, 123, 250):
                s = bytearray(sheet(*classes, race=race))
                s[game.SHEET_LEVELS:game.SHEET_LEVELS + len(levels)] = bytes(levels)
                s[game.SHEET_LEVELS_BEFORE:game.SHEET_LEVELS_BEFORE + len(before)] = bytes(before)
                struct.pack_into("<h", s, game.SHEET_HP_BASE, base)
                out.append(bytes(s))
        return out

    def test_con(self):
        for s in self.sheets():
            for con, bonus in self.CON_BONUS.items():
                for rules in (0, 16384):
                    with self.subTest(sheet=list(s[0x21:0x24]), levels=list(s[0x24:0x27]),
                                      base=s[game.SHEET_HP_BASE], con=con, rules=rules):
                        game_own = 7  # (the game's own, which one class keeps)
                        share = game.con_share(s, bonus, self.GROUPS, self.LAST_DIE)  # (the bit clear or set)
                        share = game_own if share is None else share
                        out = self.run_probe(VEC_MC_CON, s, con, rules, eax=game_own, edi=50)
                        self.assertEqual(out["di"], (50 + share) & 0xFFFF)
                        self.assertEqual((out["sp"], out["bx"], out["cx"], out["dx"], out["si"], out["bp"], out["es"]),
                                         (0x7FC, 0x2222, 0x3333, 0x4444, 2, BP, 0x5555))
                        out = self.run_probe(VEC_MC_UNCON, s, con, rules, eax=game_own, edx=80)
                        self.assertEqual(out["dx"], (80 - share) & 0xFFFF)

    def test_book_example(self):
        """Daaki: fighter 9 / preserver 10 / thief 10, CON 18 (+4), a total of 123: (123 + 4 x 29) / 3
        = 79, less 123 / 3 = 41: 38 (the old rule gave 12); a preserver/thief at CON 18 gets +2 a die."""
        s = bytearray(test_restrict.sheet(9, 11, 17))
        s[0x24:0x27] = s[0x3F:0x42] = bytes((9, 10, 10))
        struct.pack_into("<h", s, game.SHEET_HP_BASE, 123)
        self.assertEqual(game.con_share(bytes(s), 4, self.GROUPS, self.LAST_DIE), 38)
        s = bytearray(test_restrict.sheet(11, 17))
        s[0x24:0x26] = s[0x3F:0x41] = bytes((10, 10))
        struct.pack_into("<h", s, game.SHEET_HP_BASE, 60)
        self.assertEqual(game.con_share(bytes(s), 4, self.GROUPS, self.LAST_DIE), (60 + 40) // 2 - 30)


@unittest.skipIf(Uc is None, "unicorn is not installed")
class KindsAllowedTests(unittest.TestCase):
    """DSCLOG's KINDS_ALLOWED against restrict.allowed_kinds, on the game's weapon types (their
    flags, material and classes, as DSUN's IT1R has them): a kind open if any of its types is
    usable, so a fire or earth cleric's long sword (obsidian or metal) and mace (obsidian)."""
    # type: (flags, material byte, classes)
    WEAPONS = {45: (1, 3, 0x167E), 63: (1, 4, 0x1672), 81: (1, 1, 0x1678), 47: (1, 4, 0x1672),
               41: (1, 1, 0x1672), 50: (1, 1, 0x1772), 85: (1, 3, 0x1676), 97: (1, 1, 0x1FF2),
               98: (1, 3, 0x1776), 17: (1, 3, 0x1FF6), 33: (1, 2, 0x1FF2), 84: (0x11, 4, 0x1FF2),
               94: (1, 3, 0x1FF2), 20: (1, 1, 0x167A), 46: (1, 3, 0x167E), 18: (1, 0, 0x177A),
               22: (1, 4, 0x177A), 2: (1, 0x40, 0x166C), 112: (1, 2, 0x177A), 3: (1, 0, 0x1EFA),
               80: (1, 0, 0x1EFA), 19: (1, 1, 0x167A), 111: (1, 1, 0x167A), 44: (1, 1, 0x177B),
               21: (1, 1, 0x167B), 48: (0x12, 3, 0x1F77), 1: (0x0A, 0, 0x177B), 69: (0x0A, 0, 0x177B),
               64: (2, 5, 0x1EF9), 0: (2, 5, 0x1EF1), game.SHORT_SWORD_TYPE: (1, 4, 0x1672),
               game.BONE_SHORT_SWORD_TYPE: (1, 1, 0x1778), game.BONE_AXE_TYPE: (1, 1, 0x1778),
               game.OBSIDIAN_SHORT_SWORD_TYPE: (1, 3, 0x177E), game.OBSIDIAN_AXE_TYPE: (1, 3, 0x177E),
               game.METAL_SHORT_SWORD_TYPE: (1, 4, 0x1672), game.METAL_DAGGER_TYPE: (1, 4, 0x1FF2),
               game.METAL_MACE_TYPE: (1, 4, 0x1672), game.METAL_GREAT_AXE_TYPE: (1, 4, 0x1662),
               game.METAL_PICK_TYPE: (1, 4, 0x1772), game.METAL_POLEARM_TYPE: (1, 4, 0x1672),
               game.AIR_DAGGER_TYPE: (1, 4, 0x1FF3), game.BONE_GREAT_AXE_TYPE: (1, 1, 0x1668),
               game.OBSIDIAN_GREAT_AXE_TYPE: (1, 3, 0x166E), game.BONE_DAGGER_TYPE: (1, 1, 0x1FFA),
               game.METAL_CAHULAKS_TYPE: (1, 4, 0x167B), game.OBSIDIAN_CAHULAKS_TYPE: (1, 3, 0x167F),
               # (Wake of the Ravager's kinds, npcitems.TYPES' 34th to 42nd, three metal: the double spear and trikal gladiators')
               game.TWOHAND_SWORD_TYPE: (1, 3, 0x166E), game.LOTULIS_TYPE: (1, 2, 0x167A),
               game.DOUBLE_SPEAR_TYPE: (1, 0x80, 0x1040), game.TRIKAL_TYPE: (1, 0x80, 0x1040),
               game.JAVELIN_TYPE: (0x12, 0x83, 0x127F), game.DARTS_TYPE: (0x12, 0x80, 0x1FFB),
               game.METAL_TWOHAND_SWORD_TYPE: (1, 4, 0x166E), game.METAL_LOTULIS_TYPE: (1, 4, 0x167A),
               game.METAL_JAVELIN_TYPE: (0x12, 4, 0x127F)}
    TYPES = 0x8000  # (segment)

    def record(self, t):
        rec = bytearray(game.ITEM_TYPE_SIZE)
        if t in self.WEAPONS:
            flags, material, classes = self.WEAPONS[t]
            rec[0], rec[8] = flags, material
            rec[0x10:0x12] = classes.to_bytes(2, "little")
        return bytes(rec)

    def test_as_the_python(self):
        image = load_image()
        import re
        start = re.search(rb"\x51\x52\x56\x66\x57\xe8..\x16", image, re.S).start()  # (KINDS_ALLOWED: its kit first)
        self.assertGreater(start, 0)
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        mu.mem_write(TSR * 16 + 0xFFF0, bytes((0xF4,)))  # (hlt: where KINDS_ALLOWED returns)
        mu.mem_write(GAME_DS * 16 + 0x1669, struct.pack("<HH", 0, self.TYPES))
        mu.mem_write(self.TYPES * 16, b"".join(self.record(t) for t in range(game.DARTS_TYPE + 1)))  # (KIND_TYPES: the game's and the Loader's)
        sheet = test_restrict.sheet
        combos = [(9,), (13,), (10,), (11,), (12,), (17,), (9, 12), (9, 17), (9, 11), (13, 5), (13, 12)]
        for c in range(1, 5):
            combos += [(c,), (9, c), (12 + c, c)]
        for classes in combos:
            s = sheet(*classes)
            with self.subTest(classes=classes):
                mu.mem_write(SS * 16 + 0x500, s)
                mu.mem_write(SS * 16 + 0x7FC, struct.pack("<H", 0xFFF0))
                for name, value in dict(cs=TSR, ds=GAME_DS, es=SS, ebx=0x500, ss=SS, esp=0x7FC).items():
                    mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                mu.emu_start(TSR * 16 + start, TSR * 16 + 0xFFF0)
                got = mu.reg_read(r.UC_X86_REG_EAX)
                want = restrict.allowed_kinds(s, self.record)
                self.assertEqual([k for k in range(len(specialize.KINDS)) if got >> k & 1], want)
        old, hdr = game.RULES_IN_FORCE, TSR * 16 + image.find(HDR_SIG)
        try:  # the kits that limit weapons: a Brute's two-handed melee kinds (no missile spec), a Lifebinder's blunt
            game.RULES_IN_FORCE = game.RULE_KITS
            mu.mem_write(hdr + 270, struct.pack("<H", 1))
            for classes, kit in (((10,), 3), ((10,), 2), ((5,), 2), ((17,), 3), ((5,), 1), ((11,), 2), ((11,), 1),
                                 ((13,), 3), ((14,), 3), ((15,), 3), ((16,), 3), ((13,), 2), ((1,), 1), ((3,), 1),
                                 ((1,), 3), ((12,), 2), ((9,), 1), ((9,), 2), ((17,), 1)):
                s = bytearray(sheet(*classes))
                s[0x43] = kit
                with self.subTest(classes=classes, kit=kit):
                    mu.mem_write(SS * 16 + 0x500, bytes(s))
                    mu.mem_write(SS * 16 + 0x7FC, struct.pack("<H", 0xFFF0))
                    for name, value in dict(cs=TSR, ds=GAME_DS, es=SS, ebx=0x500, ss=SS, esp=0x7FC).items():
                        mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                    mu.emu_start(TSR * 16 + start, TSR * 16 + 0xFFF0)
                    got = mu.reg_read(r.UC_X86_REG_EAX)
                    self.assertEqual([k for k in range(len(specialize.KINDS)) if got >> k & 1], restrict.allowed_kinds(bytes(s), self.record))
            from dsloader import kits
            # a Seeker: the bow offered where its sphere allows one (no ranger's expertise with it), never
            # for fire; every kind offered one it can use (restrict.kit_forbids passes it); another
            # ranger never offered the bow
            for cls in (13, 14, 15, 16):
                s = bytearray(sheet(cls))
                s[0x43] = 3
                offered = restrict.allowed_kinds(bytes(s), self.record)
                self.assertEqual(kits.BOW in offered, cls != 15, cls)
                for kind in offered:
                    self.assertTrue(any(restrict.usable(bytes(s), t, self.record(t))
                                        and not restrict.kit_forbids(bytes(s), t, self.record(t), spec=True)
                                        for t in specialize._TYPES[specialize.KINDS[kind]]), (cls, kind))
                s[0x43] = 2
                self.assertNotIn(kits.BOW, restrict.allowed_kinds(bytes(s), self.record))
            from dsloader import kits
            myrmidon, fighter = bytearray(sheet(9)), bytearray(sheet(9))
            myrmidon[0x43] = 1  # (a Myrmidon: as a fighter, the bow too, but the polearm, its second given it)
            self.assertEqual(set(restrict.allowed_kinds(bytes(fighter), self.record))
                             - set(restrict.allowed_kinds(bytes(myrmidon), self.record)), {kits.POLEARM})
            self.assertIn(kits.BOW, restrict.allowed_kinds(bytes(fighter), self.record))
            self.assertEqual(restrict.allowed_kinds(bytes(bytearray(sheet(17)) [:0x43] + b"\x01" + bytes(sheet(17))[0x44:]),
                                                    self.record), sorted(kits.SWASHBUCKLER_KINDS))
            for classes, kit in (((1,), 3), ((12,), 2)):  # a Crusader's, a Mind Warrior's: melee kinds only
                s = bytearray(sheet(*classes))
                s[0x43] = kit
                war = restrict.allowed_kinds(bytes(s), self.record)
                s[0x43] = 1
                self.assertTrue(war and set(war) <= kits.MELEE_KINDS)
                self.assertGreater(set(restrict.allowed_kinds(bytes(s), self.record)) - kits.MELEE_KINDS, set())
            chatkcha = specialize.KINDS.index("chatkcha")
            for race in (8, 1):  # a thri-kreen Mind Warrior: the chatkcha as well; another race's not
                s = bytearray(sheet(12))
                s[0x18], s[0x43] = race, 2
                with self.subTest(mind_warrior_race=race):
                    mu.mem_write(SS * 16 + 0x500, bytes(s))
                    mu.mem_write(SS * 16 + 0x7FC, struct.pack("<H", 0xFFF0))
                    for name, value in dict(cs=TSR, ds=GAME_DS, es=SS, ebx=0x500, ss=SS, esp=0x7FC).items():
                        mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                    mu.emu_start(TSR * 16 + start, TSR * 16 + 0xFFF0)
                    got = mu.reg_read(r.UC_X86_REG_EAX)
                    want = restrict.allowed_kinds(bytes(s), self.record)
                    self.assertEqual([k for k in range(len(specialize.KINDS)) if got >> k & 1], want)
                    self.assertEqual(chatkcha in want, race == 8)
                    self.assertTrue(set(want) - {chatkcha} <= kits.MELEE_KINDS)
            s = bytearray(sheet(9, 11))  # a half-elf fighter/preserver Spellarcher: the bow only
            s[0x18], s[0x43] = 4, 1
            mu.mem_write(SS * 16 + 0x500, bytes(s))
            mu.mem_write(SS * 16 + 0x7FC, struct.pack("<H", 0xFFF0))
            for name, value in dict(cs=TSR, ds=GAME_DS, es=SS, ebx=0x500, ss=SS, esp=0x7FC).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(TSR * 16 + start, TSR * 16 + 0xFFF0)
            self.assertEqual(mu.reg_read(r.UC_X86_REG_EAX), 1 << specialize.KINDS.index("bow"))
            self.assertEqual(restrict.allowed_kinds(bytes(s), self.record), [specialize.KINDS.index("bow")])
            s = bytearray(sheet(9, 17))  # a halfling fighter/thief Poisoner: the dagger and short sword
            s[0x18], s[0x43] = 6, 1
            mu.mem_write(SS * 16 + 0x500, bytes(s))
            mu.mem_write(SS * 16 + 0x7FC, struct.pack("<H", 0xFFF0))
            for name, value in dict(cs=TSR, ds=GAME_DS, es=SS, ebx=0x500, ss=SS, esp=0x7FC).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(TSR * 16 + start, TSR * 16 + 0xFFF0)
            poison = [specialize.KINDS.index("dagger"), specialize.KINDS.index("short sword")]
            self.assertEqual([k for k in range(len(specialize.KINDS)) if mu.reg_read(r.UC_X86_REG_EAX) >> k & 1], poison)
            self.assertEqual(restrict.allowed_kinds(bytes(s), self.record), poison)
            for cls in (1, 2, 3, 4):  # an elf cleric/fighter Battle Dancer: the long sword and bow, whatever its sphere
                s = bytearray(sheet(9, cls))
                s[0x18], s[0x43] = 3, 1
                with self.subTest(dancer=cls):
                    mu.mem_write(SS * 16 + 0x500, bytes(s))
                    mu.mem_write(SS * 16 + 0x7FC, struct.pack("<H", 0xFFF0))
                    for name, value in dict(cs=TSR, ds=GAME_DS, es=SS, ebx=0x500, ss=SS, esp=0x7FC).items():
                        mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                    mu.emu_start(TSR * 16 + start, TSR * 16 + 0xFFF0)
                    got = mu.reg_read(r.UC_X86_REG_EAX)
                    self.assertEqual([k for k in range(len(specialize.KINDS)) if got >> k & 1], restrict.allowed_kinds(bytes(s), self.record))
                    self.assertEqual(restrict.allowed_kinds(bytes(s), self.record), [0, specialize.KINDS.index("bow")])
            game.RULES_IN_FORCE = game.RULE_KITS | game.RULE_RESTRICT  # an Elementalist's second sphere's kinds too
            for cls, second in ((1, 3), (3, 3), (3, 0), (2, 2)):
                s = bytearray(sheet(cls))
                s[0x43], s[0x45] = 1, second + 1
                with self.subTest(cls=cls, second=second):
                    mu.mem_write(SS * 16 + 0x500, bytes(s))
                    mu.mem_write(SS * 16 + 0x7FC, struct.pack("<H", 0xFFF0))
                    for name, value in dict(cs=TSR, ds=GAME_DS, es=SS, ebx=0x500, ss=SS, esp=0x7FC).items():
                        mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                    mu.emu_start(TSR * 16 + start, TSR * 16 + 0xFFF0)
                    got = mu.reg_read(r.UC_X86_REG_EAX)
                    want = restrict.allowed_kinds(bytes(s), self.record)
                    self.assertEqual([k for k in range(len(specialize.KINDS)) if got >> k & 1], want)
                    s[0x45] = 0
                    self.assertLessEqual(set(restrict.allowed_kinds(bytes(s), self.record)), set(want))
        finally:
            game.RULES_IN_FORCE = old
            mu.mem_write(hdr + 270, struct.pack("<H", 0))
        ranger = restrict.allowed_kinds(sheet(13), self.record)  # (no bow: a ranger's expertise already)
        self.assertNotIn(specialize.KINDS.index("bow"), ranger)
        self.assertIn(specialize.KINDS.index("bow"), restrict.allowed_kinds(sheet(9), self.record))
        fire = restrict.allowed_kinds(sheet(9, 3), self.record)
        self.assertEqual([specialize.KINDS[k] for k in fire],
                         ["long sword", "dagger", "short sword", "mace", "axe", "great axe", "cahulaks", "chatkcha",
                          "two-handed sword", "javelin"])


@unittest.skipIf(Uc is None, "unicorn is not installed")
class XpNextTests(unittest.TestCase):
    """View Character's next-level XP (PROBE_XP_NEXT): for more than one class, the class (or
    classes) whose next level it is before the ")", by the game's own XP tables; for one, the
    game's ")" as before, and for a human (who dual-classes: the game counts the first class
    only). (The screen's copy of the sheet numbers classes 1-8: 3 fighter, 5 preserver, 6
    psionicist, 8 thief; its +18h is the race, 1 human, 3 elf.)"""
    SHEET, TABLE = 0x8000, 0x9000
    RULES = 170

    def setUp(self):
        image = load_image()
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        at = image.find(bytes.fromhex("50535152565706" "0fa8"))
        self.assertGreater(at, 18)
        mu.mem_write(VEC_XP_NEXT * 4, struct.pack("<HH", at - 15, TSR))  # (past the three pops)
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        mu.mem_write(CALLER * 16 + 0x602 - 0x8B, bytes((0xB8,)) + struct.pack("<H", self.TABLE))  # mov ax,seg
        mu.mem_write(SS * 16 + BP + 0x0A, struct.pack("<HH", 0, self.SHEET))
        for cls, level, xp in ((3, 4, 16000), (5, 4, 20000), (8, 5, 20000), (6, 4, 20000), (3, 9, 0), (3, 10, 0)):
            mu.mem_write(self.TABLE * 16 + cls * 40 + level * 2 + 0x27C, struct.pack("<H", xp // 100))

    def run_with(self, classes, levels, least, rules=0, race=3):
        mu = self.mu
        mu.mem_write(TSR * 16 + load_image().find(HDR_SIG) + self.RULES, struct.pack("<H", rules))
        sheet = bytearray(0x30)
        sheet[0x18] = race
        sheet[0x21:0x24], sheet[0x24:0x27] = bytes(classes), bytes(levels)
        mu.mem_write(self.SHEET * 16, bytes(sheet))
        mu.mem_write(SS * 16 + BP - 6, struct.pack("<I", least))
        mu.mem_write(SS * 16 + 0x7FC, struct.pack("<HH", GAME_DS, 0x50))  # pushed: DS, the length
        mu.mem_write(CALLER * 16 + 0x600, bytes((0xCD, VEC_XP_NEXT, 0x90)))
        for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x7FC, ebp=BP, eflags=IF | 2, eax=0x1111,
                                ebx=0x2222, ecx=0x3333, edx=0x4444, esi=0x5555, edi=0x6666, es=0x7777).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + 0x603)
        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_AX, r.UC_X86_REG_BX, r.UC_X86_REG_CX,
                                                   r.UC_X86_REG_DX, r.UC_X86_REG_SI, r.UC_X86_REG_DI, r.UC_X86_REG_BP,
                                                   r.UC_X86_REG_DS, r.UC_X86_REG_ES)],
                         [0x7FA, 0x1111, 0x2222, 0x3333, 0x4444, 0x5555, 0x6666, BP, GAME_DS, 0x7777])
        off, seg, length = struct.unpack("<HHH", mu.mem_read(SS * 16 + 0x7FA, 6))
        self.assertEqual(length, 0x50)
        if seg == GAME_DS:
            return off
        return bytes(mu.mem_read(seg * 16 + off, 12)).split(b"\0")[0].decode()

    def test_one_class_due(self):
        self.assertEqual(self.run_with((3, 5, 8), (4, 4, 5), 16000), " F)")  # (Xan)

    def test_two_due_at_once(self):
        self.assertEqual(self.run_with((3, 5, 8), (5, 4, 5), 20000), " Pr/T)")

    def test_cleric_and_psionicist(self):
        """(AD&D's tables, always on: a cleric's and a psionicist's 7th both 55,000.)"""
        self.assertEqual(self.run_with((1, 6, 0), (6, 6, 0), 55000), " C/Ps)")

    def test_one_class_as_the_game(self):
        """An elf fighter: one class, nothing to tell apart."""
        self.assertEqual(self.run_with((3, 0, 0), (4, 0, 0), 16000), 0x10F4)

    def test_human_as_the_game(self):
        """A dual-classed human: the game's own line, whatever the slots hold."""
        self.assertEqual(self.run_with((3, 8, 0), (4, 5, 0), 16000, race=1), 0x10F4)

    def test_at_the_cap(self):
        """A class at the level cap (9, or 10 with that rule) has no next level, so isn't named."""
        self.assertEqual(self.run_with((3, 5, 0), (9, 4, 0), 20000), " Pr)")
        self.assertEqual(self.run_with((3, 5, 0), (10, 4, 0), 20000, rules=128), " Pr)")


@unittest.skipIf(Uc is None, "unicorn is not installed")
class ItemSaveTests(unittest.TestCase):
    """The acid's and corroding touch's item checks (PROBE_ITEM_*): the number a d20 needs, the
    easier of the game's and AD&D's (RULE_ITEM_SAVES, always on), and each check recorded."""
    ITEMS, TYPES = 0xA000, 0xB000
    RULES = 170
    # item: (type, material, plus, power)
    GEAR = {4: (6, 5, 0, 0), 5: (57, 4, 0, 0), 6: (79, 5, 1, 89), 7: (81, 1, 0, 0), 8: (63, 4, 1, 0),
            9: (17, 3, 0, 0), 10: (90, 0x40, 2, 0)}

    def setUp(self):
        image = load_image()
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        self.hdr_off = struct.unpack_from("<H", image, 20)[0]
        self.ring = struct.unpack_from("<H", image, 16)[0]
        for vec, head in ((VEC_ITEM_WEAPON, "5650535157ba08002b56fe"), (VEC_ITEM_ARMOUR, "5650535157ba0a002b56fe"),
                          (VEC_ITEM_SKIP, "5589e5836606bf5dcf")):
            at = image.find(bytes.fromhex(head))
            self.assertGreater(at, 0, head)
            mu.mem_write(vec * 4, struct.pack("<HH", at, TSR))
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        mu.mem_write(GAME_DS * 16 + 0x165D, struct.pack("<HH", 0, self.ITEMS))
        mu.mem_write(GAME_DS * 16 + 0x1669, struct.pack("<HH", 0, self.TYPES))
        for item, (typ, material, plus, power) in self.GEAR.items():
            rec = bytearray(21)
            struct.pack_into("<H", rec, 0x0A, typ)
            rec[0x0F], rec[0x14] = power & 0xFF, plus & 0xFF
            mu.mem_write(self.ITEMS * 16 + item * 21, bytes(rec))
            mu.mem_write(self.TYPES * 16 + typ * 0x14 + 8, bytes([material]))
        # the routine's frame: the saved BP (its caller's, the special attack's: 187 on target 3
        # from 44), its argument (the target); the list's entry 2 holds the item
        mu.mem_write(SS * 16 + BP, struct.pack("<HHHH", PARENT_BP, 0, 0, 3))
        mu.mem_write(SS * 16 + PARENT_BP, struct.pack("<HHHHHHHH", 0, 0, 0, 3, 44, 0, 0, 187))
        self.at = 0x600

    def rules(self, value):
        self.mu.mem_write(TSR * 16 + load_image().find(HDR_SIG) + self.RULES, struct.pack("<H", value))

    def run_int(self, vec, item, word, roll, armour):
        """INT VEC with the list's entry 2 the item, [BP-2] WORD (the plus or the power), AX the
        d20: DX, ZF and the entry recorded (None if none)."""
        mu = self.mu
        list_at = BP - (0x31E if armour else 0x320) + 2 * 0x0A
        mu.mem_write(SS * 16 + list_at, struct.pack("<H", item))
        mu.mem_write(SS * 16 + BP - 2, struct.pack("<h", word))
        seq_at = TSR * 16 + self.hdr_off + 8
        before = struct.unpack("<H", mu.mem_read(seq_at, 2))[0]
        self.at += 0x20
        mu.mem_write(CALLER * 16 + self.at, bytes((0xCD, vec)))
        for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, eax=roll,
                                esi=2, ebx=0x2222, ecx=0x3333, edx=0x4444, edi=0x5555, es=0x6666).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(CALLER * 16 + self.at, CALLER * 16 + self.at + 2)
        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_AX, r.UC_X86_REG_BX,
                                                   r.UC_X86_REG_CX, r.UC_X86_REG_SI, r.UC_X86_REG_DI,
                                                   r.UC_X86_REG_BP, r.UC_X86_REG_DS, r.UC_X86_REG_ES)],
                         [0x800, roll, 0x2222, 0x3333, 2, 0x5555, BP, GAME_DS, 0x6666])
        seq, widx, nent = struct.unpack("<HHH", mu.mem_read(seq_at, 6))
        entry = None
        if seq != before:
            entry = Entry.parse(bytes(mu.mem_read(RING_SEG * 16 + self.ring + ((seq - 1) % nent) * Entry.SIZE,
                                                  Entry.SIZE)))
        dx = struct.unpack("<h", struct.pack("<H", mu.reg_read(r.UC_X86_REG_DX)))[0]
        return dx, bool(mu.reg_read(r.UC_X86_REG_EFLAGS) & 0x40), entry

    def weapon(self, item, roll=10):
        return self.run_int(VEC_ITEM_WEAPON, item, self.GEAR[item][2], roll, False)

    def armour(self, item, roll=10):
        return self.run_int(VEC_ITEM_ARMOUR, item, self.GEAR[item][3], roll, True)

    def test_weapons_bit_clear(self):
        """The rule always on: its bit clear in RULES the same (obsidian AD&D's 5), each recorded."""
        self.rules(0)
        for item, want in ((7, 8), (8, 7), (9, 5)):
            dx, _, e = self.weapon(item, 12)
            self.assertEqual(dx, want, item)
            self.assertEqual((e.kind, e.raw, e.extra, e.arg(6), e.parent_arg(0x0E)), (4, 12 | want << 8, item, 3, 187))

    def test_weapons_the_easier(self):
        """Bone (11) and metal +1 (12) keep the game's 8 and 7; obsidian gets AD&D's 5."""
        self.rules(2048)
        self.assertEqual([self.weapon(item)[0] for item in (7, 8, 9)], [8, 7, 5])

    def test_armour_bit_clear(self):
        """The rule always on: its bit clear the same: armour with no magical power rolls too (the
        game's destroyed without a roll gone with the switch); Drake Armor's 89 never."""
        self.rules(0)
        for item in (4, 5, 6, 10):
            dx, zf, e = self.run_int(VEC_ITEM_SKIP, item, self.GEAR[item][3], 0x1234, True)
            self.assertEqual((zf, e), (False, None), item)
        self.assertEqual([self.armour(item)[0] for item in (4, 5, 6, 10)], [10, 13, 10 - 89, 10])

    def test_armour_the_easier(self):
        """Leather 10, metal 13, cloth +2 10; Drake Armor keeps the game's (never)."""
        self.rules(2048)
        for item in (4, 5, 6, 10):
            dx, zf, e = self.run_int(VEC_ITEM_SKIP, item, self.GEAR[item][3], 0x1234, True)
            self.assertEqual((zf, e), (False, None), item)
        self.assertEqual([self.armour(item)[0] for item in (4, 5, 6, 10)], [10, 13, 10 - 89, 10])
        dx, _, e = self.armour(5, 14)
        self.assertEqual((e.raw, e.extra), (14 | 13 << 8, 0x8000 | 5))


@unittest.skipIf(Uc is None, "unicorn not installed")
class RuleTests(RingTests):
    """The Loader's rule changes: two weapons' to-hit, and the doubled save d20."""
    RULES = 170  # the header's RULES word

    def setUp(self):
        super().setUp()
        image = load_image()
        def handler(vector):  # (DSCLOG's install table: the vector, its handler)
            at = install_at(image, vector)
            return struct.unpack_from("<H", image, at + 4)[0] if at > 0 else -1
        two, double = handler(VEC_TWO), handler(VEC_DOUBLE)
        self.assertGreater(min(two, double), 0)
        self.mu.mem_write(VEC_TWO * 4, struct.pack("<HH", two, TSR))
        self.mu.mem_write(VEC_DOUBLE * 4, struct.pack("<HH", double, TSR))

    def rules(self, value):
        self.mu.mem_write(TSR * 16 + self.RULES, struct.pack("<H", value))

    def two(self, dex_adjust, item):
        """INT VEC_TWO with AX the DEX's initiative adjustment, [BP+0Ah] the attack's item and
        CX the attacker's object (3: creature 1): the adjustment in DX."""
        self.mu.mem_write(SS * 16 + BP + 0x0A, struct.pack("<H", item))
        self.run_at(bytes((0xCD, VEC_TWO)), eax=dex_adjust & 0xFFFF, ebx=0x2222, ecx=3, es=0x6666)
        self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_BX, r.UC_X86_REG_CX, r.UC_X86_REG_ES)],
                         [0x2222, 3, 0x6666])
        return struct.unpack("<h", struct.pack("<H", self.mu.reg_read(r.UC_X86_REG_DX)))[0]

    def hands(self, right=(81, 3), left=(81, 10)):
        """Creature 1's items 4 and 7 as (type, slot); type 81 is a melee weapon (class 1),
        type 90 a shield (class 0)."""
        self.mu.mem_write(GAME_DS * 16 + 0x1669, struct.pack("<HH", 0, self.TYPES))
        things = (GAME_DS + 0x3972 - 0x4356) * 16 + 0xC36  # where the game keeps them, from DS
        for thing, kind, index in ((3, 2, 1), (10, 1, 4), (11, 1, 7), (12, 1, 5)):
            self.mu.mem_write(things + thing * 3, struct.pack("<BH", kind, index))
        for typ, cls in ((81, 1), (90, 0), (60, 2)):
            self.mu.mem_write(self.TYPES * 16 + typ * 0x14 + 0x0A, bytes([cls]))
        for item, (typ, slot) in ((4, right), (7, left)):
            rec = bytearray(self.mu.mem_read(self.ITEMS * 16 + item * 21, 21))
            struct.pack_into("<H", rec, 0x0A, typ)
            rec[0x11] = slot
            self.mu.mem_write(self.ITEMS * 16 + item * 21, bytes(rec))

    def test_two_weapons_bit_clear(self):
        """AD&D's two weapons always (the game's way, the DEX adjustment's bonus alone, gone with
        the switch): the rule's bit clear in RULES changes nothing."""
        self.rules(0)
        self.hands()
        self.assertEqual([self.two(adj, 4) for adj in (-3, 0, 1, 2, 5)], [-5, -2, -1, 0, 0])
        self.assertEqual([self.two(adj, 7) for adj in (-3, 0, 2, 3, 4, 5)], [-7, -4, -2, -1, 0, 0])

    def test_two_weapons_adnd(self):
        """A weapon in each hand: item 4 in the right (main), item 7 in the left (off)."""
        self.rules(4)
        self.hands()
        self.assertEqual([self.two(adj, 4) for adj in (-3, 0, 1, 2, 5)], [-5, -2, -1, 0, 0])
        self.assertEqual([self.two(adj, 7) for adj in (-3, 0, 2, 3, 4, 5)], [-7, -4, -2, -1, 0, 0])

    def test_cahulaks(self):
        """The cahulaks' rule (RULES_HI 8192): the cahulaks (type 21) in the right hand alone are two
        weapons, AD&D's numbers whatever the two-weapon rule: the main head's -2 plus the DEX adjustment, no
        better than 0, and CAH_EXTRA how much worse the off head's (-4 plus it) is, for attacker CX
        (CAH_WHO); the rules' bits clear the same (always on)."""
        import test_dsclog_drawing as tdd
        _, sym = tdd.build()
        self.hands(right=(21, 3), left=(90, 99))
        rules_hi = TSR * 16 + self.RULES + 100
        def extra():
            return struct.unpack("<hh", self.mu.mem_read(TSR * 16 + sym["cah_extra"], 4))
        try:
            for rules in (0, 4):
                self.rules(rules)
                self.mu.mem_write(rules_hi, struct.pack("<H", 8192))
                for adj, main, off in ((-3, -5, -7), (0, -2, -4), (1, -1, -3), (2, 0, -2), (3, 0, -1), (5, 0, 0)):
                    self.assertEqual(self.two(adj, 4), main, (rules, adj))
                    self.assertEqual(extra(), (main - off, 3), (rules, adj))
            self.mu.mem_write(rules_hi, struct.pack("<H", 0))  # (the rules' bits clear: the same, always on)
            self.rules(4)
            self.assertEqual(self.two(0, 4), -2)
            self.rules(0)
            self.assertEqual(self.two(-6, 4), -8)
        finally:
            self.mu.mem_write(rules_hi, struct.pack("<H", 0))

    def test_twin_blade(self):
        """A Twin-blade (kits on): no AD&D two-weapon penalty, as kits.py's (the rule's bit clear
        too)."""
        self.hands()
        seg, off = struct.unpack("<HH", self.mu.mem_read(GAME_DS * 16 + 0x1665, 4))[::-1]
        sheets = 0xB800
        self.mu.mem_write(GAME_DS * 16 + 0x1661, struct.pack("<HH", 0, sheets))
        self.mu.mem_write(seg * 16 + off + 0x3A + 4, struct.pack("<H", 1))  # (creature 1: sheet 1)
        sheet = bytearray(game.SHEET_SIZE)
        sheet[0x21], sheet[0x43] = 10, 2
        self.mu.mem_write(sheets * 16 + 0x47, bytes(sheet))
        self.mu.mem_write(TSR * 16 + self.RULES + 100, struct.pack("<H", 1))  # (RULES_HI, +270)
        try:
            self.rules(4)
            self.assertEqual([self.two(adj, 4) for adj in (-3, 0)] + [self.two(adj, 7) for adj in (-3, 0)], [0] * 4)
            self.rules(0)
            self.assertEqual(self.two(-6, 4), 0)
            self.rules(4)
            self.body_armour(4)  # metal on the chest: AD&D's penalties, as anyone's
            self.assertEqual([self.two(0, 4), self.two(0, 7)], [-2, -4])
            self.body_armour(5)  # leather: none again
            self.assertEqual([self.two(0, 4), self.two(0, 7)], [0, 0])
        finally:
            self.mu.mem_write(TSR * 16 + self.RULES + 100, struct.pack("<H", 0))

    def test_multiclass_two_weapons(self):
        """A Ghetto Fighter (a dwarf fighter/thief): AD&D's penalties 2 better (none, -2); a Battle
        Dancer (an elf cleric/fighter) none in light armour, as a Twin-blade."""
        from dsloader import kits
        self.hands()
        seg, off = struct.unpack("<HH", self.mu.mem_read(GAME_DS * 16 + 0x1665, 4))[::-1]
        sheets = 0xB800
        self.mu.mem_write(GAME_DS * 16 + 0x1661, struct.pack("<HH", 0, sheets))
        self.mu.mem_write(seg * 16 + off + 0x3A + 4, struct.pack("<H", 1))
        self.mu.mem_write(TSR * 16 + self.RULES + 100, struct.pack("<H", 1))
        try:
            self.rules(4)
            ghetto = bytearray(game.SHEET_SIZE)
            ghetto[0x18], ghetto[0x21], ghetto[0x22], ghetto[0x43] = 2, 9, 17, 1
            self.mu.mem_write(sheets * 16 + 0x47, bytes(ghetto))
            self.assertEqual([self.two(0, 4), self.two(0, 7), self.two(-1, 7), self.two(2, 7)], [0, -2, -3, 0])
            self.assertEqual([kits.two_weapon_base(kits.GHETTO, b) for b in (-2, -4)], [0, -2])
            dancer = bytearray(game.SHEET_SIZE)
            dancer[0x18], dancer[0x21], dancer[0x22], dancer[0x43] = 3, 1, 9, 1
            self.mu.mem_write(sheets * 16 + 0x47, bytes(dancer))
            self.assertEqual([self.two(0, 4), self.two(0, 7)], [0, 0])
            self.body_armour(4)
            self.assertEqual([self.two(0, 4), self.two(0, 7)], [-2, -4])
        finally:
            self.mu.mem_write(TSR * 16 + self.RULES + 100, struct.pack("<H", 0))

    def test_a_brutes_two_weapons(self):
        """A half-giant Brute with a melee weapon in each hand: 3 worse than AD&D's in both, whatever its DEX;
        with a shield in the other hand nothing."""
        from dsloader import kits
        self.hands()
        seg, off = struct.unpack("<HH", self.mu.mem_read(GAME_DS * 16 + 0x1665, 4))[::-1]
        sheets = 0xB800
        self.mu.mem_write(GAME_DS * 16 + 0x1661, struct.pack("<HH", 0, sheets))
        self.mu.mem_write(seg * 16 + off + 0x3A + 4, struct.pack("<H", 1))
        self.mu.mem_write(TSR * 16 + self.RULES + 100, struct.pack("<H", 1))
        try:
            self.rules(4)
            brute = bytearray(game.SHEET_SIZE)
            brute[0x18], brute[0x21], brute[0x43] = 5, 10, 3
            self.mu.mem_write(sheets * 16 + 0x47, bytes(brute))
            self.assertEqual(kits.BRUTE_TWO, 3)
            self.assertEqual([self.two(adj, 4) for adj in (-3, 0, 1, 2, 5)], [-8, -5, -4, -3, -3])
            self.assertEqual([self.two(adj, 7) for adj in (-3, 0, 2, 5)], [-10, -7, -5, -3])
            self.hands(left=(90, 10))
            self.assertEqual(self.two(0, 4), 0)
        finally:
            self.mu.mem_write(TSR * 16 + self.RULES + 100, struct.pack("<H", 0))

    def body_armour(self, material):
        """Item 5 (in creature 1's first list, after item 4) worn on the chest: type 70, armour
        (+0Fh 80h) of MATERIAL (5 leather, 4 metal, 40h none)."""
        self.mu.mem_write(self.TYPES * 16 + 70 * 0x14, bytes(0x14))
        self.mu.mem_write(self.TYPES * 16 + 70 * 0x14 + 8, bytes([material]))
        self.mu.mem_write(self.TYPES * 16 + 70 * 0x14 + 0x0F, bytes([0x80]))
        rec = self.ITEMS * 16 + 5 * 21
        self.mu.mem_write(rec + 0x0A, struct.pack("<H", 70))
        self.mu.mem_write(rec + 0x11, bytes([9]))

    def test_ranger_light_armour(self):
        """RG_TWO, where the game asks whether the attacker is a ranger (sheet flag 200h), its
        "jnz" to no adjustment after it: ZF clear for a ranger, set for anyone else; with the
        two-weapon rule (always on: its bit clear too), a ranger in armour that isn't light (metal)
        gets ZF set, as anyone."""
        image = load_image()
        from dsloader import gamepatch
        VEC_CR_SPELLS = gamepatch.VEC_CR_SPELLS
        at = install_at(image, VEC_CR_SPELLS)
        self.assertGreater(at, 0)
        self.mu.mem_write(VEC_CR_SPELLS * 4, struct.pack("<HH", struct.unpack_from("<H", image, at + 4)[0], TSR))
        self.hands()
        sheet = 0xB900
        self.mu.mem_write(SS * 16 + BP - 2, struct.pack("<H", 1))  # (the attacker: creature 1)

        def zf(flags, rules, material=None):
            self.rules(rules)
            if material is not None:
                self.body_armour(material)
            self.mu.mem_write(sheet * 16 + 0x12, struct.pack("<H", flags))
            self.at += 0x20
            code = bytes((0xCD, VEC_CR_SPELLS, gamepatch.RG_TWO, 0x90, 0x90, 0x90))
            self.mu.mem_write(CALLER * 16 + self.at, code)
            for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2,
                                    es=sheet, ebx=0, eax=0x1111, edx=0x4444).items():
                self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            self.mu.emu_start(CALLER * 16 + self.at, CALLER * 16 + self.at + 6)
            self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_AX, r.UC_X86_REG_DX,
                                                            r.UC_X86_REG_ES)], [0x800, 0x1111, 0x4444, sheet])
            return bool(self.mu.reg_read(r.UC_X86_REG_EFLAGS) & 0x40)

        self.assertEqual([zf(0x200, 0), zf(0x200, 4), zf(0x40, 4), zf(0, 0)], [False, False, True, True])
        self.assertEqual([zf(0x200, 4, 4), zf(0x200, 0, 4), zf(0x200, 4, 5), zf(0x200, 4, 0x40)],
                         [True, True, False, False])
        # a Justifier (kits on; the ranger's second kit) in metal: none still, with kits off the rule's
        hdr = TSR * 16 + load_image().find(HDR_SIG)
        self.mu.mem_write(sheet * 16 + 0x21, bytes((13, 0, 0)))
        self.mu.mem_write(sheet * 16 + 0x18, bytes((2,)))
        self.mu.mem_write(sheet * 16 + 0x43, bytes((2,)))
        self.mu.mem_write(hdr + 270, struct.pack("<H", 1))  # (RULES_HI: kits)
        try:
            self.assertEqual([zf(0x200, 4, 4), zf(0x200, 4, 5)], [False, False])
            self.mu.mem_write(sheet * 16 + 0x43, bytes((3,)))  # a Seeker: light armour only
            self.assertTrue(zf(0x200, 4, 4))
            self.mu.mem_write(sheet * 16 + 0x43, bytes((2,)))
            self.mu.mem_write(hdr + 270, struct.pack("<H", 0))
            self.assertTrue(zf(0x200, 4, 4))
        finally:
            self.mu.mem_write(hdr + 270, struct.pack("<H", 0))

    def test_one_weapon_no_penalty(self):
        """A shield in the other hand, a bow in the missile slot, or the weapon not in a hand:
        no penalty, whatever the DEX."""
        self.rules(4)
        for right, left in (((81, 3), (90, 10)), ((81, 3), (60, 2)), ((81, 3), (81, 0xFF)), ((81, 2), (81, 10))):
            self.hands(right, left)
            self.assertEqual([self.two(adj, 4) for adj in (-3, 0)], [0, 0], (right, left))

    def test_doubled_save(self):
        """Never doubled (Saving throws against spells, always on): the bit clear or set."""
        for rules, want in ((0, 7), (16, 7)):
            self.rules(rules)
            self.run_at(bytes((0xCD, VEC_DOUBLE)), eax=7)
            self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AL), want)

    XP_SEG, ROWS_SEG = 0x40, 0x90  # (from TYPES: the game's XP table, its class rows)

    def level(self, level, classes=(5,), levels=None, race=2, slot=0, view=False):
        """INT VEC_LEVEL at the level up (87BE6h: the slot in DI, sheet classes 1-17, a row each at
        the rows' segment's +0CAh) or on View Character (VIEW, 67D08h: the slot in DX, classes as rows),
        ES:BX the sheet (CLASSES, LEVELS, RACE) past its start by SLOT, whose class there is at LEVEL:
        (below the cap, at it), from the flags the game's JL and JZ read; AX and interrupts as they were."""
        image = load_image()
        probe = if_framed(image, bytes.fromhex("66600fa00fa8"))  # (pushad, push fs, push gs)
        self.assertGreater(probe, 0)
        mu = self.mu
        mu.mem_write(VEC_LEVEL * 4, struct.pack("<HH", probe, TSR))
        levels = list(levels or [level] * len(classes))
        levels[slot] = level
        sheet = bytearray(0x47)
        sheet[0x18] = race
        sheet[0x21:0x21 + len(classes)] = bytes(classes)
        sheet[0x24:0x24 + len(levels)] = bytes(levels)
        mu.mem_write(self.TYPES * 16 + 0x100, bytes(sheet))
        for cls, row in ((5, 2), (1, 1), (9, 3), (10, 4), (11, 5), (12, 6), (13, 7), (17, 8)):
            mu.mem_write((self.TYPES + self.ROWS_SEG) * 16 + 0xCA + cls * 2, bytes([row]))
        self.at += 0x80
        ret = self.at + 2
        code = bytearray(0x40)
        code[0:5] = bytes((0xCD, VEC_LEVEL, 0x90, 0x90, 0x90))
        code[5] = 0x74 if view else 0x7C
        if view:
            struct.pack_into("<H", code, 2 + 0x2C, self.TYPES + self.XP_SEG)
        else:
            mu.mem_write(CALLER * 16 + ret - 0x5F, struct.pack("<H", self.TYPES + self.ROWS_SEG))
            mu.mem_write(CALLER * 16 + ret - 0x38, struct.pack("<H", self.TYPES + self.XP_SEG))
        mu.mem_write(CALLER * 16 + self.at, bytes(code))
        regs = dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, es=self.TYPES,
                    ebx=0x100 + slot, eax=0x1234, edi=0 if view else slot, edx=slot if view else 0x5555)
        for name, value in regs.items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(CALLER * 16 + self.at, CALLER * 16 + ret)
        flags = mu.reg_read(r.UC_X86_REG_EFLAGS)
        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_AX, r.UC_X86_REG_BX,
                                                    r.UC_X86_REG_ES)], [0x800, 0x1234, 0x100 + slot, self.TYPES])
        self.assertTrue(flags & IF)
        return bool(flags & 0x80) != bool(flags & 0x800), bool(flags & 0x40)

    def test_level_cap(self):
        """The XP cap (749,999, AD&D's XP with RULES_HI 8), rule 128 always on (its bit clear too;
        the game's cap of 9 gone with the switch): a class rises while its next level needs no more
        than its share."""
        below, at = (True, False), (False, True)
        self.mu.mem_write(TSR * 16 + self.RULES + 100, struct.pack("<H", 8))  # (RULES_HI: AD&D's tables)
        for view, rules in ((False, 128), (True, 128), (False, 0), (True, 0)):
            self.rules(rules)
            druid, cleric = (2, 1) if view else (5, 1)
            fighter, gladiator = (3, 4) if view else (9, 10)
            with self.subTest(view=view):
                self.assertEqual([self.level(n, (druid,), view=view) for n in (11, 12)], [below, at])
                self.assertEqual([self.level(n, (cleric,), view=view) for n in (10, 11)], [below, at])
                # two classes: 374,999 each (cleric 9th needs 450,000 for 10th); three: 249,999
                self.assertEqual([self.level(n, (cleric, fighter), (8, 8), view=view) for n in (8, 9)], [below, at])
                self.assertEqual(self.level(8, (cleric, fighter, druid), (8, 8, 8), slot=1, view=view), at)
                self.assertEqual(self.level(10, (cleric, fighter, druid), (8, 8, 8), slot=2, view=view), below)
                # a human: what its old classes' levels needed comes off (fighter 7th 64,000, gladiator 75,000)
                self.assertEqual(self.level(10, (cleric, fighter), (10, 7), race=1, view=view), below)
                self.assertEqual(self.level(10, (cleric, gladiator), (10, 7), race=1, view=view), at)
                self.assertEqual(self.level(12, (druid,), race=1, view=view), at)
        self.mu.mem_write(TSR * 16 + self.RULES + 100, struct.pack("<H", 0))

    def test_level_room_is_the_xp_share(self):
        """The Loader's twin of LEVEL_ROOM's share (game.xp_share, where tracker.py holds a party
        member's XP): a class rises exactly while its next level needs no more than the share, for
        one class, several and a human who changed class; so XP held at the share is at, or just
        short of, the top level."""
        from dsloader import game, tables
        self.mu.mem_write(TSR * 16 + self.RULES + 100, struct.pack("<H", 8))  # (RULES_HI: AD&D's tables)
        self.rules(128)
        try:
            for race, classes, levels in ((2, (9,), (1,)), (3, (17,), (1,)), (2, (1, 9), (1, 1)),
                                          (3, (5, 11, 17), (1, 1, 1)), (6, (10, 12), (1, 1)),
                                          (1, (13,), (1,)), (1, (1, 9), (1, 7)), (1, (12, 10), (1, 9)),
                                          (1, (11, 17, 9), (1, 9, 5))):
                sheet = bytearray(game.SHEET_SIZE)
                sheet[game.SHEET_RACE] = race
                sheet[game.SHEET_CLASSES:game.SHEET_CLASSES + len(classes)] = bytes(classes)
                sheet[game.SHEET_LEVELS:game.SHEET_LEVELS + len(levels)] = bytes(levels)
                share = game.xp_share(bytes(sheet))
                slots = (0,) if race == game.HUMAN else range(len(classes))
                for slot in slots:
                    row = tables.CLASS_ROWS[classes[slot]]
                    for n in range(6, 14):
                        with self.subTest(race=race, classes=classes, slot=slot, level=n):
                            below = tables.xp_needed(row, n) <= share
                            self.assertEqual(self.level(n, classes, levels, race=race, slot=slot),
                                             (below, not below))
        finally:
            self.mu.mem_write(TSR * 16 + self.RULES + 100, struct.pack("<H", 0))

    def hit_dice(self, cls, levels=9):
        """INT VEC_HD_ROLL with ES:BX a hit point group whose dice go up to LEVELS and the
        game's [BP+8] the class: the levels that roll dice, in AL."""
        image = load_image()
        probe = image.find(bytes.fromhex("268a4701") + bytes.fromhex("3c09"))
        self.assertGreater(probe, 0)
        self.mu.mem_write(VEC_HD_ROLL * 4, struct.pack("<HH", probe, TSR))
        self.mu.mem_write(self.TYPES * 16 + 0x200, bytes([6, levels, 2, 6]))
        self.mu.mem_write(SS * 16 + BP + 8, struct.pack("<H", cls))
        self.run_at(bytes((0xCD, VEC_HD_ROLL)), es=self.TYPES, ebx=0x200, eax=0x1200)
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AH), 0x12)
        return self.mu.reg_read(r.UC_X86_REG_AL)

    def test_thief_hit_dice(self):
        """A thief (17) rolls up to 10th with rule 128 (always on: its bit clear too); a psionicist
        (12) still stops at 9th."""
        self.rules(0)
        self.assertEqual([self.hit_dice(c) for c in (17, 12)], [10, 9])
        self.rules(128)
        self.assertEqual([self.hit_dice(c) for c in (17, 12)], [10, 9])
        self.assertEqual(self.hit_dice(17, levels=10), 10)  # (a preserver's group: as it was)

    def thief_skill(self, skill, level, dex, base_race):
        """INT VEC_THIEF_SKILL with DX the skill's base + race adjustment (the game's bases at
        ES:0), SI the thief level, the game's [BP+8] the skill and [BP-0Ch] DEX: (SI, CF), with
        DX and ES as they were."""
        image = load_image()
        probe = image.find(bytes.fromhex("fb83fe01"))  # (sti; cmp si,1)
        self.assertGreater(probe, 0)
        self.mu.mem_write(VEC_THIEF_SKILL * 4, struct.pack("<HH", probe, TSR))
        self.mu.mem_write(self.TYPES * 16, bytes([28, 18, 13, 28, 18, 23, 78, 252]))  # the game's bases
        self.mu.mem_write(SS * 16 + BP + 8, struct.pack("<I", skill))
        self.mu.mem_write(SS * 16 + BP - 0x0C, struct.pack("<H", dex))
        self.run_at(bytes((0xCD, VEC_THIEF_SKILL)), es=self.TYPES, esi=level, edx=base_race, eax=0x1234, ebx=0x5678)
        regs = [self.mu.reg_read(x) for x in (r.UC_X86_REG_AX, r.UC_X86_REG_BX, r.UC_X86_REG_ES, r.UC_X86_REG_BP)]
        self.assertEqual(regs, [0x1234, 0x5678, self.TYPES, BP])
        return self.mu.reg_read(r.UC_X86_REG_SI), self.mu.reg_read(r.UC_X86_REG_EFLAGS) & 1

    def test_thief_skills(self):
        """AD&D's table, the race and Dark Sun's DEX adjustment (past the game's formula), rule 256
        always on (its bit clear too). Azil: 3rd level elf, DEX 22."""
        self.rules(0)
        self.assertEqual(self.thief_skill(1, 3, 22, 18 - 5), (33 - 5 + 30, 1))  # open locks
        self.rules(256)
        self.assertEqual(self.thief_skill(0, 3, 22, 28 + 5), (40 + 5 + 27, 1))  # pick pockets
        self.assertEqual(self.thief_skill(1, 3, 22, 18 - 5), (33 - 5 + 30, 1))
        self.assertEqual(self.thief_skill(3, 3, 22, 28 + 5), (27 + 5 + 30, 1))  # move silently
        self.assertEqual(self.thief_skill(4, 3, 22, 18 + 10), (20 + 10 + 22, 1))  # hide
        self.assertEqual(self.thief_skill(5, 3, 22, 23 + 5), (15 + 5, 1))  # hear noise: no DEX
        self.assertEqual(self.thief_skill(6, 3, 22, 78), (87, 1))  # climb walls
        self.assertEqual(self.thief_skill(4, 1, 9, 18), (10 - 10, 1))  # DEX 9
        self.assertEqual(self.thief_skill(3, 1, 7, 28), ((15 - 20) & 0xFFFF, 1))  # below 9: as 9 (the game clamps at 0 later)
        self.assertEqual(self.thief_skill(0, 12, 24, 28), (95 + 27, 1))  # 12th and DEX 22
        self.assertEqual(self.thief_skill(4, 15, 22, 18), (85 + 22, 1))  # past 13th as 13th
        self.assertEqual(self.thief_skill(7, 3, 22, (252 - 256) & 0xFFFF), (0, 1))  # read languages
        self.assertEqual(self.thief_skill(0, 0, 22, 28), (28, 0))  # no thief level: the game's

    def test_bone_helm_counts_as_a_helm(self):
        """Helms give AC 1 (rule 1): the Loader's bone helm (type 117) as the game's (5)."""
        for typ in (5, 117):
            for rules, want in ((1, 1), (0, 0)):
                self.rules(rules)
                self.mu.mem_write(self.TYPES * 16 + 0x12, bytes([9]))
                self.run_at(bytes((0xCD, VEC_RING_AC)), es=self.TYPES, ebx=0, ecx=typ, eax=0)
                self.assertEqual(self.mu.mem_read(self.TYPES * 16 + 0x12, 1)[0], want, (typ, rules))

    def two_handed(self, race, flags=0x40):
        """INT VEC_TWO_HANDED with ES:BX an item type whose +0Fh is FLAGS, for the character on
        show (number 2, at the game's 0348h:25Bh) of RACE: ZF (the game's JE: not two-handed),
        with AX, BX and ES as they were."""
        image = load_image()
        probe = vector_table(image)[VEC_TWO_HANDED][1]
        self.mu.mem_write(VEC_TWO_HANDED * 4, struct.pack("<HH", probe, TSR))
        who = (GAME_DS + 0x3931 - 0x4356) & 0xFFFF  # (as the running game has it: DS - 0A25h)
        self.mu.mem_write(who * 16 + 0x25B, struct.pack("<H", 2))
        sheets = self.TYPES * 16 + 0x400
        self.mu.mem_write(GAME_DS * 16 + 0x1661, struct.pack("<HH", 0x400, self.TYPES))
        self.mu.mem_write(sheets + 2 * 0x47 + 0x18, bytes([race]))
        self.mu.mem_write(self.TYPES * 16 + 0x300 + 0x0F, bytes([flags]))
        self.run_at(bytes((0xCD, VEC_TWO_HANDED)), es=self.TYPES, ebx=0x300, eax=0x1234)
        regs = [self.mu.reg_read(x) for x in (r.UC_X86_REG_AX, r.UC_X86_REG_BX, r.UC_X86_REG_ES)]
        self.assertEqual(regs, [0x1234, 0x300, self.TYPES])
        return bool(self.mu.reg_read(r.UC_X86_REG_EFLAGS) & 0x40)

    def test_half_giants_two_handed_in_one_hand(self):
        """Rule 512: a half-giant's two-handed weapon counts as one-handed; anyone else's, or
        without the rule, as the game has it; a one-handed weapon is one-handed for all."""
        self.rules(0)
        self.assertEqual([self.two_handed(r) for r in (5, 1)], [False, False])  # (ZF clear: two-handed)
        self.rules(512)
        self.assertEqual([self.two_handed(r) for r in (5, 1)], [True, False])
        self.assertEqual([self.two_handed(r, flags=0) for r in (5, 1)], [True, True])

    def test_a_brutes_two_greatweapons(self):
        """The same INT at the weight check's last compare (its JLE after it, 6F3A1h) for the character on show,
        the other hand's type in DX, the new one's at [BP-6], its box at [BP+8] (7 the right hand's, 0Eh the
        left's): "not heavy" for what kits.brute_pair allows, else by the weight, for every two kinds and
        materials; a half-giant's (the test before this one turns anyone else away)."""
        from dsloader import kits, specialize
        image = load_image()
        self.mu.mem_write(VEC_TWO_HANDED * 4, struct.pack("<HH", vector_table(image)[VEC_TWO_HANDED][1], TSR))
        who = (GAME_DS + 0x3931 - 0x4356) & 0xFFFF
        self.mu.mem_write(who * 16 + 0x25B, struct.pack("<H", 2))
        types, sheets = 0xB000, 0xB800
        self.mu.mem_write(GAME_DS * 16 + 0x1661, struct.pack("<HH", 0, sheets))
        self.mu.mem_write(GAME_DS * 16 + 0x1669, struct.pack("<HH", 0, types))
        metal, bone, obsidian = 4, 1, 3
        weapons = {2: metal, 137: bone, 138: obsidian, 154: metal, 158: bone, 148: obsidian,  # (great axes, great swords)
                   81: bone, 3: 0}  # (a long sword, a quarterstaff)
        for t, material in weapons.items():
            rec = bytearray(0x14)
            rec[0], rec[8], rec[0x0F] = 1, material, 0x40
            struct.pack_into("<H", rec, 4, 70)
            self.mu.mem_write(types * 16 + t * 0x14, bytes(rec))
        self.mu.mem_write(TSR * 16 + self.RULES + 100, struct.pack("<H", 1))  # (RULES_HI: the kits)
        try:
            self.rules(512)
            seen = 0
            for kit in (3, 2, 0):  # (a gladiator's: the Brute, the Twin-blade, none)
                sheet = bytearray(0x47)
                sheet[0x18], sheet[0x21], sheet[0x24], sheet[0x43] = 5, 10, 5, kit
                self.mu.mem_write(sheets * 16 + 2 * 0x47, bytes(sheet))
                for new in weapons:
                    for other in weapons:
                        for box in (7, 0x0E):
                            left, right = (other, new) if box == 7 else (new, other)
                            want = kits.brute_pair(True, kit == 3, specialize.kind_of(right), specialize.kind_of(left),
                                                   weapons[left] == metal)
                            self.mu.mem_write(SS * 16 + BP - 6, struct.pack("<H", new))
                            self.mu.mem_write(SS * 16 + BP + 8, struct.pack("<H", box))
                            code = bytes((0xCD, VEC_TWO_HANDED, 0x90, 0x90, 0x90, 0x7E, 0x18))
                            self.mu.mem_write(CALLER * 16 + 0x600, code)
                            for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x700, ebp=BP, eflags=IF | 2,
                                                    eax=0x1234, ebx=other * 0x14, edx=other, es=types).items():
                                self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                            self.mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + 0x602)
                            self.assertEqual([self.mu.reg_read(x) for x in (
                                r.UC_X86_REG_AX, r.UC_X86_REG_BX, r.UC_X86_REG_DX, r.UC_X86_REG_ES, r.UC_X86_REG_SP)],
                                [0x1234, other * 0x14, other, types, 0x700])
                            flags = self.mu.reg_read(r.UC_X86_REG_EFLAGS)
                            fits = bool(flags & 0x40) or bool(flags & 0x80) != bool(flags & 0x800)  # (JLE)
                            self.assertEqual(fits, want, (kit, new, other, box))
                            seen += want
            self.assertEqual(seen, 2 * 6 * 4)  # (any of the six in the right hand, the four others in the left)
        finally:
            self.mu.mem_write(TSR * 16 + self.RULES + 100, struct.pack("<H", 0))

    def test_half_giants_cahulaks_take_both_hands(self):
        """The cahulaks (type 21: a blade in each hand) take both hands, a half-giant's too; the
        type found by its place in the table (DS:1669h), whichever segment names it."""
        self.rules(512)
        base = 0x300 - 21 * 20  # (the table's start, so that ES:BX is type 21)
        self.mu.mem_write(GAME_DS * 16 + 0x1669, struct.pack("<HH", base, self.TYPES))
        self.assertEqual([self.two_handed(r) for r in (5, 1)], [False, False])
        self.mu.mem_write(GAME_DS * 16 + 0x1669, struct.pack("<HH", base + 0x10, self.TYPES - 1))  # (same place)
        self.assertEqual(self.two_handed(5), False)
        self.mu.mem_write(GAME_DS * 16 + 0x1669, struct.pack("<HH", base + 20, self.TYPES))  # (type 20 there)
        self.assertEqual(self.two_handed(5), True)

    def tu_info_at(self, image):
        """DSCLOG's TU_INFO (TSR's segment), from PROBE_SPELL_TEXT (its handler in ALL_VECTORS):
        six calls (FRAME_UP: "add sp,0Ch"), then "mov byte [cs:tu_info],0" and IRET; and the
        probe's offset."""
        import re
        probe = vector_table(image)[VEC_SPELL_TEXT][1]
        found = re.compile(rb"(?:\xe8..){6}\x2e\xc6\x06(..)\x00\xcf", re.S).match(image, probe)
        self.assertIsNotNone(found)
        return TSR * 16 + struct.unpack("<H", found.group(1))[0], probe

    def test_spell_text_ends_tu_info(self):
        """After the game read a description (SPIN DI, 12 bytes of arguments): SP past them,
        TU_INFO 0, the text as read (the mod's own are SPIN chunks: spelltexts.py)."""
        tu_info, probe = self.tu_info_at(load_image())
        self.mu.mem_write(VEC_SPELL_TEXT * 4, struct.pack("<HH", probe, TSR))
        self.mu.mem_write(tu_info, bytes((2,)))
        code = bytes.fromhex("666a00666a00666a00") + bytes((0xCD, VEC_SPELL_TEXT))
        self.at += 0x20
        self.mu.mem_write(CALLER * 16 + self.at, code)
        for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, edi=1000, eax=112).items():
            self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        self.mu.emu_start(CALLER * 16 + self.at, CALLER * 16 + self.at + len(code))
        self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_AX, r.UC_X86_REG_DI)],
                         [0x800, 112, 1000])
        self.assertEqual(self.mu.mem_read(tu_info, 1), b"\0")

    def chunk_id(self, limit=0x0100, kind=b"ICON", number=21000, info=0):
        """INT VEC_CHUNK_ID at the start of a chunk-loading routine (its [BP+6] chunk KIND, [BP+0Ah]
        NUMBER), the game's stack limit (DS:9Ch) LIMIT, DSCLOG's TU_INFO INFO: CF from the stack
        check, and the number the routine goes on with."""
        image = load_image()
        tu_info, _ = self.tu_info_at(image)
        probe = if_framed(image, bytes.fromhex("2e803e") + struct.pack("<H", tu_info - TSR * 16))
        self.assertGreater(probe, 0)
        self.mu.mem_write(VEC_CHUNK_ID * 4, struct.pack("<HH", probe, TSR))
        self.mu.mem_write(GAME_DS * 16 + 0x9C, struct.pack("<H", limit))
        self.mu.mem_write(tu_info, bytes((info,)))
        self.mu.mem_write(SS * 16 + BP + 6, kind + struct.pack("<I", number))
        self.run_at(bytes((0xCD, VEC_CHUNK_ID)), eax=0x1234)
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 0x1234)
        self.assertTrue(self.mu.reg_read(r.UC_X86_REG_EFLAGS) & IF)  # (interrupts on: RETF 2 keeps flags)
        number, = struct.unpack("<I", self.mu.mem_read(SS * 16 + BP + 10, 4))
        return self.mu.reg_read(r.UC_X86_REG_EFLAGS) & 1, number

    def test_chunk_spin_for_the_purse_and_arrows(self):
        """Turn Undead's SPIN 1000 read for the purse's box (TU_INFO 2) or a spell arrow's (3-6) is
        999 + TU_INFO (spelltexts.PICK_SPIN on); for Turn Undead's own (1), another SPIN or another
        type, as asked."""
        from dsloader import spelltexts
        for info in range(2, 7):
            self.assertEqual(self.chunk_id(kind=b"SPIN", number=1000, info=info)[1], spelltexts.PICK_SPIN + info - 2)
        self.assertEqual(self.chunk_id(kind=b"SPIN", number=1000, info=1)[1], 1000)
        self.assertEqual(self.chunk_id(kind=b"SPIN", number=197, info=2)[1], 197)
        self.assertEqual(self.chunk_id(kind=b"ICON", number=1000, info=2)[1], 1000)
        self.assertTrue(all(len(t) + 2 < 195 for t in spelltexts.TEXTS.values()))

    def test_chunk_stack_check(self):
        """The stack check as the game's: CF when its limit is below SP (0x800), not when above."""
        self.assertEqual(self.chunk_id()[0], 1)
        self.assertEqual(self.chunk_id(limit=0x900)[0], 0)

    def con_levels(self, cls, level):
        """INT VEC_HD_CON with AL a class's level, ES:BX its group (dice up to 9), the game's
        [BP-4] a sheet whose second class (CX = 1) is CLS: whether the level is past the cap
        (the game's JNG not taken); DX and the sheet's ES:BX as they were."""
        image = load_image()
        probe = if_framed(image, bytes.fromhex("52268a5701"))
        self.assertGreater(probe, 0)
        self.mu.mem_write(VEC_HD_CON * 4, struct.pack("<HH", probe, TSR))
        self.mu.mem_write(self.TYPES * 16 + 0x200, bytes([6, 9, 2, 6]))
        self.mu.mem_write(self.CREATURES * 16 + 0x300 + 0x21, bytes([12, cls, 0]))
        self.mu.mem_write(SS * 16 + BP - 4, struct.pack("<HH", 0x300, self.CREATURES))
        self.run_at(bytes((0xCD, VEC_HD_CON)), es=self.TYPES, ebx=0x200, ecx=1, edx=0x5555, eax=level)
        mu = self.mu
        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_DX, r.UC_X86_REG_ES, r.UC_X86_REG_BX)],
                         [0x5555, self.TYPES, 0x200])
        flags = mu.reg_read(r.UC_X86_REG_EFLAGS)
        return not (flags & 0x40 or bool(flags & 0x80) != bool(flags & 0x800))

    def test_thief_con_levels(self):
        self.rules(0)  # (rule 128 always on: its bit clear the same)
        self.assertEqual([self.con_levels(c, n) for c, n in ((17, 9), (17, 10), (12, 10))], [False, False, True])
        self.rules(128)
        self.assertEqual([self.con_levels(c, n) for c, n in ((17, 9), (17, 10), (12, 10))], [False, False, True])



@unittest.skipIf(Uc is None, "unicorn not installed")
class GraceTests(RuleTests):
    """Cat's Grace (new spell 196, rule 32): Strength's code, its own effect (54), DEX."""

    def setUp(self):
        super().setUp()
        image = load_image()
        for vector, start in ((VEC_GRACE_CAST, "8b460e2ef606aa0020"), (VEC_GRACE_EFFECT, "c746ec4300817e0e9400"),
                              (VEC_GRACE_ABILITY, "8946f6b90700")):
            at = image.find(bytes.fromhex(start))
            self.assertGreater(at, 0)
            self.mu.mem_write(vector * 4, struct.pack("<HH", at, TSR))

    def word(self, offset, value=None):
        at = SS * 16 + (BP + offset) % 0x10000
        if value is not None:
            self.mu.mem_write(at, struct.pack("<h", value))
        return struct.unpack("<h", self.mu.mem_read(at, 2))[0]

    def test_cast_goes_to_strength(self):
        for rules, spell, want in ((32, 196, 23), (0, 196, 196), (32, 14, 14), (32, 23, 23), (32, 201, 23),
                                   (0, 201, 201)):
            self.rules(rules)
            self.word(0x0E, spell)
            self.run_at(bytes((0xCD, VEC_GRACE_CAST)))
            self.assertEqual((self.word(-0x1A), self.mu.reg_read(r.UC_X86_REG_AX)), (want, spell if want == spell else 23))

    def test_its_own_effect(self):
        for rules, spell, want in ((32, 196, 54), (0, 196, 0x43), (32, 14, 0x43), (32, 23, 0x43), (32, 0x94, 0x42),
                                   (0, 0x94, 0x42), (0, 201, 0x43)):
            self.rules(rules)
            self.word(0x0E, spell)
            self.run_at(bytes((0xCD, VEC_GRACE_EFFECT)))
            self.assertEqual(self.word(-0x14), want, (rules, spell))

    def test_friends_rolls_2d4(self):
        """Friends (201): effect 74, and the handler's "push dword 60001h" (1d6) after the INT's 17
        NOPs done as 2d4 (count 2, sides 4) instead, the INT returning past it."""
        self.rules(32)
        self.word(0x0E, 201)
        mu = self.mu
        self.at += 0x20
        code = bytes((0xCD, VEC_GRACE_EFFECT)) + b"\x90" * 17 + bytes.fromhex("666801000600") + b"\x90"
        mu.mem_write(CALLER * 16 + self.at, code)
        for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, ebx=0x1234,
                                eax=0x5678).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(CALLER * 16 + self.at, CALLER * 16 + self.at + 25)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x7FC)
        self.assertEqual(struct.unpack("<HH", mu.mem_read(SS * 16 + 0x7FC, 4)), (2, 4))
        self.assertEqual((mu.reg_read(r.UC_X86_REG_BX), mu.reg_read(r.UC_X86_REG_AX)), (0x1234, 0x5678))
        self.assertEqual(self.word(-0x14), 74)

    def test_adds_to_dex(self):
        effects = 0x9800
        self.mu.mem_write(effects * 16 + 0x10F, bytes([5]))
        for effect, dex, want in ((54, 15, 20), (54, 21, 24), (67, 15, 15)):
            self.word(-0x340, dex)
            self.word(-0x342, 18)  # STR, untouched
            self.run_at(bytes((0xCD, VEC_GRACE_ABILITY)), eax=effect, ebx=0, es=effects, ecx=0)
            self.assertEqual((self.word(-0x340), self.word(-0x342), self.word(-0x0A)), (want, 18, effect))
            self.assertEqual(self.mu.reg_read(r.UC_X86_REG_CX), 7)

    def test_friends_adds_to_cha(self):
        """Friends' effect (74): CHA ([BP-338h]) its amount at +10Fh (the 2d4) more, at most 25
        (one above kept)."""
        effects = 0x9800
        self.mu.mem_write(effects * 16 + 0x10F, bytes([5]))
        for effect, cha, want in ((74, 12, 17), (74, 21, 25), (74, 27, 27), (67, 12, 12)):
            self.word(-0x338, cha)
            self.word(-0x340, 15)  # DEX, untouched
            self.run_at(bytes((0xCD, VEC_GRACE_ABILITY)), eax=effect, ebx=0, es=effects, ecx=0)
            self.assertEqual((self.word(-0x338), self.word(-0x340), self.word(-0x0A)), (want, 15, effect))
            self.assertEqual(self.mu.reg_read(r.UC_X86_REG_CX), 7)


@unittest.skipIf(Uc is None, "unicorn not installed")
class NewSpellTests(RuleTests):
    """The new spells' sites (INT 98h and a site's number, gamepatch.NS_*): the compares that tell
    a wizard's spell from the rest, Erdlu Claw's unarmed dice and Fogbolt's to-hit."""

    def setUp(self):
        super().setUp()
        image = load_image()
        at = install_at(image, 0x98)
        self.assertGreater(at, 0)
        self.mu.mem_write(0x98 * 4, struct.pack("<HH", struct.unpack_from("<H", image, at + 4)[0], TSR))
        # (NS_SETUP's tables: the game's spell levels, records and effects, all zero here)

    def site(self, number, skip=0, **regs):
        """INT 98h and site NUMBER (then a NOP), back past it: the flags."""
        mu = self.mu
        self.at += 0x20
        code = bytes((0xCD, 0x98, number, 0x90))
        mu.mem_write(CALLER * 16 + self.at, code)
        for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, **regs).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(CALLER * 16 + self.at, CALLER * 16 + self.at + 3 + skip)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x800)
        return mu.reg_read(r.UC_X86_REG_EFLAGS)

    def test_creation_weapons_site(self):
        """CR_WEAPONS (DONE's "pop cx / push si / nop", 666DFh): the word under the INT's frame into
        CX and SI in its place, as the three bytes did; no weapon window with the rule off, or for
        a member past the party's four (gamepatch's site number and DSCLOG's agree). With the rule
        off a new member is still named for the Loader's creation gear (GEAR_MARK: GEAR_WHO, GEAR_DUE;
        no Loader here, its LOADER_BEAT stale, so GEAR_HOLD doesn't wait); past the four, not."""
        from dsloader import dicelog, game, gamepatch
        self.assertEqual(next(p for p in gamepatch.PATCHES if p.name == "cr_weapons").offset, 0x666DF)
        hdr = TSR * 16 + load_image().find(HDR_SIG)
        self.mu.mem_write(0x46C, struct.pack("<H", 0x4000))
        self.mu.mem_write(hdr + dicelog.TSR_LOADER_BEAT, struct.pack("<H", 0x4000 - 200))
        for rules, si, marked in ((0, 2, True), (0, 3, True), (game.RULE_SPECIALIZE, 5, False),
                                  (0, 6, False)):
            with self.subTest(rules=rules, si=si):
                self.rules(rules)
                self.mu.mem_write(hdr + dicelog.TSR_GEAR_DUE, b"\0")
                self.mu.mem_write(hdr + dicelog.TSR_GEAR_WHO, b"\xff")
                self.mu.mem_write(SS * 16 + 0x800, struct.pack("<H", 0x1234))
                self.site(gamepatch.CR_WEAPONS, esi=si, ecx=0)
                self.assertEqual(self.mu.reg_read(r.UC_X86_REG_CX), 0x1234)
                self.assertEqual(struct.unpack("<H", self.mu.mem_read(SS * 16 + 0x800, 2))[0], si)
                self.assertEqual((self.mu.mem_read(hdr + dicelog.TSR_GEAR_DUE, 1)[0],
                                  self.mu.mem_read(hdr + dicelog.TSR_GEAR_WHO, 1)[0]),
                                 (1, si) if marked else (0, 0xFF))

    def test_creation_gear_held_rule_off(self):
        """CR_WEAPONS with weapon specialization off and the Loader there (LOADER_BEAT fresh): the
        game's roster write after the site waits (GEAR_HOLD) until the Loader clears GEAR_DUE, its
        kit and fuller starting gear in the character; an EDIT that kept its race, classes and kit
        (ED_SAME) is neither named nor held."""
        import re
        from unicorn import UC_HOOK_MEM_READ
        from dsloader import dicelog, gamepatch
        image = load_image()
        hdr = TSR * 16 + image.find(HDR_SIG)
        due = hdr + dicelog.TSR_GEAR_DUE
        state = {"reads": 0}

        def tick(uc, access, address, size, value, data):  # (each read of the timer: a tick on; the
            if address == 0x46C:                          #   Loader's pass done at the 4th)
                state["reads"] += 1
                uc.mem_write(0x46C, struct.pack("<H", struct.unpack("<H", uc.mem_read(0x46C, 2))[0] + 1))
                if state["reads"] == 4:
                    uc.mem_write(due, b"\0")
        self.mu.hook_add(UC_HOOK_MEM_READ, tick, begin=0x46C, end=0x46D)
        specs = struct.unpack("<H", re.search(KitTests.ED_KEEP, image, re.S).group(1))[0]
        ed_on = TSR * 16 + specs - 10
        self.rules(0)
        for edit, want in ((0, (0, 1, 4)), (1, (0, 0xFF, 0))):
            with self.subTest(edit=edit):
                state["reads"] = 0
                self.mu.mem_write(ed_on, bytes((edit,)))  # (ED_SAME: the sheet's all zero, as ED_*'s)
                for at in (specs - 8, specs + 4, specs + 5):
                    self.mu.mem_write(TSR * 16 + at, bytes(4 if at == specs - 8 else 1))
                self.mu.mem_write(GAME_DS * 16 + 0x1661, struct.pack("<HH", 0, 0x9C00))
                self.mu.mem_write(0x9C00 * 16, bytes(0x47 * 4))
                self.mu.mem_write(0x46C, struct.pack("<H", 0x4000))
                self.mu.mem_write(hdr + dicelog.TSR_LOADER_BEAT, struct.pack("<H", 0x4000 - 3))
                self.mu.mem_write(due, b"\0")
                self.mu.mem_write(hdr + dicelog.TSR_GEAR_WHO, b"\xff")
                self.site(gamepatch.CR_WEAPONS, esi=1, ecx=0)
                self.assertEqual((self.mu.mem_read(due, 1)[0], self.mu.mem_read(hdr + dicelog.TSR_GEAR_WHO, 1)[0],
                                  state["reads"]), want)
                self.mu.mem_write(ed_on, b"\0")

    def test_compares(self):
        """772BBh's "cmp dx,0C4h" (NS_CMP site 11): a new spell is below it as a wizard's while the
        rule is on; others, and with it off, as compared."""
        from dsloader import gamepatch
        site = gamepatch.NS_CMP + 11
        self.assertEqual(gamepatch.NS_CMP_SITES[11][0], 0x772BB)
        CF, ZF = 1, 0x40
        self.rules(32)
        self.assertEqual(self.site(site, edx=196) & (CF | ZF), CF)
        self.assertEqual(self.site(site, edx=198) & (CF | ZF), CF)
        self.assertEqual(self.site(site, edx=199) & (CF | ZF), 0)  # (no room for its record yet)
        self.assertEqual(self.site(site, edx=0x95) & (CF | ZF), CF)
        self.moved(1)
        for spell in (199, 200, 201):
            self.assertEqual(self.site(site, edx=spell) & (CF | ZF), CF)
        for spell in range(202, 212):  # (the 6th-level priest spells: as a priest's, below it too)
            self.assertEqual(self.site(site, edx=spell) & (CF | ZF), CF)
        self.assertEqual(self.site(site, edx=212) & (CF | ZF), 0)
        priest = gamepatch.NS_CMP + 1  # (55865h, "cmp si,45h": a wizard's spell below it, a priest's not)
        self.assertEqual(gamepatch.NS_CMP_SITES[1], (0x55865, "83fe45"))
        self.assertEqual(self.site(priest, esi=200) & (CF | ZF), CF)
        self.assertEqual(self.site(priest, esi=202) & (CF | ZF), ZF)
        self.rules(0)
        self.assertEqual(self.site(site, edx=196) & (CF | ZF), ZF)
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_DX), 196)

    def moved(self, value):
        """The header's SEG_MOVED: the new spells' records' room made (SEG_MOVE) or not."""
        self.mu.mem_write(TSR * 16 + SEG_MOVED, bytes([value]))

    def test_scroll_use(self):
        """SCROLL_USE (6D3B9h, an item's box opened): the class test as the game made it; a scroll's
        picture is a button for the Tome of Understanding and the Manual of Quickness in Action whoever
        looks, not for another scroll."""
        from dsloader import gamepatch, tome
        items, types = 0x9000, 0x9100
        self.mu.mem_write(GAME_DS * 16 + 0x165D, struct.pack("<HH", 0, items))
        self.mu.mem_write(GAME_DS * 16 + 0x1669, struct.pack("<HH", 0, types))
        self.mu.mem_write(GAME_DS * 16 + 0x1661, struct.pack("<HH", 0, 0x9200))
        self.mu.mem_write(0x9200 * 16, bytes(0x47))
        self.mu.mem_write(SS * 16 + BP - 6, struct.pack("<H", 5))  # (the item's number)
        scroll, other = tome.SCROLL_TYPE * 0x14, 7 * 0x14
        for at in (scroll, other):
            self.mu.mem_write(types * 16 + at + 0x10, struct.pack("<H", 0x0880))
        for kind, spell, mask, button in (
                (scroll, tome.TOME_SPELL, 0x40, True), (scroll, tome.MANUAL_SPELL, 0x40, True),
                (scroll, tome.MANUAL_SPELL, 0x80, True), (scroll, 12, 0x40, False), (scroll, 12, 0x80, True),
                (scroll, tome.TOME_SPELL - 1, 0x40, False), (scroll, tome.MANUAL_SPELL + 1, 0x40, False),
                (other, tome.MANUAL_SPELL, 0x40, False)):
            with self.subTest(kind=kind, spell=spell, mask=mask):
                self.mu.mem_write(items * 16 + 5 * 0x15 + 0x0F, bytes([spell + 1]))
                self.mu.reg_write(r.UC_X86_REG_ES, types)
                flags = self.site(gamepatch.SCROLL_USE, ebx=kind, eax=mask, esi=0)
                self.assertEqual(not flags & 0x40, button)

    def test_image_chance(self):
        """A touch spell from thing DI at a thing with Mirror Images (25) on it (NS_IMAGE, thing SI,
        the d100 AX): an image takes it on 75 or less, on 50 or less if Reflected Image (199) put
        the effect there; the flags of that compare. Never one cast on oneself or by a party
        member on another."""
        from dsloader import gamepatch
        effects = (GAME_DS - (0x4356 - 0x3BF6)) * 16 + 0x106
        self.mu.mem_write(effects, struct.pack("<hhhBB", 2, 0, 19, 25, 0) + bytes(2)
                          + struct.pack("<hhhBB", 1, 0, 199, 25, 0) + bytes(2))
        self.mu.mem_write(GAME_DS * 16 + 0x1E24, struct.pack("<H", 2))
        def greater(thing, roll, caster=40):
            flags = self.site(gamepatch.NS_IMAGE, esi=thing, edi=caster, eax=roll)
            self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), roll)
            return not flags & 0x40 and bool(flags & 0x80) == bool(flags & 0x800)
        self.rules(32)
        self.moved(1)
        self.assertEqual([greater(2, n) for n in (50, 51, 75, 76)], [False, False, False, True])
        self.assertEqual([greater(1, n) for n in (50, 51, 75, 76)], [False, True, True, True])
        self.assertEqual([greater(2, n, caster) for n in (1, 75) for caster in (2, 0, 3)], [True] * 6)
        self.assertEqual([greater(40, n, 40) for n in (1, 100)], [True, True])
        self.assertEqual([greater(40, 75, 2), greater(2, 75, 41)], [False, False])
        self.rules(0)
        self.assertEqual([greater(1, n) for n in (50, 51, 75, 76)], [False, False, False, True])

    def test_image_spell_sides(self):
        """NS_IMAGE: only a foe's spell (caster DI and target SI on opposite sides: party members
        below 4) meets the images; one from the target's own side never does."""
        from dsloader import gamepatch
        def greater(thing, caster, roll=1):
            flags = self.site(gamepatch.NS_IMAGE, esi=thing, edi=caster, eax=roll)
            return not flags & 0x40 and bool(flags & 0x80) == bool(flags & 0x800)
        self.rules(0)
        self.assertEqual([greater(3, 3), greater(3, 0), greater(40, 40), greater(40, 41)], [True] * 4)
        self.assertEqual([greater(3, 40), greater(40, 2)], [False, False])
        self.assertEqual([greater(3, 40, 75), greater(3, 40, 76)], [False, True])

    def test_image_blow(self):
        """NS_BLOW (an attack's hit, "cmp word [bp+1Ah],0"): with Mirror Images on the target
        ([494Ah]), the game's rand() (its d100: rand x 100 / 32768 + 1) at or under 75 (50 for
        Reflected Image's) has the game use an image up (598:57h: target, 25) and the attack go
        on as a miss (58A46h); over it, or with no images, on as before, the compare's flags kept."""
        from dsloader import gamepatch
        mu = self.mu
        effects = (GAME_DS - (0x4356 - 0x3BF6)) * 16 + 0x106
        mu.mem_write(effects, struct.pack("<hhhBB", 40, 3, 19, 25, 0) + bytes((4, 0))
                     + struct.pack("<hhhBB", 41, 3, 199, 25, 0) + bytes((1, 0)))
        mu.mem_write(GAME_DS * 16 + 0x1E24, struct.pack("<H", 2))
        load = (GAME_DS - 0x4356) & 0xFFFF
        charge = ((load + 0x428F) & 0xFFFF) * 16 + 0x57  # (records its arguments at DS:600h)
        mu.mem_write(charge, bytes.fromhex("558bec8b4606a300068b4608a302065dcb"))
        mu.mem_write(load * 16 + 0x822, bytes.fromhex("a10007cb"))
        def blow(target, raw, flag=0):
            mu.mem_write(GAME_DS * 16 + 0x700, struct.pack("<H", raw))  # (rand(): mov ax,[700h] / retf)
            mu.mem_write(GAME_DS * 16 + 0x494A, struct.pack("<H", target))
            mu.mem_write(GAME_DS * 16 + 0x600, bytes(4))
            mu.mem_write(SS * 16 + BP + 0x1A, struct.pack("<H", flag))
            mu.mem_write(SS * 16 + BP + 0x18, struct.pack("<H", 2))
            self.at += 0x80
            start = CALLER * 16 + self.at
            mu.mem_write(start, bytes((0xCD, 0x98, gamepatch.NS_BLOW, 0x90)))
            for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(start, 0, count=20000)  # (to a HLT at either way out)
            ip = mu.reg_read(r.UC_X86_REG_IP) - self.at
            used = struct.unpack("<HH", bytes(mu.mem_read(GAME_DS * 16 + 0x600, 4)))
            return ip, used, mu.reg_read(r.UC_X86_REG_EFLAGS) & 0x40
        for at in range(self.at + 0x80, self.at + 0x80 * 12, 0x80):  # (a HLT past the site's NOP, and at the miss)
            mu.mem_write(CALLER * 16 + at + 4, b"\xf4")
            mu.mem_write(CALLER * 16 + at + 3 + 0x58A46 - 0x58A03, b"\xf4")
        miss = 3 + 0x58A46 - 0x58A03 + 1
        d100 = lambda n: (n - 1) * 0x8000 // 100 + 1  # (a rand() giving that d100)
        self.rules(0)
        self.assertEqual(blow(40, d100(75)), (miss, (40, 25), 0x40))
        self.assertEqual(blow(40, d100(76)), (5, (0, 0), 0x40))
        self.assertEqual(blow(40, d100(76), flag=1), (5, (0, 0), 0))
        self.assertEqual(blow(42, d100(1)), (5, (0, 0), 0x40))  # (no images)
        self.assertEqual(blow(41, d100(60))[0], miss)  # (the rule off: 75 for Reflected Image's too)
        self.rules(32)
        self.moved(1)
        self.assertEqual(blow(41, d100(50))[:2], (miss, (41, 25)))
        self.assertEqual(blow(41, d100(51))[0], 5)
        self.assertEqual(blow(40, d100(75))[0], miss)

    def test_hold_undead(self):
        """NS_HOLD (7A333h, "or al,al / jz", AL nonzero for an undead target, SI the spell): an
        undead target goes on as before (the site's NOP); a living one is immune (7A1F0h) to Hold
        Undead (spell 31) and takes any other spell as before (7A359h)."""
        from dsloader import gamepatch
        mu = self.mu
        def hold(al, si):
            self.at += 0x80
            start = CALLER * 16 + self.at
            mu.mem_write(start, bytes((0xCD, 0x98, gamepatch.NS_HOLD, 0x90)))
            for back in (3, 0x7A359 - 0x7A333, 0x7A1F0 - 0x7A333):  # (a HLT at each way out)
                mu.mem_write(CALLER * 16 + ((self.at + back) & 0xFFFF), b"\xf4")
            for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2,
                                    eax=al, esi=si).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(start, 0, count=20000)
            self.assertEqual((mu.reg_read(r.UC_X86_REG_SP), mu.reg_read(r.UC_X86_REG_SI)), (0x800, si))
            return (mu.reg_read(r.UC_X86_REG_IP) - self.at - 1) & 0xFFFF
        self.assertEqual(hold(1, 31), 3)
        self.assertEqual(hold(1, 40), 3)
        self.assertEqual(hold(0, 31), (0x7A1F0 - 0x7A333) & 0xFFFF)
        self.assertEqual(hold(0, 40), 0x7A359 - 0x7A333)

    def test_classless_save_level(self):
        """HD_SAVE (79D8Ch, "mov [bp-6],ax", AX the level routine's answer, the target's sheet at
        [BP-0Eh] far): the level stored; a 0 for a creature with no class (+21h..23h) its hit dice
        (+24h) instead; a classed creature's 0 kept."""
        from dsloader import gamepatch
        patch = next(p for p in gamepatch.PATCHES if p.name == "classless_save_level")
        self.assertEqual((patch.offset, patch.replacement[2]), (0x79D8C, gamepatch.HD_SAVE_SITE))
        mu = self.mu
        mu.mem_write(SS * 16 + BP - 0x0E, struct.pack("<HH", 0x100, 0xA000))
        def level(ax, classes, hd):
            mu.mem_write(0xA000 * 16 + 0x100 + 0x21, bytes(classes) + bytes((hd, 0, 0)))
            mu.mem_write(SS * 16 + BP - 6, struct.pack("<H", 0x5555))
            self.at += 0x20
            start = CALLER * 16 + self.at
            mu.mem_write(start, patch.replacement)
            for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, eax=ax,
                                    ebx=0x2222, es=0x4444).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(start, start + len(patch.replacement))
            self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_BX, r.UC_X86_REG_ES, r.UC_X86_REG_SP)],
                             [0x2222, 0x4444, 0x800])
            return struct.unpack("<h", mu.mem_read(SS * 16 + BP - 6, 2))[0]
        self.assertEqual(level(5, (1, 0, 0), 5), 5)  # (a classed creature: the routine's)
        self.assertEqual(level(0, (0, 0, 0), 12), 12)  # (an elemental of 12 HD)
        self.assertEqual(level(0, (0, 0, 3), 12), 0)  # (a class: its 0 kept)
        self.assertEqual(level(0, (0, 2, 0), 12), 0)
        self.assertEqual(level(7, (0, 0, 0), 12), 7)  # (a human's +24h, the routine's)

    def test_color_spray_level(self):
        """SPRAY_SITE (79F83h, Dismissal's "cmp word [bp+14h],3Ch / jnz", 6 bytes; SI the modifier,
        [BP+14h] the spell, [BP+16h] the caster's level, [BP-6] the target's): Color Spray (4) on a
        target of the caster's level or lower: -100; higher, or another spell: none. Then Dismissal
        (3Ch) on to its case (79F89h), any other spell past it (79F95h)."""
        from dsloader import gamepatch
        patch = next(p for p in gamepatch.PATCHES if p.name == "color_spray_level")
        self.assertEqual((patch.offset, patch.replacement[2]), (0x79F83, gamepatch.SPRAY_SITE))
        mu = self.mu
        def spray(spell, caster, target):
            mu.mem_write(SS * 16 + BP + 0x14, struct.pack("<HH", spell, caster))
            mu.mem_write(SS * 16 + BP - 6, struct.pack("<h", target))
            self.at += 0x40
            start = CALLER * 16 + self.at
            mu.mem_write(start, patch.replacement)
            for back in (6, 0x79F95 - 0x79F83):  # (a HLT at each way out)
                mu.mem_write(start + back, b"\xf4")
            for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, eax=0x1234,
                                    esi=3).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(start, 0, count=200)
            self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_AX, r.UC_X86_REG_SP, r.UC_X86_REG_BP)],
                             [0x1234, 0x800, BP])
            si = struct.unpack("<h", struct.pack("<H", mu.reg_read(r.UC_X86_REG_SI)))[0]
            return si, mu.reg_read(r.UC_X86_REG_IP) - self.at - 1
        past = 0x79F95 - 0x79F83
        self.assertEqual(spray(4, 5, 5), (-97, past))
        self.assertEqual(spray(4, 5, 0), (-97, past))
        self.assertEqual(spray(4, 5, 6), (3, past))  # (more levels than the caster: saves as usual)
        self.assertEqual(spray(4, 0x105, 6), (3, past))  # (the level a byte)
        self.assertEqual(spray(5, 9, 1), (3, past))  # (another spell)
        self.assertEqual(spray(0x3C, 9, 1), (3, 6))  # (Dismissal: on to its case)

    def test_spell_to_hit(self):
        """SPELL_HIT (7A15Ah, "mov [bp-6],si" past a spell's immunity checks; SI the spell, DI the
        target) and SPELL_STUB (the always-hit stub's "mov ax,1", 78BA3h): the cast CAST_SITE saw
        (caster [BP+6], target [BP+8], spell [BP+0Ah], level [BP+0Ch]) of a missile spell, or a touch
        spell at a creature of another side (+1Dh), rolls a d20 once with the game's rand(): THAC0
        (+1Fh; Acid Arrow's 21 - the level) less the to-hit adjustments (5B8:EDh: target, caster,
        no weapon, 2 a missile, 1 a touch) and a monster's difficulty ([11AEh] - 1), less the AC
        (4E0:7Fh: target, caster, 0); a 20 hits, a 1 misses; Minute Meteors (33) +2 more. Recorded (kind 12); a miss makes the
        stub answer 0 once, and [BP-6] Acid Arrow's (12h), so that the stub is called (the same for
        the table's missiles; touch spells and Minute Meteors aren't in it). Nothing for another spell, a second roll of one cast, a weapon's spell, or one's own side."""
        from dsloader import gamepatch
        hit_patch = next(p for p in gamepatch.PATCHES if p.name == "spell_hit")
        stub_patch = next(p for p in gamepatch.PATCHES if p.name == "spell_hit_stub")
        self.assertEqual((hit_patch.offset, hit_patch.replacement[2]), (0x7A15A, gamepatch.SPELL_HIT_SITE))
        self.assertEqual((stub_patch.offset, stub_patch.replacement[2]), (0x78BA3, gamepatch.SPELL_STUB_SITE))
        self.assertEqual(gamepatch.SPELL_TO_HIT, ("spell_hit", "spell_hit_stub"))
        mu = self.mu
        image = load_image()
        hdr_off, ring = struct.unpack_from("<H", image, 20)[0], struct.unpack_from("<H", image, 16)[0]
        things = (GAME_DS + 0x3972 - 0x4356) * 16 + 0xC36
        mu.mem_write(things + 2 * 3, struct.pack("<BH", 2, 5))  # (combatant 2: creature 5, a member)
        mu.mem_write(things + 40 * 3, struct.pack("<BH", 2, 7))  # (combatant 40: creature 7, a monster)
        mu.mem_write(things + 41 * 3, struct.pack("<BH", 2, 8))  # (41: creature 8, a monster on the party's side)
        mu.mem_write(GAME_DS * 16 + 0x1665, struct.pack("<HH", 0, 0x9000))
        for creature, side, thac0 in ((5, 1, 16), (7, 2, 13), (8, 1, 18)):
            mu.mem_write(0x9000 * 16 + creature * 0x3A + 0x1D, bytes((side, 0, thac0)))
        mu.mem_write(GAME_DS * 16 + 0x11AE, struct.pack("<H", 3))
        stub = lambda seg, off: ((GAME_DS - (0x4356 - seg)) & 0xFFFF) * 16 + off
        mu.mem_write(stub(0x42AB, 0xED), bytes.fromhex("558bec8b4606a300068b4608a302068b460ea30406"
                                                     "8b460aa30606b802005dcb"))  # (+2, its arguments at DS:600h)
        mu.mem_write(stub(0x41BE, 0x7F), bytes.fromhex("558bec8b4606a310068b4608a312068b460aa31406"
                                                     "b804005dcb"))  # (AC 4, its arguments at DS:610h)
        mu.mem_write(stub(0x41F1, 0x66), bytes.fromhex("b80100cb"))  # (DEX +1)
        mu.mem_write(stub(0x41F1, 0x61), bytes.fromhex("b80300cb"))  # (STR +3)
        load = (GAME_DS - 0x4356) & 0xFFFF
        mu.mem_write(load * 16 + 0x822, bytes.fromhex("a10007cb"))  # (rand(): mov ax,[700h] / retf)
        d20 = lambda n: ((n - 1) * 0x8000 + 19) // 20  # (a rand() giving that d20)

        def run(code, **regs):
            self.at += 0x40
            start = CALLER * 16 + self.at
            mu.mem_write(start, code + b"\xf4")
            for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, **regs).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(start, 0, count=20000)
            self.assertEqual(mu.reg_read(r.UC_X86_REG_IP) - self.at, len(code) + 1)

        def seq():
            return struct.unpack("<H", mu.mem_read(TSR * 16 + hdr_off + 8, 2))[0]

        def cast(caster, target, spell, level=5, weapon=False):
            if weapon:  # (ARROW_LEVEL first, as a weapon's spell on a hit: its frame left 4 bytes down)
                run(bytes((0xCD, 0x98, gamepatch.ARROW_LEVEL)) + b"\x90" * 4, ecx=spell, edi=caster)
            mu.mem_write(SS * 16 + BP + 6, struct.pack("<4H", caster, target, spell, level))
            run(bytes((0xCD, 0x98, gamepatch.CAST_SITE)))

        def lands(spell, target, raw):
            """The site run (DI the target, SI the spell): [BP-6] after it, then the stub's AX twice,
            and the entry recorded (None for none)."""
            mu.mem_write(GAME_DS * 16 + 0x700, struct.pack("<H", raw))
            mu.mem_write(SS * 16 + BP - 6, struct.pack("<H", 0x5555))
            before = seq()
            run(hit_patch.replacement, esi=spell, edi=target, eax=0x1111, ebx=0x2222)
            self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_BP, r.UC_X86_REG_SI,
                                                       r.UC_X86_REG_DI, r.UC_X86_REG_AX, r.UC_X86_REG_BX)],
                             [0x800, BP, spell, target, 0x1111, 0x2222])
            kept, = struct.unpack("<H", mu.mem_read(SS * 16 + BP - 6, 2))
            answers = []
            for _ in range(2):
                run(stub_patch.replacement, eax=0x9999)
                answers.append(mu.reg_read(r.UC_X86_REG_AX))
            e = None
            if seq() != before:
                n = struct.unpack("<HHH", mu.mem_read(TSR * 16 + hdr_off + 8, 6))
                e = Entry.parse(bytes(mu.mem_read(RING_SEG * 16 + ring + ((n[0] - 1) % n[2]) * Entry.SIZE,
                                                  Entry.SIZE)))
                e = (e.kind, e.raw) + tuple(e.arg(at) for at in range(6, 0x1C, 2))
            return kept, answers, e

        # Magical Stone (75) by member 2 at monster 40: THAC0 16, +2, AC 4: 10 or more hits
        cast(2, 40, 75)
        self.assertEqual(lands(75, 40, d20(10)), (75, [1, 1], (12, 10, 2, 40, 75, 16, 2, 1, 0, 4, 10, 2, 1)))
        self.assertEqual(struct.unpack("<4H", mu.mem_read(GAME_DS * 16 + 0x600, 8)), (40, 2, 2, 0))
        self.assertEqual(struct.unpack("<3H", mu.mem_read(GAME_DS * 16 + 0x610, 6)), (40, 2, 0))
        self.assertEqual(lands(75, 40, d20(1)), (75, [1, 1], None))  # (one roll a cast)
        cast(2, 40, 75)
        self.assertEqual(lands(75, 40, d20(9)), (0x12, [0, 1], (12, 9, 2, 40, 75, 16, 2, 1, 0, 4, 9, 2, 0)))
        cast(2, 40, 75)
        self.assertEqual(lands(75, 40, d20(1))[1], [0, 1])  # (a natural 1)
        mu.mem_write(0x9000 * 16 + 5 * 0x3A + 0x1F, bytes((30,)))
        cast(2, 40, 75)
        self.assertEqual(lands(75, 40, d20(20))[1], [1, 1])  # (a natural 20, though 28 is needed)
        mu.mem_write(0x9000 * 16 + 5 * 0x3A + 0x1F, bytes((16,)))
        # Acid Arrow (18) at level 7: THAC0 14 (a fighter's), so 8 or more
        cast(2, 40, 18, level=7)
        self.assertEqual(lands(18, 40, d20(8))[2][4:6], (18, 14))
        cast(2, 40, 18, level=7)
        self.assertEqual(lands(18, 40, d20(7))[:2], (0x12, [0, 1]))
        # ... a Scholar's (a preserver, kits on) 1 worse, as its own THAC0 is: 15, so 9 or more
        hdr = TSR * 16 + image.find(HDR_SIG)
        sheets = 0x9800
        mu.mem_write(GAME_DS * 16 + 0x1661, struct.pack("<HH", 0, sheets))
        mu.mem_write(0x9000 * 16 + 5 * 0x3A + 4, struct.pack("<H", 3))  # (creature 5's sheet: 3)
        scholar = bytearray(game.SHEET_SIZE)
        scholar[0x21], scholar[0x24], scholar[0x43] = 11, 7, 1
        mu.mem_write(sheets * 16 + 3 * 0x47, bytes(scholar))
        mu.mem_write(hdr + 270, struct.pack("<H", game.RULE_KITS >> 16))
        cast(2, 40, 18, level=7)
        self.assertEqual(lands(18, 40, d20(9))[2][4:6], (18, 15))
        cast(2, 40, 18, level=7)
        self.assertEqual(lands(18, 40, d20(8))[:2], (0x12, [0, 1]))
        mu.mem_write(hdr + 270, struct.pack("<H", 0))
        # Minute Meteors (33): a missile with its own +2 (in the adjustments): 8 or more
        cast(2, 40, 33)
        self.assertEqual(lands(33, 40, d20(8)), (33, [1, 1], (12, 8, 2, 40, 33, 16, 4, 1, 0, 4, 8, 2, 1)))
        cast(2, 40, 33)
        self.assertEqual(lands(33, 40, d20(7))[:2], (0x12, [0, 1]))  # (not in the table: Acid Arrow's)
        # Chill Touch (3): a touch, STR's +3; a miss puts Acid Arrow's 12h for the dispatch
        cast(2, 40, 3)
        self.assertEqual(lands(3, 40, d20(9)), (0x12, [0, 1], (12, 9, 2, 40, 3, 16, 2, 3, 0, 4, 9, 1, 0)))
        self.assertEqual(mu.mem_read(GAME_DS * 16 + 0x604, 2), struct.pack("<H", 1))  # (kind 1)
        cast(2, 40, 3)
        self.assertEqual(lands(3, 40, d20(10))[:2], (3, [1, 1]))
        cast(2, 41, 3)
        self.assertEqual(lands(3, 41, d20(1)), (3, [1, 1], None))  # (its own side: no roll)
        mu.mem_write(0x9000 * 16 + 8 * 0x3A + 0x1D, bytes((0x09,)))  # (side 1, a bit above the side's 3)
        cast(2, 41, 3)
        self.assertEqual(lands(3, 41, d20(1)), (3, [1, 1], None))  # (its own side still: the low 3 bits)
        mu.mem_write(0x9000 * 16 + 8 * 0x3A + 0x1D, bytes((0x01,)))
        # a monster (40) at member 2: THAC0 13, +2, difficulty 3 - 1, AC 4: 5 or more
        cast(40, 2, 113)
        self.assertEqual(lands(113, 2, d20(5))[2], (12, 5, 40, 2, 113, 13, 2, 3, 2, 4, 5, 1, 1))
        cast(40, 2, 180)
        self.assertEqual(lands(180, 2, d20(4))[:2], (0x12, [0, 1]))
        # none for another spell, another target, a weapon's spell
        cast(2, 40, 71)
        self.assertEqual(lands(71, 40, d20(1)), (71, [1, 1], None))
        cast(2, 40, 75)
        self.assertEqual(lands(75, 41, d20(1)), (75, [1, 1], None))
        self.assertEqual(lands(75, 40, d20(1))[1], [0, 1])  # (still the cast's, at its own target)
        cast(2, 40, 3, weapon=True)
        self.assertEqual(lands(3, 40, d20(1)), (3, [1, 1], None))
        cast(2, 40, 3)  # (the next cast rolls again)
        self.assertEqual(lands(3, 40, d20(1))[1], [0, 1])

    def test_cell_lifebinder(self):
        """CELL_SITE (Cell Adjustment's "push 2 / jmp", 795A2h; [BP+8] the user, DI the target): AX
        1d4 from the game's seed, a Lifebinder's (a druid, kit awake) a d4 more (kits.CELL_MORE), a
        Healer's (a cleric) or Rescuer's (a half-elf cleric/ranger) 1 more (kits.CELL_PLUS),
        back to the routine's "push ax"; recorded (MN_CELL: the healing, then the cure's byte and the
        Lifebinder's die above it)."""
        from dsloader import gamepatch, kits
        mu = self.mu
        image = load_image()
        hdr = TSR * 16 + image.find(HDR_SIG)
        hdr_off, ring = struct.unpack_from("<H", image, 20)[0], struct.unpack_from("<H", image, 16)[0]
        creatures, sheets = 0x8800, 0x8A00
        mu.mem_write(GAME_DS * 16 + 0x1665, struct.pack("<HH", 0, creatures))
        mu.mem_write(GAME_DS * 16 + 0x1661, struct.pack("<HH", 0, sheets))
        rec = bytearray(0x3A)
        rec[4:6] = struct.pack("<H", 5)
        mu.mem_write(creatures * 16 + 5 * 0x3A, bytes(rec))
        things = ((GAME_DS + 0x3972 - 0x4356) & 0xFFFF) * 16 + 0xC36
        mu.mem_write(things + 7 * 3, struct.pack("<Bh", 2, 5))
        back = 0x79617 - (0x795A2 + 3)
        roll = lambda seed: ((((seed * 0x015A4E35 + 1) & 0xFFFFFFFF) >> 16) & 0x7FFF) * 4 // 32768 + 1
        for rules, cls, kit, more in ((game.RULE_KITS, 5, 2, "die"), (game.RULE_KITS, 5, 1, None), (0, 5, 2, None),
                                      (game.RULE_KITS, 1, 2, "plus"), (game.RULE_KITS, (1, 13), 1, "plus"),
                                      (game.RULE_KITS, 1, 3, None)):
            with self.subTest(rules=rules, cls=cls, kit=kit):
                mu.mem_write(hdr + 170, struct.pack("<H", rules & 0xFFFF))
                mu.mem_write(hdr + 270, struct.pack("<H", rules >> 16))
                sheet = bytearray(0x47)
                # (a druid 3: Lifebinder 2, Grove Warden 1; a cleric: Healer 2, Crusader 3; a half-elf
                # cleric/ranger: Rescuer 1)
                first, second = (cls, 0) if isinstance(cls, int) else cls
                sheet[0x21], sheet[0x22], sheet[0x24], sheet[0x25], sheet[0x43] = first, second, 3, 3 if second else 0, kit
                sheet[0x18] = 4 if second else 0
                mu.mem_write(sheets * 16 + 5 * 0x47, bytes(sheet))
                mu.mem_write(SS * 16 + BP + 8, struct.pack("<H", 7))
                seed = 0x12345678
                mu.mem_write(GAME_DS * 16 + 0x4122, struct.pack("<I", seed))
                self.at += 0x200
                start = CALLER * 16 + self.at
                mu.mem_write(start, bytes((0xCD, 0x98, gamepatch.CELL_SITE, 0x90)))
                mu.mem_write(CALLER * 16 + self.at + 3 + back, b"\xf4")
                for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2,
                                        edi=40).items():
                    mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                mu.emu_start(start, CALLER * 16 + self.at + 3 + back)
                one = roll(seed)
                two = roll((seed * 0x015A4E35 + 1) & 0xFFFFFFFF)
                extra = one if more == "die" else kits.CELL_PLUS if more == "plus" else 0
                want = (one + two) if more == "die" else one + extra
                self.assertEqual(mu.reg_read(r.UC_X86_REG_AX), want)
                self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x800)
                n = struct.unpack("<HHH", mu.mem_read(TSR * 16 + hdr_off + 8, 6))
                e = Entry.parse(bytes(mu.mem_read(RING_SEG * 16 + ring + ((n[0] - 1) % n[2]) * Entry.SIZE, Entry.SIZE)))
                self.assertEqual((e.arg(6), e.arg(8), e.arg(0x0A), e.arg(0x0C) >> 8), (40, 7, want, extra))
        self.assertEqual(kits.CELL_MORE, 4)

    def test_turn_undead_manual(self):
        """TURN_SITE (7AE01h, Turn Undead's "mov al,[es:bx+24h]", 4 bytes; ES:BX the undead's sheet,
        [BP+6] the target, [BP+8] the priest, [BP+0Ch] its level, [BP-4] the sheet's number): AD&D's
        table's cell (dicelog's turn_cell) for the hit dice and level. A number: a d20 (rand()) of it
        or more turns (598:3Eh adds Afraid, 17, for 3d4 x 60, then the routine's end, 7AE7Eh); less,
        the failure (7AE75h), and this priest's next try on it this fight ends at once (7AE7Eh), no
        roll; a turning out of a fight forgets the failures. T turns and D destroys (7AE60h), no roll;
        D* destroys and the next 2d4 of its sheet this cast are destroyed with no roll; "---" none.
        Recorded (kind 13: the d20, then caster, target, cell (0 when not looked up), level, HD,
        outcome, rounds, more)."""
        from dsloader import gamepatch
        from dsloader.dicelog import DiceLog
        patch = next(p for p in gamepatch.PATCHES if p.name == "turn_undead_manual")
        self.assertEqual((patch.offset, patch.original.hex(), patch.replacement[2]),
                         (0x7AE01, "268a4724", gamepatch.TURN_SITE))
        self.assertIn("turn_undead_manual", gamepatch.SPELLS_MANUAL)
        mu = self.mu
        image = load_image()
        hdr_off, ring = struct.unpack_from("<H", image, 20)[0], struct.unpack_from("<H", image, 16)[0]
        load = (GAME_DS - 0x4356) & 0xFFFF
        mu.mem_write(load * 16 + 0x822, bytes.fromhex("8b1e02078b8704078306020702cb"))  # (rand(): DS:704h on)
        stub = ((GAME_DS - (0x4356 - 0x428F)) & 0xFFFF) * 16 + 0x3E
        mu.mem_write(stub, bytes.fromhex("5589e5565751061e078d7606bf2006b90700f336a5ff061e0607595f5e5dcb"))
        fight = ((GAME_DS - (0x4356 - 0x377E)) & 0xFFFF) * 16 + 0x19
        die = lambda n, sides: ((n - 1) * 0x8000 + sides - 1) // sides  # (a rand() giving that roll)
        destroy, fail, end = 0x7AE60 - 0x7AE04, 0x7AE75 - 0x7AE04, 0x7AE7E - 0x7AE04

        def seq():
            return struct.unpack("<H", mu.mem_read(TSR * 16 + hdr_off + 8, 2))[0]

        def cast():
            mu.mem_write(SS * 16 + BP + 6, struct.pack("<4H", 2, 40, 190, 3))
            self.at += 0x40
            start = CALLER * 16 + self.at
            mu.mem_write(start, bytes((0xCD, 0x98, gamepatch.CAST_SITE, 0xF4)))
            for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(start, 0, count=20000)

        def turn(hd, level, rolls=(), caster=2, target=40, sheet=7, fighting=1):
            mu.mem_write(GAME_DS * 16 + 0x702, struct.pack("<H", 0) + b"".join(struct.pack("<H", x) for x in rolls))
            mu.mem_write(GAME_DS * 16 + 0x61E, bytes(16))
            mu.mem_write(fight, struct.pack("<H", fighting))
            mu.mem_write(0x9000 * 16 + 0x24, bytes((hd,)))
            mu.mem_write(SS * 16 + BP - 4, struct.pack("<H", sheet))
            mu.mem_write(SS * 16 + BP + 6, struct.pack("<HHHH", target, caster, 0x0777, level))
            self.at += 0x100
            start = CALLER * 16 + self.at
            mu.mem_write(start, patch.replacement)
            for back in (destroy, fail, end):
                mu.mem_write(CALLER * 16 + ((self.at + 3 + back) & 0xFFFF), b"\xf4")
            for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, es=0x9000,
                                    ebx=0, esi=target, edi=0x0777).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            before = seq()
            mu.emu_start(start, 0, count=50000)
            self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_BP, r.UC_X86_REG_SI,
                                                       r.UC_X86_REG_DI, r.UC_X86_REG_BX, r.UC_X86_REG_ES)],
                             [0x800, BP, target, 0x0777, 0, 0x9000])
            way = (mu.reg_read(r.UC_X86_REG_IP) - self.at - 4) & 0xFFFF
            self.assertEqual(seq(), before + 1)
            n = struct.unpack("<HHH", mu.mem_read(TSR * 16 + hdr_off + 8, 6))
            e = Entry.parse(bytes(mu.mem_read(RING_SEG * 16 + ring + ((n[0] - 1) % n[2]) * Entry.SIZE, Entry.SIZE)))
            self.assertEqual(e.kind, 13)
            added = None
            if struct.unpack("<H", mu.mem_read(GAME_DS * 16 + 0x61E, 2))[0]:
                added = struct.unpack("<7H", mu.mem_read(GAME_DS * 16 + 0x620, 14))
            return way, (e.raw,) + tuple(e.arg(at) for at in range(6, 0x16, 2)), added

        # the table's cells, against dicelog's
        cell = lambda hd, level: DiceLog.turn_cell(hd, level)
        self.assertEqual([cell(1, lv) for lv in (1, 2, 3, 4, 6, 8, 14)], [10, 7, 4, 21, 22, 23, 23])
        self.assertEqual([cell(11, lv) for lv in (7, 8, 9, 11, 13, 14, 20)], [0, 20, 19, 16, 13, 10, 10])
        self.assertEqual([cell(5, lv) for lv in (1, 7, 8, 10, 12, 14)], [20, 4, 21, 22, 22, 23])
        self.assertEqual([cell(2, 1), cell(3, 1), cell(4, 3), cell(6, 3), cell(6, 2)], [16, 19, 13, 20, 0])
        # a number: 2 HD at level 3, 10 needed; a 10 turns, Afraid 3d4 (2 + 3 + 4) rounds
        cast()
        self.assertEqual(turn(2, 3, (die(10, 20), die(2, 4), die(3, 4), die(4, 4))),
                         (end, (10, 2, 40, 10, 3, 2, 1, 9, 0), (40, 2, 190, 17, 540, 0, 0)))
        # a 9 fails; the same priest's next try on it ends at once; another priest rolls
        self.assertEqual(turn(2, 3, (die(9, 20),)), (fail, (9, 2, 40, 10, 3, 2, 0, 0, 0), None))
        self.assertEqual(turn(2, 3, (die(20, 20),)), (end, (0, 2, 40, 0, 3, 2, 5, 0, 0), None))
        self.assertEqual(turn(2, 3, (die(10, 20), 0, 0, 0), caster=1)[0], end)
        self.assertEqual(turn(2, 3, (die(10, 20), 0, 0, 0), target=41)[1][6], 1)  # (another target)
        self.assertEqual(turn(2, 3, (), fighting=1)[1][6], 5)
        self.assertEqual(turn(2, 3, (die(10, 20), 0, 0, 0), fighting=0)[1][6], 1)  # (out of a fight: forgotten)
        # combatants past 64 (map things up to 520: the people the Loader adds are past 256), each its own
        self.assertEqual(turn(2, 3, (die(9, 20),), target=300)[0], fail)
        self.assertEqual(turn(2, 3, (), target=300)[1][6], 5)
        self.assertEqual(turn(2, 3, (die(10, 20), 0, 0, 0), target=44)[1][6], 1)  # (not 300's)
        # at night (KIT_OUTDOORS' DN_NIGHT: NIGHT_HD) the undead counts 1 HD more, 13 needed, the HD's high byte
        # saying so
        from dsloader import daynight
        hdr = TSR * 16 + hdr_off
        try:
            mu.mem_write(hdr + 350, bytes((daynight.DN_NIGHT,)))
            way, rec, _ = turn(2, 3, (die(12, 20),), target=45)
            self.assertEqual((way, rec[3], rec[5]), (fail, cell(3, 3), 0x103))
        finally:
            mu.mem_write(hdr + 350, bytes(1))
        self.assertEqual(turn(2, 3, (die(9, 20),), target=519)[0], fail)
        self.assertEqual(turn(2, 3, (die(10, 20), 0, 0, 0), target=519, caster=3)[1][6], 1)  # (another priest)
        self.assertEqual(turn(2, 3, (), target=519)[1][6], 5)
        self.assertEqual(turn(2, 3, (die(9, 20),), target=520)[0], fail)  # (past the map things: no memory)
        self.assertEqual(turn(2, 3, (die(9, 20),), target=520)[1][6], 0)
        self.assertEqual(turn(2, 3, (die(10, 20), 0, 0, 0), fighting=0, target=300)[1][6], 1)  # (forgotten)
        # T, D: no roll
        self.assertEqual(turn(1, 4, (0, 0, 0)), (end, (0, 2, 40, 21, 4, 1, 1, 3, 0), (40, 2, 190, 17, 180, 0, 0)))
        self.assertEqual(turn(1, 6), (destroy, (0, 2, 40, 22, 6, 1, 2, 0, 0), None))
        # "---": nothing
        self.assertEqual(turn(6, 2), (end, (0, 2, 40, 0, 2, 6, 6, 0, 0), None))
        # D*: 2d4 (1 + 2) more of sheet 7 this cast, with no roll; then its own D* again
        self.assertEqual(turn(1, 9, (die(1, 4), die(2, 4)), target=41), (destroy, (0, 2, 41, 23, 9, 1, 3, 0, 3), None))
        self.assertEqual(turn(2, 3, target=42), (destroy, (0, 2, 42, 0, 3, 2, 4, 0, 2), None))
        self.assertEqual(turn(2, 3, (die(9, 20),), target=43, sheet=8)[0], fail)  # (another kind)
        self.assertEqual(turn(2, 3, target=44)[1][6:], (4, 0, 1))
        self.assertEqual(turn(2, 3, target=45)[1][6:], (4, 0, 0))
        self.assertEqual(turn(2, 3, (die(9, 20),), target=46)[1][6], 0)
        self.assertEqual(turn(1, 9, (die(4, 4), die(4, 4)), target=47)[1][6:], (3, 0, 8))
        cast()  # (a new cast: none more)
        self.assertEqual(turn(2, 3, (die(9, 20),), target=48)[1][6], 0)

    def test_flame_arrow_count(self):
        """FLAME_SITE (7567Fh, the cast's tail's "mov dl,[es:bx]", the record's +0, its bits 2-7 the
        casts): Flame Arrow (28, [BP+0Ah]) one for every five of the cast's levels ([BP+0Ch]), at
        least one; any other spell its record's byte."""
        from dsloader import gamepatch
        patch = next(p for p in gamepatch.PATCHES if p.name == "flame_arrow_count")
        self.assertEqual((patch.offset, patch.original.hex(), patch.replacement[2]),
                         (0x7567F, "268a17", gamepatch.FLAME_SITE))
        self.assertIn("flame_arrow_count", gamepatch.SPELLS_MANUAL)
        mu = self.mu
        mu.mem_write(0x9000 * 16 + 0x30, bytes((0x0E,)))
        def count(spell, level):
            mu.mem_write(SS * 16 + BP + 0x0A, struct.pack("<HH", spell, level))
            self.at += 0x20
            start = CALLER * 16 + self.at
            mu.mem_write(start, patch.replacement + b"\xf4")
            for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, es=0x9000,
                                    ebx=0x30, eax=0x1234, edx=0xAB00).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(start, 0, count=200)
            self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_AX, r.UC_X86_REG_DH,
                                                       r.UC_X86_REG_IP)], [0x800, 0x1234, 0xAB, self.at + 4])
            return mu.reg_read(r.UC_X86_REG_DL)
        self.assertEqual([count(28, lv) >> 2 for lv in (1, 4, 5, 9, 10, 15, 22)], [1, 1, 1, 1, 2, 3, 4])
        self.assertEqual(count(75, 10), 0x0E)

    def test_hold_undead_level(self):
        """HOLD_HD (7A345h, the undead's "test word [bp+0Eh],100h", 5 bytes; SI the spell, DI the
        target's thing, [BP+14h] the caster's level): Hold Undead (31) on an undead of more levels
        than the caster's (its sheet's, SHEET_LEVEL's) immune (7A1F0h); else the game's test: the
        bit set, immune; clear, on to the next (7A34Fh)."""
        from dsloader import gamepatch
        patch = next(p for p in gamepatch.PATCHES if p.name == "hold_undead_level")
        self.assertEqual((patch.offset, patch.replacement[2]), (0x7A345, gamepatch.HOLD_HD_SITE))
        mu = self.mu
        things = (GAME_DS + 0x3972 - 0x4356) * 16 + 0xC36
        mu.mem_write(things + 40 * 3, struct.pack("<BH", 2, 7))
        mu.mem_write(things + 41 * 3, struct.pack("<BH", 1, 7))  # (not a creature)
        mu.mem_write(GAME_DS * 16 + 0x1665, struct.pack("<HH", 0, 0x9000))
        mu.mem_write(GAME_DS * 16 + 0x1661, struct.pack("<HH", 0, 0xA000))
        mu.mem_write(0x9000 * 16 + 7 * 0x3A + 4, struct.pack("<H", 3))  # (creature 7: sheet 3)
        immune, on = (0x7A1F0 - 0x7A345) & 0xFFFF, 0x7A34F - 0x7A345
        def hold(spell, caster, sheet, flags=0, thing=40):
            race, classes, levels = sheet
            mu.mem_write(0xA000 * 16 + 3 * 0x47 + 0x18, bytes((race,)))
            mu.mem_write(0xA000 * 16 + 3 * 0x47 + 0x21, bytes(classes) + bytes(levels))
            mu.mem_write(SS * 16 + BP + 0x0E, struct.pack("<H", flags))
            mu.mem_write(SS * 16 + BP + 0x14, struct.pack("<H", caster))
            self.at += 0x80
            start = CALLER * 16 + self.at
            mu.mem_write(start, patch.replacement)
            for back in (on, immune):
                mu.mem_write(CALLER * 16 + ((self.at + back) & 0xFFFF), b"\xf4")
            for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, eax=0x1234,
                                    ebx=0x2222, es=0x4444, esi=spell, edi=thing).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(start, 0, count=500)
            self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_AX, r.UC_X86_REG_BX, r.UC_X86_REG_ES,
                                                       r.UC_X86_REG_SP, r.UC_X86_REG_SI, r.UC_X86_REG_DI)],
                             [0x1234, 0x2222, 0x4444, 0x800, spell, thing])
            return (mu.reg_read(r.UC_X86_REG_IP) - self.at - 1) & 0xFFFF
        skeleton = (3, (4, 0, 0), (6, 0, 0))  # (a 6th-level undead fighter, its race not human)
        self.assertEqual(hold(31, 6, skeleton), on)
        self.assertEqual(hold(31, 9, skeleton), on)
        self.assertEqual(hold(31, 5, skeleton), immune)
        self.assertEqual(hold(31, 5, (3, (4, 1, 0), (2, 6, 0))), immune)  # (its highest class's)
        self.assertEqual(hold(31, 5, (3, (4, 0, 0), (2, 6, 0))), on)  # (a level with no class: none)
        self.assertEqual(hold(31, 5, (3, (0, 0, 0), (8, 0, 0))), immune)  # (classless: its hit dice)
        self.assertEqual(hold(31, 5, (1, (0, 0, 0), (8, 0, 0))), immune)  # (a human's +24h)
        self.assertEqual(hold(40, 1, skeleton), on)  # (another spell)
        self.assertEqual(hold(40, 9, skeleton, flags=0x100), immune)  # (the game's test)
        self.assertEqual(hold(31, 9, skeleton, flags=0x100), immune)
        self.assertEqual(hold(31, 1, skeleton, flags=0x0FF), immune)
        self.assertEqual(hold(31, 1, skeleton, thing=41), on)  # (no creature: as before)

    def test_npp_save(self):
        """NS_NPP (7A7E9h, "add sp,4 / push 6 / push 27h", the charge's two arguments still on the
        stack): the save made through its stub (5B8:2Fh) with the game's arguments (SI, DI, 27h, 6),
        Vampiric Touch's own record's save byte made 21h for the call only; then on at 7A7F9h with
        the two arguments taken off and AX the save's. Nothing is written past the records' room
        (record 212, where a copy had gone, is left alone), with the room made or not."""
        from dsloader import gamepatch
        mu = self.mu
        records = ((GAME_DS - (0x4356 - 0x3CB4)) & 0xFFFF) * 16 + 0x30
        touch = bytes(range(0x1F)) + bytes((0xA0,))
        mu.mem_write(records + 0x27 * 0x20, touch)
        past = bytes(range(0x40, 0x60))
        mu.mem_write(records + 0xD4 * 0x20, past)
        stub = ((GAME_DS - (0x4356 - 0x42AB)) & 0xFFFF) * 16 + 0x2F
        # the save's stand-in: its arguments kept at DS:600h, AX the record's save byte, its level above
        mu.mem_write(stub, bytes.fromhex(
            "558bec0653" "8b5e06891e0006" "8b5e08891e0206" "8b5e0a891e0406"
            "8cd82da2068ec0" "c1e305" "268a474f" "8a660c" "5b075dcb"))
        def save():
            self.at += 0x20
            start = CALLER * 16 + self.at
            mu.mem_write(start, bytes((0xCD, 0x98, gamepatch.NS_NPP)) + b"\x90" * 4)
            mu.mem_write(SS * 16 + 0x7FC, struct.pack("<HH", 0x1234, 0x2A))
            for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x7FC, ebp=BP, eflags=IF | 2,
                                    esi=0x0005, edi=0x0007, eax=0x9999).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(start, start + 3 + (0x7A7F9 - 0x7A7EC))
            self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_BP, r.UC_X86_REG_SI,
                                                       r.UC_X86_REG_DI, r.UC_X86_REG_CS)],
                             [0x800, BP, 5, 7, CALLER])
            return mu.reg_read(r.UC_X86_REG_AX), struct.unpack("<3H", bytes(mu.mem_read(GAME_DS * 16 + 0x600, 6)))
        for moved in (0, 1):
            self.moved(moved)
            self.assertEqual(save(), (0x0621, (5, 7, 0x27)))
            self.assertEqual(bytes(mu.mem_read(records + 0x27 * 0x20, 0x20)), touch)
            self.assertEqual(bytes(mu.mem_read(records + 0xD4 * 0x20, 0x20)), past)

    def test_script_request(self):
        """REQ_SITE (7FF42h, "mov bx,[bp+6] / dec bx" in the REQUEST routine): the request recorded
        (kind 6, the request as its value, the frame for who and the two values), then BX the
        request less 1, as the game's two instructions leave it."""
        from dsloader import gamepatch
        mu = self.mu
        image = load_image()
        hdr_off, ring = struct.unpack_from("<H", image, 20)[0], struct.unpack_from("<H", image, 16)[0]
        mu.mem_write(SS * 16 + BP + 6, struct.pack("<4H", 8, 0x7FFE, 1, 0))
        self.at += 0x20
        start = CALLER * 16 + self.at
        mu.mem_write(start, bytes((0xCD, 0x98, gamepatch.REQ_SITE, 0x90)))
        for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, eax=0x1111,
                                esi=0x2222).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(start, start + 4)
        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_BX, r.UC_X86_REG_AX,
                                                   r.UC_X86_REG_SI)], [0x800, 7, 0x1111, 0x2222])
        seq, _, nent = struct.unpack("<HHH", mu.mem_read(TSR * 16 + hdr_off + 8, 6))
        e = Entry.parse(bytes(mu.mem_read(RING_SEG * 16 + ring + ((seq - 1) % nent) * Entry.SIZE, Entry.SIZE)))
        self.assertEqual((e.kind, e.raw, e.arg(8), e.arg(0x0A), e.arg(0x0C)), (6, 8, 0x7FFE, 1, 0))

    def test_spell_cast(self):
        """CAST_SITE (772AAh, "mov cx,[bp+6]" in the routine casting a spell or a power): the cast
        recorded (kind 8, the spell as its value, the frame for the caster and the target), then CX
        the caster, as the game's instruction leaves it."""
        from dsloader import gamepatch
        self.assertEqual(next(p for p in gamepatch.PATCHES if p.name == "spell_cast").offset, 0x772AA)
        mu = self.mu
        image = load_image()
        hdr_off, ring = struct.unpack_from("<H", image, 20)[0], struct.unpack_from("<H", image, 16)[0]
        mu.mem_write(SS * 16 + BP + 6, struct.pack("<3H", 2, 0x29, 11))
        self.at += 0x20
        start = CALLER * 16 + self.at
        mu.mem_write(start, bytes((0xCD, 0x98, gamepatch.CAST_SITE)))
        for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, eax=0x1111,
                                ecx=0x3333, esi=0x2222).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(start, start + 3)
        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_CX, r.UC_X86_REG_AX,
                                                   r.UC_X86_REG_SI)], [0x800, 2, 0x1111, 0x2222])
        seq, _, nent = struct.unpack("<HHH", mu.mem_read(TSR * 16 + hdr_off + 8, 6))
        e = Entry.parse(bytes(mu.mem_read(RING_SEG * 16 + ring + ((seq - 1) % nent) * Entry.SIZE, Entry.SIZE)))
        self.assertEqual((e.kind, e.raw, e.arg(6), e.arg(8)), (8, 11, 2, 0x29))

    def test_games_rest(self):
        """REST_SITE (806C3h, "mov ax,si / imul ax,ax,3Ah" in the game's rest, each member's turn):
        recorded as request 0 (kind 6), then AX the member times 3Ah, as the game's instructions
        leave it; the other registers kept."""
        from dsloader import gamepatch
        patch = next(p for p in gamepatch.PATCHES if p.name == "game_rest")
        self.assertEqual((patch.offset, len(patch.replacement)), (0x806C3, 5))
        mu = self.mu
        image = load_image()
        hdr_off, ring = struct.unpack_from("<H", image, 20)[0], struct.unpack_from("<H", image, 16)[0]
        self.at += 0x20
        start = CALLER * 16 + self.at
        mu.mem_write(start, patch.replacement)
        for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, eax=0x1111,
                                ecx=0x3333, esi=2).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(start, start + 5)
        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_AX, r.UC_X86_REG_CX,
                                                   r.UC_X86_REG_SI)], [0x800, 2 * 0x3A, 0x3333, 2])
        seq, _, nent = struct.unpack("<HHH", mu.mem_read(TSR * 16 + hdr_off + 8, 6))
        e = Entry.parse(bytes(mu.mem_read(RING_SEG * 16 + ring + ((seq - 1) % nent) * Entry.SIZE, Entry.SIZE)))
        self.assertEqual((e.kind, e.raw), (6, 0))

    def test_harm_damage(self):
        """AREA_DMG (754ECh, "mov [bp-12h],ax" after a spell's damage roll; [BP-18h] the one it reaches,
        SI its caster, DI the spell): Harm's damage the target's hit points less 1d4 (none below 0), with
        the new spells on, and the most it could roll ([BP-14h], a helpless target's) the same; any
        other spell, or the rule off, the roll kept."""
        from dsloader import gamepatch, game
        patch = next(p for p in gamepatch.PATCHES if p.name == "area_damage")
        self.assertEqual((patch.offset, patch.replacement[2]), (0x754EC, gamepatch.AREA_DMG))
        mu = self.mu
        things = (GAME_DS + 0x3972 - 0x4356) * 16 + 0xC36
        mu.mem_write(things + 40 * 3, struct.pack("<BH", 2, 7))
        mu.mem_write(things, struct.pack("<BH", 2, 0))
        mu.mem_write(GAME_DS * 16 + 0x1665, struct.pack("<HH", 0, 0x9000))
        mu.mem_write(0x9000 * 16, struct.pack("<h", 31))
        def damage(spell, hp, roll=18, rules=32):
            self.rules(rules)
            mu.mem_write(0x9000 * 16 + 7 * 0x3A, struct.pack("<h", hp))
            self.at += 0x20
            start = CALLER * 16 + self.at
            mu.mem_write(start, patch.replacement)
            for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, eax=roll,
                                    ebx=0x2222, esi=9, edi=spell, es=0x4444).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.mem_write(SS * 16 + BP - 0x18, struct.pack("<hh", 40, 0) + struct.pack("<h", 27))
            mu.emu_start(start, start + 3)
            self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_BX, r.UC_X86_REG_SI,
                                                       r.UC_X86_REG_DI, r.UC_X86_REG_ES)],
                             [0x800, 0x2222, 9, spell, 0x4444])
            dealt, most = struct.unpack("<hh", mu.mem_read(SS * 16 + BP - 0x12, 2) + mu.mem_read(SS * 16 + BP - 0x14, 2))
            return dealt, most
        for _ in range(8):
            dealt, most = damage(game.HARM_SPELL, 96)
            self.assertIn(dealt, range(92, 96))
            self.assertEqual(most, dealt)
        self.assertEqual(damage(game.HARM_SPELL, 1), (0, 0))
        self.assertEqual(damage(game.HARM_SPELL, 96, rules=0), (18, 27))
        self.assertEqual(damage(game.HEAL_SPELL, 96), (18, 27))

    def test_acid_sites(self):
        """Acid burning each round: ACID_ROUNDS (76525h, the routine adding an effect: [BP+0Ch] the
        effect, [BP+0Eh] its time) makes an Acid's seconds rounds as charges (negative: 1 a started
        minute), others kept, and returns the compare with -9999's flags; ACID_BURN (78982h) notes
        a burn, which ACID_ONCE (78DEFh) then answers "no effect" once (ZF set), else compares
        [BP-1Eh]; ACID_USE (76808h) makes a call spending Acid's charges return at once (its IP
        moved to the routine's end) unless ACID_ROUND made it."""
        from dsloader import gamepatch
        mu = self.mu
        patches = {p.name: p for p in gamepatch.PATCHES}
        def run(name, until=None):
            self.at += 0x200
            start = CALLER * 16 + self.at
            code = patches[name].replacement
            mu.mem_write(start, code)
            for reg, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
            mu.emu_start(start, start + (until or len(code)))
            return mu.reg_read(r.UC_X86_REG_EFLAGS), mu.reg_read(r.UC_X86_REG_IP) - self.at
        def rounds(effect, time):
            mu.mem_write(SS * 16 + BP + 0x0C, struct.pack("<Bxi", effect, time))
            flags, _ = run("acid_rounds")
            return struct.unpack("<i", mu.mem_read(SS * 16 + BP + 0x0E, 4))[0], flags
        self.assertEqual(rounds(1, 221)[0], -4)
        self.assertEqual(rounds(1, 60)[0], -1)
        self.assertEqual(rounds(1, 1)[0], -1)
        self.assertEqual(rounds(1, 100000)[0], -127)
        self.assertEqual(rounds(1, -3)[0], -3)  # (charges already)
        self.assertEqual(rounds(34, 221)[0], 221)  # (not Acid)
        time, flags = rounds(1, -9999)
        self.assertEqual((time, flags & 0x40), (-9999, 0x40))  # (permanent: the compare's ZF)
        self.assertEqual(rounds(34, 221)[1] & 0x40, 0)
        # a burn: its damage puts no effect on, once
        mu.mem_write(SS * 16 + BP - 0x1E, struct.pack("<H", 1))
        mu.mem_write(SS * 16 + BP + 6, struct.pack("<H", 0x2C))
        run("acid_burn")
        self.assertEqual(mu.reg_read(r.UC_X86_REG_SI), 0x2C)
        self.assertEqual(run("acid_once")[0] & 0x40, 0x40)
        self.assertEqual(run("acid_once")[0] & 0x40, 0)
        # Acid's charges spent by the game's own calls: none (out at once); another effect's, on
        mu.mem_write(SS * 16 + BP + 6, struct.pack("<HH", 0x2C, 1))
        _, ip = run("acid_use", until=3 + 0x768FE - 0x7680B)
        self.assertEqual(ip, 3 + 0x768FE - 0x7680B)
        mu.mem_write(SS * 16 + BP + 6, struct.pack("<HH", 0x2C, 2))
        _, ip = run("acid_use")
        self.assertEqual((ip, mu.reg_read(r.UC_X86_REG_DI)), (3, 0x2C))

    def test_backstab_dice(self):
        """STAB_ROLL (58A29h, AX the damage rolled, [BP-12h] what it added to the dice) keeps the
        dice's sum and returns "cmp word [bp+16h],1"'s flags; STAB_TIMES (58A80h, AX the
        multiplier, [BP-4] the damage): Thieves as in AD&D (always on: its bit clear too), the dice
        added again for each time past the first; a miss (0) stays 0; an Assassin's multiplier one
        more (kits.backstab_times)."""
        from dsloader import gamepatch, kits
        mu = self.mu
        patches = {p.name: p for p in gamepatch.PATCHES}
        def run(name, ax):
            self.at += 0x200
            start = CALLER * 16 + self.at
            code = patches[name].replacement
            mu.mem_write(start, code)
            for reg, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eax=ax,
                                   eflags=IF | 2).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
            mu.emu_start(start, start + len(code))
            return mu.reg_read(r.UC_X86_REG_EFLAGS)
        def stab(rules_hi, rolled, bonus, damage, times, mode=1, made=0):
            self.rules_merged(rules_hi)
            mu.mem_write(SS * 16 + BP - 0x14, struct.pack("<h", made))  # (the round's attacks so far)
            mu.mem_write(SS * 16 + BP - 0x12, struct.pack("<h", bonus))
            mu.mem_write(SS * 16 + BP + 0x16, struct.pack("<H", mode))
            flags = run("stab_roll", rolled)
            mu.mem_write(SS * 16 + BP - 4, struct.pack("<h", damage))  # (after the STR bonus)
            run("stab_times", times)
            return struct.unpack("<h", mu.mem_read(SS * 16 + BP - 4, 2))[0], flags
        # 1d8 rolled 5, -1 bone: 4; +12 STR: 16; x3
        self.assertEqual(stab(128, 4, -1, 16, 3)[0], 26)  # (5 x 3 - 1 + 12)
        self.assertEqual(stab(0, 4, -1, 16, 3)[0], 26)
        self.assertEqual(stab(128, 4, -1, 0, 3)[0], 0)
        self.assertEqual(stab(128, 4, -1, 16, 3, made=1)[0], 16)  # (the round's second attack: AD&D's one)
        self.assertEqual(stab(0, 4, -1, 16, 3, made=1)[0], 16)
        self.assertEqual(stab(128, 4, -1, 16, 3, mode=1)[1] & 0x40, 0x40)  # (melee: ZF)
        self.assertEqual(stab(128, 4, -1, 16, 3, mode=2)[1] & 0x40, 0)
        self.assertEqual([kits.backstab_times(k, 5) for k in (kits.ASSASSIN, kits.SWASHBUCKLER, 0)], [6, 5, 5])

    def test_enlarge_dice(self):
        """ENL_SITE (7C246h, AX the Enlarges' levels, SI the damage after STR): with STAB_ROLL's dice
        (RULE_HI_ENLARGE, 512, always on: its bit clear the same), only the dice, rounded up, the rest
        added once, and the kept dice made the enlarged ones (a backstab then multiplies those); the
        dice used once; without dice, the game's (100 + 10 a level)% of it all, rounded down."""
        from dsloader import gamepatch
        mu = self.mu
        patches = {p.name: p for p in gamepatch.PATCHES}
        def run(name, regs):
            self.at += 0x200
            start = CALLER * 16 + self.at
            code = patches[name].replacement
            mu.mem_write(start, code)
            for reg, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, **regs).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
            mu.emu_start(start, start + len(code))
        def enlarge(rules_hi, levels, damage, rolled=None, bonus=-1, times=3):
            self.rules_merged(rules_hi)
            if rolled is not None:  # (the hit's roll: STAB_ROLL keeps its dice)
                mu.mem_write(SS * 16 + BP - 0x12, struct.pack("<h", bonus))
                mu.mem_write(SS * 16 + BP + 0x16, struct.pack("<H", 1))
                run("stab_roll", dict(eax=rolled))
            mu.mem_write(SS * 16 + BP - 4, struct.pack("<H", 0))  # (no Graft Weapon: psionicbook's graft follows here)
            run("enlarge_dice", dict(eax=levels, esi=damage))
            si = mu.reg_read(r.UC_X86_REG_SI)
            mu.mem_write(SS * 16 + BP - 0x14, struct.pack("<h", 0))
            mu.mem_write(SS * 16 + BP - 4, struct.pack("<h", si))
            mu.mem_write(SS * 16 + BP + 0x0E, struct.pack("<H", 9))  # (not a party member)
            run("stab_times", dict(eax=times))
            return si, struct.unpack("<h", mu.mem_read(SS * 16 + BP - 4, 2))[0]
        # 1d8 rolled 5, -1 bone: 4; +12 STR: 16; Enlarge level 4 (x140%)
        self.assertEqual(enlarge(0, 4, 16, rolled=4)[0], 18)  # (the bit clear: 5 x 1.4 = 7: +2)
        self.assertEqual(enlarge(512, 4, 16, rolled=4)[0], 18)  # (5 x 1.4 = 7: +2)
        self.assertEqual(enlarge(512, 3, 16, rolled=4)[0], 18)  # (5 x 1.3 = 6.5, up to 7)
        self.assertEqual(enlarge(512, 4, 16)[0], 22)  # (no dice since the last: the game's)
        self.assertEqual(enlarge(512 | 128, 4, 16, rolled=4), (18, 32))  # (backstab: 7 x 3 - 1 + 12)

    def test_regeneration(self):
        """REGEN_SITE (228BFh, after the game's "div ebx" by 300: EAX the 300s, EDX the rest, CX the
        member): AX the hit points, (26 - CON) x 600 seconds a hit point (RULE_HI_CON, 1024, always
        on: its bit clear the same; the game's 1 a 300 seconds gone with the switch), the rest kept
        for the member's next; DX the member x 3Ah, as the game's own two instructions left it."""
        from dsloader import gamepatch
        patch = next(p for p in gamepatch.PATCHES if p.name == "regen_rate")
        self.assertEqual((patch.offset, patch.replacement[2]), (0x228BF, gamepatch.REGEN_SITE))
        mu = self.mu
        mu.mem_write(GAME_DS * 16 + 0x1665, struct.pack("<HH", 0, 0x9000))
        def regen(rules_hi, member, con, seconds):
            self.rules_hi(rules_hi)
            mu.mem_write(0x9000 * 16 + member * 0x3A + 0x24, bytes((con,)))
            self.at += 0x20
            start = CALLER * 16 + self.at
            mu.mem_write(start, patch.replacement)
            for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2,
                                    eax=(seconds // 300) & 0xFFFFFFFF, edx=seconds % 300, ecx=member,
                                    ebx=300).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(start, start + len(patch.replacement))
            self.assertEqual(mu.reg_read(r.UC_X86_REG_DX), member * 0x3A)
            self.assertEqual(mu.reg_read(r.UC_X86_REG_EBX), 300)
            return mu.reg_read(r.UC_X86_REG_AX)
        self.assertEqual(regen(0, 0, 20, 3599), 0)  # (an hour a hit point at CON 20)
        self.assertEqual(regen(1024, 0, 20, 0), 0)  # (none more: the bit clear kept the 3599 too)
        self.assertEqual(regen(1024, 0, 20, 301), 1)  # (the 3599 kept: 3900 seconds)
        self.assertEqual(regen(1024, 0, 20, 3300), 1)  # (300 + 3300)
        self.assertEqual(regen(1024, 1, 25, 1800), 3)  # (10 minutes at CON 25; each member its own)
        self.assertEqual(regen(1024, 2, 22, 8 * 3600), 12)  # (a night's rest: 40 minutes at 22)
        self.assertEqual(regen(1024, 3, 23, (-600) & 0xFFFFFFFF), 0)  # (the clock gone back)

    def test_dwarves_poison_saves(self):
        """RACE_SAVE (79F3Dh, the save modifiers' "cmp word [bp+12h],1 / jnz", 41 bytes; SI the modifier,
        [BP+12h] the save, [BP+14h] the spell, [BP-4] its kinds, [BP-0Eh] the sheet, [BP-0Ah] the creature)
        and CON_SAVE (5EAA1h, AX the CON): Dark Sun's racial bonus of a dwarf or halfling (Tables 9 and 11,
        found by the Preserver Engine's team) against rods, staves and wands, poison and wizard spells, CON's
        adjustment none then; with RULE_HI_CON clear the game's CON x 2 / 7 on the paralysis/poison/death
        save alone and CON's adjustment too. Out at the CON getter's call (79F66h) for that save, past it
        (79F6Fh) for the rest."""
        from dsloader import gamepatch
        race = next(p for p in gamepatch.PATCHES if p.name == "race_save")
        con = next(p for p in gamepatch.PATCHES if p.name == "con_save")
        self.assertEqual((race.offset, race.replacement[2]), (0x79F3D, gamepatch.RACE_SAVE_SITE))
        self.assertEqual((con.offset, con.replacement[2]), (0x5EAA1, gamepatch.CON_SITE))
        mu = self.mu
        ppd, rest = 0x79F66 - 0x79F3D, 0x79F6F - 0x79F3D
        mu.mem_write(GAME_DS * 16 + 0x810, bytes(range(26)))  # (CON's adjustment: the CON itself, to tell)
        mu.mem_write(SS * 16 + BP - 0x0E, struct.pack("<HH", 0x100, 0xA000))
        mu.mem_write(SS * 16 + BP - 0x0A, struct.pack("<HH", 0x200, 0x9000))

        def run(code, outs, **regs):
            self.at += 0x40
            start = CALLER * 16 + self.at
            mu.mem_write(start, code)
            for back in outs:  # (a HLT at each way out)
                mu.mem_write(start + back, b"\xf4")
            for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, es=0x4444,
                                    **regs).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(start, 0, count=300)
            self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_BP, r.UC_X86_REG_ES)],
                             [0x800, BP, 0x4444])
            return mu.reg_read(r.UC_X86_REG_IP) - self.at - 1

        def save(rules_hi, kind, spell, kinds, race_no, con_score):
            """(the bonus added to SI, the way out, CON's adjustment then; None past the CON getter)."""
            self.rules_hi(rules_hi)
            mu.mem_write(SS * 16 + BP + 0x12, struct.pack("<Hh", kind, spell))
            mu.mem_write(SS * 16 + BP - 4, struct.pack("<H", kinds))
            mu.mem_write(0xA000 * 16 + 0x100 + 0x18, bytes((race_no,)))
            mu.mem_write(0x9000 * 16 + 0x200 + 0x24, bytes((con_score,)))
            out = run(race.replacement, (ppd, rest), esi=100, eax=0x1234)
            self.assertEqual(mu.reg_read(r.UC_X86_REG_AX), 0x1234)
            bonus = mu.reg_read(r.UC_X86_REG_SI) - 100
            if out != ppd:
                return bonus, out, None
            run(con.replacement, (len(con.replacement),), eax=con_score)
            return bonus, out, mu.reg_read(r.UC_X86_REG_AL)
        on = 1024
        # (Dark Sun's: rod, staff, wand whatever the spell; poison; a wizard spell, the new ones too)
        self.assertEqual(save(on, 2, -1, 0, 2, 17), (4, rest, None))
        self.assertEqual(save(on, 1, 57, 1, 2, 17), (4, ppd, 0))  # (a poison: no CON adjustment)
        self.assertEqual(save(on, 5, 10, 0, 6, 21), (5, rest, None))  # (a wizard spell)
        self.assertEqual(save(on, 5, 198, 0, 6, 25), (5, rest, None))  # (a new one; a halfling's most 5)
        self.assertEqual(save(on, 5, 198, 0, 2, 25), (6, rest, None))  # (a dwarf's 6)
        self.assertEqual(save(on, 5, 120, 0, 2, 17), (0, rest, None))  # (a priest's spell: none)
        self.assertEqual(save(on, 1, 120, 0, 2, 17), (0, ppd, 17))  # (paralysis, death: CON's adjustment)
        self.assertEqual(save(on, 1, -1, 0, 6, 3), (0, ppd, 3))  # (CON 3: none)
        self.assertEqual(save(on, 1, 57, 1, 1, 17), (0, ppd, 17))  # (a human)
        self.assertEqual([save(on, 2, -1, 0, 2, c)[0] for c in (3, 4, 6, 7, 10, 11, 14, 15, 18, 19, 21, 22, 24)],
                         [0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6])
        # (the game's, the rule off: CON x 2 / 7 on paralysis/poison/death alone, CON's adjustment too)
        self.assertEqual(save(0, 1, -1, 0, 2, 17), (4, ppd, 17))
        self.assertEqual(save(0, 1, 57, 1, 6, 18), (5, ppd, 18))
        self.assertEqual(save(0, 2, -1, 0, 2, 17), (0, rest, None))
        self.assertEqual(save(0, 1, 57, 1, 1, 17), (0, ppd, 17))

    def test_wall_damage(self):
        """WALL_DMG for Wall of Thorns' damage (761A9h; DI the spell, keyed in its own ground
        picture's entry; each creature on its own, SI): 8 + the creature's AC (its sheet's, at
        least 1; the most, [BP-8], the same); recorded (kind 9: the damage | the spell << 8, the
        creature the extra, with the AC + 80h in its high byte). Blade Barrier's, the fire walls',
        any other spell's, or with the rule off: the roll kept."""
        from dsloader import gamepatch, game
        patch = next(p for p in gamepatch.PATCHES if p.name == "wall_damage")
        mu = self.mu
        image = load_image()
        hdr_off, ring = struct.unpack_from("<H", image, 20)[0], struct.unpack_from("<H", image, 16)[0]
        def run(code, regs):
            self.at += 0x20
            start = CALLER * 16 + self.at
            mu.mem_write(start, code)
            for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, **regs).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(start, start + len(code))
            self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x800)
        def damage(spell=54, roll=16, rules=32, who=40):
            self.rules(rules)
            mu.mem_write(SS * 16 + BP - 8, struct.pack("<h", 22))
            seq_before = struct.unpack("<H", mu.mem_read(TSR * 16 + hdr_off + 8, 2))[0]
            run(patch.replacement, dict(eax=roll, ebx=0x2222, ecx=0x3333, esi=who, edi=spell, es=0x4444))
            self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_BX, r.UC_X86_REG_CX, r.UC_X86_REG_SI,
                                                       r.UC_X86_REG_DI, r.UC_X86_REG_ES)],
                             [0x2222, 0x3333, who, spell, 0x4444])
            dealt, most = struct.unpack("<hh", mu.mem_read(SS * 16 + BP - 6, 2) + mu.mem_read(SS * 16 + BP - 8, 2))
            self.assertEqual(mu.reg_read(r.UC_X86_REG_AX), dealt)
            seq, _, nent = struct.unpack("<HHH", mu.mem_read(TSR * 16 + hdr_off + 8, 6))
            entry = None
            if seq != seq_before:
                e = Entry.parse(bytes(mu.mem_read(RING_SEG * 16 + ring + ((seq - 1) % nent) * Entry.SIZE, Entry.SIZE)))
                entry = (e.kind, e.raw, e.extra)
            return dealt, most, entry
        for spell in (54, 137, game.BLADE_SPELL):  # (their own dice, rolled by the game)
            self.assertEqual(damage(spell), (16, 22, None))
        # (Wall of Thorns: 8 + the creature's AC, its sheet's +27h: creature 7, sheet 3, AC 4)
        things = (GAME_DS + 0x3972 - 0x4356) * 16 + 0xC36
        mu.mem_write(things + 40 * 3, struct.pack("<BH", 2, 7))
        mu.mem_write(GAME_DS * 16 + 0x1665, struct.pack("<HH", 0, 0x9000))
        mu.mem_write(0x9000 * 16 + 7 * 0x3A + 4, struct.pack("<H", 3))
        mu.mem_write(GAME_DS * 16 + 0x1661, struct.pack("<HH", 0, 0x9400))
        mu.mem_write(0x9400 * 16 + 3 * 0x47 + 0x27, struct.pack("b", 4))
        self.assertEqual(damage(spell=game.THORNS_SPELL), (12, 12, (9, 12 | game.THORNS_SPELL << 8, 40 | (4 + 0x80) << 8)))
        mu.mem_write(0x9400 * 16 + 3 * 0x47 + 0x27, struct.pack("b", -9))  # (AC -9: at least 1)
        self.assertEqual(damage(spell=game.THORNS_SPELL), (1, 1, (9, 1 | game.THORNS_SPELL << 8, 40 | (-9 + 0x80) << 8)))
        # (a 10th-level gladiator: its optimisation, 2, only in armour: PROBE_WORN, ARMOUR_WORN)
        sheet = 0x9400 * 16 + 3 * 0x47
        mu.mem_write(sheet + 0x27, struct.pack("b", 4))
        mu.mem_write(sheet + 0x12, struct.pack("<H", 0x40))
        mu.mem_write(sheet + 0x21, bytes([10]))
        mu.mem_write(sheet + 0x24, bytes([10]))
        self.assertEqual(damage(spell=game.THORNS_SPELL)[:2], (12, 12))  # nothing worn
        mu.mem_write(things + 41 * 3, struct.pack("<BH", 1, 4))  # item 4: chest armour, AC 0 and no plus
        mu.mem_write(0x9000 * 16 + 7 * 0x3A + 8, struct.pack("<HHH", 41, 9999, 9999))
        mu.mem_write(GAME_DS * 16 + 0x165D, struct.pack("<HH", 0, 0xA000))
        mu.mem_write(GAME_DS * 16 + 0x1669, struct.pack("<HH", 0, 0xB000))
        item = bytearray(21)
        struct.pack_into("<H", item, 4, 9999)
        struct.pack_into("<H", item, 0x0A, 6)
        item[0x11] = 9
        mu.mem_write(0xA000 * 16 + 4 * 21, bytes(item))
        mu.mem_write(0xB000 * 16 + 6 * 0x14 + 0x0F, bytes([0x80]))
        self.assertEqual(damage(spell=game.THORNS_SPELL)[:2], (10, 10))  # in armour: AC 4 - 2
        mu.mem_write(0xB000 * 16 + 6 * 0x14 + 0x12, bytes([1]))  # (the armour AC 1: AC 4 - 1 - 2)
        self.assertEqual(damage(spell=game.THORNS_SPELL)[:2], (9, 9))
        # (in the held list, +0Ah, as the game's routine: no AC; still armour on, for the gladiator)
        mu.mem_write(0x9000 * 16 + 7 * 0x3A + 8, struct.pack("<HHH", 9999, 41, 9999))
        self.assertEqual(damage(spell=game.THORNS_SPELL)[:2], (10, 10))
        mu.mem_write(sheet + 0x12, struct.pack("<H", 0))
        mu.mem_write(0x9000 * 16 + 7 * 0x3A + 8, struct.pack("<HHH", 9999, 9999, 9999))
        # (a party member: the AC the game last worked out for it, PROBE_AC's [BP+6] the combatant)
        mu.mem_write(SS * 16 + BP + 6, struct.pack("<H", 2))
        mu.mem_write(SS * 16 + BP - 6, struct.pack("<h", 3))
        mu.mem_write(VEC_AC * 4, struct.pack("<HH", struct.unpack_from("<H", image, hdr_off + 110)[0], TSR))
        run(bytes((0xCD, VEC_AC)), dict(esi=0xFFFF))  # (AC 3 - 1 = 2)
        self.assertEqual(damage(spell=game.THORNS_SPELL, who=2)[:2], (10, 10))
        self.assertEqual(damage(spell=game.THORNS_SPELL, who=1)[:2], (8, 8))  # (none seen yet: its sheet's, 0 here)
        self.assertEqual(damage(spell=55), (16, 22, None))  # (not a wall)
        self.assertEqual(damage(spell=game.THORNS_SPELL, rules=0), (16, 22, None))

    def test_heal_cures_blindness(self):
        """CAST_SITE's HEAL_SIGHT: Heal (with the new spells) takes its target's Blind entries (8)
        out of the game's table of active effects (10 bytes each from DS - 760h:0106h, the count
        at DS:1E24h), the rest moved down; another spell, another target's, or the rule off: kept."""
        from dsloader import gamepatch, game
        mu = self.mu
        table = (GAME_DS - (0x4356 - 0x3BF6)) * 16 + 0x106
        def put(entries):
            mu.mem_write(GAME_DS * 16 + 0x1E24, struct.pack("<H", len(entries)))
            mu.mem_write(table, b"".join(struct.pack("<HHHB3x", who, 0, 99, eff) for who, eff in entries))
        def now():
            count = struct.unpack("<H", mu.mem_read(GAME_DS * 16 + 0x1E24, 2))[0]
            data = bytes(mu.mem_read(table, count * 10))
            return [(struct.unpack_from("<H", data, i * 10)[0], data[i * 10 + 6]) for i in range(count)]
        def cast(spell, target=5, rules=32):
            self.rules(rules)
            mu.mem_write(SS * 16 + BP + 6, struct.pack("<3H", 1, target, spell))
            self.at += 0x20
            start = CALLER * 16 + self.at
            code = bytes((0xCD, 0x98, gamepatch.CAST_SITE))
            mu.mem_write(start, code)
            for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2,
                                    eax=0x1111, ebx=0x2222, ecx=0x3333, edx=0x4444, esi=0x5555, edi=0x6666).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(start, start + len(code))
            self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_BX, r.UC_X86_REG_DX,
                                                       r.UC_X86_REG_SI, r.UC_X86_REG_DI)],
                             [0x800, 0x2222, 0x4444, 0x5555, 0x6666])
        start = [(5, 8), (3, 8), (5, 13), (5, 8), (7, 2)]
        put(start)
        cast(game.HARM_SPELL)
        self.assertEqual(now(), start)
        cast(game.HEAL_SPELL, rules=0)
        self.assertEqual(now(), start)
        cast(game.HEAL_SPELL)
        self.assertEqual(now(), [(3, 8), (5, 13), (7, 2)])
        cast(game.HEAL_SPELL, target=3)
        self.assertEqual(now(), [(5, 13), (7, 2)])

    def test_spell_aim(self):
        """AIM_SITE (8455Bh, "cmp dx,-1" after a clicked cast's aim check, DX = AX): a refusal (AX
        negative) recorded (kind 7: the answer, the spell DS:9428h, the caster DS:9426h in EXTRA);
        the compare's flags returned either way, every register kept."""
        from dsloader import gamepatch
        mu = self.mu
        image = load_image()
        hdr_off, ring = struct.unpack_from("<H", image, 20)[0], struct.unpack_from("<H", image, 16)[0]
        mu.mem_write(GAME_DS * 16 + 0x9426, struct.pack("<HH", 2, 27))
        def aim(ax):
            seq_before = struct.unpack("<H", mu.mem_read(TSR * 16 + hdr_off + 8, 2))[0]
            self.at += 0x20
            start = CALLER * 16 + self.at
            mu.mem_write(start, bytes((0xCD, 0x98, gamepatch.AIM_SITE)))
            for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, eax=ax,
                                    edx=ax, esi=0x2222).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(start, start + 3)
            self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_AX, r.UC_X86_REG_SI)],
                             [0x800, ax, 0x2222])
            flags = mu.reg_read(r.UC_X86_REG_EFLAGS)
            seq, _, nent = struct.unpack("<HHH", mu.mem_read(TSR * 16 + hdr_off + 8, 6))
            e = Entry.parse(bytes(mu.mem_read(RING_SEG * 16 + ring + ((seq - 1) % nent) * Entry.SIZE, Entry.SIZE)))
            return seq != seq_before, e, flags
        recorded, e, flags = aim(0xFFFC)
        self.assertTrue(recorded)
        self.assertEqual((e.kind, e.raw, e.extra), (7, 0xFC | 27 << 8, 2))
        self.assertEqual(flags & 0x8C0, 0x80)  # -4 against -1: SF, no OF or ZF ("jng" taken)
        recorded, e, flags = aim(1)
        self.assertFalse(recorded)
        self.assertEqual(flags & 0x8C0, 0)  # 1 against -1: "jng" not taken

    def test_side_back(self):
        """NS_SIDE (78785h, "jmp 788BBh", the effect ended at the game's [BP+8]): Berserk (3) and
        Confused (11) on to the charm's case (787E9h), which puts the side back; any other to 788BBh."""
        from dsloader import gamepatch
        mu = self.mu
        def end(effect):
            self.at += 0x200
            start = CALLER * 16 + self.at
            mu.mem_write(start, bytes((0xCD, 0x98, gamepatch.NS_SIDE)))
            for back in (0x788BB - 0x78785, 0x787E9 - 0x78785):
                mu.mem_write(CALLER * 16 + self.at + back, b"\xf4")
            mu.mem_write(SS * 16 + BP + 8, struct.pack("<H", effect))
            for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2,
                                    ebx=0x4321).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(start, 0, count=2000)
            self.assertEqual((mu.reg_read(r.UC_X86_REG_SP), mu.reg_read(r.UC_X86_REG_BX),
                              mu.reg_read(r.UC_X86_REG_BP)), (0x800, 0x4321, BP))
            return mu.reg_read(r.UC_X86_REG_IP) - 1 - self.at
        self.assertEqual(end(3), 0x787E9 - 0x78785)
        self.assertEqual(end(11), 0x787E9 - 0x78785)
        self.assertEqual(end(10), 0x788BB - 0x78785)
        self.assertEqual(end(17), 0x788BB - 0x78785)

    def test_ai_wall(self):
        """NS_WALL (5A38Ch, the computer's cast pushing its two points, the cell [BP-2], [BP-4]):
        a wall (the record's +0Ch 2) across the line from the caster (DS:669Dh + SI x 20h, in
        sixteenths) WALL_HALF either way (23 each way on the slant); anything else both points at
        the cell's middle, as the game had them. Point 1 on top: x, y, then point 2."""
        from dsloader import gamepatch
        mu = self.mu
        records = ((GAME_DS - (0x4356 - 0x3CB4)) & 0xFFFF) * 16 + 0x30
        mu.mem_write(records + 54 * 0x20 + 0x0C, bytes((2,)))
        mu.mem_write(records + 27 * 0x20 + 0x0C, bytes((1,)))
        def cast(spell, caster_x, caster_y, cell=(10, 20)):
            self.at += 0x40
            start = CALLER * 16 + self.at
            mu.mem_write(start, bytes((0xCD, 0x98, gamepatch.NS_WALL)) + b"\x90" * 0x25)
            mu.mem_write(GAME_DS * 16 + 0x669D + 5 * 0x20, struct.pack("<HH", caster_x, caster_y))
            mu.mem_write(SS * 16 + BP - 4, struct.pack("<HH", cell[1], cell[0]))
            for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2,
                                    esi=5, edi=spell, eax=0x1111, ebx=0x2222, ecx=0x3333).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(start, start + 3)
            self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_SI, r.UC_X86_REG_DI,
                                                       r.UC_X86_REG_BP, r.UC_X86_REG_AX, r.UC_X86_REG_BX,
                                                       r.UC_X86_REG_CX, r.UC_X86_REG_DS)],
                             [0x7F8, 5, spell, BP, 0x1111, 0x2222, 0x3333, GAME_DS])
            return struct.unpack("<4h", bytes(mu.mem_read(SS * 16 + 0x7F8, 8)))
        mid = (10 * 16 + 8, 20 * 16 + 8)
        self.assertEqual(cast(27, 0, 0), mid + mid)
        self.assertEqual(cast(54, mid[0] - 100, mid[1] + 10), (mid[0], mid[1] + 32, mid[0], mid[1] - 32))
        self.assertEqual(cast(54, mid[0] + 5, mid[1] - 90), (mid[0] + 32, mid[1], mid[0] - 32, mid[1]))
        self.assertEqual(cast(54, mid[0] - 50, mid[1] - 50), (mid[0] - 23, mid[1] + 23, mid[0] + 23, mid[1] - 23))
        self.assertEqual(cast(54, mid[0] - 50, mid[1] + 50), (mid[0] + 23, mid[1] + 23, mid[0] - 23, mid[1] - 23))

    def rules_hi(self, value):
        self.mu.mem_write(TSR * 16 + load_image().find(HDR_SIG) + 270, struct.pack("<H", value))

    def rules_merged(self, rules_hi):
        """RULES_HI as the tests give it, the merged switches' old bits (the backstab dice's 128, the
        buyback's 64) moved to the switches they are now part of: Thieves as in AD&D (RULES 256) and
        Shops as in AD&D (RULES_HI 16)."""
        hdr = TSR * 16 + load_image().find(HDR_SIG)
        lo = struct.unpack("<H", self.mu.mem_read(hdr + 170, 2))[0] & ~256
        if rules_hi & 128:
            lo |= 256
        self.mu.mem_write(hdr + 170, struct.pack("<H", lo))
        hi = rules_hi & ~(128 | 64)
        if rules_hi & 64:
            hi |= 16
        self.rules_hi(hi)

    def test_sell_price(self):
        """What a shop pays (SELL_PRICE, "mov si,es:[bx+6]", ES:BX the item): 60%, rounded down,
        never below 1 (the CHA prices rule, RULE_HI 16, always on: its bit clear the same); 9999 (not
        for sale) kept."""
        from dsloader import gamepatch
        item = 0x9800 * 16 + 0x40
        def pays(price, rules_hi):
            self.rules_hi(rules_hi)
            self.mu.mem_write(item + 6, struct.pack("<H", price))
            self.site(gamepatch.SELL_PRICE, es=0x9800, ebx=0x40, esi=0x1234)
            return self.mu.reg_read(r.UC_X86_REG_SI)
        self.assertEqual([pays(p, 16) for p in (3000, 7, 1, 0, 9999, 65000)], [1800, 4, 1, 0, 9999, 39000])
        self.assertEqual(pays(3000, 0), 1800)

    def test_sell_count(self):
        """A shop reading the count of the item sold (SELL_COUNT, "mov ax,es:[bx+2]", ES:BX the item, SI
        its price): for a type that stacks (+0Fh bit 2) and more than one, SI the total and AX 1, so
        the offer shows what TAKE IT pays (SI times AX); a total past a word, or any other item, as the
        game had it (AX the count, SI the price). ES, BX and the rest kept."""
        from dsloader import gamepatch
        self.assertEqual(next(p for p in gamepatch.PATCHES if p.name == "sell_count").offset, 0x83CE8)
        item, types = 0x9800 * 16 + 0x40, 0x9900 * 16
        self.mu.mem_write(GAME_DS * 16 + 0x1669, struct.pack("<HH", 0, 0x9900))
        def read(count, price, stacks):
            self.mu.mem_write(item + 2, struct.pack("<H", count))
            self.mu.mem_write(item + 0x0A, struct.pack("<H", 7))
            self.mu.mem_write(types + 7 * 0x14 + 0x0F, bytes((0x02 if stacks else 0x40,)))
            self.site(gamepatch.SELL_COUNT, es=0x9800, ebx=0x40, esi=price, ecx=0x1111, edx=0x2222)
            regs = [self.mu.reg_read(x) for x in (r.UC_X86_REG_AX, r.UC_X86_REG_SI, r.UC_X86_REG_ES,
                                                  r.UC_X86_REG_BX, r.UC_X86_REG_CX, r.UC_X86_REG_DX)]
            self.assertEqual(regs[2:], [0x9800, 0x40, 0x1111, 0x2222])
            return regs[0], regs[1]
        self.assertEqual(read(240, 1, True), (1, 240))
        self.assertEqual(read(20, 3, True), (1, 60))
        self.assertEqual(read(1, 9, True), (1, 9))
        self.assertEqual(read(0, 9, True), (0, 9))
        self.assertEqual(read(2, 40000, True), (2, 40000))  # (past a word: paid in full, shown as one's)
        self.assertEqual(read(5, 7, False), (5, 7))  # (no stack: the count is not paid for)

    def test_price_line(self):
        """A shop's price under an item (PRICE_LINE at 83C13h, DX:AX the total): "<number>$" at SS:[BP-56h],
        a stack's 32-bit total whole (216,000 was shown 19,392), the registers kept; the patches send one
        item there with DX 0 and jump past the game's sprintf."""
        from dsloader import gamepatch
        p = {q.name: q for q in gamepatch.PATCHES}
        self.assertEqual(p["stack_price_line"].replacement,
                         bytes.fromhex("f7e1eb048bc131d2cd98") + bytes((gamepatch.PRICE_LINE,)) + bytes.fromhex("eb0d"))
        self.assertEqual(p["stack_price_one"].replacement, bytes.fromhex("7428"))
        for total, text in ((216000, b"216000$"), (9000, b"9000$"), (0, b"0$"), (0xFFFFFFFF, b"4294967295$")):
            self.mu.mem_write(SS * 16 + BP - 0x56, b"\xaa" * 16)
            self.site(gamepatch.PRICE_LINE, eax=total & 0xFFFF, edx=total >> 16, ebx=0x1234, ecx=0x5678, edi=0x9A)
            self.assertEqual(bytes(self.mu.mem_read(SS * 16 + BP - 0x56, len(text) + 1)), text + b"\0")
            self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_EAX, r.UC_X86_REG_EDX, r.UC_X86_REG_EBX,
                                                            r.UC_X86_REG_ECX, r.UC_X86_REG_EDI)],
                             [total & 0xFFFF, total >> 16, 0x1234, 0x5678, 0x9A])

    def test_sell_keep(self):
        """A shop freeing the thing holding an item sold ("push word [179Eh]", SELL_KEEP): with the
        buyback (Shops as in AD&D, RULE_HI_CHA_PRICES) and a magical item (a plus or a power), 270Fh pushed in its place
        and the thing, the merchant (DS:179Ch) and the list's first item queued in the header (+308
        counted, +310 the entries, +1868 their items), with the Loader there (its heartbeat, +1865,
        under LOADER_FRESH old; the rule's bit clear the same); anything else, or no Loader, the thing
        pushed (freed as the game does: the item was lost)."""
        from dsloader import gamepatch
        hdr = TSR * 16 + load_image().find(HDR_SIG)
        GAME_DS = 0x3800  # (the things table 9E4h paragraphs below DS: clear of DSCLOG's image)
        things = (GAME_DS + 0x3972 - 0x4356) * 16 + 0xC36
        self.mu.mem_write(GAME_DS * 16 + 0x165D, struct.pack("<HH", 0, 0x9800))
        self.mu.mem_write(things + 330 * 3, struct.pack("<BH", 1, 5))
        self.mu.mem_write(GAME_DS * 16 + 0x179E, struct.pack("<HH", 330, 77)[:2])
        self.mu.mem_write(GAME_DS * 16 + 0x179C, struct.pack("<H", 77))
        def sell(plus, power, rules_hi, name=0):
            self.rules_merged(rules_hi)
            rec = bytearray(0x15)
            rec[0x14], rec[0x0F] = plus & 0xFF, power
            struct.pack_into("<H", rec, 0x12, name)
            self.mu.mem_write(0x9800 * 16 + 5 * 0x15, bytes(rec))
            mu = self.mu
            self.at += 0x20
            mu.mem_write(CALLER * 16 + self.at, bytes((0xCD, 0x98, gamepatch.SELL_KEEP, 0x90)))
            for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2,
                                    eax=0x1111, ebx=0x2222, ecx=0x3333, es=0x4444).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(CALLER * 16 + self.at, CALLER * 16 + self.at + 3)
            self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x7FE)
            self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_AX, r.UC_X86_REG_BX, r.UC_X86_REG_CX,
                                                       r.UC_X86_REG_ES)], [0x1111, 0x2222, 0x3333, 0x4444])
            pushed, = struct.unpack("<H", mu.mem_read(SS * 16 + 0x7FE, 2))
            return pushed, struct.unpack("<H", mu.mem_read(hdr + 308, 2))[0]
        self.mu.mem_write(hdr + 308, struct.pack("<H", 0))
        self.mu.mem_write(hdr + 1868, struct.pack("<4H", *[0xFFFF] * 4))
        self.mu.mem_write(0x46C, struct.pack("<H", 5000))  # (the BIOS timer)
        self.mu.mem_write(hdr + 1865, struct.pack("<H", 5000 - 90))  # (the Loader's beat: fresh)
        self.assertEqual(sell(1, 0, 64), (0x270F, 1))
        self.assertEqual(struct.unpack("<HH", self.mu.mem_read(hdr + 310, 4)), (330, 77))
        self.assertEqual(sell(0, 3, 64), (0x270F, 2))  # (a power: a wand, a scroll...)
        self.assertEqual(struct.unpack("<4H", self.mu.mem_read(hdr + 1868, 8)), (5, 5, 0xFFFF, 0xFFFF))
        self.assertEqual(sell(0, 0, 64), (330, 2))  # (nothing magical: freed)
        self.assertEqual(sell(-1, 0, 64), (330, 2))  # (cursed: no plus)
        self.assertEqual(sell(0, 0, 64, 0x17E), (0x270F, 3))  # (the Eternal Light Coin, by its name)
        self.assertEqual(sell(0, 0, 64, 0x17D), (330, 3))  # (the Hooded Lantern: freed)
        self.assertEqual(sell(2, 0, 0), (0x270F, 4))  # (the rule's bit clear: the same)
        self.mu.mem_write(hdr + 1865, struct.pack("<H", 5000 - 91))  # (no beat for five seconds:
        self.assertEqual(sell(1, 0, 64), (330, 4))                   #   no Loader, freed)
        self.mu.mem_write(hdr + 1865, struct.pack("<H", 0))
        self.assertEqual(sell(1, 0, 64), (330, 4))
        self.assertEqual(struct.unpack("<4H", self.mu.mem_read(hdr + 1868, 8)), (5, 5, 5, 5))

    def test_reflect_entry(self):
        """Where the game finds an effect's entry by its number times 6 (NS_ENTRY: the Effects
        screen's AX for the character on show, the Look box's BX for thing [BP+0Ah], a portrait's BX
        for member DI): Mirror Images (25) from Reflected Image (199) is REFLECT_ENTRY's, which
        NS_SETUP names Reflected Image with its icon; from Mirror Image (19), or with the rule off or
        before SEG_MOVE, 25 x 6."""
        from dsloader import gamepatch
        effects = (GAME_DS - (0x4356 - 0x3BF6)) * 16 + 0x106
        self.mu.mem_write(effects, struct.pack("<hhhBB", 2, 0, 19, 25, 0) + bytes(2)
                          + struct.pack("<hhhBB", 1, 0, 199, 25, 0) + bytes(2))
        self.mu.mem_write(GAME_DS * 16 + 0x1E24, struct.pack("<H", 2))
        shown = (GAME_DS - (0x4356 - 0x3931)) * 16 + 0x25B
        table = (GAME_DS - (0x4356 - 0x3F8D)) * 16
        entry = (0x3FB9 - 0x3F8D) * 16 + 0x19C + (196 + 16) * 7
        self.assertEqual(entry, (0x4010 - 0x3F8D) * 16 + 0x1F8)
        def ef(member, effect):
            self.mu.mem_write(shown, struct.pack("<H", member))
            self.site(gamepatch.NS_ENTRY_EF, eax=effect)
            return self.mu.reg_read(r.UC_X86_REG_AX)
        def look(thing, effect):
            self.mu.mem_write(SS * 16 + BP + 0x0A, struct.pack("<H", thing))
            self.site(gamepatch.NS_ENTRY_LOOK, ebx=effect)
            return self.mu.reg_read(r.UC_X86_REG_BX)
        def status(member, effect):
            self.site(gamepatch.NS_ENTRY_STATUS, ebx=effect, edi=member)
            return self.mu.reg_read(r.UC_X86_REG_BX)
        self.rules(32)
        self.assertEqual([ef(1, 25), look(1, 25), status(1, 25)], [25 * 6] * 3)  # (not moved yet)
        self.moved(1)
        for how in (ef, look, status):
            self.assertEqual([how(1, 25), how(2, 25), how(1, 17), how(3, 25)],
                             [entry + 6, 25 * 6, 17 * 6, 25 * 6])
        far, icon = struct.unpack("<IH", self.mu.mem_read(table + entry, 6))
        name = self.mu.mem_read((far >> 16) * 16 + (far & 0xFFFF), 16)
        self.assertEqual(bytes(name), b"Reflected Image\0")
        self.assertEqual(icon, 21199)
        self.rules(0)
        self.assertEqual([ef(1, 25), look(1, 25), status(1, 25)], [25 * 6] * 3)
        self.assertEqual(bytes(self.mu.mem_read(table + entry, 6)), bytes(6))

    def test_new_records(self):
        """NS_SETUP once the records have room (SEG_MOVED): Reflected Image is Mirror Image's record
        with one image (1d1, none a level), Spook Charm Person's with Afraid (17) for 3 rounds and
        Charm Person's flight byte (FFh, none, in the game) and fear's flag, Friends Strength's for 1d4 rounds and 1 a level on
        the caster; their rows 1st level; Friends' effect (74) named. Without the room their records' place is left alone."""
        from dsloader import gamepatch
        recs = (GAME_DS - (0x4356 - 0x3CB4)) * 16 + 0x30
        rows = (GAME_DS + 0x3FB9 - 0x4356) * 16 + 0x19C
        names = (GAME_DS - (0x4356 - 0x3F8D)) * 16
        for spell, fill in ((19, 0x19), (2, 0x02), (23, 0x23)):
            self.mu.mem_write(recs + spell * 0x20, bytes([fill]) * 0x20)
        self.mu.mem_write(recs + 199 * 0x20, b"\xEE" * 0x60)
        afraid = bytes(self.mu.mem_read(names + 16 * 6, 6))
        self.rules(32)
        self.site(gamepatch.NS_CMP + 11, edx=0)
        self.assertEqual(bytes(self.mu.mem_read(recs + 199 * 0x20, 0x60)), b"\xEE" * 0x60)
        self.moved(1)
        self.site(gamepatch.NS_CMP + 11, edx=0)
        reflect, spook, friends = (bytes(self.mu.mem_read(recs + n * 0x20, 0x20)) for n in (199, 200, 201))
        self.assertEqual((reflect[4], reflect[5:7], reflect[0x19]), (0x11, b"\0\0", 0x19))
        self.assertEqual((spook[4], struct.unpack_from("<H", spook, 7)[0], spook[0x10], spook[0x19]), (0x13, 60, 0x02, 17))
        self.assertEqual(struct.unpack_from("<H", spook, 0x11)[0], 0x4304)  # (Charm Person's 4204h and fear's 100h)
        self.assertEqual((friends[4], struct.unpack_from("<HH", friends, 5), friends[0x0C], friends[1:3]),
                         (0x41, (1, 60), 7, b"\xff\xff"))
        self.assertEqual([self.mu.mem_read(rows + n * 7, 1)[0] for n in (199, 200, 201)], [1, 1, 1])
        self.assertEqual(struct.unpack("<HHH", self.mu.mem_read(names + 73 * 6, 6))[1:], (TSR, 21201))
        for effect, label in ((54, b"Cat's Grace"), (6, b"Erdlu Claw"), (27, b"Fogbolt"), (74, b"Friends")):
            off, seg, icon = struct.unpack("<HHH", self.mu.mem_read(names + (effect - 1) * 6, 6))
            self.assertEqual(bytes(self.mu.mem_read(seg * 16 + off, len(label) + 1)), label + b"\0")
            self.site(gamepatch.NS_NAME, skip=0x5E57C - 0x5E563, eax=icon - 21000)
            use = self.mu.reg_read(r.UC_X86_REG_DX) * 16 + self.mu.reg_read(r.UC_X86_REG_AX)
            self.assertEqual(bytes(self.mu.mem_read(use, len(label) + 1)), label.upper() + b"\0")
        self.assertEqual(bytes(self.mu.mem_read(names + 16 * 6, 6)), afraid)  # (Afraid's own, as it was)

    def test_rule_set_in_play(self):
        """The New spells box ticked in play, in a game started with it unticked (the rule's bit set in the
        running helper: DiceLog.set_rules): NS_SETUP makes the sixteen rows and records at the game's next
        question about a spell, each from its template's record as at a start with the box ticked, and empties
        them when it is unticked again. Shattered Lands' records are DSCLOG's own, made in the game's memory,
        where the sequel's are in the copy of its files (ravlog.rules_over_copy holds its rule back over a copy
        without them): nothing waits for the next start here (played 2026-12-14)."""
        from dsloader import gamepatch
        recs = (GAME_DS - (0x4356 - 0x3CB4)) * 16 + 0x30
        rows = (GAME_DS + 0x3FB9 - 0x4356) * 16 + 0x19C
        names = (GAME_DS - (0x4356 - 0x3F8D)) * 16
        new = range(game.GRACE_SPELL, game.NEW_SPELLS_END)
        self.assertEqual(len(new), 16)
        for spell in range(1, game.GRACE_SPELL):  # (the game's own records, the templates among them: not empty)
            self.mu.mem_write(recs + spell * 0x20, bytes([spell]) * 0x20)

        def asked():
            self.site(gamepatch.NS_CMP + 11, edx=0)
            return ([self.mu.mem_read(rows + n * 7, 1)[0] for n in new],
                    [bytes(self.mu.mem_read(recs + n * 0x20, 0x20)) for n in new],
                    bytes(self.mu.mem_read(names + 73 * 6, 6)))  # (Friends' effect, 74: its name and icon)

        self.moved(1)
        self.rules(0)  # (the start, the box unticked)
        off = asked()
        self.assertEqual(off[:2], ([0] * 16, [bytes(0x20)] * 16))
        self.assertEqual(struct.unpack("<HHH", off[2])[2], 0)  # (no icon of the helper's for the effect)
        self.rules(game.RULE_NEW_SPELLS)  # (ticked in play)
        levels, records, friends = asked()
        self.assertEqual(levels, [2, 1, 1, 1, 1, 1] + [6] * 10)
        self.assertEqual([spell for spell, record in zip(new, records) if not any(record)], [])
        self.assertEqual(struct.unpack("<HHH", friends)[1:], (TSR, 21201))
        self.assertEqual(records[game.CLAW_SPELL - game.GRACE_SPELL][0], 5)  # (Enlarge's record, its template)
        self.rules(0)  # (unticked again)
        self.assertEqual(asked(), off)
        self.rules(game.RULE_NEW_SPELLS)  # (and ticked once more: made again)
        self.assertEqual(asked(), (levels, records, friends))

    def test_claw(self):
        """A natural attack's dice (NS_CLAW, thing SI, attack DX): with Erdlu Claw's effect (6) on the
        thing, the first set's (fists; a thri-kreen's claws, not its bite, set 2) 1d6+1 where that is
        better on average than its own; then on to the game's effects for the first attack only (the
        JNE past them for the others)."""
        from dsloader import gamepatch
        effects = (GAME_DS - (0x4356 - 0x3BF6)) * 16 + 0x106
        self.mu.mem_write(effects, struct.pack("<hhhBB", 2, 0, 197, 9, 0) + bytes(2)
                          + struct.pack("<hhhBB", 5, 0, 197, 6, 0) + bytes(2))
        self.mu.mem_write(GAME_DS * 16 + 0x1E24, struct.pack("<H", 2))
        out = self.TYPES * 16 + 0x700
        for k, off in enumerate((0x0E, 0x12, 0x16)):
            self.mu.mem_write(SS * 16 + BP + off, struct.pack("<HH", 0x700 + 2 * k, self.TYPES))
        def run(thing, dice, attack=0):
            self.mu.mem_write(out, struct.pack("<3H", *dice))
            self.at += 0x100
            at = CALLER * 16 + self.at
            self.mu.mem_write(at, bytes((0xCD, 0x98, gamepatch.NS_CLAW, 0x90)))
            for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2,
                                    esi=thing, edx=attack).items():
                self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            past = 0x7B755 - 0x7B70D
            hook = self.mu.hook_add(UC_HOOK_CODE, lambda uc, a, size, d: uc.emu_stop(), begin=at + 3, end=at + 3 + past)
            self.mu.emu_start(at, at + 3 + past + 1)
            self.mu.hook_del(hook)
            ip = self.mu.reg_read(r.UC_X86_REG_IP) - self.at
            return struct.unpack("<3H", self.mu.mem_read(out, 6)), ip
        self.rules(32)
        self.assertEqual(run(5, (1, 4, 0)), ((1, 6, 1), 3))  # (a thri-kreen's claw: 1d4 -> 1d6+1)
        self.assertEqual(run(5, (1, 4, 1), attack=2), ((1, 4, 1), 3 + 0x7B755 - 0x7B70D))  # (its bite: as it is)
        self.assertEqual(run(5, (2, 4, 0))[0], (2, 4, 0))  # (2d4 is as good: kept)
        self.assertEqual(run(5, (1, 8, 2))[0], (1, 8, 2))  # (better: kept)
        self.assertEqual(run(2, (1, 2, 0))[0], (1, 2, 0))  # (not on it)
        self.rules(0)
        self.assertEqual(run(5, (1, 4, 0))[0], (1, 4, 0))

    def test_fist(self):
        """A melee hit's magic (NS_FIST, attacker SI): with Erdlu Claw's effect on it, a natural
        attack ([BP-2] -1: no weapon) of the first set ([BP-22h] 0: fists, a thri-kreen's claws) is
        +1 to hit ([BP-8]) and at least a +1 weapon ([BP-0Ch]); a thri-kreen's bite (set 2) has
        neither, a party member's starting from none; then the game's "cmp word [bp-0Ch],0"."""
        from dsloader import gamepatch
        effects = (GAME_DS - (0x4356 - 0x3BF6)) * 16 + 0x106
        self.mu.mem_write(effects, struct.pack("<hhhBB", 5, 0, 197, 6, 0) + bytes(2))
        self.mu.mem_write(GAME_DS * 16 + 0x1E24, struct.pack("<H", 1))
        def run(thing, item, plus, magic, natural_set=0):
            self.mu.mem_write(SS * 16 + BP - 0x0C, struct.pack("<hhhhhh", magic, 0, plus, 0, 0, item))
            self.mu.mem_write(SS * 16 + BP - 0x22, struct.pack("<h", natural_set))
            flags = self.site(gamepatch.NS_FIST, esi=thing)
            magic, _, plus = struct.unpack("<hhh", self.mu.mem_read(SS * 16 + BP - 0x0C, 6))
            return plus, magic, bool(flags & 0x40)
        self.rules(32)
        self.assertEqual(run(5, -1, 0, 0), (1, 1, False))  # (clawed and unarmed: +1, a +1 weapon)
        self.assertEqual(run(5, -1, 0, 2), (1, 2, False))  # (a monster's own +2 kept)
        self.assertEqual(run(5, -1, 0, 0, natural_set=2), (0, 0, True))  # (a thri-kreen's bite: no talons)
        self.assertEqual(run(1, -1, 1, 1, natural_set=2), (0, 0, True))  # (a party member's bite: the
        #   claws' +1 and magic, kept by the routine from set to set, gone)
        self.assertEqual(run(5, 40, 1, 1), (1, 1, False))  # (a weapon: as it was)
        self.assertEqual(run(5, 40, 0, 0), (0, 0, True))
        self.assertEqual(run(2, -1, 0, 0), (0, 0, True))  # (not on it)
        self.rules(0)
        self.assertEqual(run(5, -1, 0, 0), (0, 0, True))

    def test_fist_claws_cut(self):
        """NS_FIST's damage kinds ([BP-14h], the game's crushing for a natural attack): Erdlu
        Claw's talons and a thri-kreen of the party's claws are slashing; a monster's own natural
        attack, the party's other races' and a weapon's are as they were."""
        from dsloader import gamepatch
        effects = (GAME_DS - (0x4356 - 0x3BF6)) * 16 + 0x106
        self.mu.mem_write(effects, struct.pack("<hhhBB", 5, 0, 197, 6, 0) + bytes(2))
        self.mu.mem_write(GAME_DS * 16 + 0x1E24, struct.pack("<H", 1))
        creatures, sheets = 0x6000, 0x6200
        self.mu.mem_write(GAME_DS * 16 + 0x1665, struct.pack("<HH", 0, creatures))
        self.mu.mem_write(GAME_DS * 16 + 0x1661, struct.pack("<HH", 0, sheets))
        for creature, race in ((1, 8), (2, 4), (6, 8)):  # (a thri-kreen, a human; a thri-kreen monster)
            self.mu.mem_write(creatures * 16 + creature * 0x3A + 4, struct.pack("<H", creature))
            self.mu.mem_write(sheets * 16 + creature * 0x47 + 0x18, bytes((race,)))
        def kinds(thing, item, before, rules=32, natural_set=0):
            self.rules(rules)
            self.mu.mem_write(SS * 16 + BP - 0x14, struct.pack("<H", before))
            self.mu.mem_write(SS * 16 + BP - 0x22, struct.pack("<h", natural_set))
            self.mu.mem_write(SS * 16 + BP - 0x0C, struct.pack("<hhhhhh", 0, 0, 0, 0, 0, item))
            self.site(gamepatch.NS_FIST, esi=thing)
            return struct.unpack("<H", self.mu.mem_read(SS * 16 + BP - 0x14, 2))[0]
        self.assertEqual(kinds(5, -1, 0x08), 0x10)  # (Erdlu Claw's talons)
        self.assertEqual(kinds(1, -1, 0x08), 0x10)  # (a thri-kreen of the party's claws)
        self.assertEqual(kinds(1, -1, 0x08, rules=0), 0x10)  # (whatever the rules)
        self.assertEqual(kinds(1, -1, 0x08, natural_set=2), 0x10)  # (its bite too)
        self.assertEqual(kinds(2, -1, 0x08), 0x08)  # (a human's fists)
        self.assertEqual(kinds(6, -1, 0x08), 0x08)  # (a monster's own)
        self.assertEqual(kinds(1, 40, 0x20), 0x20)  # (a weapon's)
        self.rules(0)

    def test_fog_flight(self):
        """NS_SETUP (on a site's way): Fogbolt's record is Charm Person's, flying flight 15 when the
        game has the objects' copy open (OBJECTS_ON), which is then object 8118 at Magic Missile's
        speed; without the copy, or with the rule off, no flight and flight 15 the game's."""
        from dsloader import gamepatch, icons
        recs = (GAME_DS - (0x4356 - 0x3CB4)) * 16
        def flights():
            return struct.unpack("<HB", self.mu.mem_read(recs + 15 * 3, 3)), self.mu.mem_read(recs + 0x30 + 198 * 0x20 + 0x10, 1)[0]
        self.mu.mem_write(recs + 4 * 3, struct.pack("<HB", icons.MISSILE_OBJECT, 8))
        self.mu.mem_write(recs + 15 * 3, struct.pack("<HB", 8116, 16))
        self.mu.mem_write(recs + 0x30 + 2 * 0x20 + 0x0F, bytes([79, 0xFF, 0, 0, 75, 0x6C, 0x20, 96]))  # (Charm Person's)
        objects_on = TSR * 16 + icons.TSR_OBJECTS_ON
        for on, rules, expected in ((1, 32, ((icons.FOG_BOLT_OBJECT, 8), 15)), (0, 32, ((8116, 16), 0xFF)),
                                    (1, 0, ((8116, 16), 0))):
            self.mu.mem_write(objects_on, struct.pack("<H", on))
            self.rules(rules)
            self.site(gamepatch.NS_CMP + 11, edx=0)
            self.assertEqual(flights(), expected)
            if rules:  # (its sounds: Fog Cloud's cast and landing, Charm Person's flight)
                sounds = self.mu.mem_read(recs + 0x30 + 198 * 0x20 + 0x0F, 8)
                self.assertEqual((sounds[0], sounds[4], sounds[7]), (82, 75, 98))
                landing = [self.mu.mem_read(recs + 0x30 + n * 0x20 + 0x16, 1)[0] for n in (196, 197)]
                self.assertEqual(landing, [96, 77])  # (Cat's Grace: Haste's; Erdlu Claw: Shocking Grasp's)

    def test_fog(self):
        """The to-hit adjustments from effects (NS_HIT, SI their sum): 3 off for a fogged attacker
        (effect 27: bit 3 of [BP-15h]), 2 on against a fogged target ([BP-0Bh]); then Blur's test."""
        from dsloader import gamepatch
        def run(attacker, target, blur=False):
            self.mu.mem_write(SS * 16 + BP - 0x18, bytes(0x18))
            if attacker:
                self.mu.mem_write(SS * 16 + BP - 0x15, bytes([8]))
            if target:
                self.mu.mem_write(SS * 16 + BP - 0x0B, bytes([8]))
            if blur:
                self.mu.mem_write(SS * 16 + BP - 8, bytes([0x80]))
            zf = bool(self.site(gamepatch.NS_HIT, esi=10) & 0x40)
            return self.mu.reg_read(r.UC_X86_REG_SI), zf
        self.rules(32)
        self.assertEqual(run(True, False), (7, True))
        self.assertEqual(run(False, True), (12, True))
        self.assertEqual(run(True, True, blur=True), (9, False))
        self.rules(0)
        self.assertEqual(run(True, True), (10, True))


@unittest.skipIf(Uc is None, "unicorn not installed")
class NamesTests(unittest.TestCase):
    """The game's name table: noted in NAMES_PTR once read with the Loader's names in it (its copy of
    GPLDATA's NAME chunk, dsloader/itemtables.py: the chunk's length the dword at [BP-4])."""
    NAMES_SEG = 0x5000

    def setUp(self):
        self.image = image = load_image()
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        fill = fill_probes(image)[0]
        self.assertGreater(fill, 0)
        mu.mem_write(VEC_NAMES_FILL * 4, struct.pack("<HH", fill, TSR))
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        mu.mem_write(GAME_DS * 16 + 0x166D, struct.pack("<HH", 4, self.NAMES_SEG))
        self.hdr = TSR * 16 + image.find(HDR_SIG)

    def interrupt(self, vector, size=(0x142 + item_names.EXTRA) * 25, **regs):
        mu = self.mu
        mu.mem_write(SS * 16 + BP - 4, struct.pack("<I", size))
        mu.mem_write(CALLER * 16 + 0x600, bytes((0xCD, vector, 0x90)))
        for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, **regs).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + 0x602)
        return mu.reg_read(r.UC_X86_REG_SP)

    def test_noted(self):
        """In place of "add sp,0Ch": with the chunk read (AX 0) and the Loader's names in it, the
        table noted; nothing written to it; registers as they were."""
        self.assertEqual(self.interrupt(VEC_NAMES_FILL, eax=0, edi=0xD1D1, es=0xE5E5), 0x80C)
        self.assertEqual(struct.unpack("<HH", self.mu.mem_read(self.hdr + 200, 4)), (4, self.NAMES_SEG))
        self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_AX, r.UC_X86_REG_DS, r.UC_X86_REG_BP,
                                                       r.UC_X86_REG_DI, r.UC_X86_REG_ES)],
                         [0, GAME_DS, BP, 0xD1D1, 0xE5E5])

    def test_not_read(self):
        self.assertEqual(self.interrupt(VEC_NAMES_FILL, eax=1), 0x80C)
        self.assertEqual(bytes(self.mu.mem_read(self.hdr + 200, 4)), bytes(4))
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 1)

    def test_the_games_own_chunk(self):
        """The game's own file read (322 names, no copy of the Loader's): not noted, so the Loader
        names none of its items."""
        self.assertEqual(self.interrupt(VEC_NAMES_FILL, size=8050, eax=0), 0x80C)
        self.assertEqual(bytes(self.mu.mem_read(self.hdr + 200, 4)), bytes(4))


def kits_to_level():
    """PROBE_POISON's way to 508:2Ah's far address: from the INT's way back (DSUN.EXE 7A6DFh) to
    7A7ADh."""
    return 0x7A7AD - 0x7A6DF


@unittest.skipIf(Uc is None, "unicorn not installed")
class TickTests(unittest.TestCase):
    """PROBE_TICK: the game's timer handler's first instruction done, and every TICK_EVERY
    strikes where the game was noted in TICKS (in the tail at the header's +356, counted at +358)."""
    VEC_TICK, EVERY, SLOTS = 0x87, 32, 8

    def setUp(self):
        self.image = image = load_image()
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        at = image.find(bytes.fromhex("fc5589e51e50538e5e04ff060400"))
        self.assertGreater(at, 0)
        self.assertEqual(image.count(bytes.fromhex("fc5589e51e50538e5e04ff060400")), 1)
        mu.mem_write(self.VEC_TICK * 4, struct.pack("<HH", at, TSR))
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        self.hdr = TSR * 16 + image.find(HDR_SIG)

    def strike(self, ip):
        """The timer strikes at 5678h:IP, SP 800h: the handler (CALLER:600h) runs its first
        instruction."""
        mu = self.mu
        mu.mem_write(CALLER * 16 + 0x600, bytes((0xCD, self.VEC_TICK, 0x90, 0x90, 0x90)))
        mu.mem_write(SS * 16 + 0x7FA, struct.pack("<HHH", ip, 0x5678, 0x0246))
        for name, value in dict(cs=CALLER, ds=GAME_DS, es=0x4321, ss=SS, esp=0x7FA, ebp=BP, eflags=2).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + 0x605)
        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_DS, r.UC_X86_REG_BP,
                                                   r.UC_X86_REG_ES)], [0x7FA, GAME_DS, BP, 0x4321])

    def test_noted(self):
        mu = self.mu
        ticks, = struct.unpack("<H", mu.mem_read(self.hdr + 356, 2))
        for n in range(self.EVERY * (self.SLOTS + 2)):
            self.strike(0x1000 + n)
        self.assertEqual(struct.unpack("<H", mu.mem_read(CALLER * 16 + 4, 2))[0], self.EVERY * (self.SLOTS + 2))
        self.assertEqual(struct.unpack("<H", mu.mem_read(self.hdr + 358, 2))[0], self.SLOTS + 2)
        tail, = struct.unpack("<H", mu.mem_read(self.hdr + 1834, 2))  # (TICKS: the tail's)
        slots = [struct.unpack("<8H", mu.mem_read(tail * 16 + ticks + 16 * k, 16)) for k in range(self.SLOTS)]
        # the newest (the 10th) in slot 1, the 9th in slot 0, the 3rd in slot 2
        want = lambda k: (0x1000 + self.EVERY * k - 1, 0x5678, 0x0246, SS, 0x800, BP, GAME_DS, 0x4321)
        self.assertEqual(slots[1], want(self.SLOTS + 2))
        self.assertEqual(slots[0], want(self.SLOTS + 1))
        self.assertEqual(slots[2], want(3))


@unittest.skipIf(Uc is None, "unicorn not installed")
class StealthTests(unittest.TestCase):
    """A hidden thief's attack (RULE_STEALTH, 64): from behind, a backstab when it can be."""
    SHEETS, TYPES, CREATURES = 0x8000, 0x9000, 0xA000

    def setUp(self):
        self.image = image = load_image()
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        self.hdr = TSR * 16 + image.find(HDR_SIG)
        import re  # (its three pops, "call rear_fresh", "mov byte [cs:st_now],0" and "cmp si,3")
        at = re.search(rb"(?:\x2e\x8f\x06..){3}\xe8..\x2e\xc6\x06..\x00\x83\xfe\x03", image, re.S).start()
        self.assertGreater(at, 0)
        mu.mem_write(VEC_STEALTH * 4, struct.pack("<HH", at, TSR))
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        mu.mem_write(GAME_DS * 16 + 0x1661, struct.pack("<HH", 0, self.SHEETS))
        mu.mem_write(GAME_DS * 16 + 0x1669, struct.pack("<HH", 0, self.TYPES))
        mu.mem_write(TSR * 16 + 170, struct.pack("<H", 64))
        # the attacker's creature ([BP-0Eh], 7) and its THAC0, 15 (REAR_FRESH's: what the game took off)
        mu.mem_write(GAME_DS * 16 + 0x1665, struct.pack("<HH", 0, self.CREATURES))
        mu.mem_write(self.CREATURES * 16 + 7 * 0x3A + 0x1F, bytes((15,)))
        # the game's clock (STAB_FIRST's): each attack a new round unless a test keeps it
        self.clock, self.new_rounds = 0xC000, True
        mu.mem_write(GAME_DS * 16 + 0x9B72, struct.pack("<HH", 0, self.clock))

    def word(self, offset, value=None):
        at = SS * 16 + (BP + offset) % 0x10000
        if value is not None:
            self.mu.mem_write(at, struct.pack("<h", value))
        return struct.unpack("<h", self.mu.mem_read(at, 2))[0]

    def attack(self, attacker=2, hidden=0b0100, behind=0, stab=0, thac0=15, thief=True, melee=1,
               weight=20, target_object=0, target=6):
        """INT VEC_STEALTH with SI the attacker; its sheet 5 ([BP-12h]) a thief or not, its
        weapon of type 7 ([BP-4]): ([BP-1Ah], [BP-24h], [BP-20h], what was pushed, STEALTH,
        STEALTH_USED)."""
        mu = self.mu
        if self.new_rounds:
            mu.mem_write(self.clock * 16, struct.pack("<I", struct.unpack("<I", mu.mem_read(self.clock * 16, 4))[0] + 60))
        mu.mem_write(self.hdr + 204, struct.pack("<HH", hidden, 0))
        mu.mem_write(self.SHEETS * 16 + 5 * 0x47 + 0x12, struct.pack("<H", 0x400 if thief else 0))
        mu.mem_write(self.TYPES * 16 + 7 * 0x14 + 4, struct.pack("<H", weight))
        for offset, value in ((-0x12, 5), (-0x0E, 7), (-4, getattr(self, "weapon_type", 7)), (-0x1A, behind), (-0x24, stab), (-0x20, thac0),
                              (-0x1C, target_object), (0x0E, melee)):
            self.word(offset, value)
        mu.mem_write(CALLER * 16 + 0x600, bytes((0xCD, VEC_STEALTH, 0x90)))
        for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, esi=attacker,
                                edi=target, eax=0x1111, ebx=0x2222, es=0x6666).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + 0x602)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x7FE)
        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_AX, r.UC_X86_REG_BX, r.UC_X86_REG_ES)],
                         [0x1111, 0x2222, 0x6666])
        pushed, = struct.unpack("<h", mu.mem_read(SS * 16 + 0x7FE, 2))
        stealth, used = struct.unpack("<HH", mu.mem_read(self.hdr + 204, 4))
        return self.word(-0x1A), self.word(-0x24), self.word(-0x20), pushed, stealth, used

    def test_backstab(self):
        self.assertEqual(self.attack(), (1, 1, 11, 1, 0, 1))

    def test_behind_already(self):
        """The game had it from behind: only the backstab's +2 more."""
        self.assertEqual(self.attack(behind=1, thac0=13), (1, 1, 11, 1, 0, 1))

    def test_no_backstab(self):
        """From behind only: not a thief, a missile, a weapon too heavy."""
        for kw in (dict(thief=False), dict(melee=2), dict(weight=41)):
            self.assertEqual(self.attack(**kw), (1, 0, 13, 1, 0, 1), kw)

    def test_not_hidden(self):
        self.assertEqual(self.attack(hidden=0b1011), (0, 0, 15, 0, 0b1011, 0))
        self.assertEqual(self.attack(attacker=0x29, hidden=0b1111), (0, 0, 15, 0, 0b1111, 0))

    def test_an_object(self):
        """Attacking an object (no back): nothing, but the hiding is over."""
        self.assertEqual(self.attack(target_object=1), (0, 0, 15, 0, 0, 1))

    def test_rule_bit_clear(self):
        """The rule always on: its bit clear in RULES changes nothing."""
        self.mu.mem_write(TSR * 16 + 170, struct.pack("<H", 0))
        self.assertEqual(self.attack(), (1, 1, 11, 1, 0, 1))

    def test_missile_from_behind_only_unseen(self):
        """MISSILE_REAR: a missile is from behind only as a hidden archer's shot (unseen: +2, the
        target's DEX and shield not counting); the game's from behind by the target's facing is
        taken back for a missile (its +2 too), whatever the rule; melee keeps it."""
        self.assertEqual(self.attack(melee=2, behind=1, thac0=13, hidden=0)[:3], (0, 0, 15))
        self.assertEqual(self.attack(melee=2)[:3], (1, 0, 13))  # (hidden: unseen)
        self.assertEqual(self.attack(melee=1, behind=1, thac0=13, hidden=0)[:3], (1, 0, 13))
        self.mu.mem_write(TSR * 16 + 170, struct.pack("<H", 0))  # (the stealth rule off)
        self.assertEqual(self.attack(melee=2, behind=1, thac0=13, hidden=0)[:3], (0, 0, 15))

    def test_backstab_first_attack_only(self):
        """STAB_FIRST (Thieves as in AD&D, always on): a party member's later attacks in the same round (the
        game's clock unchanged) are no backstab, the +2 taken back, whatever the game said; from
        behind stays. Another member's first is one; the next round's first is one again; a
        creature not in the party is left to the game. (A thief with two weapons and a weapon
        spec's extra attack had the third, the off-hand one, multiplied after a first that missed.)"""
        mu, clock = self.mu, self.clock
        self.new_rounds = False
        mu.mem_write(clock * 16, struct.pack("<I", 600))
        self.assertEqual(self.attack()[:3], (1, 1, 11))  # hidden: the round's first, a backstab
        game_stab = dict(behind=1, stab=1, thac0=11, hidden=0)
        self.assertEqual(self.attack(**game_stab)[:3], (1, 0, 13))  # its second: from behind only
        self.assertEqual(self.attack(**game_stab)[:3], (1, 0, 13))  # (and its third, the off-hand)
        self.assertEqual(self.attack(attacker=1, **game_stab)[:3], (1, 1, 11))  # another's first
        self.assertEqual(self.attack(attacker=0x29, **game_stab)[:3], (1, 1, 11))  # not the party's
        self.assertEqual(self.attack(attacker=0x29, **game_stab)[:3], (1, 1, 11))
        mu.mem_write(clock * 16, struct.pack("<I", 660))  # the next round
        self.assertEqual(self.attack(**game_stab)[:3], (1, 1, 11))

    def test_later_attack_flags_its_own(self):
        """REAR_FRESH: the attack routine sets from behind and backstab ([BP-1Ah], [BP-24h]) once a
        call but runs a round's attacks in it, [BP-20h] the creature's THAC0 again each time: a flag
        left from an earlier attack, its 2 to hit not taken off this one, is cleared, not paid back
        (Seneca's Shadowseeker after a backstab with her Hayneedle: THAC0 19 +2 STR = 17, not 15;
        logs/2026-11-19-backstab-str-line.md). A flag the game paid for this time stays."""
        mu, clock = self.mu, self.clock
        self.new_rounds = False
        mu.mem_write(clock * 16, struct.pack("<I", 600))
        self.assertEqual(self.attack()[:3], (1, 1, 11))  # hidden: the round's first, a backstab
        left = dict(behind=1, stab=1, hidden=0)
        self.assertEqual(self.attack(thac0=15, **left)[:3], (0, 0, 15))  # neither this time
        self.assertEqual(self.attack(thac0=13, **left)[:3], (1, 0, 13))  # from behind only (a heavier weapon)
        self.assertEqual(self.attack(thac0=11, **left)[:3], (1, 0, 13))  # both: STAB_FIRST's, as before
        mu.mem_write(clock * 16, struct.pack("<I", 660))  # the next round
        self.assertEqual(self.attack(thac0=15, **left)[:3], (0, 0, 15))  # (no backstab's damage for nothing)
        self.assertEqual(self.attack(hidden=0, behind=1, thac0=15, target_object=1)[:3], (0, 0, 15))

    def girdle(self, item_type, weapon_type=7):
        """Creature 6 (the target) wearing an item of ITEM_TYPE at the waist (none: 0), the
        Loader's types from 115 (the header's TYPES_FIRST), the attacker's weapon of WEAPON_TYPE."""
        mu, creatures, items = self.mu, 0xA000, 0xB000
        mu.mem_write(GAME_DS * 16 + 0x1665, struct.pack("<HH", 0, creatures))
        mu.mem_write(GAME_DS * 16 + 0x165D, struct.pack("<HH", 0, items))
        mu.mem_write(self.hdr + 212, struct.pack("<H", 115))
        things = (GAME_DS + 0x3972 - 0x4356) * 16 + 0xC36
        mu.mem_write(things + 12 * 3, struct.pack("<BH", 1, 4))
        mu.mem_write(creatures * 16 + 6 * 0x3A + 8, struct.pack("<HHH", 12 if item_type else 0x270F, 0x270F, 0x270F))
        rec = bytearray(21)
        struct.pack_into("<H", rec, 4, 0x270F)
        struct.pack_into("<H", rec, 0x0A, item_type)
        rec[0x11] = 5  # (the waist)
        mu.mem_write(items * 16 + 4 * 21, bytes(rec))
        self.word(-4, weapon_type)
        self.weapon_type = weapon_type

    def test_girdle_of_back_defense(self):
        """ITEM_REAR: a target wearing the Girdle of Back Defense is attacked neither from behind nor
        by a backstab, the to hit they gave taken back; another belt changes nothing."""
        from dsloader import game as g
        self.girdle(g.BACK_GIRDLE_TYPE)
        self.assertEqual(self.attack()[:4], (0, 0, 15, 0))
        self.assertEqual(self.attack(behind=1, stab=1, thac0=11, hidden=0)[:4], (0, 0, 15, 0))
        self.girdle(42)  # (the game's Belt)
        self.assertEqual(self.attack(behind=1, stab=1, thac0=11, hidden=0)[:4], (1, 1, 11, 1))

    def test_girdle_of_urnst(self):
        """ITEM_REAR: the Golden Girdle of Urnst makes a sword's melee attack 3 worse to hit (the
        long and short swords: KIND_OF_TYPE), not another weapon's or a missile's."""
        from dsloader import game as g, specialize
        long_sword = next(t for t, k in specialize.KIND_OF_TYPE.items() if k == specialize.KINDS.index("long sword"))
        short_sword = next(t for t, k in specialize.KIND_OF_TYPE.items() if k == specialize.KINDS.index("short sword"))
        club = next(t for t, k in specialize.KIND_OF_TYPE.items() if k == specialize.KINDS.index("club"))
        for weapon, want in ((long_sword, 18), (short_sword, 18), (club, 15)):
            self.girdle(g.URNST_GIRDLE_TYPE, weapon)
            self.assertEqual(self.attack(hidden=0)[2], want, weapon)
        self.girdle(g.URNST_GIRDLE_TYPE, long_sword)
        self.assertEqual(self.attack(hidden=0, melee=2)[2], 15)
        self.girdle(0, long_sword)
        self.assertEqual(self.attack(hidden=0)[2], 15)

    def test_kits(self):
        """KIT_REAR (kits on): a Military Scout's backstab under a roof taken back, its +2 with it, from behind
        kept (kits.backstabs); a Rescuer's attack from behind +1, not +2 (kits.rear_to_hit); a
        fighter as the game has it."""
        from dsloader import kits
        creatures = 0xA000
        self.mu.mem_write(GAME_DS * 16 + 0x1665, struct.pack("<HH", 0, creatures))
        self.mu.mem_write(creatures * 16 + 2 * 0x3A + 4, struct.pack("<H", 5))  # (creature 2: sheet 5)
        self.mu.mem_write(self.hdr + 270, struct.pack("<H", 1))  # (kits on)

        def make(classes, race, kit):
            at = self.SHEETS * 16 + 5 * 0x47
            self.mu.mem_write(at + 0x18, bytes((race,)))
            self.mu.mem_write(at + 0x21, bytes(classes[:2] + (0,) + classes[2:] + (0,)))  # (classes, levels)
            self.mu.mem_write(at + 0x43, bytes((kit,)))
        try:
            make((9, 17, 3, 3), 4, 2)  # a half-elf fighter/thief Military Scout
            self.assertFalse(kits.backstabs(kits.SCOUT, False))
            self.assertEqual(self.attack()[:4], (1, 0, 13, 1))  # (from behind, no backstab)
            self.assertEqual(self.attack(behind=1, stab=1, thac0=11, hidden=0)[:4], (1, 0, 13, 1))  # (the game's)
            self.assertTrue(kits.backstabs(kits.SCOUT, True))
            self.mu.mem_write(self.hdr + 350, b"\x04")  # (under the open sky, its KIT_OUTDOORS bit: as the game has it)
            self.assertEqual(self.attack()[:4], (1, 1, 11, 1))
            self.mu.mem_write(self.hdr + 350, b"\0")
            make((9, 17, 3, 3), 4, 1)  # a Shadowblade: as the game has it
            self.assertEqual(self.attack()[:4], (1, 1, 11, 1))
            make((1, 13, 3, 3), 4, 1)  # a half-elf cleric/ranger Rescuer
            self.assertEqual(kits.rear_to_hit(kits.RESCUER), 1)
            self.assertEqual(self.attack(behind=1, thac0=13, hidden=0, thief=False)[:4], (1, 0, 14, 1))
            self.assertEqual(self.attack(behind=0, thac0=15, hidden=0, thief=False)[:4], (0, 0, 15, 0))
            make((9, 0, 3, 0), 1, 0)
            self.assertEqual(self.attack(behind=1, thac0=13, hidden=0, thief=False)[:4], (1, 0, 13, 1))
        finally:
            self.mu.mem_write(self.hdr + 270, struct.pack("<H", 0))


@unittest.skipIf(Uc is None, "unicorn not installed")
class TypesTests(unittest.TestCase):
    """The game's item type table: noted, and the Loader's types counted from the game's 115 when
    the chunk read has them (its copy of GPLDATA's IT1R chunk, dsloader/itemtables.py)."""
    TYPES_SEG = 0x5000

    def setUp(self):
        image = load_image()
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        names_fill, fill = fill_probes(image)
        self.assertGreater(fill - names_fill, 0)
        mu.mem_write(VEC_TYPES_FILL * 4, struct.pack("<HH", fill, TSR))
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        mu.mem_write(GAME_DS * 16 + 0x1669, struct.pack("<HH", 0, self.TYPES_SEG))
        self.hdr = TSR * 16 + image.find(HDR_SIG)

    def interrupt(self, vector, **regs):
        mu = self.mu
        mu.mem_write(CALLER * 16 + 0x600, bytes((0xCD, vector, 0x90)))
        for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, **regs).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + 0x602)
        return mu.reg_read(r.UC_X86_REG_SP)

    def test_room_and_filled(self):
        """The Loader's chunk read (the game's 115 types and its 44 more): the table noted, its types
        numbered from 115; registers as they were."""
        from dsloader import npcitems
        self.mu.mem_write(SS * 16 + BP - 4, struct.pack("<I", 2300 + 20 * len(npcitems.TYPES)))
        self.assertEqual(self.interrupt(VEC_TYPES_FILL, eax=0, edi=0xD1D1, es=0xE5E5), 0x80C)
        first, off, seg = struct.unpack("<HHH", self.mu.mem_read(self.hdr + 212, 6))
        self.assertEqual((first, off, seg), (115, 0, self.TYPES_SEG))
        self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_AX, r.UC_X86_REG_DS, r.UC_X86_REG_DI,
                                                       r.UC_X86_REG_ES)], [0, GAME_DS, 0xD1D1, 0xE5E5])

    def test_the_games_own_chunk(self):
        """The game's own 115 (no copy of the Loader's): the table noted (for STINK_SIDES), but none
        of the Loader's types counted in (TYPES_FIRST 0)."""
        self.mu.mem_write(self.hdr + 212, struct.pack("<H", 115))
        self.mu.mem_write(SS * 16 + BP - 4, struct.pack("<I", 2300))
        self.assertEqual(self.interrupt(VEC_TYPES_FILL, eax=0), 0x80C)
        self.assertEqual(struct.unpack("<HHH", self.mu.mem_read(self.hdr + 212, 6)), (0, 0, self.TYPES_SEG))

    def test_not_read(self):
        self.mu.mem_write(SS * 16 + BP - 4, struct.pack("<I", 3180))
        self.assertEqual(self.interrupt(VEC_TYPES_FILL, eax=1), 0x80C)
        self.assertEqual(bytes(self.mu.mem_read(self.hdr + 212, 6)), bytes(6))


@unittest.skipIf(Uc is None, "unicorn is not installed")
class SavePageTests(unittest.TestCase):
    """PROBE_SAVE_PAGE (PgUp, PgDn) and PROBE_SAVE_CLICK (PAGE 1, PAGE 2) in the save/load window's
    event routine: the page's letter in the game's two save names, the window's own routines run
    (here each a RETF, counted), and the routine going on where it should."""
    DS, OV = 0x9000, 0xA000  # the game's DS; the window's overlay segment (DSUN.EXE 74300h)
    SAVE = DS + 0x3BA7 - 0x4356
    KEY_AT, CLICK_AT = 0x601, 0x89F  # (where the patches are, in the overlay: 74901h, 74B9Fh)
    DONE, KEY_END, CLICK_END, ENTER = 0x721, 0xAEC, 0xAE5, 0x968  # 74A21h, 74DECh, 74DE5h, 74C68h
    STUBS = {"scan": (OV, 0xE2), "row": (OV, 0xB36), "pick": (OV, 0xBCD),
             "button": (DS + 0x2A1D - 0x4356, 0x71A), "window": (DS + 0x25EC - 0x4356, 0x618)}

    def setUp(self):
        import re
        from dsloader.gamepatch import VEC_SAVE_CLICK, VEC_SAVE_PAGE
        image = load_image()
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        # the two handlers: "push bp / mov bp,sp / sti / pushad / push es", then sp_done's value
        starts = {struct.unpack_from("<H", image, m.end() + 2)[0]: m.start()
                  for m in re.finditer(re.escape(bytes.fromhex("5589e5fb6660062ec706")), image)}
        mu.mem_write(VEC_SAVE_PAGE * 4, struct.pack("<HH", starts[0x74A21 - 0x74903], TSR))
        mu.mem_write(VEC_SAVE_CLICK * 4, struct.pack("<HH", starts[(0x74A21 - 0x74BA1) & 0xFFFF], TSR))
        mu.mem_write(self.OV * 16 + self.KEY_AT, bytes((0xCD, VEC_SAVE_PAGE, 0x90)))
        mu.mem_write(self.OV * 16 + self.CLICK_AT, bytes((0xCD, VEC_SAVE_CLICK, 0x90)))
        self.calls = {}
        for name, (seg, off) in self.STUBS.items():
            mu.mem_write(seg * 16 + off, b"\xcb")  # RETF
            mu.hook_add(UC_HOOK_CODE, lambda *_, n=name: self.calls.__setitem__(n, self.calls.get(n, 0) + 1),
                        begin=seg * 16 + off, end=seg * 16 + off)
        mu.mem_write(self.DS * 16 + 0x1DCF, b"SAVE??.SAV\0SAVE%.2d.SAV\0")
        mu.mem_write(self.SAVE * 16 + 0x4E4, struct.pack("<HIH", 3, 0x12345678, 0))  # row 3, saving

    def page(self):
        return bytes(self.mu.mem_read(self.DS * 16 + 0x1DCF + 3, 1)) + bytes(self.mu.mem_read(self.DS * 16 + 0x1DDA + 3, 1))

    def run_at(self, at, word, value):
        """The event routine (its BP+WORD holding VALUE) at the patch AT: where it goes on, and SI."""
        mu = self.mu
        self.calls.clear()
        mu.mem_write(SS * 16 + BP + word, struct.pack("<H", value))
        for name, v in dict(cs=self.OV, ds=self.DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, esi=0x4321,
                            edi=1, es=0x4444).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), v)
        ends = (self.DONE, self.KEY_END, self.CLICK_END, self.ENTER)
        mu.hook_add(UC_HOOK_CODE, lambda m, *_: m.emu_stop() if m.reg_read(r.UC_X86_REG_CS) == self.OV
                    and m.reg_read(r.UC_X86_REG_IP) in ends else None)
        mu.emu_start(self.OV * 16 + at, 0, count=20000)
        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_DI, r.UC_X86_REG_ES)],
                         [0x800, 1, 0x4444])
        return mu.reg_read(r.UC_X86_REG_IP), mu.reg_read(r.UC_X86_REG_SI)

    def test_keys(self):
        self.assertEqual(self.run_at(self.KEY_AT, 0x12, 0x5100), (self.DONE, 0x4321))  # PgDn
        self.assertEqual(self.page(), b"BB")
        self.assertEqual(self.calls, {"scan": 1, "row": 10, "button": 2, "pick": 1, "window": 1})
        self.run_at(self.KEY_AT, 0x12, 0x5100)
        self.run_at(self.KEY_AT, 0x12, 0x5100)
        self.assertEqual(self.page(), b"DD")
        self.run_at(self.KEY_AT, 0x12, 0x5100)
        self.assertEqual(self.page(), b"QQ")  # (the quick saves' and autosaves': quicksave.py)
        self.assertEqual(self.run_at(self.KEY_AT, 0x12, 0x5100), (self.KEY_END, 0x4321))  # (the last page)
        self.assertEqual((self.page(), self.calls), (b"QQ", {}))
        self.assertEqual(self.run_at(self.KEY_AT, 0x12, 0x49E0), (self.DONE, 0x4321))  # PgUp, the grey key
        self.assertEqual(self.page(), b"DD")
        self.run_at(self.KEY_AT, 0x12, 0x4900)
        self.run_at(self.KEY_AT, 0x12, 0x4900)
        self.run_at(self.KEY_AT, 0x12, 0x4900)
        self.assertEqual(self.page(), b"EE")
        self.assertEqual(self.run_at(self.KEY_AT, 0x12, 0x4900), (self.KEY_END, 0x4321))  # (the first page)
        self.assertEqual(self.run_at(self.KEY_AT, 0x12, 0x1E61), (self.KEY_END, 0x4321))  # another key
        self.assertEqual((self.page(), self.calls), (b"EE", {}))

    def test_buttons(self):
        for button, page in ((0x818, b"DD"), (0x819, b"QQ"), (0x816, b"BB"), (0x817, b"CC"), (0x815, b"EE")):
            self.assertEqual(self.run_at(self.CLICK_AT, 8, button), (self.DONE, 0))  # (the routine returns 0)
            self.assertEqual(self.page(), page)
        self.assertEqual(self.run_at(self.CLICK_AT, 8, 0x815), (self.CLICK_END, 0x4321))  # (the page shown)
        self.assertEqual(self.run_at(self.CLICK_AT, 8, 0x81A), (self.CLICK_END, 0x4321))  # another button
        self.assertEqual((self.page(), self.calls), (b"EE", {}))

    def test_loading_a_page_with_no_saves(self):
        self.mu.mem_write(self.SAVE * 16 + 0x4EA, struct.pack("<H", 1))  # the load window; no saves found
        self.assertEqual(self.run_at(self.KEY_AT, 0x12, 0x5100), (self.KEY_END, 0x4321))
        self.assertEqual(self.page(), b"EE")  # (back)
        self.assertEqual(self.calls, {"scan": 5})  # (pages 2, 3, 4 and QUICK looked at)
        # a button's page is shown even with none, its first row chosen (SAVE_LABEL greys LOAD)
        self.assertEqual(self.run_at(self.CLICK_AT, 8, 0x817), (self.DONE, 0))
        self.assertEqual(self.page(), b"CC")
        self.assertEqual(self.calls, {"scan": 1, "row": 10, "button": 2, "pick": 1, "window": 1})
        self.assertEqual(struct.unpack("<H", self.mu.mem_read(self.SAVE * 16 + 0x4E4, 2))[0], 0)

    def test_enter(self):
        """Enter (out of the window's key table) goes on to LOAD or SAVE, as the table took it, but
        not in the load window on a row with no save (the game would start a new game)."""
        mu = self.mu
        self.assertEqual(self.run_at(self.KEY_AT, 0x12, 0x1C0D), (self.ENTER, 0x4321))  # (saving)
        mu.mem_write(self.SAVE * 16 + 0x4EA, struct.pack("<H", 1))  # loading, row 3
        self.assertEqual(self.run_at(self.KEY_AT, 0x12, 0x1C0D), (self.KEY_END, 0x4321))  # (no save there)
        mu.mem_write(self.SAVE * 16 + 2 + 3 * 0x7D, b"SAVE04.SAV\0")
        self.assertEqual(self.run_at(self.KEY_AT, 0x12, 0x1C0D), (self.ENTER, 0x4321))
        self.assertEqual(self.calls, {})

    def test_loading_passes_a_page_with_no_saves(self):
        """PgDn in the load window: page 2 has none, page 3 a save in its third row."""
        mu = self.mu
        mu.mem_write(self.SAVE * 16 + 0x4EA, struct.pack("<H", 1))
        rows = self.SAVE * 16 + 2 + 2 * 0x7D
        scan = self.STUBS["scan"]
        # the folder search: a save in the third row when the page's letter is C
        mu.hook_add(UC_HOOK_CODE, lambda m, *_: m.mem_write(rows, b"x" if bytes(m.mem_read(self.DS * 16 + 0x1DD2, 1)) == b"C"
                                                             else b"\0"),
                    begin=scan[0] * 16 + scan[1], end=scan[0] * 16 + scan[1])
        self.assertEqual(self.run_at(self.KEY_AT, 0x12, 0x5100), (self.DONE, 0x4321))
        self.assertEqual(self.page(), b"CC")
        self.assertEqual(struct.unpack("<H", mu.mem_read(self.SAVE * 16 + 0x4E4, 2))[0], 2)  # (chosen: that row)


@unittest.skipIf(Uc is None, "unicorn not installed")
class LevelPickTests(unittest.TestCase):
    """PROBE_LV_PICK: at a level gained, a warrior short of weapon kinds has the psionicists' pop-up
    called (here a stand-in that counts its calls), if there is a kind it can pick (the stand-in
    weapons are bone: none for a fire cleric); the PROBE_PK_* probes in that pop-up, out of weapon
    mode, do just what they replaced."""
    SHEETS, TYPES_SEG = 0x8000, 0x9000
    RULES, RULES_HI = 170, 270
    STAND_IN, CALLS = 0x700, 0x7F0
    SPELL_STAND_IN, SPELL_CALLS = 0x720, 0x7F2
    PLAIN_TYPES = (81, 18, 17, 115, 20, 22, 2, 112, 3, 19, 44, 21, 48, 1, 64, 0)

    def setUp(self):
        from dsloader.gamepatch import VEC_LV_PICK
        self.image = image = load_image()
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        at = image.find(bytes.fromhex("fb66600689e31e5636c57722"))
        self.assertGreater(at, 0)
        mu.mem_write(VEC_LV_PICK * 4, struct.pack("<HH", at, TSR))
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        mu.mem_write(GAME_DS * 16 + 0x1661, struct.pack("<HH", 0, self.SHEETS))
        mu.mem_write(GAME_DS * 16 + 0x1669, struct.pack("<HH", 0, self.TYPES_SEG))
        for t in self.PLAIN_TYPES:  # (every class may use them; melee, bone)
            rec = bytearray(game.ITEM_TYPE_SIZE)
            rec[0], rec[8] = 1, 1
            rec[0x10:0x12] = b"\xff\xff"
            mu.mem_write(self.TYPES_SEG * 16 + t * game.ITEM_TYPE_SIZE, bytes(rec))
        # the level-up routine: the INT, its NOPs and the JNZ; the far call to the pop-up 13h on
        mu.mem_write(CALLER * 16 + 0x600, bytes((0xCD, VEC_LV_PICK, 0x90, 0x90, 0x75, 0x07)))
        mu.mem_write(CALLER * 16 + 0x602 + 0x13, struct.pack("<HH", self.STAND_IN, CALLER))
        mu.mem_write(CALLER * 16 + self.STAND_IN, bytes.fromhex("2eff06f007cb"))  # inc word [cs:7F0h]; retf
        # CHOOSE A SPELL's far call ("push si; lcall"), past the JNZ: its stand-in counts at 7F2h
        mu.mem_write(CALLER * 16 + 0x606, bytes((0x56, 0x9A)) + struct.pack("<HH", self.SPELL_STAND_IN, CALLER))
        mu.mem_write(CALLER * 16 + self.SPELL_STAND_IN, bytes.fromhex("2eff06f207cb"))
        self.stops = []

        def stop(uc, address, size, _):
            uc.emu_stop()
            self.stops.append(address - CALLER * 16)
        mu.hook_add(UC_HOOK_CODE, stop, begin=CALLER * 16 + 0x606, end=CALLER * 16 + 0x606)
        mu.hook_add(UC_HOOK_CODE, stop, begin=CALLER * 16 + 0x60D, end=CALLER * 16 + 0x60D)

    def level_up(self, classes, levels, chosen=(), member=1, cls=None, rules=4096, race=2, kit=0):
        """(the pop-up's calls, where the routine went on) for a level gained in class CLS."""
        from dsloader import kitpages
        mu = self.mu
        mu.mem_write(TSR * 16 + self.image.find(HDR_SIG) + self.RULES, struct.pack("<H", rules & 0xFFFF))
        mu.mem_write(TSR * 16 + self.image.find(HDR_SIG) + self.RULES_HI, struct.pack("<H", rules >> 16))
        mu.mem_write(CALLER * 16 + self.CALLS, bytes(4))
        sheet = bytearray(test_restrict.sheet(*classes, race=race))
        sheet[kitpages.KIT_BYTE] = kit
        sheet[0x24:0x24 + len(levels)] = bytes(levels)
        sheet[0x12:0x14] = b"\xff\x07"
        sheet[4:8] = bytes.fromhex("00004041")  # (a ranger's species enemy, chosen: test_speciesenemy.py has the asking)
        for i, k in enumerate(chosen):
            sheet[0x14 + i] = k + 1
        mu.mem_write(self.SHEETS * 16 + member * 0x47, bytes(sheet))
        mu.mem_write(SS * 16 + BP + 8, struct.pack("<H", classes[0] if cls is None else cls))
        self.stops.clear()
        for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x7FC, ebp=BP, eflags=IF | 2, esi=member,
                                es=0x6666).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + 0x6FF, count=200000)
        self.assertEqual([mu.reg_read(getattr(r, "UC_X86_REG_" + x)) for x in ("SP", "SI", "ES", "DS")],
                         [0x7FC, member, 0x6666, GAME_DS])
        return struct.unpack("<H", mu.mem_read(CALLER * 16 + self.CALLS, 2))[0], self.stops[0]

    def test_asked_while_short(self):
        cases = [  # (classes, levels, kinds it has, asked)
            ((10,), (5,), (), True), ((10,), (5,), (0,), True), ((10,), (5,), (0, 1), False),
            ((10,), (6,), (0, 1), True), ((10,), (6,), (0, 1, 2), False), ((10,), (9,), (0, 1, 2), True),
            ((9,), (2,), (), True), ((9,), (2,), (3,), False), ((14,), (3,), (), True),
            ((9, 4), (4, 4), (), True), ((9, 3), (4, 4), (), False), ((11,), (5,), (), False), ((12,), (5,), (), False),
        ]
        for classes, levels, chosen, asked in cases:
            with self.subTest(classes=classes, levels=levels, chosen=chosen):
                self.assertEqual(self.level_up(classes, levels, chosen)[0], int(asked))

    def test_not_asked(self):
        self.assertEqual(self.level_up((10,), (5,), rules=0)[0], 1)  # (weapon specialization always on: its bit clear asks too)
        self.assertEqual(self.level_up((10,), (5,), member=4)[0], 0)  # (not in the party)
        # a human fighter turned preserver: not until the preserver's level passes the fighter's
        self.assertEqual(self.level_up((11, 9), (3, 4), race=game.HUMAN)[0], 0)
        self.assertEqual(self.level_up((11, 9), (5, 4), race=game.HUMAN)[0], 1)

    def spell_calls(self):
        return struct.unpack("<H", self.mu.mem_read(CALLER * 16 + self.SPELL_CALLS, 2))[0]

    def test_shinobi_picks_a_spell(self):
        """A Shinobi gone up a thief level, from SHINOBI_FIRST, on to the preservers' CHOOSE A
        SPELL (past the JNZ); before that, or the kits off, or another thief, to the JNZ's target (a
        Swashbuckler, kit 1, asked its weapon spec first)."""
        from dsloader import kits
        for level, kit, rules, to in ((6, 3, game.RULE_KITS, 0x606), (10, 3, game.RULE_KITS, 0x606),
                                      (5, 3, game.RULE_KITS, 0x60D), (6, 1, game.RULE_KITS, 0x60D),
                                      (6, 3, 0, 0x60D)):
            with self.subTest(level=level, kit=kit, rules=rules):
                self.assertEqual(self.level_up((17,), (level,), cls=17, kit=kit, rules=rules), (int(kit == 1), to))
        self.assertEqual(self.level_up((17,), (8,), cls=17, kit=3, rules=game.RULE_KITS, member=4)[1], 0x60D)
        self.assertEqual(kits.SHINOBI_FIRST, 6)

    def test_scholar_picks_one_more(self):
        """A Scholar gone up a preserver level has CHOOSE A SPELL once from the probe (then the
        game's own, past the JNZ); another preserver, or the kits off, none from the probe (a Battle
        Mage, kit 2, asked its weapon spec)."""
        for kit, rules, calls in ((1, game.RULE_KITS, 1), (2, game.RULE_KITS, 0), (0, game.RULE_KITS, 0),
                                  (1, 0, 0)):
            with self.subTest(kit=kit, rules=rules):
                self.assertEqual(self.level_up((11,), (5,), cls=11, kit=kit, rules=rules), (int(kit == 2), 0x606))
                self.assertEqual(self.spell_calls(), calls)

    def test_goes_on_as_the_compare(self):
        """A preserver's level on to its spell (past the JNZ), any other to the JNZ's target."""
        self.assertEqual(self.level_up((11,), (5,), cls=11)[1], 0x606)
        self.assertEqual(self.level_up((10,), (5,), cls=10)[1], 0x60D)
        self.assertEqual(self.level_up((10,), (5,), cls=10, rules=0)[1], 0x60D)

    def run_probe(self, pattern, vector, code, regs, stop):
        import re
        at = vector_table(self.image)[vector][1] if pattern is None else re.search(pattern, self.image, re.S).start()
        mu = self.mu
        mu.mem_write(vector * 4, struct.pack("<HH", at, TSR))
        self.code_at = getattr(self, "code_at", 0x800) + 0x20  # (each its own: the emulator keeps
        mu.mem_write(CALLER * 16 + self.code_at, bytes(code))    #  the code it has translated)
        values = dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x7FC, ebp=BP, eflags=IF | 2)
        values.update(regs)
        for name, value in values.items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(CALLER * 16 + self.code_at, CALLER * 16 + self.code_at + stop)

    def test_popup_probes_as_the_game(self):
        from dsloader.gamepatch import VEC_PK_COUNT, VEC_PK_WIN, VEC_PK_LEFT, VEC_PK_TITLE, VEC_PK_FILL, VEC_PK_CLICK
        mu = self.mu
        mu.mem_write(GAME_DS * 16 + 0x4AEC, bytes((3,)))
        self.run_probe(rb"\xa0\xec\x4a\x2e\x80\x3e", VEC_PK_LEFT, (0xCD, VEC_PK_LEFT, 0x90), dict(eax=0x1200), 3)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_AX), 0x1203)
        for ax, zero in ((0, True), (5, False)):
            self.run_probe(rb"\x89\xc2\x2e\x80\x3e..\x00\x74\x03\xba\x02\x00", VEC_PK_COUNT, (0xCD, VEC_PK_COUNT, 0x90, 0x90), dict(eax=ax, edx=0x99), 4)
            self.assertEqual(mu.reg_read(r.UC_X86_REG_DX), ax)
            self.assertEqual(bool(mu.reg_read(r.UC_X86_REG_EFLAGS) & 0x40), zero)
        self.run_probe(None, VEC_PK_WIN, (0xCD, VEC_PK_WIN, 0x90), {}, 3)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x7FA)
        self.assertEqual(struct.unpack("<H", mu.mem_read(SS * 16 + 0x7FA, 2))[0], 0x445D)
        self.run_probe(None, VEC_PK_TITLE, bytes((0xCD, VEC_PK_TITLE, 0x90, 0x90)) + bytes(16), {}, 4)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x7F8)
        self.assertEqual(struct.unpack("<HH", mu.mem_read(SS * 16 + 0x7F8, 4)), (0x3026, GAME_DS))
        after = CALLER * 16 + self.code_at + 2  # (the line's colours, in the pushes after it: the game's)
        self.assertEqual((mu.mem_read(after + 6, 1)[0], mu.mem_read(after + 0xC, 1)[0]), (0xD0, 0xD3))
        self.run_probe(rb"\x31\xff\x89\xfe\x2e\x80\x3e", VEC_PK_FILL, (0xCD, VEC_PK_FILL, 0x90, 0x90), dict(esi=5, edi=6), 4)
        self.assertEqual((mu.reg_read(r.UC_X86_REG_SI), mu.reg_read(r.UC_X86_REG_DI)), (0, 0))
        mu.mem_write(SS * 16 + BP + 8, struct.pack("<H", 0x2C38))
        self.run_probe(rb"\x55\x89\xe5\x53\x8b\x5e\x00\x36\x8b\x47\x08", VEC_PK_CLICK, (0xCD, VEC_PK_CLICK, 0x90), {}, 3)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_AX), 0x2C38)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x7FC)

    def test_hit_die_best_of_two(self):
        """PROBE_HP_BEST: with the rule, the first roll sends the game back to roll again (872FDh,
        1Eh before the INT's return); the second gives CX the better of the two. Without, CX the
        roll, as the "mov cx,ax" it replaced."""
        import re
        from dsloader.gamepatch import VEC_HP_BEST
        mu = self.mu
        at = re.search(rb"\x2e\xf7\x06..\x00\x80\x74", self.image, re.S).start()
        mu.mem_write(VEC_HP_BEST * 4, struct.pack("<HH", at, TSR))
        int_at = 0xA00 + 0x8731B - 0x872FD - 2  # (the INT, so that going back lands on 0xA00)
        mu.mem_write(CALLER * 16 + int_at, bytes((0xCD, VEC_HP_BEST)))

        def roll(ax):
            for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x7FC, ebp=BP, eflags=IF | 2, eax=ax,
                                    ecx=0x3333).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(CALLER * 16 + int_at, 0, count=40)
            return mu.reg_read(r.UC_X86_REG_IP), mu.reg_read(r.UC_X86_REG_CX), mu.reg_read(r.UC_X86_REG_SP)
        for rules, first, second in ((32768, 3, 8), (32768, 9, 2), (32768, 5, 5)):
            with self.subTest(first=first, second=second):
                mu.mem_write(TSR * 16 + self.image.find(HDR_SIG) + self.RULES, struct.pack("<H", rules))
                mu.mem_write(CALLER * 16 + 0xA00, bytes((0xF4,)))  # (hlt: back at the roll)
                mu.mem_write(CALLER * 16 + int_at + 2, bytes((0xF4,)))
                self.assertEqual(roll(first)[:3:2], (0xA01, 0x7FC))  # back to roll again (past the hlt)
                self.assertEqual(roll(second), (int_at + 3, max(first, second), 0x7FC))
        mu.mem_write(TSR * 16 + self.image.find(HDR_SIG) + self.RULES, struct.pack("<H", 0))
        self.assertEqual(roll(4)[:2], (int_at + 3, 4))

    def test_effects_rows_pops(self):
        """PROBE_EF_ROWS does the "pop di / pop si" it replaced (nothing drawn: the lower panel in
        use, past 21 cells; the rules' bits clear or set alike)."""
        from dsloader.gamepatch import VEC_EF_ROWS
        mu = self.mu
        for rules, cells in ((0, 30), (4096, 30)):
            with self.subTest(rules=rules, cells=cells):
                mu.mem_write(TSR * 16 + self.image.find(HDR_SIG) + self.RULES, struct.pack("<H", rules))
                mu.mem_write(SS * 16 + BP - 4, struct.pack("<H", cells))
                mu.mem_write(SS * 16 + 0x7F8, struct.pack("<HH", 0x1111, 0x2222))  # (DI's, then SI's)
                self.run_probe(rb"\xfb\x66\x60\x06\x83\x7e\xfc\x15", VEC_EF_ROWS,
                               (0xCD, VEC_EF_ROWS), dict(esp=0x7F8, esi=5, edi=6), 2)
                self.assertEqual([mu.reg_read(getattr(r, "UC_X86_REG_" + x)) for x in ("DI", "SI", "SP", "BP")],
                                 [0x1111, 0x2222, 0x7FC, BP])


@unittest.skipIf(Uc is None, "unicorn is not installed")
class TomeTests(unittest.TestCase):
    """PROBE_TOME (the Tome of Understanding, tome.py), where the game would show its message
    for a scroll it has no use for: the tome raises its reader's WIS and goes on to the game's
    using the scroll up (8B7E2h, 2Ch before the INT's way back); at 25 already, the message only
    (8B810h, past the NOPs); any other scroll, the game's own "push ds / push 3440h"."""
    SHEETS, CREATURES, WHO = 0x8000, 0x8800, 0x9000
    INT_AT = 0x600

    def setUp(self):
        from dsloader.gamepatch import VEC_TOME
        from dsloader import tome
        self.assertEqual(tome.TOME_SPELL, 0xB0)
        image = load_image()
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        at = image.find(bytes.fromhex("807efdb074"))  # cmp byte [bp-3], TOME_SPELL / je
        self.assertGreater(at, 0)
        mu.mem_write(VEC_TOME * 4, struct.pack("<HH", at, TSR))
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        mu.mem_write(GAME_DS * 16 + 0x1661, struct.pack("<HH", 0, self.SHEETS))
        mu.mem_write(GAME_DS * 16 + 0x1665, struct.pack("<HH", 0, self.CREATURES))
        back = self.INT_AT + 2
        mu.mem_write(CALLER * 16 + self.INT_AT, bytes((0xCD, VEC_TOME, 0x90, 0x90, 0xF4)))  # (8B810h: hlt)
        mu.mem_write(CALLER * 16 + back - 0x2C, b"\xf4\xb8" + struct.pack("<H", self.WHO))  # 8B7E2h: hlt; the "mov ax"
        mu.mem_write(self.WHO * 16 + 0x25B, struct.pack("<H", 1))  # the reader: party member 1
        mu.mem_write(self.CREATURES * 16 + 0x3A + 0x28, b"Cilla\0")

    def read(self, spell, score, at=(0x1F, 0x26)):
        """The scroll of SPELL clicked by one whose ability at AT (the sheet's, the creature's: WIS) is SCORE."""
        mu = self.mu
        mu.mem_write(self.SHEETS * 16 + 0x47 + at[0], bytes((score,)))
        mu.mem_write(self.CREATURES * 16 + 0x3A + at[1], bytes((score,)))
        mu.mem_write(SS * 16 + BP - 3, bytes((spell,)))
        mu.mem_write(SS * 16 + BP - 0x54, bytes(0x50))
        for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, eax=0x1111,
                                esi=0x2222).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(CALLER * 16 + self.INT_AT, 0, count=400)
        text = bytes(mu.mem_read(SS * 16 + BP - 0x54, 0x50)).split(b"\0")[0]
        regs = {x: mu.reg_read(getattr(r, "UC_X86_REG_" + x.upper())) for x in ("ip", "sp", "ax", "si", "bp")}
        return regs, text, mu.mem_read(self.SHEETS * 16 + 0x47 + at[0], 1)[0], \
            mu.mem_read(self.CREATURES * 16 + 0x3A + at[1], 1)[0]

    def test_read(self):
        regs, text, sheet, creature = self.read(0xB0, 18)
        self.assertEqual((regs["ip"], regs["sp"], regs["ax"], regs["si"], regs["bp"]),
                         (self.INT_AT + 2 - 0x2C + 1, 0x800, 0x1111, 0x2222, BP))  # (past the hlt)
        self.assertEqual((text, sheet, creature), (b"Cilla's WIS is now 19.", 19, 19))
        self.assertEqual(self.read(0xB0, 8)[1], b"Cilla's WIS is now 9.")

    def test_wise_enough(self):
        regs, text, sheet, creature = self.read(0xB0, 25)
        self.assertEqual((regs["ip"], regs["sp"], regs["ax"]), (self.INT_AT + 5, 0x7FC, 0x1111))
        self.assertEqual(struct.unpack("<HH", self.mu.mem_read(SS * 16 + 0x7FC, 4)), (BP - 0x54, SS))
        self.assertEqual((text, sheet, creature), (b"Cilla can grow no wiser.", 25, 25))

    def test_the_manual(self):
        """The Manual of Quickness in Action (tome.MANUAL): the same for DEX, in its own words, WIS left alone."""
        from dsloader import tome
        self.assertEqual(tome.MANUAL_SPELL, 0xB1)
        self.mu.mem_write(self.SHEETS * 16 + 0x47 + 0x1F, b"\x0e")
        regs, text, sheet, creature = self.read(0xB1, 17, (0x1C, 0x23))
        self.assertEqual((regs["ip"], text, sheet, creature),
                         (self.INT_AT + 2 - 0x2C + 1, b"Cilla's DEX is now 18.", 18, 18))
        self.assertEqual(self.mu.mem_read(self.SHEETS * 16 + 0x47 + 0x1F, 1)[0], 14)
        regs, text, sheet, creature = self.read(0xB1, 25, (0x1C, 0x23))
        self.assertEqual((regs["ip"], text, sheet, creature),
                         (self.INT_AT + 5, b"Cilla can grow no quicker.", 25, 25))
        self.assertEqual(self.read(0xB0, 18)[1], b"Cilla's WIS is now 19.")

    def test_other_scrolls(self):
        regs, text, sheet, _ = self.read(0xAD, 18)
        self.assertEqual((regs["ip"], regs["sp"], regs["ax"]), (self.INT_AT + 5, 0x7FC, 0x1111))
        self.assertEqual(struct.unpack("<HH", self.mu.mem_read(SS * 16 + 0x7FC, 4)), (0x3440, GAME_DS))
        self.assertEqual((text, sheet), (b"", 18))


@unittest.skipIf(Uc is None, "unicorn is not installed")
class KitTests(unittest.TestCase):
    """The kits' routines against kitpages.py: WP_IDS (the panel's windows for the classes being
    made, the rules on or off) as panel_windows, and KIT_OF_SHEET (the Effects screen's line) as
    kit_name."""
    DS = 0x9000  # (the game's DS: its things table 9E4h paragraphs below, its spells' 6A2h, clear of DSCLOG's image)
    RULES, RULES_HI = 170, 270
    CREATION, SHEET = 0x8000, 0x8100

    def setUp(self):
        self.image = load_image()
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, self.image)
        mu.mem_write(TSR * 16 + 0xFFF0, bytes((0xF4,)))
        mu.mem_write(self.DS * 16 + 0x119C, struct.pack("<HH", 0, self.CREATION))
        self.hdr = TSR * 16 + self.image.find(HDR_SIG)
        mu.mem_write(self.hdr + SEG_MOVED, b"\x01")  # (as in the game: SEG_MOVE done at its start)

    def rules(self, rules):
        self.mu.mem_write(self.hdr + self.RULES, struct.pack("<H", rules & 0xFFFF))
        self.mu.mem_write(self.hdr + self.RULES_HI, struct.pack("<H", rules >> 16))

    def test_seg_move(self):
        """SEG_MOVE (at a file open, the game's PSP from DOS's 62h): the segment table's entries for
        3E3Fh and 3E45h (selectors 3B8h, 3C0h), the 200h bytes from 3E3Fh copied into SEG_SPACE and
        the entries pointing there, once; the ground pictures' table (3C81h, selector 3A8h: 45
        entries of 18 bytes) copied into AREA_SPACE with Blade Barrier's, Wall of Thorns', Fire
        Seeds' and Whirlwind's after it (their templates' entries, keyed to them, their pictures),
        AREA_SITE then reading it there; nothing if the table isn't the game's."""
        import re
        from dsloader import gamepatch
        mu = self.mu
        # (its body in the tail, SEG_MOVE_FAR; run from its stub, "call tail_go / dw SEG_MOVE_FAR / ret")
        at = re.search(rb"\x65\x80\x3e..\x00(?:\x75.|\x0f\x85..)\x60\x1e\x06\xb4\x62\x9c\x65\xff\x1e(..)",
                       self.image, re.S)
        far, old21 = at.start() - struct.unpack_from("<H", self.image, 1836)[0] * 16, struct.unpack("<H", at.group(1))[0]
        stubs = [m.start() for m in re.finditer(rb"\xe8.." + re.escape(struct.pack("<H", far)) + rb"\xc3", self.image, re.S)]
        self.assertEqual(len(stubs), 1)
        start = stubs[0]
        stub = 0x8F00  # (DOS: AH=62h, BX the PSP)
        mu.mem_write(stub * 16, bytes.fromhex("bbf06fcf"))  # mov bx,6FF0h / iret
        mu.mem_write(TSR * 16 + old21, struct.pack("<HH", 0, stub))
        load = 0x7000
        table = (load + 0x4137) * 16
        data = bytes(range(256)) * 2
        def setup(records_len=0x18B0):
            mu.mem_write(table + 0x3B0, struct.pack("<HH", load + 0x3CB4, records_len))
            mu.mem_write(table + 0x3B8, struct.pack("<HH", load + 0x3E3F, 0x60))
            mu.mem_write(table + 0x3C0, struct.pack("<HH", load + 0x3E45, 0x192))
            mu.mem_write((load + 0x3E3F) * 16, data)
            mu.mem_write(table + 0x3A8, struct.pack("<HH", load + 0x3C81, 45 * 18))
            mu.mem_write((load + 0x3C81) * 16, areas)
        areas = bytes(i * 7 & 0xFF for i in range(45 * 18))
        def run():
            self.call(re.escape(self.image[start:start + 16]))
            return struct.unpack("<HH", mu.mem_read(table + 0x3B8, 4))[0], \
                struct.unpack("<H", mu.mem_read(table + 0x3C0, 2))[0], mu.mem_read(self.hdr + SEG_MOVED, 1)[0]
        # AREA_SITE (the game's own reads): AX and ES the table's segment, AL entry BX's +2
        patch = next(p for p in gamepatch.PATCHES if p.name == "area_table_0")
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        at = install_at(self.image, gamepatch.VEC_CR_SPELLS)
        mu.mem_write(gamepatch.VEC_CR_SPELLS * 4, struct.pack("<HH", struct.unpack_from("<H", self.image, at + 4)[0], TSR))
        def area_site():
            code = stub * 16 + 0x100
            mu.mem_write(code, patch.replacement)
            for name, value in dict(cs=stub, ds=self.DS, ss=SS, esp=0x7FC, ebx=46 * 18, eax=0).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(code, code + len(patch.replacement))
            return mu.reg_read(r.UC_X86_REG_ES), mu.reg_read(r.UC_X86_REG_AX)
        mu.mem_write(self.hdr + SEG_MOVED, b"\x00")
        setup(records_len=0x1234)
        self.assertEqual(run(), (load + 0x3E3F, load + 0x3E45, 0))  # (not the game's table: left)
        mu.mem_write(0x3C81 * 16 + 46 * 18 + 2, b"\x5A")  # (and read where the code's word says)
        self.assertEqual(area_site(), (0x3C81, 0x3C5A))
        setup()
        stack, kinds, moved = run()
        self.assertEqual((kinds - stack, moved), (6, 1))
        self.assertTrue(TSR <= stack and (stack - TSR) * 16 + 0x200 <= len(self.image))  # (in DSCLOG)
        self.assertEqual(bytes(mu.mem_read(stack * 16, 0x200)), data)
        seg, length = struct.unpack("<HH", mu.mem_read(table + 0x3A8, 4))
        self.assertEqual(length, 49 * 18)
        self.assertTrue(TSR <= seg and (seg - TSR) * 16 + 49 * 18 <= len(self.image))
        moved = bytes(mu.mem_read(seg * 16, 49 * 18))
        self.assertEqual(moved[:45 * 18], areas)
        for n, (template, spell, picture) in enumerate(((22, game.BLADE_SPELL, 8419), (22, game.THORNS_SPELL, 8419),
                                                         (37, game.SEEDS_SPELL, 8405),
                                                         (8, game.WHIRLWIND_SPELL, 8403))):
            want = bytearray(areas[template * 18:template * 18 + 18])
            struct.pack_into("<H", want, 0, spell)
            struct.pack_into("<H", want, 3, picture)
            if spell == game.BLADE_SPELL:
                want[0x0B] = 0x31  # (3 rounds a level, the Player's Handbook p. 288: the row's time, not the record's)
            elif spell == game.THORNS_SPELL:
                struct.pack_into("<H", want, 0x0C, 600)  # (a turn a level, p. 291)
            self.assertEqual(moved[(45 + n) * 18:(46 + n) * 18], want)
        self.assertEqual(area_site(), (seg, seg & 0xFF00 | moved[46 * 18 + 2]))
        mu.mem_write(table + 0x3B8, struct.pack("<H", load + 0x3E3F))
        self.assertEqual(run()[0], load + 0x3E3F)  # (once only)

    def test_known_bits(self):
        """NS_SHEET_KNOWS, NS_SHEET_LEARN, NS_SHEET_FORGET: each new spell's bit (game.NEW_KNOWN), as
        game.knows_new_spell reads them; Friends' in the kit byte's top bit, none while it is
        KIT_OPEN (0FFh), which learning it makes 0 (no kit) first."""
        import re
        from dsloader import kitpages
        mu = self.mu
        sheet = self.SHEET * 16
        def find(pattern):
            return re.escape(self.image[re.search(pattern, self.image, re.S).start():][:12])
        # (each starts "push ax / push di / call ns_bit / cmp di,43h": forget, in the header's room, then knows and learn)
        starts = [m.start() for m in re.finditer(rb"\x50\x57\xe8..\x83\xff\x43", self.image, re.S)]
        self.assertEqual(len(starts), 3)
        forget, knows, learn = starts
        def go(at, spell, before):
            mu.mem_write(sheet, bytes(before))
            for name, value in dict(cs=TSR, ds=self.DS, ss=SS, esp=0x7FC, es=self.SHEET, ebx=0,
                                    ecx=spell - game.GRACE_SPELL, eflags=0).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.mem_write(SS * 16 + 0x7FC, struct.pack("<H", 0xFFF0))
            mu.emu_start(TSR * 16 + at, TSR * 16 + 0xFFF0)
            return bytes(mu.mem_read(sheet, game.SHEET_SIZE)), mu.reg_read(r.UC_X86_REG_EFLAGS) & 1
        for spell in game.NEW_SPELLS:
            for kit in (0, 2, 0xFF):
                blank = bytearray(game.SHEET_SIZE)
                blank[kitpages.KIT_BYTE], blank[0x45] = kit, 3  # (and an Elementalist's second sphere)
                with self.subTest(spell=spell, kit=kit):
                    learnt, _ = go(learn, spell, blank)
                    self.assertTrue(game.knows_new_spell(learnt, spell))
                    self.assertEqual([game.knows_new_spell(learnt, n) for n in game.NEW_SPELLS],
                                     [n == spell for n in game.NEW_SPELLS])
                    self.assertEqual(learnt[0x45] & 7, 3)
                    self.assertEqual(go(knows, spell, learnt)[1], 1)
                    self.assertEqual(go(knows, spell, blank)[1], 0)
                    forgot, _ = go(forget, spell, learnt)
                    self.assertFalse(game.knows_new_spell(forgot, spell))
                    if kit == 0xFF and spell == game.FRIENDS_SPELL:
                        self.assertEqual((learnt[kitpages.KIT_BYTE], forgot[kitpages.KIT_BYTE]), (0x80, 0))
                    else:
                        self.assertEqual(forgot, bytes(blank))

    def test_spook_save(self):
        """SPOOK_SAVE (the saving throw: SI the spell, [BP+8] the caster, [BP-2] the total): Spook's
        total 1 less for each 2 of the caster's wizard levels (a preserver's, or a Shinobi's casting
        level), at most 6 less, no less than 0; others' and with the rule off as they were."""
        import re
        from dsloader import kits
        at = re.search(rb"\x2e\xf6\x06..\x20\x74.\x81\xfe\xc8\x00", self.image, re.S).start()
        def run(spell, total, rules=game.RULE_NEW_SPELLS):
            self.rules(rules | game.RULE_KITS)
            self.mu.mem_write(SS * 16 + BP + 8, struct.pack("<H", 7))
            self.mu.mem_write(SS * 16 + BP - 2, bytes([total]))
            self.call(re.escape(self.image[at:at + 12]), esi=spell, ebp=BP)
            self.assertEqual(self.mu.reg_read(r.UC_X86_REG_SI), spell)
            return self.mu.mem_read(SS * 16 + BP - 2, 1)[0]
        for cls, kit, level, want in ((11, 0, 1, 0), (11, 0, 5, 2), (11, 0, 9, 4), (11, 0, 20, 6),
                                      (17, 3, 10, 2), (17, 0, 10, 0), (9, 0, 10, 0)):
            with self.subTest(cls=cls, kit=kit, level=level):
                self.creature(cls, kit, index=6, level=level)
                self.assertEqual(run(200, 15), 15 - want)
                self.assertEqual(-want, kits.spook_penalty(level if cls == 11 else 0,
                                                            level if (cls, kit) == (17, 3) else 0))
        self.creature(11, 0, index=6, level=12)
        self.assertEqual(run(200, 3), 0)
        self.assertEqual(run(2, 15), 15)
        self.assertEqual(run(200, 15, rules=0), 15)

    def test_age_dice(self):
        """AGE_DICE (the creation screen's roll of Table 7's dice, CR_AGE's): AL each race's dice
        less their count, within 0 to their most, every value of a human's d8 coming up in time;
        a thri-kreen's none."""
        import re
        at = re.search(rb"\x53\x51\x52[\x30\x32]\xdb\x2e\x0f\xb6\x8c", self.image, re.S).start()
        from dsloader import aging
        for race, ages in aging.RACES.items():
            count, sides = ages.start_dice
            seen = set()
            for _ in range(300):
                self.call(re.escape(self.image[at:at + 10]), esi=(race - 1) * 3)
                seen.add(self.mu.reg_read(r.UC_X86_REG_AL))
            with self.subTest(race=race):
                self.assertTrue(seen <= set(range(count * (sides - 1) + 1)), seen)
                if race == 1:
                    self.assertEqual(seen, set(range(8)))
                if count == 0:
                    self.assertEqual(seen, {0})

    def call(self, pattern, **regs):
        import re
        at = re.search(pattern, self.image, re.S).start()
        mu = self.mu
        mu.mem_write(SS * 16 + 0x7FC, struct.pack("<H", 0xFFF0))
        for name, value in dict(cs=TSR, ds=self.DS, ss=SS, esp=0x7FC, **regs).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(TSR * 16 + at, TSR * 16 + 0xFFF0)

    def test_panel_windows(self):
        from dsloader import kitpages
        combos = [(c, 0, 0) for c in range(1, 9)] + [(3, 6, 0), (3, 8, 0), (7, 1, 0), (1, 5, 0), (5, 8, 0),
                                                     (3, 5, 8), (4, 2, 0), (6, 8, 0)]
        for rules in (0, game.RULE_SPECIALIZE, game.RULE_KITS, game.RULE_SPECIALIZE | game.RULE_KITS):
            self.rules(rules)
            for classes in combos:
                with self.subTest(rules=rules, classes=classes):
                    sheet = bytearray(game.SHEET_SIZE)
                    sheet[0x21:0x24] = bytes(classes)
                    self.mu.mem_write(self.CREATION * 16, bytes(sheet))
                    for race in (1, 4):
                        sheet[0x18] = race
                        self.mu.mem_write(self.CREATION * 16, bytes(sheet))
                        self.call(rb"\x53\x51\xe8..\x89\xc1\xe8..\x88\xc3\xb8\xc4\x0b")
                        got = (self.mu.reg_read(r.UC_X86_REG_AX), self.mu.reg_read(r.UC_X86_REG_DX))
                        self.assertEqual(got, kitpages.panel_windows(classes, rules, race=race))
        self.assertEqual(kitpages.panel_windows((8, 0, 0), game.RULE_KITS), (kitpages.KIT_DISCIPLINES,
                                                                              kitpages.KIT_SPHERES))

    def test_pick_word(self):
        """PK_WORD: the weapon window's first line for a kind pointed at, as weaponchoice.pick_word:
        "EXPERT IN" for a ranger's or a Battle Mage's kind, "WEAPON OF CHOICE" for a Swashbuckler's,
        "SPECIALIZE IN" for a fighter's or
        gladiator's (any of its kinds) and a Justifier's; LV_MEMBER's sheet as it was after."""
        from dsloader import weaponchoice
        rules = game.RULE_SPECIALIZE | game.RULE_KITS
        self.rules(rules)
        self.mu.mem_write(self.DS * 16 + 0x1661, struct.pack("<HH", 0, self.SHEET))
        cases = (((9, 0, 0), (), 0, 0, "SPECIALIZE IN"),        # a fighter's first kind
                 ((9, 0, 0), (1,), 0, 5, "SPECIALIZE IN"),      # ... and its second
                 ((10, 0, 0), (), 0, 1, "SPECIALIZE IN"),       # a gladiator
                 ((13, 0, 0), (), 0, 0, "EXPERT IN"),           # a ranger
                 ((13, 0, 0), (1,), 0, 13, "EXPERT IN"),        # ... its bow
                 ((13, 0, 0), (), 2, 0, "SPECIALIZE IN"),       # a Justifier
                 ((11, 0, 0), (), 2, 1, "EXPERT IN"),           # a Battle Mage
                 ((17, 0, 0), (), 1, 2, "WEAPON OF CHOICE"),    # a Swashbuckler (no skill from it)
                 ((9, 17, 0), (), 1, 2, "SPECIALIZE IN"),       # ... a fighter/thief one specializes
                 ((9, 0, 0), (1, 2, 3, 4), 0, 5, "SPECIALIZE IN"))  # (no slot left: as before)
        old = game.RULES_IN_FORCE
        try:
            game.RULES_IN_FORCE = rules
            for classes, chosen, kit, kind, want in cases:
                with self.subTest(classes=classes, chosen=chosen, kit=kit, kind=kind):
                    sheet = bytearray(game.SHEET_SIZE)
                    sheet[0x21:0x24], sheet[0x24], sheet[0x43] = bytes(classes), 4, kit
                    sheet[0x14:0x14 + len(chosen)] = bytes(chosen)
                    self.mu.mem_write(self.SHEET * 16, bytes(sheet))
                    self.call(rb"\x50\x53\x56\x06\xba..\xc4\x1e\x61\x16", eax=kind)
                    dx = self.mu.reg_read(r.UC_X86_REG_DX)
                    text = bytes(self.mu.mem_read(TSR * 16 + dx, 16)).split(b"\0")[0].decode()
                    self.assertEqual(text, want)
                    self.assertEqual(weaponchoice.pick_word(bytes(sheet), kind), want)
                    self.assertEqual(bytes(self.mu.mem_read(self.SHEET * 16, game.SHEET_SIZE)), bytes(sheet))
                    self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX) & 0xFF, kind)
        finally:
            game.RULES_IN_FORCE = old

    def test_pick_title(self):
        """LV_TITLE_OF: the weapon window's title for LV_MEMBER, judged as PK_WORD judges its first
        kind: "PICK A WEAPON OF EXPERTISE," for a ranger or a Battle Mage (the user's report: a
        ranger was asked for a specialty), "PICK A WEAPON OF CHOICE," for a Swashbuckler,
        "PICK A WEAPON SPECIALTY," for a fighter, a gladiator or a
        Justifier; the sheet as it was after."""
        rules = game.RULE_SPECIALIZE | game.RULE_KITS
        self.rules(rules)
        self.mu.mem_write(self.DS * 16 + 0x1661, struct.pack("<HH", 0, self.SHEET))
        cases = (((9, 0, 0), 0, "PICK A WEAPON SPECIALTY,"), ((10, 0, 0), 0, "PICK A WEAPON SPECIALTY,"),
                 ((13, 0, 0), 0, "PICK A WEAPON OF EXPERTISE,"), ((13, 0, 0), 2, "PICK A WEAPON SPECIALTY,"),
                 ((11, 0, 0), 2, "PICK A WEAPON OF EXPERTISE,"), ((17, 0, 0), 1, "PICK A WEAPON OF CHOICE,"))
        old = game.RULES_IN_FORCE
        try:
            game.RULES_IN_FORCE = rules
            for classes, kit, want in cases:
                with self.subTest(classes=classes, kit=kit):
                    sheet = bytearray(game.SHEET_SIZE)
                    sheet[0x21:0x24], sheet[0x24], sheet[0x43] = bytes(classes), 4, kit
                    self.mu.mem_write(self.SHEET * 16, bytes(sheet))
                    self.call(rb"\x52\x31\xc0\xe8..\xb8..\x81\xfa..\x74", edx=0x1234)
                    ax = self.mu.reg_read(r.UC_X86_REG_AX)
                    text = bytes(self.mu.mem_read(TSR * 16 + ax, 32)).split(b"\0")[0].decode()
                    self.assertEqual(text, want)
                    self.assertEqual(self.mu.reg_read(r.UC_X86_REG_DX), 0x1234)
                    self.assertEqual(bytes(self.mu.mem_read(self.SHEET * 16, game.SHEET_SIZE)), bytes(sheet))
        finally:
            game.RULES_IN_FORCE = old

    SPEC_GET = rb"\x26\xf6\x47\x16\x80\x75\x06\x26\x0f\xb6\x40\x14\xc3"
    SPEC_SET = rb"\x50\x56\x57\x89\xf7\x31\xf6\x50\xe8"
    # (a new member's sheet at creation's DONE, CR_WEAPONS: no specs and no age, packed)
    AGE_PUT = rb"\x66\x50\x66\x52\x56\x26\x0f\xb6\x77\x18"

    def test_spec_layouts(self):
        """SPEC_GET reads the four layouts alike (a gladiator's four kinds: a byte each up to 2.12,
        5 bits each in 2.13, base 17 in V2; V3's the first and the others ascending); SPEC_SET puts any in V3, 2.13's age kept
        and no roll known, a roll kept as it was. As game.spec_kinds and game.packed_specs."""
        import re
        for pattern in (self.SPEC_GET, self.SPEC_SET, self.AGE_PUT):
            self.assertEqual(len(re.findall(pattern, self.image, re.S)), 1)
        kinds = (9, 16, 1, 2)
        at = self.SHEET * 16
        five = (sum(k << 5 * i for i, k in enumerate(kinds)) | 0x800000).to_bytes(3, "little") + bytes((30,))
        base17 = (sum(k * 17 ** i for i, k in enumerate(kinds)) | 7 << 17 | 0xC00000).to_bytes(3, "little") + bytes((30,))

        def slots():
            out = []
            for i in range(4):
                self.call(self.SPEC_GET, es=self.SHEET, ebx=0, esi=i)
                out.append(self.mu.reg_read(r.UC_X86_REG_AX))
            return tuple(out)

        for name, layout, want in (("bytes", bytes(kinds), kinds), ("2.13", five, kinds), ("base 17", base17, kinds),
                                   ("V3", game.packed_specs(kinds, 30, 7), (9, 1, 2, 16))):
            with self.subTest(layout=name):
                sheet = bytes(0x14) + layout + bytes(0x2F)
                self.mu.mem_write(at, sheet)
                self.assertEqual(slots(), want)
                self.assertEqual(tuple(game.spec_kinds(sheet)), want)
        for layout, age, roll in ((bytes(kinds), 0, None), (five, 30, None), (base17, 30, 7),
                                  (game.packed_specs(kinds, 30, 7), 30, 7)):
            with self.subTest(set_on=layout.hex()):
                self.mu.mem_write(at, bytes(0x14) + layout + bytes(0x2F))
                new = list(slots())  # (slot 3 as SPEC_GET reads it now: 2, or V3's 16)
                new[3] = 22
                self.call(self.SPEC_SET, es=self.SHEET, ebx=0, esi=3, eax=22)
                self.assertEqual(bytes(self.mu.mem_read(at + 0x14, 4)), game.packed_specs(new, age, roll))
                self.assertEqual(slots(), tuple(game.spec_kinds(bytes(0x14) + game.packed_specs(new))))
        import random
        picks = [(22, 21, 20, 19), (17, 0, 0, 0), (0, 0, 0, 0), (3, 22, 0, 0), (19, 18, 0, 0), (1, 2, 3, 4)]
        rng = random.Random(5)
        picks += [tuple(rng.sample(range(1, 23), 4)) for _ in range(40)]
        for many in picks:
            with self.subTest(many=many):  # (SPEC_SET slot by slot: as game.packed_specs, the first kept first)
                self.mu.mem_write(at, bytes(0x14) + game.packed_specs((), 4, 2) + bytes(0x2F))
                for i, k in enumerate(many):
                    if k:
                        self.call(self.SPEC_SET, es=self.SHEET, ebx=0, esi=i, eax=k)
                self.assertEqual(bytes(self.mu.mem_read(at + 0x14, 4)), game.packed_specs(many, 4, 2))
                chosen = [k for k in many if k]
                chosen = chosen[:1] + sorted(chosen[1:])
                self.assertEqual(slots(), tuple(chosen + [0] * (4 - len(chosen))))

    def test_age_put(self):
        """DONE's AGE_PUT: the new member's +14h..+17h no specs, a roll of its race's dice (0 to the
        dice less their count's most) and the age it gives; no race: no roll, no age."""
        at = self.SHEET * 16
        for race, (count, sides) in ((1, (1, 8)), (2, (4, 6)), (8, (0, 1))):
            for _ in range(20):
                sheet = bytearray(0x47)
                sheet[0x14:0x18] = b"\xff\xff\xff\xff"  # (the slot's last character's)
                sheet[0x18] = race
                self.mu.mem_write(at, bytes(sheet))
                self.call(self.AGE_PUT, es=self.SHEET, ebx=0, esi=0x1234)
                got = bytes(self.mu.mem_read(at, 0x47))
                roll = game.sheet_roll(got)
                self.assertEqual(game.spec_kinds(got), bytes(4))
                self.assertTrue(0 <= roll <= count * (sides - 1), (race, roll))
                self.assertEqual(game.sheet_age(got), count + roll + 1)
                self.assertEqual(self.mu.reg_read(r.UC_X86_REG_SI), 0x1234)
        sheet = bytearray(0x47)
        self.mu.mem_write(at, bytes(sheet))
        self.call(self.AGE_PUT, es=self.SHEET, ebx=0)
        got = bytes(self.mu.mem_read(at, 0x47))
        self.assertEqual((game.sheet_roll(got), game.sheet_age(got), game.spec_kinds(got)), (None, 0, bytes(4)))

    ED_KEEP = rb"\x66\x50\x66\x52\x2e\x66\x8b\x16(..)\x66\xf7\xc2\x00\x00\x40\x00"

    def test_edit_keeps_its_specs(self):
        """DONE after EDIT (CR_OPEN's ED_*): ED_SAME only for the member's own race, classes and kit, and
        ED_KEEP its weapon specs as they were, with the creation screen's roll and the age it gives
        (an older sheet's dword as it was)."""
        import re
        specs = struct.unpack("<H", re.search(self.ED_KEEP, self.image, re.S).group(1))[0]
        ed_on, ed_classes, ed_kit, ed_race = specs - 10, specs - 8, specs + 4, specs + 5
        same = rb"\x2e\x80\x3e" + re.escape(struct.pack("<H", ed_on)) + rb"\x00\x74.\x66\x50"
        at = self.SHEET * 16
        kept = game.packed_specs(b"\x01\x04", 3, 2)
        for on, classes, kit, race, want in ((1, (9, 0, 0), 2, 1, True), (1, (9, 0, 0), 1, 1, False),
                                            (1, (10, 0, 0), 2, 1, False), (0, (9, 0, 0), 2, 1, False),
                                            (1, (9, 0, 0), 2, 2, False)):  # (another race: another group's kit)
            with self.subTest(on=on, classes=classes, kit=kit, race=race):
                self.mu.mem_write(TSR * 16 + ed_on, bytes((on,)))
                self.mu.mem_write(TSR * 16 + ed_classes, bytes((9, 0, 0, 0)))
                self.mu.mem_write(TSR * 16 + ed_kit, bytes((2,)))
                self.mu.mem_write(TSR * 16 + ed_race, bytes((1,)))
                sheet = bytearray(0x47)
                sheet[0x21:0x24], sheet[0x43], sheet[0x18] = bytes(classes), kit, race
                self.mu.mem_write(at, bytes(sheet))
                self.call(same, es=self.SHEET, ebx=0)
                self.assertEqual(not self.mu.reg_read(r.UC_X86_REG_EFLAGS) & 1, want)
        for before in (kept, bytes((2, 0, 0, 0))):  # (v2; a 2.12 sheet's bytes)
            with self.subTest(before=before.hex()):
                self.mu.mem_write(TSR * 16 + specs, before)
                sheet = bytearray(0x47)
                sheet[0x14:0x18], sheet[0x18] = b"\xff\xff\xff\xff", 1
                self.mu.mem_write(at, bytes(sheet))
                self.call(self.ED_KEEP, es=self.SHEET, ebx=0, esi=0x1234)
                got = bytes(self.mu.mem_read(at, 0x47))
                self.assertEqual(game.spec_kinds(got), game.spec_kinds(bytes(0x14) + before + bytes(0x2F)))
                if before is kept:
                    roll = game.sheet_roll(got)
                    self.assertTrue(0 <= roll <= 7)
                    self.assertEqual(game.sheet_age(got), roll + 2)
                else:
                    self.assertEqual(got[0x14:0x18], before)
                self.assertEqual(self.mu.reg_read(r.UC_X86_REG_SI), 0x1234)

    def test_effects_specs(self):
        """EF_LINES_OF: the Effects screen's weapon lines, the chosen kinds' and then a ranger's bow,
        chosen or not (as GameData.specializations): a cleric/ranger's long sword and bow."""
        import re
        from unicorn import UC_HOOK_CODE
        self.rules(game.RULE_SPECIALIZE)
        line = re.search(rb"\x50\x2e\xa1..\x2e\xff\x06..\x2e\x80\x3e..\x00", self.image, re.S).start()
        lines = []

        def seen(mu, address, size, data):
            si = mu.reg_read(r.UC_X86_REG_SI)
            lines.append(bytes(mu.mem_read(TSR * 16 + si, 24)).split(b"\0")[0].decode().strip())
        hook = self.mu.hook_add(UC_HOOK_CODE, seen, begin=TSR * 16 + line, end=TSR * 16 + line)
        bow = 13
        cases = (((1, 13, 0), (0,), ["EXPERT IN", "LONG SWORD", "BOW"]),     # the Rescuer's
                 ((13, 0, 0), (bow,), ["EXPERT IN", "BOW"]),                # chosen: once
                 ((9, 0, 0), (0,), ["SPECIALIZED IN", "LONG SWORD"]))       # a fighter: no bow
        try:
            for classes, chosen, want in cases:
                with self.subTest(classes=classes):
                    sheet = bytearray(game.SHEET_SIZE)
                    sheet[0x21:0x24] = bytes(classes)
                    sheet[0x24:0x27] = bytes(3 if c else 0 for c in classes)
                    for i, k in enumerate(chosen):
                        sheet[0x14 + i] = k + 1
                    self.mu.mem_write(self.SHEET * 16, bytes(sheet))
                    del lines[:]
                    self.call(rb"\x2e\xc6\x06..\xff\x2e\xc7\x06..\x00\x00\xe8", es=self.SHEET, ebx=0)
                    self.assertEqual(lines, want)
            # an age in each member's STATS (aging.py) adds no lines: it is on the inventory panel
            hdr = TSR * 16 + self.image.find(HDR_SIG)
            stats = TSR * 16 + struct.unpack("<H", bytes(self.mu.mem_read(hdr + 162, 2)))[0]
            entry = bytearray(34)
            entry[0] = 1
            struct.pack_into("<HBBH", entry, 28, 23, 0, 1, 40)
            for member in range(4):
                self.mu.mem_write(stats + member * 34, bytes(entry))
            del lines[:]
            self.call(rb"\x2e\xc6\x06..\xff\x2e\xc7\x06..\x00\x00\xe8", es=self.SHEET, ebx=0)
            self.assertEqual(lines, ["SPECIALIZED IN", "LONG SWORD"])
            self.mu.mem_write(stats, bytes(34 * 4))
        finally:
            self.mu.hook_del(hook)

    def test_effects_line(self):
        """KIT_OF_SHEET: the Effects screen's line for kit AL ("KIT: RAVAGER")."""
        from dsloader import kitpages
        for name, kid in kitpages.KIT_IDS.items():
            with self.subTest(name=name):
                self.call(rb"\x50\x51\x57\x1e\x2e\x8e\x1e..\xbe..\x80\x3c\x00", eax=kid)
                si = self.mu.reg_read(r.UC_X86_REG_SI)
                text = bytes(self.mu.mem_read(TSR * 16 + si, 24)).split(b"\0")[0].decode()
                self.assertEqual(text, "KIT: " + kitpages.row_text(name))

    CREATURES, ITEMS, TYPES = 0x8200, 0x8300, 0x8400

    def test_two_kits_ac(self):
        """KIT_AC for a human with a kit for each of two classes, both awake: a Ravager fighter 3 who
        became a Grove Warden druid, now 4: both kits' (kits.ac), added."""
        from dsloader import kits, kitpages
        self.rules(game.RULE_KITS)
        for druid, both in ((4, True), (2, False)):
            with self.subTest(druid=druid):
                self.creature(5, 0)
                sheet = bytearray(self.mu.mem_read(self.SHEET * 16 + 5 * 0x47, game.SHEET_SIZE))
                sheet[0x18], sheet[0x21:0x23], sheet[0x24:0x26], sheet[kitpages.KIT_BYTE] = 1, bytes((5, 9)), bytes((druid, 3)), 0b0111
                self.mu.mem_write(self.SHEET * 16 + 5 * 0x47, bytes(sheet))
                self.assertEqual(kitpages.kit_ids(bytes(sheet)), [kits.RAVAGER, kits.GROVE_WARDEN] if both else [kits.GROVE_WARDEN])
                want = 10 + kits.ac(kits.GROVE_WARDEN, False, druid) + (kits.ac(kits.RAVAGER, False, 3, 10) if both else 0)
                self.assertEqual(self.kit_ac(), want)

    def test_grove_warden_ac(self):
        """KIT_AC for a Grove Warden: 1 better for every 3 druid levels (kits.ac)."""
        from dsloader import kits
        self.rules(game.RULE_KITS)
        for level in range(1, 11):
            with self.subTest(level=level):
                self.creature(5, 1, level=level)
                self.assertEqual(self.kit_ac(), 10 + kits.ac(kits.GROVE_WARDEN, False, level))

    def test_ravager_ac(self):
        """KIT_AC for a Ravager: its table by level where better than the sheet's base AC (+27h),
        the armour's improvement kept (kits.ac)."""
        from dsloader import kits
        self.rules(game.RULE_KITS)
        for level in (0, 1, 2, 3, 8, 9, 12, 17, 18, 20):
            for base in (10, 5, 0):
                with self.subTest(level=level, base=base):
                    self.creature(9, 3, level=level, base=base)
                    self.assertEqual(self.kit_ac(), 10 + kits.ac(kits.RAVAGER, False, level, base))
        for level in (0, 1):  # (level 0 as 1: the table's first, not its last, AC 3)
            self.creature(9, 3, level=level, base=10)
            self.assertEqual(self.kit_ac(), 7)

    def test_shield_ac(self):
        """KIT_AC with a shield in a hand and without: a Sentinel's 2, an Arena Champion's 1;
        a Shapeshifter's none."""
        from dsloader import kits, kitpages
        self.rules(game.RULE_KITS)
        for cls, kit in ((9, 2), (10, 1), (5, 3), (10, 2), (9, 0)):
            for shield in (True, False):
                with self.subTest(cls=cls, kit=kit, shield=shield):
                    self.creature(cls, kit, shield=shield)
                    sheet = bytearray(game.SHEET_SIZE)
                    sheet[0x21], sheet[kitpages.KIT_BYTE] = cls, kit
                    self.assertEqual(self.kit_ac(), 10 + kits.ac(first_kit(bytes(sheet)), shield))

    def test_dance_ac(self):
        """KIT_AC for a Battle Dancer (an elf cleric/fighter, party member 2): its dance (the header's
        +351, KIT_DANCE) 1 better or 1 worse; nothing for another party member's dance."""
        from dsloader import kits
        self.rules(game.RULE_KITS)
        hdr = TSR * 16 + self.image.find(HDR_SIG)
        try:
            for dance in (1, -1, 0):
                with self.subTest(dance=dance):
                    self.mu.mem_write(hdr + 351, struct.pack("4b", 0, 0, dance, 0))
                    self.creature(1, 1, index=2, second=9, race=3)
                    self.assertEqual(self.kit_ac(), 10 + kits.dance_ac(kits.BATTLE_DANCER, dance))
            self.mu.mem_write(hdr + 351, struct.pack("4b", 1, 1, 0, 1))
            self.creature(1, 1, index=2, second=9, race=3)
            self.assertEqual(self.kit_ac(), 10)
        finally:
            self.mu.mem_write(hdr + 351, bytes(4))

    def test_wild_ac(self):
        """KIT_AC for a Wild Fury (a mul druid/fighter, party member 2) fighting wild (the header's
        +355, KIT_WILD bit 2: the Loader sets it whatever the check, bit 6 too when it passed): 3
        worse, no worse than 10 (kits.wild_ac); bit 6 alone (never set so), as it is."""
        from dsloader import kits
        self.rules(game.RULE_KITS)
        hdr = TSR * 16 + self.image.find(HDR_SIG)
        try:
            self.creature(5, 1, index=2, second=9, race=7)
            self.assertEqual(self.kit_of(5, 1, game.RULE_KITS, 9, 7), kits.WILD_FURY)
            self.assertNotEqual(self.kit_of(1, 1, game.RULE_KITS, 9, 7), kits.WILD_FURY)  # (a mul cleric/fighter: none)
            self.assertNotEqual(self.kit_of(1, 1, game.RULE_KITS, 9, 3), kits.WILD_FURY)  # (an elf's: Battle Dancer)
            for bits in (0x04, 0x44, 0x40, 0x0B):
                for ac in (-2, 3, 8, 10, 12):
                    with self.subTest(bits=bits, ac=ac):
                        self.mu.mem_write(hdr + 355, bytes((bits,)))
                        self.assertEqual(self.kit_ac(ac), kits.wild_ac(ac) if bits & 0x04 else ac)
            self.assertEqual([kits.wild_ac(a) for a in (-2, 8, 10, 12)], [1, 10, 10, 12])
        finally:
            self.mu.mem_write(hdr + 355, bytes(1))

    def kit_ac(self, ac=10):
        """KIT_AC for thing 7, the game's AC AC: the AC."""
        self.mu.mem_write(SS * 16 + BP + 6, struct.pack("<H", 7))
        self.call(rb"\x2e\xf7\x06..\x01\x00(?:\x74.|\x0f\x84..)\x53\x51\x52\x06\x89\xc1", eax=ac & 0xFFFF,
                  ebp=BP)
        return struct.unpack("<h", struct.pack("<H", self.mu.reg_read(r.UC_X86_REG_AX)))[0]

    def creature(self, cls, kit, index=5, level=1, base=10, shield=False, second=0, race=0, third=0, intel=0):
        """Creature INDEX (its sheet the same number) of class CLS with kit KIT, its base AC BASE,
        a shield in its left hand or not (SHIELD); the things table's thing 7 is it, thing 8 the
        shield's item list."""
        from dsloader import kitpages
        mu = self.mu
        mu.mem_write(self.DS * 16 + 0x1665, struct.pack("<HH", 0, self.CREATURES))
        mu.mem_write(self.DS * 16 + 0x1661, struct.pack("<HH", 0, self.SHEET))
        rec = bytearray(0x3A)
        rec[4:6] = struct.pack("<H", index)
        rec[0x25] = intel
        struct.pack_into("<HHH", rec, 8, 8 if shield else 0x270F, 0x270F, 0x270F)
        mu.mem_write(self.CREATURES * 16 + index * 0x3A, bytes(rec))
        mu.mem_write(self.DS * 16 + 0x165D, struct.pack("<HH", 0, self.ITEMS))
        mu.mem_write(self.DS * 16 + 0x1669, struct.pack("<HH", 0, self.TYPES))
        item = bytearray(0x15)
        struct.pack_into("<H", item, 4, 0x270F)
        struct.pack_into("<H", item, 0x0A, 4)
        item[0x11] = 10  # (a shield, type 4, in the left hand)
        mu.mem_write(self.ITEMS * 16 + 3 * 0x15, bytes(item))
        mu.mem_write(self.TYPES * 16 + 4 * 0x14, bytes((4,)) + bytes(14) + bytes((0x80,)))
        sheet = bytearray(game.SHEET_SIZE)
        sheet[0x21], sheet[0x24], sheet[kitpages.KIT_BYTE] = cls, level, kit
        sheet[0x22], sheet[0x25], sheet[0x18] = second, level if second else 0, race  # (two classes at once)
        sheet[0x23], sheet[0x26] = third, level if third else 0  # (or three)
        sheet[0x27] = base & 0xFF
        mu.mem_write(self.SHEET * 16 + index * 0x47, bytes(sheet))
        things = ((self.DS + 0x3972 - 0x4356) & 0xFFFF) * 16 + 0xC36
        mu.mem_write(things + 7 * 3, struct.pack("<Bh", 2, index))
        mu.mem_write(things + 8 * 3, struct.pack("<Bh", 1, 3))

    def test_assassin_backstab(self):
        """STAB_TIMES (an INT handler, AX the game's multiplier, [BP-4] the damage, [BP+0Eh] the
        attacker): an Assassin's (a thief, its second kit) one more, a foe's too; another kit's, or the
        kits off, the game's (kits.backstab_times)."""
        import re
        from dsloader import kits
        at = re.search(rb"\x50\x8b\x46\x0e\xe8.." + bytes([kits.ASSASSIN]) + rb"\x58\x75", self.image, re.S).start()
        handler = self.image[at:at + 12].hex()
        for rules, kit, index, want in ((game.RULE_KITS, 2, 2, 4), (game.RULE_KITS, 1, 2, 3), (game.RULE_KITS, 2, 5, 4),
                                        (0, 2, 2, 3)):
            with self.subTest(rules=rules, kit=kit, index=index):
                self.rules(rules)
                self.creature(17, kit, index=index)
                self.mu.mem_write(SS * 16 + BP + 0x0E, struct.pack("<H", index))
                self.mu.mem_write(SS * 16 + BP - 4, struct.pack("<h", 10))
                self.run_int(0x70, handler, 2, eax=3)
                self.assertEqual(struct.unpack("<h", self.mu.mem_read(SS * 16 + BP - 4, 2))[0], 10 * want)
        self.assertEqual(kits.backstab_times(kits.ASSASSIN, 2), 3)

    def test_ac_and_move(self):
        """KIT_AC and KIT_MOVE as kits.ac (without a shield) and kits.move."""
        from dsloader import kits, kitpages
        for rules in (game.RULE_KITS, 0):
            self.rules(rules)
            for cls, kit in ((9, 3), (9, 2), (9, 1), (13, 1), (17, 1), (9, 0)):
                with self.subTest(rules=rules, cls=cls, kit=kit):
                    self.creature(cls, kit)
                    sheet = bytearray(game.SHEET_SIZE)
                    sheet[0x21], sheet[kitpages.KIT_BYTE] = cls, kit
                    kid = first_kit(bytes(sheet)) if rules else 0
                    self.mu.mem_write(SS * 16 + BP + 6, struct.pack("<H", 7))
                    self.assertEqual(self.kit_ac(), 10 + kits.ac(kid, False, 1))
                    self.call(rb"\x50\x89\xf0\xe8..\x1d", eax=120, esi=5)
                    self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 120 + 10 * kits.move(kid))
        self.rules(game.RULE_KITS)  # a half-elf cleric/ranger Rescuer: 2 more
        self.creature(1, 1, second=13, race=4)
        self.call(rb"\x50\x89\xf0\xe8..\x1d", eax=120, esi=5)
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 140)
        self.assertEqual(kits.move(kits.RESCUER), 2)

    def test_saves(self):
        """KIT_SAVE (thing 7 saving) as kits.save, for spells, psionic powers, monsters' attacks
        and the charms."""
        from dsloader import kits, kitpages
        self.rules(game.RULE_KITS)
        spells = (self.DS - (0x4356 - 0x3CB4)) * 16 + 0x40  # (the spell records, 20h each)
        kinds = {13: 2, 40: 4, 61: 3, 137: 8, 177: 4}  # (2 fire, 4 cold: no kit's since the Wanderer's went)
        for spell, k in kinds.items():
            self.mu.mem_write(spells + spell * 0x20 + 0x1A, bytes((k,)))
        for cls, kit in ((9, 1), (9, 2), (9, 3), (13, 1), (5, 3), (9, 0)):
            self.creature(cls, kit)
            sheet = bytearray(game.SHEET_SIZE)
            sheet[0x21], sheet[kitpages.KIT_BYTE] = cls, kit
            kid = first_kit(bytes(sheet))
            for spell in (0, 2, 13, 40, 61, 82, 137, 138, 158, 159, 177, 300):
                with self.subTest(cls=cls, kit=kit, spell=spell):
                    self.call(rb"\x50\x53\x51\x06\x89\xc1\xe8..\x89\xfb", eax=spell, esi=3, edi=7)
                    want = 3 + kits.save(kid, spell)
                    self.assertEqual(self.mu.reg_read(r.UC_X86_REG_SI), want & 0xFFFF)
        self.assertEqual((kits.save(kits.SENTINEL, 13), kits.save(kits.SENTINEL, 158), kits.save(kits.MYRMIDON, 2),
                          kits.save(kits.MYRMIDON, 13)), (-1, 0, -4, 0))

    def test_initiative(self):
        """PROBE_INIT: the game's 20 added, and kits.initiative (a Sentinel's 2, a Myrmidon's 2 less)."""
        from dsloader import kits, kitpages
        from dsloader.gamepatch import VEC_INIT
        at = self.image.find(bytes.fromhex("83c214"))
        self.assertGreater(at, 0)
        self.mu.mem_write(VEC_INIT * 4, struct.pack("<HH", at, TSR))
        self.mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        self.mu.mem_write(CALLER * 16 + 0x600, bytes((0xCD, VEC_INIT, 0x90)))
        self.rules(game.RULE_KITS)
        self.assertEqual(kits.initiative(kits.MYRMIDON), -2)
        for cls, kit in ((9, 2), (9, 3), (17, 2), (9, 0), (9, 1)):
            with self.subTest(cls=cls, kit=kit):
                self.creature(cls, kit)
                sheet = bytearray(game.SHEET_SIZE)
                sheet[0x21], sheet[kitpages.KIT_BYTE] = cls, kit
                for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7FC, eflags=IF | 2, edx=5, esi=5,
                                        eax=0x1111).items():
                    self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                self.mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + 0x603)
                self.assertEqual(self.mu.reg_read(r.UC_X86_REG_DX), 25 + kits.initiative(first_kit(bytes(sheet))))
                self.assertEqual((self.mu.reg_read(r.UC_X86_REG_AX), self.mu.reg_read(r.UC_X86_REG_SP)), (0x1111, 0x7FC))

    def test_avenger_spells(self):
        """A Wilderness Avenger (a half-elf druid/fighter) never knows the healing spells
        (kits.AVENGER_NO_HEAL): PROBE_EL_KNOW's AV_KNOW, as a character is made, and AV_GRANT
        (5E499h, "test es:[bx+19Dh],edx" where a priest is given its spheres' spells, [BP+6] the
        character, SI the spell), ZF set for them; its other spells, another kit's, or the kits off,
        the game's test. WALL_DMG's and AREA_DMG's AV_CAUSE: its Cause Light, Serious and Critical
        Wounds 1 more a die (kits.harm_bonus), on the damage and on a helpless target's, when it cast
        them (CAST_WHO, CAST_SITE's)."""
        from dsloader import gamepatch, kits
        image = load_image()
        at = install_at(image, gamepatch.VEC_CR_SPELLS)
        self.mu.mem_write(gamepatch.VEC_CR_SPELLS * 4, struct.pack("<HH", struct.unpack_from("<H", image, at + 4)[0], TSR))
        if not getattr(self, "hooked", False):
            self.mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
            self.hooked = True
        patch = next(p for p in gamepatch.PATCHES if p.name == "av_grant")
        self.assertEqual((patch.offset, patch.original.hex()), (0x5E499, "662685979d01"))
        spells, bit = 0x6600, 2 << 5  # (the air druid's bit)
        def site(number, length, **regs):
            self.at = getattr(self, "at", 0x600) + 0x10
            start = CALLER * 16 + self.at
            self.mu.mem_write(start, bytes((0xCD, gamepatch.VEC_CR_SPELLS, number)) + b"\x90" * (length - 3))
            for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7F0, ebp=BP, eflags=IF | 2, **regs).items():
                self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            self.mu.emu_start(start, start + length, count=20000)
            self.assertEqual(self.mu.reg_read(r.UC_X86_REG_SP), 0x7F0)
        from dsloader.gamepatch import VEC_EL_KNOW
        for rules in (game.RULE_KITS, 0):
            self.rules(rules)
            for kit in (1, 0):
                self.creature(5, kit, second=9, race=4)  # (combatant 7, creature 5)
                avenger = self.kit_of(5, kit, rules, 9, 4) == kits.AVENGER
                self.mu.mem_write(SS * 16 + BP + 6, struct.pack("<H", 7))
                for spell, mask in ((71, 0x13C3FE), (72, 0x13C3FE), (108, 0x120222), (112, 0x1003C2), (127, 0x1003C2),
                                    (128, 0x1003C2), (69, 0x13C3FE), (71, 0x10808A)):
                    self.mu.mem_write(spells * 16 + spell * 7 + 0x19D, struct.pack("<I", mask))
                    known = bool(mask & bit) and kits.knows_heal(kits.AVENGER if avenger else 0, spell)
                    with self.subTest(rules=rules, kit=kit, spell=spell, mask=hex(mask), probe="know"):
                        self.run_vector(VEC_EL_KNOW, 6, eax=bit, ebx=spell * 7, ecx=0x12345678, esi=5, es=spells)
                        self.assertEqual(not self.mu.reg_read(r.UC_X86_REG_EFLAGS) & 0x40, known)
                        self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_EAX, r.UC_X86_REG_EBX,
                                                                        r.UC_X86_REG_ECX, r.UC_X86_REG_SI)],
                                         [bit, spell * 7, 0x12345678, 5])
                    with self.subTest(rules=rules, kit=kit, spell=spell, mask=hex(mask), probe="grant"):
                        site(gamepatch.AV_GRANT, 6, ebx=spell * 7, edx=bit, esi=spell, edi=0x7777, es=spells)
                        self.assertEqual(not self.mu.reg_read(r.UC_X86_REG_EFLAGS) & 0x40, known)
                        self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_EBX, r.UC_X86_REG_EDX,
                                                                        r.UC_X86_REG_SI, r.UC_X86_REG_DI)],
                                         [spell * 7, bit, spell, 0x7777])
                cast = TSR * 16 + image.find(bytes((72, 1, 113, 2, 128, 3))) + 6  # (CAST_WHO, CAST_SPELL)
                for spell in (72, 113, 128, 71, 131):
                    for who in (7, 8):
                        with self.subTest(rules=rules, kit=kit, spell=spell, who=who, probe="cause"):
                            self.mu.mem_write(cast, struct.pack("<HH", who, spell))
                            self.mu.mem_write(SS * 16 + BP - 8, struct.pack("<h", 24))
                            site(gamepatch.WALL_DMG, 3, eax=5, edi=spell, esi=40)
                            dealt, most = struct.unpack("<hh", self.mu.mem_read(SS * 16 + BP - 8, 4))[::-1]
                            bonus = kits.harm_bonus(kits.AVENGER, spell) if avenger and who == 7 else 0
                            self.assertEqual((dealt, most), (5 + bonus, 24 + bonus))
                            self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 5 + bonus)
                        with self.subTest(rules=rules, kit=kit, spell=spell, who=who, probe="area"):
                            self.mu.mem_write(SS * 16 + BP - 0x14, struct.pack("<h", 24))
                            site(gamepatch.AREA_DMG, 3, eax=5, ebx=0x2222, edi=spell, esi=40)
                            dealt, most = struct.unpack("<hh", self.mu.mem_read(SS * 16 + BP - 0x14, 4))[::-1]
                            self.assertEqual((dealt, most), (5 + bonus, 24 + bonus))
                            self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_AX, r.UC_X86_REG_BX,
                                                                            r.UC_X86_REG_SI, r.UC_X86_REG_DI)],
                                             [5 + bonus, 0x2222, 40, spell])
                self.mu.mem_write(cast, struct.pack("<HH", 7, 113))  # (another spell cast last: the game's)
                site(gamepatch.WALL_DMG, 3, eax=5, edi=72, esi=40)
                self.assertEqual(struct.unpack("<h", self.mu.mem_read(SS * 16 + BP - 6, 2))[0], 5)
        # a Healer (a water cleric) and a Lifebinder (a druid) never know the harming spells
        # (kits.NO_HARM: AV_HARM), the kits on; a Grove Warden and a Crusader do
        self.rules(game.RULE_KITS)
        for cls, kit in ((4, 2), (5, 2), (5, 1), (4, 3)):
            self.creature(cls, kit)
            kid = self.kit_of(cls, kit)
            self.mu.mem_write(SS * 16 + BP + 6, struct.pack("<H", 7))
            for spell in (72, 113, 128, 97, 119, 136, 71, 112):
                self.mu.mem_write(spells * 16 + spell * 7 + 0x19D, struct.pack("<I", 0xFFFFFFFF))
                known = kits.knows_heal(kid, spell)
                with self.subTest(cls=cls, kit=kit, spell=spell, probe="harm know"):
                    self.run_vector(VEC_EL_KNOW, 6, eax=bit, ebx=spell * 7, ecx=0x12345678, esi=5, es=spells)
                    self.assertEqual(not self.mu.reg_read(r.UC_X86_REG_EFLAGS) & 0x40, known)
                with self.subTest(cls=cls, kit=kit, spell=spell, probe="harm grant"):
                    site(gamepatch.AV_GRANT, 6, ebx=spell * 7, edx=bit, esi=spell, edi=0x7777, es=spells)
                    self.assertEqual(not self.mu.reg_read(r.UC_X86_REG_EFLAGS) & 0x40, known)
        self.assertEqual([kits.knows_heal(k, s) for k in (kits.HEALER, kits.LIFEBINDER, kits.GROVE_WARDEN)
                          for s in (72, game.HARM_SPELL)], [False, False, False, False, True, True])
        self.assertEqual([kits.harm_bonus(kits.AVENGER, s) for s in (72, 113, 128, 71)], [1, 2, 3, 0])
        self.assertEqual(kits.harm_bonus(kits.HEALER, 72), 0)
        self.assertFalse(kits.knows_heal(kits.AVENGER, game.HEAL_SPELL))
        self.assertTrue(kits.knows_heal(kits.HEALER, 71))

    def test_amulet_resistance(self):
        """AMULET_MR (7A4FDh, "cmp word [bp-0Ch],0" in the magic resistance routine, [BP+6] the
        target's combatant): an Amulet of Magic Resistance at the neck adds 15 to [BP-0Ch] before
        the test, whose flags come back; another neck item, or one in the backpack, doesn't."""
        from dsloader import gamepatch, worldgear
        image = load_image()
        at = install_at(image, gamepatch.VEC_CR_SPELLS)
        self.mu.mem_write(gamepatch.VEC_CR_SPELLS * 4, struct.pack("<HH", struct.unpack_from("<H", image, at + 4)[0], TSR))
        self.mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        self.mu.mem_write(self.hdr + 212, struct.pack("<H", game.GAME_TYPES))
        def test(item_type, slot, resistance):
            self.creature(9, 0, shield=True)  # (creature 5, thing 7; its item 3 the one to test)
            item = bytearray(0x15)
            struct.pack_into("<H", item, 4, 0x270F)
            struct.pack_into("<H", item, 0x0A, item_type)
            item[0x11] = slot
            self.mu.mem_write(self.ITEMS * 16 + 3 * 0x15, bytes(item))
            self.mu.mem_write(SS * 16 + 0x800 + 6, struct.pack("<H", 7))
            self.mu.mem_write(SS * 16 + 0x800 - 0x0C, struct.pack("<h", resistance))
            self.mu.mem_write(CALLER * 16 + 0x600, bytes((0xCD, gamepatch.VEC_CR_SPELLS, gamepatch.AMULET_SITE, 0x90)))
            for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7F0, ebp=0x800, eflags=IF | 2).items():
                self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            self.mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + 0x603)
            got, = struct.unpack("<h", self.mu.mem_read(SS * 16 + 0x800 - 0x0C, 2))
            return got, bool(self.mu.reg_read(r.UC_X86_REG_EFLAGS) & 0x40)
        neck = game.EQUIP_SLOTS.index("neck")
        self.assertEqual(test(game.MR_AMULET_TYPE, neck, 0), (worldgear.AMULET_PERCENT, False))
        self.assertEqual(test(game.MR_AMULET_TYPE, neck, 30), (30 + worldgear.AMULET_PERCENT, False))
        self.assertEqual(test(36, neck, 0), (0, True))  # (the game's Necklace)
        self.assertEqual(test(game.MR_AMULET_TYPE, 20, 0), (0, True))  # (in the backpack)

    def test_spell_arrows(self):
        """ARROW_HIT and ARROW_SPELL (58B63h, 58B78h: the weapon attack routine's test of the
        weapon's spell, +0Fh, and its taking it): a shot from a bow with spell arrows (their name,
        kept by PROBE_ARROW) casts the arrows' spell when a Spellarcher shot it; plain arrows, a
        melee hit or a sling, the weapon's own; anyone else's shot, none (spellarrows.py). The cast's
        save is the spell's own: none against Shocking Grasp or Vampiric Touch (no ARROW_SAVE since 2.18)."""
        from dsloader import gamepatch, spellarrows
        from dsloader.gamepatch import VEC_ARROW
        image, mu = load_image(), self.mu
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        at = install_at(image, gamepatch.VEC_CR_SPELLS)
        mu.mem_write(gamepatch.VEC_CR_SPELLS * 4, struct.pack("<HH", struct.unpack_from("<H", image, at + 4)[0], TSR))
        mu.mem_write(VEC_ARROW * 4, struct.pack("<HH", image.find(bytes.fromhex("53560650c41e5d16")), TSR))
        mu.mem_write(self.DS * 16 + 0x165D, struct.pack("<HH", 0, self.ITEMS))
        ammo_seg = 0x7800

        def run(code, at, **regs):  # (each piece of code at its own place: the emulator keeps what it has run)
            mu.mem_write(CALLER * 16 + at, code)
            for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7F0, ebp=BP, eflags=IF | 2, **regs).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(CALLER * 16 + at, CALLER * 16 + at + len(code))

        self.rules(game.RULE_KITS)
        mu.mem_write(self.DS * 16 + 0x4979, struct.pack("<H", 7))  # (thing 7's turn: creature 2)

        def hit(name, weapon_type=1, mode=2, own=0, archer=True, index=2, classes=None, levels=None):
            self.creature(9, 1, index=index, level=3, second=11 if archer else 17, race=4)  # (a Spellarcher, or a Shadowblade)
            if classes:  # (another's classes and levels)
                mu.mem_write(self.SHEET * 16 + index * 0x47 + 0x21, bytes(classes + levels))
            ammo = bytearray(0x15)
            struct.pack_into("<H", ammo, 0x12, name)
            mu.mem_write(self.ITEMS * 16 + 4 * 0x15, bytes(ammo))
            mu.mem_write(SS * 16 + BP + 0x0C, struct.pack("<H", 1))  # (PROBE_ARROW: a bow's type)
            run(bytes((0xCD, VEC_ARROW, 0x90, 0x90)), 0x600, es=ammo_seg, edi=4)
            bow = bytearray(0x15)
            bow[0x0F] = own
            mu.mem_write(self.ITEMS * 16 + 5 * 0x15, bytes(bow))
            mu.mem_write(SS * 16 + BP + 0x14, struct.pack("<HH", weapon_type, mode))
            run(bytes((0xCD, gamepatch.VEC_CR_SPELLS, gamepatch.ARROW_HIT_SITE, 0x90, 0x90,
                       0xCD, gamepatch.VEC_CR_SPELLS, gamepatch.ARROW_SPELL_SITE, 0x90)), 0x640,
                es=self.ITEMS, ebx=5 * 0x15, ecx=0)
            return mu.reg_read(r.UC_X86_REG_CL), not mu.reg_read(r.UC_X86_REG_EFLAGS) & 0x40

        def cast_level(spell):  # (ARROW_LEVEL, after a hit: the level and spell pushed for the cast)
            mu.mem_write(self.DS * 16 + 0x494A, struct.pack("<H", 8))  # (the target: thing 8, not the archer)
            run(bytes((0xCD, gamepatch.VEC_CR_SPELLS, gamepatch.ARROW_LEVEL, 0x90, 0x90, 0x90, 0x90)), 0x680,
                ecx=spell, edi=7)  # (the attacker: thing 7)
            sp = mu.reg_read(r.UC_X86_REG_SP)
            self.assertEqual((sp, mu.reg_read(r.UC_X86_REG_AX)), (0x7F0 - 4, spell))
            return struct.unpack("<HH", mu.mem_read(SS * 16 + sp, 4))
        recs = ((self.DS - (0x4356 - 0x3CB4)) & 0xFFFF) * 16 + 0x30
        no_save = (10, 39)  # (Shocking Grasp's and Vampiric Touch's records allow no save: the game's 0A0h)
        for spell in no_save:
            mu.mem_write(recs + spell * 0x20 + 0x1F, b"\xa0")

        def cast(spell):  # (CAST_SITE, the cast's start: the records' save bytes after)
            mu.mem_write(SS * 16 + BP + 6, struct.pack("<HHH", 7, 8, spell))
            run(bytes((0xCD, gamepatch.VEC_CR_SPELLS, gamepatch.CAST_SITE)), 0x6C0)
            return [mu.mem_read(recs + s * 0x20 + 0x1F, 1)[0] for s in no_save]
        for arrow in spellarrows.ARROWS:
            with self.subTest(arrow=arrow.spell_name):
                self.assertEqual(hit(arrow.name), (arrow.spell + 1, True))
                self.assertEqual(cast_level(arrow.spell), (arrow.spell, 3))  # (the preserver level, not 6)
                self.assertEqual(cast(arrow.spell), [0xA0, 0xA0])  # (no save given: the spell's own)
        hit(0x36, own=0x28)
        self.assertEqual(cast_level(0x27), (0x27, 6))  # (a bow's own spell: the game's level 6)
        chill = spellarrows.ARROWS[1].name
        self.assertEqual(hit(0x36), (0, False))  # (plain arrows: the bow's, none)
        self.assertEqual(hit(0x36, own=0x28), (0x28, True))  # (Phrain's Bow's own)
        self.assertEqual(hit(chill, mode=1, own=2), (2, True))  # (a melee hit: the weapon's)
        self.assertEqual(hit(chill, weapon_type=64), (0, False))  # (from a sling)
        self.assertEqual(hit(chill, archer=False), (0, False))  # (not a Spellarcher's shot)
        # anyone not in the party (creature 5, the arena's elf champion: a ranger, levels 4 and 7)
        # casts its spell arrows' spell too, at its highest level; its plain arrows none
        for arrow in spellarrows.ARROWS:
            with self.subTest(arrow=arrow.spell_name, archer="not in the party"):
                self.assertEqual(hit(arrow.name, index=5, classes=(2, 9, 0), levels=(4, 7, 0)), (arrow.spell + 1, True))
                self.assertEqual(cast_level(arrow.spell), (arrow.spell, 7))  # (its highest level)
                self.assertEqual(cast(arrow.spell), [0xA0, 0xA0])  # (the spell's own save: Chill Touch's)
        hit(chill, index=5, classes=(9, 0, 0), levels=(0, 0, 0))
        self.assertEqual(cast_level(3), (3, 1))  # (no level: at least 1)
        self.assertEqual(hit(0x36, index=5, classes=(2, 0, 0), levels=(7, 0, 0)), (0, False))  # (plain arrows)
        self.assertEqual(hit(0x36, index=5, own=0x28, classes=(2, 0, 0), levels=(7, 0, 0)), (0x28, True))
        self.assertEqual(hit(chill, index=5, weapon_type=64, classes=(2, 0, 0), levels=(7, 0, 0)), (0, False))
        hit(chill, index=5, own=0x28, classes=(2, 0, 0), levels=(7, 0, 0))
        hit(0x36, index=5, own=0x28, classes=(2, 0, 0), levels=(7, 0, 0))
        self.assertEqual(cast_level(0x27), (0x27, 6))  # (a bow's own spell: the game's level 6, whoever shoots)

    def test_myrmidon_polearm(self):
        """MYRM_POLEARM (CR_WEAPONS, at DONE after the weapon window): a new Myrmidon's second weapon
        spec slot the polearm (kits.POLEARM + 1) when empty, in the sheet the game keeps, so the
        roster's copy has it; its first, or a second already there, kept; with no first (none
        picked) none, left for the Loader; another kit's, or the kits off, untouched."""
        import re
        from dsloader import kits
        at = re.search(rb"\x60\x06\xe8..\xe8..\x0d", self.image, re.S).start()
        self.mu.mem_write(self.DS * 16 + 0x1661, struct.pack("<HH", 0, self.SHEET))
        hdr = TSR * 16 + self.image.find(HDR_SIG)
        self.mu.mem_write(TSR * 16 + 0xFFF0, bytes((0xF4,)))
        for rules, kit, first, second, want in ((game.RULE_KITS, 1, 1, 0, [1, kits.POLEARM + 1]),
                                                (game.RULE_KITS, 1, 0, 0, [0, 0]),
                                                (game.RULE_KITS, 1, 1, 6, [1, 6]),
                                                (game.RULE_KITS, 2, 1, 0, [1, 0]),
                                                (0, 1, 1, 0, [1, 0])):
            with self.subTest(rules=rules, kit=kit, first=first, second=second):
                self.mu.mem_write(hdr + 270, struct.pack("<H", rules >> 16))
                sheet = bytearray(game.SHEET_SIZE)
                sheet[0x21], sheet[0x24], sheet[0x43] = 9, 3, kit
                sheet[0x14], sheet[0x15] = first, second  # (the byte layout, as an old sheet's)
                self.mu.mem_write(self.SHEET * 16 + 2 * 0x47, bytes(sheet))
                self.mu.mem_write(SS * 16 + 0x7FC, struct.pack("<H", 0xFFF0))
                for name, value in dict(cs=TSR, ds=self.DS, ss=SS, esp=0x7FC, esi=2, ebx=0x2222, es=0x6666).items():
                    self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                self.mu.emu_start(TSR * 16 + at, TSR * 16 + 0xFFF0)
                got = bytes(self.mu.mem_read(self.SHEET * 16 + 2 * 0x47, game.SHEET_SIZE))
                self.assertEqual(list(game.spec_kinds(got))[:2], want)
                self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_SI, r.UC_X86_REG_BX, r.UC_X86_REG_ES)],
                                 [2, 0x2222, 0x6666])
        self.mu.mem_write(hdr + 270, struct.pack("<H", 0))

    def test_gear_hold(self):
        """GEAR_HOLD (CR_WEAPONS' end, before DONE's roster write): with GEAR_DUE set and the Loader
        there (LOADER_BEAT, +1865, under LOADER_FRESH ticks old), it waits until the Loader clears
        GEAR_DUE (its gear in the character, so in the roster's copy), at most GEAR_HOLD_TICKS of the
        BIOS timer (0:46Ch), GEAR_DUE then left set; with it clear, or no Loader, no wait. Registers
        kept."""
        import re
        from unicorn import UC_HOOK_MEM_READ
        body = re.search(rb"\x65\x80\x3e..\x00\x74.\x50\x53\x06\x31\xc0\x8e\xc0\x26\x8b\x1e\x6c\x04", self.image, re.S).start()
        due = TSR * 16 + struct.unpack_from("<H", self.image, body + 3)[0]
        # (GEAR_HOLD runs from the tail since 2026-12-01's memory pass, its "cs:" made "gs:": GEAR_HOLD_FAR,
        # "call GEAR_HOLD_T / retf", just before it; run from its stub, "call tail_go / dw GEAR_HOLD_FAR / ret")
        far = body - struct.unpack_from("<H", self.image, 1836)[0] * 16 - 4
        at = re.search(rb"\xe8..%s\xc3" % re.escape(struct.pack("<H", far)), self.image[:0x10000], re.S).start()
        self.assertEqual(due, TSR * 16 + self.image.find(HDR_SIG) + 1830)  # (the header's GEAR_DUE)
        self.mu.mem_write(TSR * 16 + 0xFFF0, bytes((0xF4,)))
        state = {"reads": 0, "clear_at": None}

        def tick(uc, access, address, size, value, data):  # (each read of the timer: a tick on)
            if address == 0x46C:
                state["reads"] += 1
                uc.mem_write(0x46C, struct.pack("<H", (struct.unpack("<H", uc.mem_read(0x46C, 2))[0] + 1) & 0xFFFF))
                if state["clear_at"] == state["reads"]:
                    uc.mem_write(due, b"\0")
        self.mu.hook_add(UC_HOOK_MEM_READ, tick, begin=0x46C, end=0x46D)

        from dsloader import dicelog
        beat = TSR * 16 + self.image.find(HDR_SIG) + dicelog.TSR_LOADER_BEAT

        def run(flag, clear_at, beat_age=3):
            state["reads"], state["clear_at"] = 0, clear_at
            self.mu.mem_write(due, bytes((flag,)))
            self.mu.mem_write(0x46C, struct.pack("<H", 0xFFF0))  # (the count wraps round midnight's way too)
            self.mu.mem_write(beat, struct.pack("<H", (0xFFF0 - beat_age) & 0xFFFF))
            self.mu.mem_write(SS * 16 + 0x7FC, struct.pack("<H", 0xFFF0))
            for name, value in dict(cs=TSR, ds=0x9000, ss=SS, esp=0x7FC, eax=0x1111, ebx=0x2222, es=0x6666).items():
                self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            self.mu.emu_start(TSR * 16 + at, TSR * 16 + 0xFFF0, count=100000)
            self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_AX, r.UC_X86_REG_BX, r.UC_X86_REG_ES)],
                             [0x1111, 0x2222, 0x6666])
            return self.mu.mem_read(due, 1)[0], state["reads"]
        self.assertEqual(run(0, None), (0, 0))  # (nothing due: no wait)
        self.assertEqual(run(1, 5), (0, 5))  # (the Loader's pass done: on at once)
        flag, reads = run(1, None)  # (no pass: about ten seconds, then on, GEAR_DUE left for GEAR_WAIT)
        self.assertEqual(flag, 1)
        self.assertGreaterEqual(reads, 182)
        self.assertLess(reads, 186)
        self.assertEqual(run(1, None, beat_age=200), (1, 1))  # (no Loader: on at once, the game's gear)
        self.assertEqual(run(1, None, beat_age=91), (1, 1))
        given = due + 1  # (GEAR_GIVEN: cleared once the gear is in, no redraw due; kept while due)
        for clear_at, beat_age, want in ((5, 3, 0), (None, 200, 1)):
            self.mu.mem_write(given, b"\x01")
            run(1, clear_at, beat_age)
            self.assertEqual(self.mu.mem_read(given, 1)[0], want)

    def test_scout_and_path_finder(self):
        """A Military Scout's 2 more initiative and 1 to hit with a bow or sling under the open sky
        (its KIT_OUTDOORS bit), and the Wayfinder's Path-finder: 1 more initiative for each party
        member while a Wayfinder of the party is up (New or Okay); its Move as it is (no more since 2.18)."""
        from dsloader import kits
        from dsloader.gamepatch import VEC_INIT
        at = self.image.find(bytes.fromhex("83c214"))
        self.mu.mem_write(VEC_INIT * 4, struct.pack("<HH", at, TSR))
        self.mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        self.mu.mem_write(CALLER * 16 + 0x600, bytes((0xCD, VEC_INIT, 0x90)))
        hdr = TSR * 16 + self.image.find(HDR_SIG)
        self.rules(game.RULE_KITS)

        def initiative(member):
            for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7FC, eflags=IF | 2, edx=5, esi=member,
                                    eax=0x1111).items():
                self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            self.mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + 0x603)
            return self.mu.reg_read(r.UC_X86_REG_DX) - 25

        def move(member):
            self.call(rb"\x50\x89\xf0\xe8..\x1d", eax=120, esi=member)
            return self.mu.reg_read(r.UC_X86_REG_AX) - 120

        def to_hit(member, item_type, mode=2):
            self.mu.mem_write(SS * 16 + BP + 0x0E, struct.pack("<H", member))
            self.mu.mem_write(SS * 16 + BP + 0x14, struct.pack("<HH", item_type, mode))
            self.call(rb"\x83\x7e\x16\x01\x7e.\x56\x31\xc0", eax=0x7777, ebp=BP, esi=0x5151)
            self.assertEqual(self.mu.reg_read(r.UC_X86_REG_SI), 0x5151)
            return self.mu.reg_read(r.UC_X86_REG_AX)

        def status(member, value):
            self.mu.mem_write(self.CREATURES * 16 + member * 0x3A + 0x1C, bytes((value,)))
        try:
            self.creature(9, 2, index=0, second=17, race=4)  # a half-elf fighter/thief Military Scout
            self.creature(9, 0, index=1)  # a fighter
            self.creature(9, 0, index=2)
            self.creature(9, 0, index=3)
            self.mu.mem_write(hdr + 350, bytes((0,)))
            self.assertEqual((initiative(0), move(0), to_hit(0, 1)), (0, 0, 0))
            self.mu.mem_write(hdr + 350, bytes((1,)))  # (under the open sky)
            self.assertEqual((initiative(0), initiative(1), move(0)), (2, 0, 0))
            self.assertEqual([to_hit(0, t) for t in (1, 64, 0, 45, 48)], [1, 1, 1, 0, 0])  # bow, slings; not a sword, chatkcha
            # (nor a javelin, metal javelin or darts: kinds 20 and 21, past the staff sling's 15)
            self.assertEqual([to_hit(0, t) for t in (game.JAVELIN_TYPE, game.METAL_JAVELIN_TYPE, game.DARTS_TYPE)],
                             [0, 0, 0])
            self.assertEqual(to_hit(1, 1), 0)
            self.assertEqual(kits.initiative(kits.SCOUT, True), 2)
            self.assertEqual([kits.missile_to_hit(kits.SCOUT, k, True) for k in (13, 14, 15, 0, 12, 20, 21)],
                             [1, 1, 1, 0, 0, 0, 0])
            self.assertEqual(kits.missile_to_hit(kits.SCOUT, 13, False), 0)
            self.creature(9, 2, index=3, second=17, race=2)  # a dwarf fighter/thief Wayfinder
            # (up, New or Okay: 1 more; down, stunned to petrified, or Gone: none, no less since 2.18;
            # the Wayfinder's own 2 more, kits.initiative)
            for st, more in ((1, 1), (0, 1), (2, 0), (3, 0), (5, 0), (7, 0), (8, 0)):
                with self.subTest(status=st):
                    status(3, st)
                    self.assertEqual((initiative(1), move(1), initiative(0)), (more, 0, 2 + more))
            status(3, 1)
            self.assertEqual(initiative(3), kits.WAYFINDER_INITIATIVE + 1)  # (its own 2, and its Path-finder's 1)
            self.assertEqual(kits.initiative(kits.WAYFINDER), 2)
            status(2, 3)  # (a second Wayfinder, down: the one up counts)
            self.creature(9, 2, index=2, second=17, race=2)
            status(3, 1)
            self.assertEqual((initiative(1), move(1)), (1, 0))
            status(3, 1)
            self.assertEqual((initiative(5), move(5)), (0, 0))  # (not a party member)
        finally:
            self.mu.mem_write(hdr + 350, bytes(1))

    def test_poisoner(self):
        """PROBE_POISON: a Poisoner's (halfling fighter/thief) first melee weapon hit in a fight with
        each hand's weapon (its dose: the header's +1860, bit N main hand, N + 4 the off hand, its
        hand +1861's bit N; the Loader clears +1860 as a fight starts); not a shot or
        a throw, the header's +360 bit clear; the routine's
        [BP+12h] -1, no spell or power behind the damage: not the poison's own, which would chain)
        queues the monsters' poison (power 176) on the target through the game's routine (790D2h: target, attacker,
        power, level; the level from 508:2Ah's far call); then on to the routine's end. KIT_TO_HIT:
        nothing for it, melee or missile."""
        from dsloader import kits
        from dsloader.gamepatch import VEC_POISON
        from unicorn import UC_HOOK_CODE
        at = self.image.find(bytes.fromhex("5589e5666006") + b"\x8b\x5e\x00")
        self.assertGreater(at, 0)
        mu = self.mu
        mu.mem_write(VEC_POISON * 4, struct.pack("<HH", at, TSR))
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        hdr = TSR * 16 + self.image.find(HDR_SIG)
        site = 0x2000
        mu.mem_write(CALLER * 16 + site, bytes((0xCD, VEC_POISON, 0x90)))
        back = site + 2
        mu.mem_write(CALLER * 16 + back + kits_to_level(), struct.pack("<HH", 0x3000, CALLER))
        mu.mem_write(CALLER * 16 + 0x3000, bytes.fromhex("b80700cb"))  # (mov ax,7 / retf: level 7)
        queue = back + (0x790D2 - 0x7A6DF)
        mu.mem_write(CALLER * 16 + queue, bytes((0xCB,)))
        queued = []

        def seen(uc, address, size, data):
            sp = uc.reg_read(r.UC_X86_REG_SP)
            queued.append(struct.unpack("<4H", uc.mem_read(SS * 16 + sp + 4, 8)))
        mu.hook_add(UC_HOOK_CODE, seen, begin=CALLER * 16 + queue, end=CALLER * 16 + queue)
        self.rules(game.RULE_KITS)

        def hit(creature, spell=-1):
            del queued[:]
            mu.mem_write(SS * 16 + BP - 6, struct.pack("<H", creature))
            mu.mem_write(SS * 16 + BP + 0x12, struct.pack("<h", spell))  # (the spell behind the damage; -1 none)
            for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7F0, ebp=BP, eflags=IF | 2, esi=0x21,
                                    edi=0x02, eax=0x1111).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(CALLER * 16 + site, CALLER * 16 + site + 2 + (0x7A7C5 - 0x7A6DF))
            self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_SI, r.UC_X86_REG_DI,
                                                       r.UC_X86_REG_AX, r.UC_X86_REG_BP)],
                             [0x7F0, 0x21, 0x02, 0x1111, BP])
            return list(queued), mu.mem_read(hdr + 360, 1)[0]
        used = lambda: mu.mem_read(hdr + kits.TSR_POISON_USED, 1)[0]
        fresh = lambda: mu.mem_write(hdr + kits.TSR_POISON_USED, bytes(2))  # (a fight's start; the main hand)
        try:
            mu.mem_write(hdr + 360, bytes(1))
            fresh()
            self.creature(9, 1, index=2, second=17, race=6)  # a halfling fighter/thief Poisoner
            self.assertEqual(self.kit_of(9, 1, game.RULE_KITS, 17, 6), kits.POISONER)
            self.assertEqual(hit(2), ([(0x21, 0x02, kits.POISON_POWER, 7)], 0))
            self.assertEqual(used(), 0x04)
            self.assertEqual(hit(2), ([], 0))  # (the main hand's dose used: no more this fight)
            mu.mem_write(hdr + kits.TSR_POISON_USED + 1, bytes((0x04,)))  # (its off hand's weapon)
            self.assertEqual(hit(2), ([(0x21, 0x02, kits.POISON_POWER, 7)], 0))
            self.assertEqual(used(), 0x44)
            self.assertEqual(hit(2), ([], 0))
            fresh()  # (the next fight)
            self.assertEqual(hit(2), ([(0x21, 0x02, kits.POISON_POWER, 7)], 0))
            fresh()
            mu.mem_write(hdr + 360, bytes((0x04,)))  # (KIT_SHOT: its last attack a shot or a throw)
            self.assertEqual(hit(2), ([], 4))
            mu.mem_write(hdr + 360, bytes((0x0B,)))  # (the others' shots)
            self.assertEqual(hit(2), ([(0x21, 0x02, kits.POISON_POWER, 7)], 0x0B))
            mu.mem_write(hdr + 360, bytes(1))
            fresh()
            self.assertEqual(hit(2, kits.POISON_POWER), ([], 0))  # (the poison's own damage: not again)
            self.assertEqual(hit(2, 72), ([], 0))  # (a spell's)
            self.assertEqual(hit(5), ([], 0))  # (not a party member)
            self.creature(9, 1, index=2, second=17, race=4)  # a half-elf fighter/thief: a Shadowblade
            self.assertEqual(hit(2), ([], 0))
            # nothing to hit, melee or missile
            self.creature(9, 1, index=2, second=17, race=6)
            for mode in (1, 2):
                mu.mem_write(SS * 16 + BP + 0x0E, struct.pack("<HHHH", 2, 2, 0, 45))
                mu.mem_write(SS * 16 + BP + 0x16, struct.pack("<H", mode))
                self.call(rb"\x83\x7e\x16\x01\x7e.\x56\x31\xc0", eax=0x7777, ebp=BP)
                self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 0)
        finally:
            mu.mem_write(hdr + 360, bytes(1))

    def test_spellarcher_arrows(self):
        """PROBE_ARROW: the ammunition's plus kept (ES:[6]) for a shot; for a Spellarcher (half-elf
        fighter/preserver) whose turn it is shooting its spell arrows (named 16Ch-16Fh) from a bow,
        +1 from its 5th preserver level and +2 from its 9th (a cursed minus as none); its plain
        arrows, a sling's stones, and anyone else's as they are (kits.arrow_plus)."""
        from dsloader import kits, spellarrows
        from dsloader.gamepatch import VEC_ARROW
        mu = self.mu
        at = self.image.find(bytes.fromhex("53560650c41e5d16"))
        self.assertGreater(at, 0)
        mu.mem_write(VEC_ARROW * 4, struct.pack("<HH", at, TSR))
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        mu.mem_write(CALLER * 16 + 0x700, bytes((0xCD, VEC_ARROW, 0x90, 0x90)))
        self.rules(game.RULE_KITS)
        things = ((self.DS + 0x3972 - 0x4356) & 0xFFFF) * 16 + 0xC36
        ammo_seg = 0x7800
        spell, plain = spellarrows.ARROWS[2].name, 0x36

        def shot(plus, weapon_type, name, turn=7):
            mu.mem_write(self.DS * 16 + 0x4979, struct.pack("<H", turn))
            mu.mem_write(SS * 16 + BP + 0x0C, struct.pack("<H", weapon_type))
            mu.mem_write(ammo_seg * 16 + 6, bytes((0x55,)))
            arrows = bytearray(0x15)
            struct.pack_into("<H", arrows, 0x12, name)
            mu.mem_write(self.ITEMS * 16 + 4 * 0x15, bytes(arrows))  # (item 4, DI: the ammunition)
            for reg, value in dict(cs=CALLER, ds=self.DS, es=ammo_seg, ss=SS, esp=0x7F0, ebp=BP, eflags=IF | 2,
                                   eax=0x1100 | plus & 0xFF, ebx=0x2222, esi=0x3333, edi=4).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
            mu.emu_start(CALLER * 16 + 0x700, CALLER * 16 + 0x704)
            self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_BX, r.UC_X86_REG_SI, r.UC_X86_REG_ES)],
                             [0x2222, 0x3333, ammo_seg])
            return struct.unpack("b", mu.mem_read(ammo_seg * 16 + 6, 1))[0]
        for level in (1, 4, 5, 8, 9, 12, 13, 16):
            self.creature(9, 1, index=2, second=11, race=4, level=level)  # thing 7 is creature 2: a Spellarcher
            self.assertEqual(self.kit_of(9, 1, game.RULE_KITS, 11, 4), kits.SPELLARCHER)
            for plus in (0, 1, 3, -1):
                with self.subTest(level=level, plus=plus):
                    want = kits.arrow_plus(kits.SPELLARCHER, plus, True, level)
                    self.assertEqual(shot(plus, 1, spell), want)  # (a bow)
                    self.assertEqual(shot(plus, 69, spell), want)  # (Phrain's Bow)
                    self.assertEqual(shot(plus, 1, plain), plus)  # (plain arrows: as they are)
                    self.assertEqual(shot(plus, 64, spell), plus)  # (a sling: as it is)
        self.assertEqual([kits.arrow_plus(kits.SPELLARCHER, 0, True, lv) for lv in (4, 5, 8, 9, 12, 13)], [0, 1, 1, 2, 2, 3])
        self.assertEqual([kits.arrow_plus(kits.SPELLARCHER, p, True, 5) for p in (0, 1, 3, -1)], [1, 1, 3, 1])
        self.assertEqual(kits.arrow_plus(kits.SPELLARCHER, -1, True, 1), 0)
        self.assertEqual([kits.arrow_plus(kits.SPELLARCHER, p) for p in (0, 2, -1)], [0, 2, -1])  # (plain arrows)
        # anyone not in the party (creature 5: the arena's elf champion) shoots them as a
        # Spellarcher, at its highest level of whatever class (spellarrows.archer_level)
        for classes, levels in (((9, 11, 0), (9, 9, 0)), ((9, 0, 0), (4, 0, 0)), ((9, 0, 0), (5, 0, 0)),
                                ((2, 0, 0), (7, 0, 0)), ((9, 5, 0), (3, 6, 0)), ((9, 11, 12), (10, 2, 9))):
            self.creature(9, 0, index=5, race=2)
            mu.mem_write(self.SHEET * 16 + 5 * 0x47 + 0x21, bytes(classes + levels))
            sheet = bytes(mu.mem_read(self.SHEET * 16 + 5 * 0x47, game.SHEET_SIZE))
            level = spellarrows.archer_level(sheet, False)
            self.assertEqual(level, max(levels))
            for plus in (0, 1, 3, -1):
                with self.subTest(classes=classes, levels=levels, plus=plus):
                    self.assertEqual(shot(plus, 1, spell), kits.arrow_plus(kits.SPELLARCHER, plus, True, level))
                    self.assertEqual(shot(plus, 1, plain), plus)  # (its plain arrows as they are)
        self.assertEqual(spellarrows.archer_level(bytes(0x21) + bytes((9, 11, 0, 9, 4, 0)), True), 4)
        self.creature(9, 1, index=2, second=17, race=4, level=9)  # (a Shadowblade: a party member, no Spellarcher)
        self.assertEqual(shot(2, 1, spell), 2)
        self.assertEqual(shot(0, 1, spell), 0)

    def test_thac0(self):
        """PROBE_THAC0: 20 less SI, and kits.thac0 (the Scholar's 1 worse; the Swashbuckler's,
        Crusader's, Battle Mage's and Mind Warrior's warrior THAC0 not here: WAR_HIT gives it with the
        chosen weapon); kits off, the game's."""
        from dsloader import kits, kitpages
        from dsloader.gamepatch import VEC_THAC0, PATCHES
        self.assertIn(("thac0", 0x876BB), [(p.name, p.offset) for p in PATCHES])
        at = self.image.find(bytes.fromhex("535106b9140029f1"))
        self.assertGreater(at, 0)
        self.mu.mem_write(VEC_THAC0 * 4, struct.pack("<HH", at, TSR))
        self.mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        self.mu.mem_write(CALLER * 16 + 0x600, bytes((0xCD, VEC_THAC0, 0x90, 0x90, 0x90)))
        cases = [(17, 1, 1), (17, 1, 9), (17, 2, 5), (17, 3, 5), (1, 3, 4), (1, 1, 4), (11, 2, 6), (11, 1, 6),
                 (11, 3, 6), (12, 2, 7), (12, 1, 7), (9, 1, 5), (17, 0, 5), (2, 3, 20)]
        for rules in (game.RULE_KITS, 0):
            self.rules(rules)
            for cls, kit, level in cases:
                with self.subTest(rules=rules, cls=cls, kit=kit, level=level):
                    self.creature(cls, kit, level=level)
                    sheet = bytearray(game.SHEET_SIZE)
                    sheet[0x21], sheet[0x24], sheet[kitpages.KIT_BYTE] = cls, level, kit
                    kid = first_kit(bytes(sheet)) if rules else 0
                    own = 20 - level // 2  # (as a thief's: SI the most taken off 20)
                    self.mu.mem_write(SS * 16 + BP + 6, struct.pack("<H", 5))
                    for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7FC, ebp=BP, eflags=IF | 2,
                                            esi=20 - own, ebx=0x2222, ecx=0x3333, es=0x6666).items():
                        self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                    self.mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + 0x605)
                    self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), kits.thac0(kid, level, own))
                    self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_BX, r.UC_X86_REG_CX, r.UC_X86_REG_ES,
                                                                    r.UC_X86_REG_SP)], [0x2222, 0x3333, 0x6666, 0x7FC])
        # A human Mind Warrior (psionicist 6) who became a thief: the game's THAC0, its kit asleep or
        # awake (the warrior's is WAR_HIT's, on the attack)
        self.rules(game.RULE_KITS)
        for thief, want in ((4, 18), (6, 18), (7, 18)):
            with self.subTest(thief=thief):
                sheet = bytearray(game.SHEET_SIZE)
                sheet[0x18], sheet[0x21:0x23], sheet[0x24:0x26], sheet[kitpages.KIT_BYTE] = 1, bytes((17, 12)), bytes((thief, 6)), 2
                self.mu.mem_write(self.SHEET * 16 + 5 * game.SHEET_SIZE, bytes(sheet))
                self.assertEqual(first_kit(bytes(sheet)), kits.MIND_WARRIOR if thief > 6 else 0)
                self.assertEqual(any_kit(bytes(sheet)), kits.MIND_WARRIOR)
                self.mu.mem_write(SS * 16 + BP + 6, struct.pack("<H", 5))
                for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7FC, ebp=BP, eflags=IF | 2,
                                        esi=2, ebx=0x2222, ecx=0x3333, es=0x6666).items():
                    self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                self.mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + 0x605)
                self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), want)
        self.assertEqual([kits.thac0(kits.SWASHBUCKLER, 9, 16), kits.thac0(kits.SCHOLAR, 9, 18),
                          kits.thac0(kits.CRUSADER, 25, 4), kits.thac0(0, 9, 16)], [16, 19, 4, 16])

    KIT_CASES = ((11, 3), (11, 2), (11, 1), (1, 3), (1, 1), (13, 3), (13, 2), (13, 1), (17, 1), (9, 0))

    def kit_of(self, cls, kit, rules=game.RULE_KITS, second=0, race=0, third=0):
        from dsloader import kitpages
        sheet = bytearray(game.SHEET_SIZE)
        sheet[0x21], sheet[kitpages.KIT_BYTE] = cls, kit
        sheet[0x22], sheet[0x23], sheet[0x18] = second, third, race
        return first_kit(bytes(sheet)) if rules & game.RULE_KITS else 0

    def test_slots(self):
        """PROBE_SLOTS: the slots the game's routine gives ([BP-2]), with kits.slots."""
        from dsloader import kits
        from dsloader.gamepatch import VEC_SLOTS
        at = self.image.find(bytes.fromhex("5351068b4efe"))
        self.assertGreater(at, 0)
        self.mu.mem_write(VEC_SLOTS * 4, struct.pack("<HH", at, TSR))
        self.mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        self.mu.mem_write(CALLER * 16 + 0x600, bytes((0xCD, VEC_SLOTS, 0x90)))
        for rules in (game.RULE_KITS, game.RULE_KITS | game.RULE_ADND_TABLES, 0):
            self.rules(rules)
            for cls, kit in self.KIT_CASES + ((17, 3),):
                kid = self.kit_of(cls, kit, rules)
                for level in (1, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18):
                    self.creature(cls, kit, level=level)
                    for magic in (kits.WIZARD, kits.PRIEST):
                        for spell_level in (1, 2, 3, 4, 5, 6, 7):
                            for given in (0, 1, 3):
                                with self.subTest(rules=rules, cls=cls, kit=kit, level=level, magic=magic,
                                                  spell_level=spell_level, given=given):
                                    self.mu.mem_write(SS * 16 + BP - 2, struct.pack("<H", given))
                                    self.mu.mem_write(SS * 16 + BP + 6, struct.pack("<HHH", 7, magic, spell_level))
                                    for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7FC, ebp=BP,
                                                            eflags=IF | 2, ebx=0x2222, ecx=0x3333, edx=0x4444,
                                                            es=0x6666).items():
                                        self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                                    self.mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + 0x603)
                                    self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX),
                                                     kits.slots(kid, magic, level, spell_level, given,
                                                                True))  # (AD&D's tables always on)
                                    self.assertEqual([self.mu.reg_read(x) for x in (
                                        r.UC_X86_REG_BX, r.UC_X86_REG_CX, r.UC_X86_REG_DX, r.UC_X86_REG_ES,
                                        r.UC_X86_REG_SP)], [0x2222, 0x3333, 0x4444, 0x6666, 0x7FC])
        self.assertEqual([kits.slots(kits.SEEKER, kits.PRIEST, lv, sl, 9) for lv in (5, 6, 8, 10, 15) for sl in (1, 3)],
                         [0, 0, 1, 0, 2, 0, 2, 1, 4, 3])  # (15th: the owner's Table 51, 4 4 3 1)
        # a Justifier's: the owner's Table 46 (10th 1, 12th 2 1, 14th 2 2 1, 16th and on 3 2 2)
        self.assertEqual([[kits.slots(kits.JUSTIFIER, kits.PRIEST, lv, sl, 9) for sl in (1, 2, 3, 4)] for lv in (9, 10, 12, 14, 16, 20)],
                         [[0, 0, 0, 0], [1, 0, 0, 0], [2, 1, 0, 0], [2, 2, 1, 0], [3, 2, 2, 0], [3, 2, 2, 0]])
        self.assertEqual([kits.slots(kits.ELEMENTALIST, kits.PRIEST, lv, 7, 0) for lv in (13, 14)], [0, 1])
        # a Shinobi's wizard slots past a ranger's 10th, to its thief's 13th: The Complete Ranger's
        # Handbook's Seeker table (3 2 1, 3 2 2, 3 3 2 1)
        self.assertEqual([[kits.slots(kits.SHINOBI, kits.WIZARD, lv, sl, 0) for sl in (1, 2, 3, 4)] for lv in (10, 11, 12, 13)],
                         [[2, 2, 1, 0], [3, 2, 1, 0], [3, 2, 2, 0], [3, 3, 2, 1]])
        self.assertEqual([kits.slots(kits.SCHOLAR, kits.WIZARD, 5, 1, n) for n in (0, 2)], [0, 2])  # (no slot more: its spells more instead)
        self.assertEqual(kits.slots(kits.ARCANIST, kits.WIZARD, 5, 1, 2), 2)
        # an Elementalist: a level behind, but 1 as its own level reaches a spell level (2 x - 1)
        self.assertEqual([kits.slots(kits.ELEMENTALIST, kits.PRIEST, lv, sl, 0) for lv, sl in (
            (1, 1), (2, 2), (3, 2), (8, 5), (9, 5), (10, 6), (11, 6))], [1, 0, 1, 0, 1, 0, 1])
        self.assertEqual(kits.slots(kits.ELEMENTALIST, kits.PRIEST, 9, 4, 2), 2)
        self.assertEqual(kits.slots(kits.ELEMENTALIST, kits.PRIEST, 11, 6, 0, adnd=False), 0)  # (no 6th without AD&D's tables)
        self.assertEqual(kits.slots(kits.ELEMENTALIST, kits.PRIEST, 9, 5, 0, adnd=False), 1)
        # ... and WIS's slots beside that 1: a 1st-level one with WIS 19 has a cleric's 4, not 3 (2026-12-27)
        self.assertEqual([kits.slots(kits.ELEMENTALIST, kits.PRIEST, lv, 1, 3) for lv in (1, 2)], [4, 3])
        self.assertEqual(kits.slots(kits.ELEMENTALIST, kits.WIZARD, 9, 5, 0), 0)
        # a Wilderness Avenger (a half-elf druid/fighter): its priest slots 1 fewer, none below 0
        self.rules(game.RULE_KITS)
        self.creature(6, 1, level=5, second=9, race=4)
        self.assertEqual(self.kit_of(6, 1, game.RULE_KITS, 9, 4), kits.AVENGER)
        for magic in (kits.WIZARD, kits.PRIEST):
            for given in (0, 1, 3):
                with self.subTest(avenger=True, magic=magic, given=given):
                    self.mu.mem_write(SS * 16 + BP - 2, struct.pack("<H", given))
                    self.mu.mem_write(SS * 16 + BP + 6, struct.pack("<HHH", 7, magic, 2))
                    for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7FC, ebp=BP, eflags=IF | 2).items():
                        self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                    self.mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + 0x603)
                    self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), kits.slots(kits.AVENGER, magic, 5, 2, given))
        self.assertEqual([kits.slots(kits.AVENGER, kits.PRIEST, 5, 2, n) for n in (0, 1, 3)], [0, 1, 3])  # (as they are)

    def test_slot_level(self):
        """PROBE_SLOT_LEVEL: the class level the slot rules are given (ES:BX the sheet + DI), an
        Elementalist's 1 less (kits.slot_level); AH kept."""
        from dsloader import kits
        from dsloader.gamepatch import VEC_SLOT_LEVEL
        at = self.image.find(bytes.fromhex("53515288e589fa29fb"))
        self.assertGreater(at, 0)
        self.mu.mem_write(VEC_SLOT_LEVEL * 4, struct.pack("<HH", at, TSR))
        self.mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        self.mu.mem_write(CALLER * 16 + 0x600, bytes((0xCD, VEC_SLOT_LEVEL, 0x90, 0x90)))
        for rules in (game.RULE_KITS, 0):
            self.rules(rules)
            for cls, kit in self.KIT_CASES + ((1, 2),):
                for level in (0, 1, 7):
                    with self.subTest(rules=rules, cls=cls, kit=kit, level=level):
                        sheet = bytearray(game.SHEET_SIZE)
                        sheet[0x21], sheet[0x24], sheet[0x43] = cls, level, kit
                        self.mu.mem_write(self.SHEET * 16, bytes(sheet))
                        for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7FC, eflags=IF | 2,
                                                eax=0x5500, ebx=0, edi=0, es=self.SHEET, ecx=0x3333).items():
                            self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                        self.mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + 0x604)
                        kid = self.kit_of(cls, kit, rules)
                        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 0x5500 | kits.slot_level(kid, level))
                        self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_BX, r.UC_X86_REG_CX,
                                                                        r.UC_X86_REG_SP)], [0, 0x3333, 0x7FC])
        # A human Elementalist who became a fighter: its cleric slots (the class at place 1) a level
        # behind once the fighter level passes the cleric's; the fighter's place as it is
        from dsloader import kitpages
        self.rules(game.RULE_KITS)
        for fighter, place in ((3, 1), (5, 1), (5, 0)):
            with self.subTest(fighter=fighter, place=place):
                sheet = bytearray(game.SHEET_SIZE)
                sheet[0x18], sheet[0x21:0x23], sheet[0x24:0x26], sheet[0x43] = 1, bytes((9, 1)), bytes((fighter, 4)), 1
                self.mu.mem_write(self.SHEET * 16, bytes(sheet))
                for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7FC, eflags=IF | 2, eax=0x5500,
                                        ebx=place, edi=place, es=self.SHEET, ecx=0x3333, edx=0x4444).items():
                    self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                self.mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + 0x604)
                level = sheet[0x24 + place]
                behind = bool(kitpages.kit_at(sheet, place)) and kitpages.kit_awake(sheet, place)
                self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 0x5500 | (level - 1 if behind else level))
                self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_BX, r.UC_X86_REG_CX, r.UC_X86_REG_DX,
                                                                r.UC_X86_REG_DI)], [place, 0x3333, 0x4444, place])
        # a second class's level (DI 1): the sheet's own kit, none for more than one class
        sheet = bytearray(game.SHEET_SIZE)
        sheet[0x21], sheet[0x22], sheet[0x25], sheet[0x43] = 1, 5, 7, 1
        self.mu.mem_write(self.SHEET * 16, bytes(sheet))
        self.rules(game.RULE_KITS)
        for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7FC, eflags=IF | 2, eax=0, ebx=1, edi=1,
                                es=self.SHEET).items():
            self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        self.mu.emu_start(CALLER * 16 + 0x600, CALLER * 16 + 0x604)
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 7)

    PSP_CASES = ((12, 1), (12, 3), (12, 2), (12, 0), (11, 1), (9, 1, 12, 5))  # (a half-giant fighter/psionicist Titan Mind)

    def run_hover(self, **regs):
        """PSP_HOVER's site (INT VEC_CR_SPELLS, PSP_HOVER_SITE, 2 NOPs) run from a call site of its own."""
        from dsloader.gamepatch import VEC_CR_SPELLS, PSP_HOVER_SITE
        at = install_at(self.image, VEC_CR_SPELLS)
        self.mu.mem_write(VEC_CR_SPELLS * 4, struct.pack("<HH", struct.unpack_from("<H", self.image, at + 4)[0], TSR))
        self.mu.mem_write(CALLER * 16 + 0x500, bytes((0xCD, VEC_CR_SPELLS, PSP_HOVER_SITE, 0x90, 0x90)))
        for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7FC, ebp=BP, eflags=IF | 2, **regs).items():
            self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        self.mu.emu_start(CALLER * 16 + 0x500, CALLER * 16 + 0x505, count=20000)
        self.assertEqual((self.mu.reg_read(r.UC_X86_REG_IP), self.mu.reg_read(r.UC_X86_REG_SP)), (0x505, 0x7FC))

    def run_int(self, vector, handler_hex, code_len, **regs):
        """INT VECTOR (its handler found by HANDLER_HEX) and the NOPs after it, CODE_LEN in all, run
        from a call site of its own (the emulator keeps code it has seen)."""
        at = self.image.find(bytes.fromhex(handler_hex))
        self.assertGreater(at, 0)
        self.mu.mem_write(vector * 4, struct.pack("<HH", at, TSR))
        if not getattr(self, "hooked", False):
            self.mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
            self.hooked = True
        site = 0x400 + (vector & 0x1F) * 0x10
        self.mu.mem_write(CALLER * 16 + site, bytes((0xCD, vector)) + b"\x90" * (code_len - 2))
        for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7FC, ebp=BP, eflags=IF | 2, **regs).items():
            self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        self.mu.emu_start(CALLER * 16 + site, CALLER * 16 + site + code_len, count=2000000)
        self.assertEqual((self.mu.reg_read(r.UC_X86_REG_IP), self.mu.reg_read(r.UC_X86_REG_SP)),
                         (site + code_len, 0x7FC))

    def test_psp(self):
        """PROBE_PSP_USE (DI), PROBE_PSP_TABLE (AL from the table), PSP_HOVER (the same, for the character on show)
        and PROBE_PSP_DEFENCE (AX taken
        off the record's PSP) as kits.psp_cost: a Mind Bender's telepathy 2 less and psychokinesis
        2 more, a Kineticist's the other way, psychometabolism as it is; kits off, the game's."""
        from dsloader import kits
        from dsloader.gamepatch import VEC_PSP_USE, VEC_PSP_TABLE, VEC_PSP_DEFENCE
        table = 0x8500
        for rules in (game.RULE_KITS, 0):
            self.rules(rules)
            for cls, kit, *two in self.PSP_CASES:
                kid = self.kit_of(cls, kit, rules, *two)
                self.creature(cls, kit, second=two[0] if two else 0, race=two[1] if two else 0)  # (combatant 7, creature 5)
                self.creature(cls, kit, index=2, second=two[0] if two else 0, race=two[1] if two else 0)
                self.mu.mem_write((self.DS - (0x4356 - 0x3931)) * 16 + 0x25B, struct.pack("<H", 2))
                for power in (0, 5, 6, 19, 20, 33):
                    for cost in (0, 1, 2, 9):
                        with self.subTest(rules=rules, cls=cls, kit=kit, power=power, cost=cost):
                            want = kits.psp_cost(kid, power, cost)
                            self.mu.mem_write(SS * 16 + BP + 0x0A, struct.pack("<H", power))
                            self.run_int(VEC_PSP_USE, "505389f88b5e0a", 6, esi=7, edi=cost, eax=0x1111,
                                         ebx=0x2222)
                            self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_DI, r.UC_X86_REG_AX,
                                                                            r.UC_X86_REG_BX)], [want, 0x1111, 0x2222])
                            self.mu.mem_write(table * 16 + power * 8 + 1, bytes((cost,)))
                            self.run_int(VEC_PSP_TABLE, "535188e5260fb64701", 5, esi=7, eax=0x7700, es=table,
                                         ebx=power * 8)
                            self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 0x7700 | want)
                            self.assertEqual(self.mu.reg_read(r.UC_X86_REG_BX), power * 8)
                            self.run_hover(es=table, ebx=power * 8, eax=0x7700)  # (party member 2, on show)
                            self.assertEqual((self.mu.reg_read(r.UC_X86_REG_AL), self.mu.reg_read(r.UC_X86_REG_BX)),
                                             (want, power * 8))
                            if power != 20:
                                continue
                            rec = self.CREATURES * 16 + 5 * 0x3A
                            self.mu.mem_write(rec + 2, struct.pack("<h", 50))
                            self.mu.mem_write(SS * 16 + BP - 6, struct.pack("<H", 5))
                            self.run_int(VEC_PSP_DEFENCE, "535189c18b46fa", 4, eax=cost, es=self.CREATURES,
                                         ebx=5 * 0x3A, ecx=0x3333)
                            self.assertEqual(struct.unpack("<h", self.mu.mem_read(rec + 2, 2))[0], 50 - want)
                            self.assertEqual(self.mu.reg_read(r.UC_X86_REG_CX), 0x3333)
        self.assertEqual([kits.psp_cost(kits.MIND_BENDER, p, 9) for p in (0, 6, 20)], [11, 9, 7])
        self.assertEqual([kits.psp_cost(kits.KINETICIST, p, 2) for p in (0, 6, 20)], [1, 2, 4])
        self.assertEqual([kits.psp_cost(kits.TITAN_MIND, p, 2) for p in (0, 6, 19, 20, 33)], [2, 1, 1, 4, 4])
        self.assertEqual(self.kit_of(9, 1, game.RULE_KITS, 12, 5), kits.TITAN_MIND)

    def test_psp_wasteland_seer(self):
        """A Wasteland Seer (thri-kreen druid/fighter/psionicist, a party member): every power 2 PSP
        less under the open sky (its KIT_OUTDOORS bit), 1 more under a roof, never below 1, a cost of
        0 as it is: to use, from the table, for a defence and to keep it up (kits.psp_cost)."""
        from dsloader import kits
        from dsloader.gamepatch import VEC_PSP_USE, VEC_PSP_TABLE, VEC_PSP_DEFENCE, VEC_PSP_KEEP
        hdr = TSR * 16 + self.image.find(HDR_SIG)
        table = 0x8500
        self.rules(game.RULE_KITS)
        self.creature(5, 1, index=2, second=9, third=12, race=8)
        self.assertEqual(self.kit_of(5, 1, game.RULE_KITS, 9, 8, 12), kits.WASTE_SEER)
        try:
            for outdoors in (False, True):
                self.mu.mem_write(hdr + 350, bytes((4 if outdoors else 0,)))
                for power in (0, 6, 20, 33):
                    for cost in (0, 1, 2, 9):
                        with self.subTest(outdoors=outdoors, power=power, cost=cost):
                            want = kits.psp_cost(kits.WASTE_SEER, power, cost, outdoors)
                            self.assertEqual(want, cost and max(1, cost + (-2 if outdoors else 1)))
                            self.mu.mem_write(SS * 16 + BP + 0x0A, struct.pack("<H", power))
                            self.run_int(VEC_PSP_USE, "505389f88b5e0a", 6, esi=7, edi=cost, eax=0x1111,
                                         ebx=0x2222)
                            self.assertEqual(self.mu.reg_read(r.UC_X86_REG_DI), want)
                            self.mu.mem_write(table * 16 + power * 8 + 1, bytes((cost,)))
                            self.run_int(VEC_PSP_TABLE, "535188e5260fb64701", 5, esi=7, eax=0x7700, es=table,
                                         ebx=power * 8)
                            self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 0x7700 | want)
                            self.mu.mem_write(table * 16 + power * 8 + 2, bytes((cost,)))
                            self.run_vector(VEC_PSP_KEEP, 5, eax=0x7700, es=table, ebx=power * 8, esi=7,
                                            edx=0x4444)
                            self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 0x7700 | want)
                            if power != 20:
                                continue
                            rec = self.CREATURES * 16 + 2 * 0x3A
                            self.mu.mem_write(rec + 2, struct.pack("<h", 50))
                            self.mu.mem_write(SS * 16 + BP - 6, struct.pack("<H", 2))
                            self.run_int(VEC_PSP_DEFENCE, "535189c18b46fa", 4, eax=cost, es=self.CREATURES,
                                         ebx=2 * 0x3A, ecx=0x3333)
                            self.assertEqual(struct.unpack("<h", self.mu.mem_read(rec + 2, 2))[0], 50 - want)
            # K'ratchek (kits.OWN_BIT, no kit) as a Wasteland Seer; a thri-kreen without the bit as she is
            for own, seer in ((kits.OWN_BIT, True), (0, False)):
                self.creature(9, own, index=2, second=7, race=8, level=5)
                for outdoors in (False, True):
                    self.mu.mem_write(hdr + 350, bytes((4 if outdoors else 0,)))
                    with self.subTest(own=own, outdoors=outdoors):
                        self.mu.mem_write(SS * 16 + BP + 0x0A, struct.pack("<H", 20))
                        self.run_int(VEC_PSP_USE, "505389f88b5e0a", 6, esi=7, edi=9, eax=0x1111, ebx=0x2222)
                        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_DI),
                                         kits.psp_cost(kits.WASTE_SEER, 20, 9, outdoors) if seer else 9)
        finally:
            self.mu.mem_write(hdr + 350, b"\0")
        self.assertEqual(kits.psp_cost(kits.WASTE_SEER, 20, 9), 9)  # (not a party member: as it is)

    SEED = 0x4122  # (DS: the game's rand() seed, the header's seed_off)

    def test_cure(self):
        """PROBE_CURE: the healing pushed for the routine that heals (with DI after it) as the
        caster's kit has it (kits.cure_bonus; a Lifebinder's die from the game's seed, which moves
        on), then CS pushed as the code did."""
        from dsloader import kits
        from dsloader.gamepatch import VEC_CURE
        at = self.image.find(bytes.fromhex("5589e5608b46048946088b7e00")) - 3  # (after "call frame_down")
        self.assertGreater(at, 0)
        self.assertEqual(self.image[at], 0xE8)
        self.mu.mem_write(VEC_CURE * 4, struct.pack("<HH", at, TSR))
        self.mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        ring = RING_SEG * 16 + struct.unpack_from("<H", self.image, 16)[0]
        site = 0x480
        for rules in (game.RULE_KITS, 0):
            self.rules(rules)
            for cls, kit in ((1, 2), (5, 2), (1, 1), (5, 0), (9, 1)):
                kid = self.kit_of(cls, kit, rules)
                self.creature(cls, kit)
                for spell in (kits.CURE_LIGHT, kits.CURE_SERIOUS, kits.CURE_CRITICAL, kits.BLOOD_FLOW, 72, 71 + 256):
                    with self.subTest(rules=rules, cls=cls, kit=kit, spell=spell):
                        self.mu.mem_write(SS * 16 + BP + 8, struct.pack("<H", 7))
                        self.mu.mem_write(SS * 16 + BP + 0x0E, struct.pack("<H", spell))
                        seed = 0x12345678
                        self.mu.mem_write(self.DS * 16 + self.SEED, struct.pack("<I", seed))
                        before = struct.unpack("<H", self.mu.mem_read(self.hdr + 8, 2))[0]
                        site += 0x10  # (code the emulator hasn't seen)
                        self.mu.mem_write(CALLER * 16 + site, bytes((0x50, 0x57, 0xCD, VEC_CURE, 0x90)))
                        for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7FC, ebp=BP, eflags=IF | 2,
                                                eax=10, edi=0x0505, ebx=0x2222).items():
                            self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                        self.mu.emu_start(CALLER * 16 + site, CALLER * 16 + site + 4)
                        sp = self.mu.reg_read(r.UC_X86_REG_SP)
                        self.assertEqual(sp, 0x7FC - 6)
                        pushed_cs, pushed_di, healing = struct.unpack("<HHH", self.mu.mem_read(SS * 16 + sp, 6))
                        die = 0
                        sides = kits.cure_die(kid, spell % 256 if spell < 256 else 0)
                        if sides:
                            nxt = (seed * 0x015A4E35 + 1) & 0xFFFFFFFF
                            die = ((nxt >> 16) & 0x7FFF) * sides // 32768 + 1
                            self.assertEqual(struct.unpack("<I", self.mu.mem_read(self.DS * 16 + self.SEED, 4))[0], nxt)
                        seq, slot, count = struct.unpack("<3H", self.mu.mem_read(self.hdr + 8, 6))
                        self.assertEqual(seq, before + bool(sides))
                        if sides:
                            addr = ring + (slot - 1) % count * Entry.SIZE
                            e = Entry.parse(bytes(self.mu.mem_read(addr, Entry.SIZE)))
                            self.assertEqual((e.kind, e.raw, e.ss, e.bp, e.arg(8), e.arg(14)),
                                             (16, die, SS, BP, 7, spell))
                        want = 10 + (kits.cure_bonus(kid, spell) if spell < 256 else 0) + die
                        self.assertEqual((pushed_cs, pushed_di, healing), (CALLER, 0x0505, want))
                        self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_AX, r.UC_X86_REG_BX,
                                                                        r.UC_X86_REG_DI, r.UC_X86_REG_BP)],
                                         [10, 0x2222, 0x0505, BP])
        self.assertEqual([kits.cure_bonus(kits.HEALER, s) for s in (71, 112, 127, 108)], [1, 2, 3, 0])
        # a Rescuer (a half-elf cleric/ranger, party member 2): 1 more a die under the open sky
        # (KIT_OUTDOORS, the header's +350 bit 2), none under a roof
        self.rules(game.RULE_KITS)
        hdr = TSR * 16 + self.image.find(HDR_SIG)
        for outdoors in (True, False):
            self.mu.mem_write(hdr + 350, bytes((4 if outdoors else 0,)))
            self.creature(1, 1, index=2, second=13, race=4)
            for spell in (kits.CURE_LIGHT, kits.CURE_SERIOUS, kits.BLOOD_FLOW):
                with self.subTest(outdoors=outdoors, spell=spell):
                    self.mu.mem_write(SS * 16 + BP + 8, struct.pack("<H", 7))
                    self.mu.mem_write(SS * 16 + BP + 0x0E, struct.pack("<H", spell))
                    site += 0x10
                    self.mu.mem_write(CALLER * 16 + site, bytes((0x50, 0x57, 0xCD, VEC_CURE, 0x90)))
                    for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7FC, ebp=BP, eflags=IF | 2,
                                            eax=10, edi=0x0505, ebx=0x2222).items():
                        self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                    self.mu.emu_start(CALLER * 16 + site, CALLER * 16 + site + 4)
                    healing = struct.unpack("<H", self.mu.mem_read(SS * 16 + 0x7FC - 2, 2))[0]
                    self.assertEqual(healing, 10 + kits.cure_bonus(kits.RESCUER, spell, outdoors))
        self.mu.mem_write(hdr + 350, bytes(1))
        self.assertEqual([kits.cure_bonus(kits.RESCUER, 112, o) for o in (True, False)], [2, 2])  # (anywhere)
        self.assertEqual([kits.cure_die(kits.LIFEBINDER, s) for s in (71, 108, 72)], [8, 6, 0])

    def test_ranger_cast(self):
        """PROBE_RANGER_CAST: DX (a ranger's level) 7 less, a Seeker's 5, a Justifier's 9."""
        from dsloader import kits
        from dsloader.gamepatch import VEC_RANGER_CAST
        for rules in (game.RULE_KITS, 0):
            self.rules(rules)
            for cls, kit in ((13, 3), (13, 2), (13, 1), (14, 0)):
                kid = self.kit_of(cls, kit, rules)
                self.creature(cls, kit)
                with self.subTest(rules=rules, cls=cls, kit=kit):
                    self.mu.mem_write(SS * 16 + BP + 6, struct.pack("<H", 7))
                    self.run_int(VEC_RANGER_CAST, "50530652", 3, edx=10, eax=0x1111, ebx=0x2222, es=0x6666)
                    self.assertEqual(self.mu.reg_read(r.UC_X86_REG_DX), 10 - kits.ranger_cast_drop(kid))
                    self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_AX, r.UC_X86_REG_BX,
                                                                    r.UC_X86_REG_ES)], [0x1111, 0x2222, 0x6666])

    def test_psp_keep(self):
        """PROBE_PSP_KEEP (SI the combatant) and PROBE_PSP_KEEP_DX (DX): the table's cost to keep a
        power up (+2) as kits.psp_cost, 63h (none) as it is."""
        from dsloader import kits
        from dsloader.gamepatch import VEC_PSP_KEEP, VEC_PSP_KEEP_DX
        table = 0x8500
        for rules in (game.RULE_KITS, 0):
            self.rules(rules)
            for cls, kit, *two in self.PSP_CASES:
                kid = self.kit_of(cls, kit, rules, *two)
                self.creature(cls, kit, second=two[0] if two else 0, race=two[1] if two else 0)
                for power in (0, 6, 20):
                    for keep in (0, 1, 4, 0x63):
                        with self.subTest(rules=rules, cls=cls, kit=kit, power=power, keep=keep):
                            want = keep if keep == 0x63 else kits.psp_cost(kid, power, keep)
                            self.mu.mem_write(table * 16 + power * 8 + 2, bytes((keep,)))
                            for vector, regs in ((VEC_PSP_KEEP, dict(esi=7, edx=0x4444)),
                                                 (VEC_PSP_KEEP_DX, dict(esi=0x5555, edx=7))):
                                self.run_vector(vector, 5, eax=0x7700, es=table, ebx=power * 8, **regs)
                                self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 0x7700 | want)
                                self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_BX, r.UC_X86_REG_SI,
                                                                                r.UC_X86_REG_DX)],
                                                 [power * 8, regs["esi"], regs["edx"]])

    def run_vector(self, vector, code_len, **regs):
        """INT VECTOR as run_int, its handler where DSCLOG's install sets it (the vectors read
        from the image's own install code: "mov ax,25xxh / mov dx,handler")."""
        at = install_at(self.image, vector)
        self.assertGreater(at, 0)
        handler = struct.unpack_from("<H", self.image, at + 4)[0]
        self.run_int(vector, self.image[handler:handler + 8].hex(), code_len, **regs)

    def test_hit_round(self):
        """PROBE_HIT_ROUND: creature SI marked hit this round (ES:SI+0AFh), but not a Battle Mage."""
        from dsloader.gamepatch import VEC_HIT_ROUND
        marks = 0x8600
        for rules in (game.RULE_KITS, 0):
            self.rules(rules)
            for cls, kit in ((11, 2), (11, 1), (11, 0), (1, 2)):
                self.creature(cls, kit)  # (creature 5)
                with self.subTest(rules=rules, cls=cls, kit=kit):
                    self.mu.mem_write(marks * 16 + 5 + 0xAF, b"\0")
                    self.run_vector(VEC_HIT_ROUND, 6, esi=5, es=marks, eax=0x1111)
                    battle_mage = rules and (cls, kit) == (11, 2)
                    self.assertEqual(self.mu.mem_read(marks * 16 + 5 + 0xAF, 1)[0], 0 if battle_mage else 1)
                    self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 0x1111)

    def test_arc_level(self):
        """PROBE_SPELL_LEVEL's ARC_LEVEL: an Arcanist's (preserver kit 3, a foe's too) wizard
        spells a level higher for their duration and damage, the new wizard spells (196-201) too
        (kits.arc_level); priest spells and another preserver's as they are."""
        from dsloader import kits
        from dsloader.gamepatch import VEC_SPELL_LEVEL
        self.rules(game.RULE_KITS)
        for kit, index, kid in ((3, 2, kits.ARCANIST), (1, 2, 0), (0, 2, 0), (3, 5, kits.ARCANIST)):
            self.creature(11, kit, index=index, level=5)
            things = ((self.DS + 0x3972 - 0x4356) & 0xFFFF) * 16 + 0xC36
            self.mu.mem_write(things + 7 * 3, struct.pack("<Bh", 2, index))
            for spell in (0, 30, 68, 69, 100, 137, 196, 201, 202):
                for given in (1, 2, 5):
                    with self.subTest(kit=kit, index=index, spell=spell, given=given):
                        self.mu.mem_write(SS * 16 + BP + 6, struct.pack("<HH", 7, spell))
                        self.run_vector(VEC_SPELL_LEVEL, 2, eax=0x1111, ebx=0x2222, ecx=0x3333, edi=given)
                        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), kits.arc_level(kid, spell, given))
                        self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_BX, r.UC_X86_REG_CX)],
                                         [0x2222, 0x3333])
        self.assertEqual([kits.arc_level(kits.ARCANIST, s, 5) for s in (30, 100, 196, 202)], [6, 5, 6, 5])
        self.assertEqual(kits.arc_level(kits.SCHOLAR, 30, 5), 5)
    SHINOBI_CASES = ((17, 3), (17, 1), (11, 1), (13, 2))

    def test_cast_level(self):
        """PROBE_CAST_LEVEL and PROBE_SPELL_LEVEL: AX the level the routines' classes give ([BP-2],
        DI), a Shinobi's for a wizard spell (or a new one, 196-198) its thief level less 5 where better
        (kits.cast_level)."""
        from dsloader import kits
        from dsloader.gamepatch import VEC_CAST_LEVEL, VEC_SPELL_LEVEL
        for rules in (game.RULE_KITS, 0):
            self.rules(rules)
            for cls, kit in self.SHINOBI_CASES + ((13, 3),):
                kid = self.kit_of(cls, kit, rules)
                for level in (1, 5, 6, 8, 10):
                    self.creature(cls, kit, level=level)
                    for spell in (0, 30, 68, 69, 86, 137, 138, 195, 196, 198, 199):
                        for given in (0, 2, 7, 10):
                            with self.subTest(rules=rules, cls=cls, kit=kit, level=level, spell=spell, given=given):
                                self.mu.mem_write(SS * 16 + BP - 2, struct.pack("<H", given))
                                self.mu.mem_write(SS * 16 + BP + 6, struct.pack("<HH", 7, spell))
                                for vector, length, di, want in (
                                        (VEC_CAST_LEVEL, 3, 0x5555, kits.cast_level(kid, spell, given, level)),
                                        (VEC_SPELL_LEVEL, 2, given, kits.cast_level(kid, spell, given, level))):
                                    self.run_vector(vector, length, eax=0x1111, ebx=0x2222, ecx=0x3333, edi=di, es=0x6666)
                                    self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), want)
                                    self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_BX, r.UC_X86_REG_CX,
                                                                                    r.UC_X86_REG_DI, r.UC_X86_REG_ES)],
                                                     [0x2222, 0x3333, di, 0x6666])
        self.assertEqual([kits.shinobi_cast(n) for n in (1, 5, 6, 8, 10)], [0, 0, 1, 3, 5])

    def test_sky_level(self):
        """PROBE_SPELL_LEVEL: a Spirit Caller's (halfling cleric/psionicist) or Wasteland Seer's
        (thri-kreen druid/fighter/psionicist) priest spells 2 levels more under the open sky (its KIT_OUTDOORS
        bit), 1 less under a roof, no less than 1 (kits.sky_level); wizard spells, and others, as
        they are."""
        from dsloader import kits
        from dsloader.gamepatch import VEC_SPELL_LEVEL
        hdr = TSR * 16 + self.image.find(HDR_SIG)
        self.rules(game.RULE_KITS)
        try:
            for cls, second, third, race, kid in ((1, 12, 0, 6, kits.SPIRIT_CALLER), (5, 9, 12, 8, kits.WASTE_SEER),
                                                  (5, 9, 0, 8, 0), (1, 12, 0, 4, 0)):
                self.creature(cls, 1, index=2, second=second, race=race, level=5, third=third)
                self.assertEqual(self.kit_of(cls, 1, game.RULE_KITS, second, race, third), kid)
                for outdoors in (False, True):
                    self.mu.mem_write(hdr + 350, bytes((4 if outdoors else 0,)))
                    for spell in (30, 69, 100, 137, 138, 196, 201, 202, 211, 212):
                        for given in (1, 2, 5):
                            with self.subTest(kid=kid, outdoors=outdoors, spell=spell, given=given):
                                self.mu.mem_write(SS * 16 + BP + 6, struct.pack("<HH", 7, spell))
                                self.run_vector(VEC_SPELL_LEVEL, 2, eax=0x1111, ebx=0x2222, ecx=0x3333, edi=given)
                                want = kits.sky_level(kid, spell, given, outdoors)
                                self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), want)
                                self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_BX, r.UC_X86_REG_CX)],
                                                 [0x2222, 0x3333])
            # K'ratchek (the game's own party's thri-kreen: kits.OWN_BIT, no kit) as a Wasteland Seer;
            # a thri-kreen without the bit, or with the kits off, as she is
            for own, rules, seer in ((kits.OWN_BIT, game.RULE_KITS, True), (0, game.RULE_KITS, False),
                                     (kits.OWN_BIT, 0, False)):
                self.rules(rules)
                self.creature(9, own, index=2, second=7, race=8, level=5)
                for outdoors in (False, True):
                    self.mu.mem_write(hdr + 350, bytes((4 if outdoors else 0,)))
                    with self.subTest(own=own, rules=rules, outdoors=outdoors):
                        self.mu.mem_write(SS * 16 + BP + 6, struct.pack("<HH", 7, 100))
                        self.run_vector(VEC_SPELL_LEVEL, 2, eax=0x1111, ebx=0x2222, ecx=0x3333, edi=5)
                        want = kits.sky_level(kits.WASTE_SEER if seer else 0, 100, 5, outdoors)
                        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), want)
            self.rules(game.RULE_KITS)
            self.assertEqual([kits.sky_level(kits.SPIRIT_CALLER, 69, n, o) for n, o in ((5, True), (5, False), (1, False))],
                             [7, 4, 1])
            self.assertEqual(kits.sky_level(kits.WASTE_SEER, 30, 5, True), 5)  # (a wizard spell)
        finally:
            self.mu.mem_write(hdr + 350, bytes(1))

    def test_fire_sun(self):
        """PROBE_SPELL_LEVEL's SKY_LEVEL (DAY AND NIGHT): a party member whose FIRE_SUNS bit (the header's +1903,
        the Loader's daynight.fire_bits: a Cleric (fire) with the sun on it) is set casts its priest spells 1
        level higher, whatever its class here and the rules; a wizard spell, another member's bit or no party
        member as it was."""
        from dsloader import dicelog
        from dsloader.gamepatch import VEC_SPELL_LEVEL
        hdr = TSR * 16 + self.image.find(HDR_SIG)
        self.rules(0)
        try:
            self.creature(3, 0, index=2, race=1, level=5)
            for bits in (0, 4, 0x0B, 0x0F):
                self.mu.mem_write(hdr + dicelog.TSR_FIRE_SUNS, bytes((bits,)))
                for spell in (30, 100, 138, 201, 202, 207, 211, 212):  # (the new 6th-level priest spells, 202-211, too)
                    with self.subTest(bits=bits, spell=spell):
                        self.mu.mem_write(SS * 16 + BP + 6, struct.pack("<HH", 7, spell))
                        self.run_vector(VEC_SPELL_LEVEL, 2, eax=0x1111, ebx=0x2222, ecx=0x3333, edi=5)
                        want = 5 + ((68 < spell <= 137 or 202 <= spell <= 211) and bool(bits & 4))
                        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), want)
                        self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_BX, r.UC_X86_REG_CX)],
                                         [0x2222, 0x3333])
        finally:
            self.mu.mem_write(hdr + dicelog.TSR_FIRE_SUNS, bytes(1))

    def test_elementalist_spells(self):
        """PROBE_EL_CAST and PROBE_EL_LEVEL: the spell's mask read (EDX, EBX), an Elementalist's
        second sphere's spells its own class's too (kits.spell_spheres); PROBE_EL_GRANT: its second
        sphere's cleric bit in the priest mask the spells are given by ([BP-6]), SI cleared."""
        from dsloader import kits
        from dsloader.gamepatch import VEC_EL_CAST, VEC_EL_LEVEL, VEC_EL_GRANT
        spells = 0x6600
        for rules in (game.RULE_KITS, 0):
            self.rules(rules)
            for cls, kit, second in ((1, 1, 2), (2, 1, 0), (4, 1, 3), (1, 1, None), (1, 2, 2), (13, 3, 2), (4, 2, None),
                                     (3, 2, None)):
                self.creature(cls, kit)  # (combatant 7, creature 5, sheet 5)
                self.mu.mem_write(self.SHEET * 16 + 5 * 0x47 + kits.SPHERE2, bytes((0 if second is None else second + 1,)))
                elementalist = rules and cls <= 4 and kit == 1 and second is not None
                healer = rules and cls <= 4 and kit == 2  # (the Healer: the cosmos's spells, HEALER_COSMOS)
                kid = kits.ELEMENTALIST if elementalist else kits.HEALER if healer else 0
                self.mu.mem_write(SS * 16 + BP + 6, struct.pack("<H", 7))
                for mask in (0x110112, 0x104046, 0x10808A, 0x120222, 0x13C3FE, 0x1003C2, 0x81001, 0):
                    with self.subTest(rules=rules, cls=cls, kit=kit, second=second, mask=hex(mask)):
                        want = kits.spell_spheres(kid, cls, second, mask)
                        self.mu.mem_write(spells * 16 + 0x10 + 0x19D, struct.pack("<I", mask))
                        self.run_vector(VEC_EL_CAST, 6, eax=0x11112222, ebx=0x3333, esi=0x10, edx=0, es=spells)
                        self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_EDX, r.UC_X86_REG_EAX,
                                                                        r.UC_X86_REG_BX, r.UC_X86_REG_SI, r.UC_X86_REG_ES)],
                                         [want, 0x11112222, 0x3333, 0x10, spells])
                        self.run_vector(VEC_EL_LEVEL, 6, eax=0x11112222, ebx=0x10, ecx=0x4444, edx=0x5555, es=spells)
                        self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_EBX, r.UC_X86_REG_EAX,
                                                                        r.UC_X86_REG_CX, r.UC_X86_REG_DX)],
                                         [want, 0x11112222, 0x4444, 0x5555])
                with self.subTest(rules=rules, cls=cls, kit=kit, second=second, probe="grant"):
                    self.mu.mem_write(SS * 16 + BP - 6, struct.pack("<I", 2 << cls))
                    self.run_vector(VEC_EL_GRANT, 2, eax=0x1111, ebx=0x2222, ecx=0x3333, esi=0x5555, es=0x6666)
                    got, = struct.unpack("<I", self.mu.mem_read(SS * 16 + BP - 6, 4))
                    self.assertEqual(got, (2 << cls) | (4 << second if elementalist else 0) | (2 << (cls + 4) if healer else 0))
                    self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_SI, r.UC_X86_REG_AX, r.UC_X86_REG_BX,
                                                                    r.UC_X86_REG_CX, r.UC_X86_REG_ES)],
                                     [0, 0x1111, 0x2222, 0x3333, 0x6666])
        # PROBE_EL_KNOW: member 5's class bit (EAX) tested against the spell's mask, ZF as the test
        from dsloader.gamepatch import VEC_EL_KNOW
        for rules in (game.RULE_KITS, 0):
            self.rules(rules)
            for cls, kit, second in ((2, 1, 3), (1, 1, 2), (2, 1, None), (2, 2, 3), (4, 2, None), (13, 2, None)):
                self.creature(cls, kit)
                self.mu.mem_write(self.SHEET * 16 + 5 * 0x47 + kits.SPHERE2, bytes((0 if second is None else second + 1,)))
                kid = (kits.ELEMENTALIST if rules and kit == 1 and second is not None and cls <= 4
                       else kits.HEALER if rules and kit == 2 and cls <= 4 else 0)
                for mask in (0x120222, 0x10808A, 0x104046, 0x13C3FE, 0x1003C2):
                    with self.subTest(rules=rules, cls=cls, kit=kit, second=second, mask=hex(mask), probe="know"):
                        self.mu.mem_write(spells * 16 + 0x20 + 0x19D, struct.pack("<I", mask))
                        bit = 2 << cls
                        self.run_vector(VEC_EL_KNOW, 6, eax=bit, ebx=0x20, ecx=0x12345678, esi=5, es=spells)
                        zf = bool(self.mu.reg_read(r.UC_X86_REG_EFLAGS) & 0x40)
                        self.assertEqual(zf, not kits.spell_spheres(kid, cls, second, mask) & bit)
                        self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_EAX, r.UC_X86_REG_EBX, r.UC_X86_REG_ECX,
                                                                        r.UC_X86_REG_SI, r.UC_X86_REG_ES)],
                                         [bit, 0x20, 0x12345678, 5, spells])
        self.assertEqual(kits.spell_spheres(kits.ELEMENTALIST, 1, 2, 0x110112), 0x110116)  # (fire's: the air cleric's too)
        self.assertEqual(kits.spell_spheres(kits.ELEMENTALIST, 1, 2, 0x10808A), 0x10808A)
        self.assertEqual(kits.spell_spheres(kits.HEALER, 4, None, 0x1003C2), 0x1003E2)  # (Cure Serious Wounds: a water Healer's)
        self.assertEqual(kits.spell_spheres(kits.HEALER, 4, None, 0x110112), 0x110112)  # (Flame Blade: not)
        self.assertEqual(kits.spell_spheres(kits.HEALER, 4, None, 0x120222), 0x120222)  # (its own sphere's already)


    def test_dual_ban(self):
        """PROBE_DUAL_BAN: the game's yes (AX 1) to a class on the DUAL window made no for a class
        the kit bars (kits.dual_banned), ZF as "or ax,ax"; the game's no kept."""
        from dsloader import kits, kitpages
        from dsloader.gamepatch import VEC_DUAL_BAN
        self.creature(13, 3)  # (DS:1661h the sheets)
        for rules in (game.RULE_KITS, 0):
            self.rules(rules)
            for cls, kit in ((13, 3), (14, 2), (13, 1), (17, 3), (17, 1), (11, 2), (1, 3), (12, 2), (10, 1),
                             (9, 2), (10, 3), (10, 2), (5, 2), (4, 2)):
                sheet = bytearray(game.SHEET_SIZE)
                sheet[0x18], sheet[0x21], sheet[0x24], sheet[kitpages.KIT_BYTE] = 1, cls, 5, kit
                self.mu.mem_write(self.SHEET * 16 + 2 * game.SHEET_SIZE, bytes(sheet))
                self.mu.mem_write(SS * 16 + BP + 6, struct.pack("<H", 2))
                kid = any_kit(bytes(sheet)) if rules else 0
                for new in (1, 2, 5, 7, 8, 9, 10, 11, 12, 13, 15, 16, 17):
                    for given in (0, 1):
                        with self.subTest(rules=rules, cls=cls, kit=kit, new=new, given=given):
                            self.run_vector(VEC_DUAL_BAN, 2, eax=given, ebx=0x2222, esi=new, es=0x6666)
                            want = int(given and not kits.dual_banned(kid, new))
                            self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), want)
                            self.assertEqual(bool(self.mu.reg_read(r.UC_X86_REG_EFLAGS) & 0x40), not want)
                            self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_BX, r.UC_X86_REG_SI,
                                                                            r.UC_X86_REG_ES)], [0x2222, new, 0x6666])
        self.assertEqual([kits.dual_banned(kits.SEEKER, c) for c in (1, 8, 9, 11)], [True, True, False, False])
        self.assertEqual([kits.dual_banned(kits.SHINOBI, c) for c in (1, 11)], [False, True])
        self.assertEqual([kits.dual_banned(kits.STALKER, c) for c in (9, 17)], [False, True])
        # a Healer: water's sphere only (no air, earth or fire cleric, druid or ranger)
        self.assertEqual([c for c in range(1, 18) if kits.dual_banned(kits.HEALER, c)], [1, 2, 3, 5, 6, 7, 13, 14, 15])
        self.assertTrue(kits.dual_kit_banned(kits.HEALER, [15], [], 4))
        self.assertFalse(kits.dual_kit_banned(kits.HEALER, [16], [], 4))

    def test_sphere_barred(self):
        """PROBE_SPHERE: the sphere menu after DUAL (SI the air class, AX the row: the title or a
        closed menu air, 1-3 earth, fire, water) on as the game has it, but for a class the member's
        kit bars (a Brute's air cleric: kits.dual_banned), back to the window's close after a change
        (86B68h, SPH_ABORT before the return), no change made. The member: the word at 25Bh of the
        segment the code's "mov ax,0348h" names (SPH_WHO past the return). Registers kept."""
        from dsloader import kits
        from dsloader.gamepatch import VEC_SPHERE
        if not getattr(self, "hooked", False):
            self.mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
            self.hooked = True
        at = install_at(self.image, VEC_SPHERE)
        self.mu.mem_write(VEC_SPHERE * 4, struct.pack("<HH", struct.unpack_from("<H", self.image, at + 4)[0], TSR))
        site, who_seg, stop = 0x700, 0x7400, 0x7F0
        back = site + 2  # (the return: the NOP)
        abort = back - (0x86BC5 - 0x86B68)
        jmp = lambda frm, dl: bytes((0xB2, dl, 0xE9)) + struct.pack("<h", stop - (frm + 5))
        self.mu.mem_write(CALLER * 16 + site, bytes((0xCD, VEC_SPHERE, 0x90)) + jmp(site + 3, 1))
        self.mu.mem_write(CALLER * 16 + abort, jmp(abort, 2))
        self.mu.mem_write(CALLER * 16 + back + (0x86BDC - 0x86BC5), struct.pack("<H", who_seg))
        self.mu.mem_write(who_seg * 16 + 0x25B, struct.pack("<H", 2))
        self.mu.mem_write(CALLER * 16 + stop, b"\x90")
        self.rules(game.RULE_KITS)
        for cls, kit in ((10, 3), (10, 1), (13, 3)):
            sheet = self.dual_sheet([cls], [3], kit, member=2)
            kid = any_kit(sheet)
            for air, row in ((1, 0), (1, 1), (1, 3), (1, 0xFFFF), (5, 0), (13, 0)):
                with self.subTest(cls=cls, kit=kit, air=air, row=row):
                    new = air + row if 1 <= row <= 3 else air
                    for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7FC, ebp=BP, eflags=IF | 2,
                                            eax=row, esi=air, ebx=0x2222, edx=0, es=0x6666).items():
                        self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                    self.mu.emu_start(CALLER * 16 + site, CALLER * 16 + stop, count=20000)
                    self.assertEqual(self.mu.reg_read(r.UC_X86_REG_DL), 2 if kits.dual_banned(kid, new) else 1)
                    self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_AX, r.UC_X86_REG_SI,
                                      r.UC_X86_REG_BX, r.UC_X86_REG_ES, r.UC_X86_REG_SP)],
                                     [row, air, 0x2222, 0x6666, 0x7FC])
        self.assertTrue(kits.dual_banned(kits.BRUTE, 1))
        self.assertFalse(kits.dual_banned(kits.BRUTE, 5))

    def picker_sheet(self, cls, kit, level):
        from dsloader import kitpages
        sheet = bytearray(game.SHEET_SIZE)
        sheet[0x21], sheet[0x24], sheet[kitpages.KIT_BYTE] = cls, level, kit
        self.mu.mem_write(self.CREATION * 16, bytes(sheet))  # (DS:[119Ch] points at it)

    def test_pick_level(self):
        """PROBE_PICK_LEVEL, with every spell left to pick: AL twice the page CHOOSE A SPELL opens on, half the
        preserver level AL rounded up, for a Shinobi kits.shinobi_pick_level, no more than 5th (there are no
        6th-level wizard spells)."""
        from dsloader import kits
        from dsloader.gamepatch import VEC_PICK_LEVEL
        for rules in (game.RULE_KITS, 0):
            self.rules(rules)
            for cls, kit in self.SHINOBI_CASES:
                kid = self.kit_of(cls, kit, rules)
                for level in (5, 6, 8, 10, 11, 12, 13):
                    with self.subTest(rules=rules, cls=cls, kit=kit, level=level):
                        self.chooser(cls, kit, level)
                        al = level if cls == 11 else 0
                        self.run_vector(VEC_PICK_LEVEL, 2, eax=0x1100 | al, ebx=0x2222, es=0x6666)
                        page = kits.shinobi_pick_level(level) if kid == kits.SHINOBI else min((al + 1) // 2, 5)
                        want = 2 * page
                        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AL), want)
                        self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_BX, r.UC_X86_REG_ES)],
                                         [0x2222, 0x6666])

    def chooser(self, cls, kit, level, known=(), intelligence=18, member=2):
        """Party member MEMBER on CHOOSE A SPELL: its class, kit byte and level, the spells it KNOWS, its INT,
        with the game's spell levels."""
        self.picker_sheet(cls, kit, level)
        self.creature(cls, kit, index=member, level=level)
        self.mu.mem_write((self.DS + 0x3931 - 0x4356) * 16 + 0x25B, struct.pack("<H", member))
        self.mu.mem_write(self.CREATURES * 16 + member * 0x3A + 0x25, bytes((intelligence,)))
        levels = ((self.DS + 0x3FB9 - 0x4356) & 0xFFFF) * 16 + 0x19C
        for spell, lvl in self.PICK_LEVELS.items():
            self.mu.mem_write(levels + spell * 7, bytes((lvl,)))
        self.mu.mem_write((self.DS - (0x4356 - 0x3800)) * 16 + 0x168 + member * 0x8A,
                          bytes(1 if n in known else 0 for n in range(0x8A)))

    PICK_LEVELS = {s: 1 if s <= 11 else 2 if s <= 24 else 3 if s <= 39 else 4 if s <= 55 else 5 for s in range(1, 69)}

    def test_pick_pages(self):
        """CHOOSE A SPELL never shows an empty page while another has a spell (Daaki, 2026-12-28): it opens on
        the highest level on offer with one left (PROBE_PICK_LEVEL), and its LEVEL button (PICK_NEXT) goes to the
        next such level, round from the highest to the lowest, or stays."""
        from dsloader import intlearn, kits
        from dsloader.gamepatch import PICK_NEXT_SITE, VEC_CR_SPELLS, VEC_PICK_LEVEL
        of = {lvl: [s for s, at in self.PICK_LEVELS.items() if at == lvl] for lvl in range(1, 6)}
        shinobi = {lvl: [s for s, at in kits.SHINOBI_SPELLS if at == lvl and s not in game.NEW_SPELLS] for lvl in range(1, 5)}
        for cls, kit, pages in ((11, 0, of), (17, 3, shinobi)):
            for level in (6, 9, 13):
                top = min((level + 1) // 2, 5) if cls == 11 else kits.shinobi_pick_level(level)
                for gone in ((), (1,), (2,), (top,), (1, 3), (2, 3, 4), tuple(range(1, top + 1)), tuple(range(2, 6))):
                    for intelligence in (18, 10):
                        known = {s for lvl in gone for s in pages.get(lvl, ())}
                        if cls == 11 and intelligence == 10:  # (a level it knows its INT's most of is empty too)
                            known = {s for lvl in gone for s in pages[lvl][:intlearn.most(10)]}
                        left = [lvl for lvl in range(1, top + 1) if lvl not in gone]
                        with self.subTest(cls=cls, level=level, gone=gone, intelligence=intelligence):
                            self.rules(game.RULE_KITS)
                            self.chooser(cls, kit, level, known, intelligence)
                            al = level if cls == 11 else 0
                            self.run_vector(VEC_PICK_LEVEL, 2, eax=al, ebx=0x2222, ecx=0x3333, esi=0x4444, es=0x6666)
                            self.assertEqual((self.mu.reg_read(r.UC_X86_REG_AL) & 0xFF) >> 1, max(left, default=top))
                            for page in left or [top]:
                                self.mu.mem_write(self.DS * 16 + 0x4AEC, bytes((page + 1,)))  # (the button's own inc)
                                self.run_next(PICK_NEXT_SITE, VEC_CR_SPELLS, al + 1)
                                want = min((lvl for lvl in left if lvl > page), default=min(left, default=page))
                                self.assertEqual(self.mu.mem_read(self.DS * 16 + 0x4AEC, 1)[0], want)
                                self.assertEqual([self.mu.reg_read(x) for x in (
                                    r.UC_X86_REG_AX, r.UC_X86_REG_DX, r.UC_X86_REG_BX, r.UC_X86_REG_CX, r.UC_X86_REG_SI,
                                    r.UC_X86_REG_ES)], [want, want, 0x2222, 0x3333, 0x4444, 0x6666])

    def test_pick_nothing_left(self):
        """PROBE_PICK_ANY keeps CHOOSE A SPELL shut for a preserver who knows every wizard spell, from 11th level
        too: the new priest spells (202-211, of 6th level) aren't its to learn (played, 2026-12-28)."""
        from dsloader.gamepatch import VEC_PICK_ANY
        levels = ((self.DS + 0x3FB9 - 0x4356) & 0xFFFF) * 16 + 0x19C
        for level in (9, 10, 11, 14):
            for missing in ((), (60,)):
                with self.subTest(level=level, missing=missing):
                    self.rules(game.RULE_KITS | game.RULE_NEW_SPELLS)
                    self.chooser(11, 1, level, set(range(1, 69)) - set(missing))
                    things = ((self.DS + 0x3972 - 0x4356) & 0xFFFF) * 16 + 0xC36
                    self.mu.mem_write(things + 2 * 3, struct.pack("<Bh", 2, 2))  # (the party's thing 2: the member)
                    self.mu.mem_write(self.SHEET * 16 + 2 * 0x47 + 0x45, bytes((0xF8,)))  # (the new wizard spells known)
                    self.mu.mem_write(self.SHEET * 16 + 2 * 0x47 + 0x43, bytes((0x81,)))
                    for spell, lvl in {196: 2, **dict.fromkeys(range(197, 202), 1), **dict.fromkeys(range(202, 212), 6)}.items():
                        self.mu.mem_write(levels + spell * 7, bytes((lvl,)))
                    self.run_vector(VEC_PICK_ANY, 5, eax=level, esi=2, ebx=0x2222, edi=0)
                    self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), level if missing else 0)

    def run_next(self, site, vector, ax):
        """The LEVEL button's site (INT 98h, its number, NOPs) at 85BEDh, AX the preserver level + 1."""
        at = install_at(self.image, vector)
        self.mu.mem_write(vector * 4, struct.pack("<HH", struct.unpack_from("<H", self.image, at + 4)[0], TSR))
        start = CALLER * 16 + 0x780
        self.mu.mem_write(start, bytes((0xCD, vector, site, 0x90, 0x90)))
        for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7FC, ebp=BP, eflags=IF | 2, eax=ax, ebx=0x2222,
                                ecx=0x3333, edx=0x7777, esi=0x4444, es=0x6666).items():
            self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        self.mu.emu_start(start, start + 5, count=2000000)
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_SP), 0x7FC)

    def dual_sheet(self, classes, levels, kit, member=3):
        """Human member MEMBER's sheet (DS:[1661h] the sheets): CLASSES, LEVELS, the kit byte KIT."""
        from dsloader import kitpages
        sheet = bytearray(game.SHEET_SIZE)
        sheet[0x18], sheet[kitpages.KIT_BYTE] = 1, kit
        sheet[0x21:0x21 + len(classes)], sheet[0x24:0x24 + len(levels)] = bytes(classes), bytes(levels)
        self.mu.mem_write(self.DS * 16 + 0x1661, struct.pack("<HH", 0, self.SHEET))
        self.mu.mem_write(self.SHEET * 16 + member * 0x47, bytes(sheet))
        return bytes(sheet)

    def test_cr_spells(self):
        """PROBE_CR_SPELLS: a new preserver of level [BP-2] 1-3 picks its spells on CHOOSE A SPELL (2,
        4, or 4 and two of 2nd level) and goes on past the game's grants (66F83h); another level:
        AX [BP-2], on as before."""
        from dsloader.gamepatch import VEC_CR_SPELLS, VEC_PICK_LEVEL
        at = install_at(self.image, VEC_PICK_LEVEL)
        self.mu.mem_write(VEC_PICK_LEVEL * 4, struct.pack("<HH", struct.unpack_from("<H", self.image, at + 4)[0], TSR))
        self.rules(0)
        stub = (self.DS + 0x430A - 0x4356) * 16 + 0x5C
        # the stub as the window: count the calls, and the spell levels on offer at preserver level 9
        self.mu.mem_write(stub, bytes.fromhex(PICK_STUB % VEC_PICK_LEVEL))
        at = install_at(self.image, VEC_CR_SPELLS)
        self.mu.mem_write(VEC_CR_SPELLS * 4, struct.pack("<HH", struct.unpack_from("<H", self.image, at + 4)[0], TSR))
        if not getattr(self, "hooked", False):
            self.mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
            self.hooked = True
        site = 0x400 + (VEC_CR_SPELLS & 0x1F) * 0x10
        past = site + 2 + (0x66F83 - 0x66F2F)
        self.mu.mem_write(CALLER * 16 + site, bytes((0xCD, VEC_CR_SPELLS, 0x90)))
        self.mu.mem_write(CALLER * 16 + past, b"\x90")
        # the grants' caller (SS:[BP+2], [BP+4]): DONE's 66556h, or START GAME's for the game's own
        # party (65480h+6FBh), which keeps the game's spells; a far way back into DONE
        done = (site + 2 - (0x66F2F - 0x66556)) & 0xFFFF
        for level, picks, back in ((0, None, (done, CALLER)), (1, (2, 2), (done, CALLER)),
                                   (2, (2, 2, 2, 2), (done, CALLER)), (3, (2, 2, 2, 2, 4, 4), (done, CALLER)),
                                   (4, None, (done, CALLER)), (1, None, (0x6FB, CALLER)),
                                   (3, None, (0x6FB, CALLER)), (3, None, (done, CALLER + 1))):
            with self.subTest(level=level, back=back):
                self.mu.mem_write(SS * 16 + BP + 2, struct.pack("<HH", *back))
                self.mu.mem_write(self.DS * 16 + 0xF000, bytes(0x12))
                self.mu.mem_write((self.DS - 0xB56) * 16 + KNOWN_3, bytes(0x8A))
                self.mu.mem_write(SS * 16 + BP - 2, struct.pack("<H", level))
                for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7FC, ebp=BP, eflags=IF | 2, esi=3,
                                        eax=0x1234, ecx=0x5678).items():
                    self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                end = past if picks else site + 3
                self.mu.emu_start(CALLER * 16 + site, CALLER * 16 + end, count=5000000)
                self.assertEqual((self.mu.reg_read(r.UC_X86_REG_IP), self.mu.reg_read(r.UC_X86_REG_SP)), (end, 0x7FC))
                count, = struct.unpack("<H", self.mu.mem_read(self.DS * 16 + 0xF000, 2))
                self.assertEqual(count, len(picks) if picks else 0)
                if picks:
                    self.assertEqual(bytes(self.mu.mem_read(self.DS * 16 + 0xF002, len(picks))), bytes(picks))
                    self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_AX, r.UC_X86_REG_CX, r.UC_X86_REG_SI,
                                                                    r.UC_X86_REG_BP)], [level, 0x5678, 3, BP])
                else:
                    self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), level)

    def test_cr_spells_exit(self):
        """EXIT on CHOOSE A SPELL (the window left with no spell learnt): the picks are over, and the
        ones left are the game's own starting spells not yet known (PICK_FILL): 1st level Grease (7),
        Magic Missile (8), Shield (0Bh), Wall of Fog (9); 2nd level Fog Cloud (0Fh), Mirror Image (16h)."""
        from dsloader.gamepatch import VEC_CR_SPELLS, VEC_PICK_LEVEL
        at = install_at(self.image, VEC_PICK_LEVEL)
        self.mu.mem_write(VEC_PICK_LEVEL * 4, struct.pack("<HH", struct.unpack_from("<H", self.image, at + 4)[0], TSR))
        self.rules(0)
        self.mu.mem_write((self.DS + 0x430A - 0x4356) * 16 + 0x5C, bytes.fromhex(PICK_STUB % VEC_PICK_LEVEL))
        at = install_at(self.image, VEC_CR_SPELLS)
        self.mu.mem_write(VEC_CR_SPELLS * 4, struct.pack("<HH", struct.unpack_from("<H", self.image, at + 4)[0], TSR))
        if not getattr(self, "hooked", False):
            self.mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
            self.hooked = True
        site = 0x480
        past = site + 2 + (0x66F83 - 0x66F2F)
        self.mu.mem_write(CALLER * 16 + site, bytes((0xCD, VEC_CR_SPELLS, 0x90)))
        self.mu.mem_write(CALLER * 16 + past, b"\x90")
        self.mu.mem_write(SS * 16 + BP + 2, struct.pack("<HH", (site + 2 - (0x66F2F - 0x66556)) & 0xFFFF, CALLER))
        known = (self.DS - 0xB56) * 16 + KNOWN_3
        for level, before, want in ((1, (), (7, 8)), (3, (), (7, 8, 9, 0x0B, 0x0F, 0x16)),
                                    (1, (7,), (7, 8, 0x0B)), (2, (8, 9), (7, 8, 9, 0x0B))):
            with self.subTest(level=level, before=before):
                self.mu.mem_write(self.DS * 16 + 0xF000, bytes(0x12))
                self.mu.mem_write(self.DS * 16 + 0xF010, b"\x01")
                self.mu.mem_write(known, bytes(0x8A))
                for spell in before:
                    self.mu.mem_write(known + spell, b"\x01")
                self.mu.mem_write(SS * 16 + BP - 2, struct.pack("<H", level))
                for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7FC, ebp=BP, eflags=IF | 2, esi=3,
                                        eax=0x1234, ecx=0x5678).items():
                    self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                self.mu.emu_start(CALLER * 16 + site, CALLER * 16 + past, count=50000)
                self.assertEqual((self.mu.reg_read(r.UC_X86_REG_IP), self.mu.reg_read(r.UC_X86_REG_SP)), (past, 0x7FC))
                got = bytes(self.mu.mem_read(known, 0x8A))
                self.assertEqual(tuple(i for i, b in enumerate(got) if b & 0x0F), want)
                self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_CX, r.UC_X86_REG_SI)], [0x5678, 3])

    def test_dual_kit_banned(self):
        """DK_BANNED: a kit for a human's new class (first on its sheet) barred by its other classes
        or their kits, asleep too (kits.dual_kit_banned)."""
        from dsloader import kitpages, kits
        self.rules(game.RULE_KITS)
        import re
        at = re.search(rb"\x66\x60\x3c" + bytes((kits.HEALER,)) + rb"\x75", self.image).start()
        cases = [((11, 9), (1, 4), 0b01), ((11, 9), (1, 4), 0b10), ((10, 9), (1, 4), 0b11), ((1, 10), (1, 4), 0b10),
                 ((17, 10), (1, 4), 0b10), ((17, 12, 11), (1, 3, 4), 0b0100), ((12, 17), (1, 4), 0b11),
                 ((5, 10), (1, 4), 0b11), ((13, 1), (1, 4), 0), ((9, 17, 2), (1, 2, 3), 0b0011),
                 ((4, 10), (1, 4), 0b10), ((4, 9), (1, 4), 0),  # (a water cleric's new kit: the Healer's allowed)
                 ((4, 15), (1, 4), 0), ((4, 16), (1, 4), 0), ((4, 6), (1, 4), 0)]  # (from a fire ranger: no Healer)
        for classes, levels, kit in cases:
            sheet = self.dual_sheet(classes, levels, kit, member=0)
            others = [c for c in classes[1:]]
            kids = [k for k, place, _ in kitpages.kits_of(sheet) if place]
            for kid in sorted(kitpages.KIT_IDS.values()):
                with self.subTest(classes=classes, kit=kit, kid=kid):
                    self.mu.mem_write(TSR * 16 + 0xFFF0, b"\x90")
                    mu = self.mu
                    mu.mem_write(SS * 16 + 0x7FC, struct.pack("<H", 0xFFF0))
                    for name, value in dict(cs=TSR, ds=self.DS, ss=SS, esp=0x7FC, es=self.SHEET, ebx=0, eax=kid,
                                            eflags=2).items():
                        mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                    mu.emu_start(TSR * 16 + at, TSR * 16 + 0xFFF0)
                    self.assertEqual(bool(mu.reg_read(r.UC_X86_REG_EFLAGS) & 1),
                                     kits.dual_kit_banned(kid, others, kids, classes[0]))
                    self.assertEqual(mu.reg_read(r.UC_X86_REG_AX), kid)
        self.assertTrue(kits.dual_kit_banned(kits.SHINOBI, [11], [], 17))
        self.assertTrue(kits.dual_kit_banned(kits.STALKER, [17], [], 13))  # (a thief turned ranger: no Stalker)
        self.assertFalse(kits.dual_kit_banned(kits.SEEKER, [17], [], 13))
        self.assertTrue(kits.dual_kit_banned(kits.HEALER, [10], [kits.TWIN_BLADE], 4))
        self.assertFalse(kits.dual_kit_banned(kits.HEALER, [10], [kits.CHAMPION], 4))
        self.assertTrue(kits.dual_kit_banned(kits.HEALER, [10], [kits.CHAMPION], 3))  # (a fire cleric: no Healer)
        self.assertTrue(kits.dual_kit_banned(kits.GROVE_WARDEN, [9], [kits.RAVAGER], 5))  # (either way round)
        self.assertTrue(kits.dual_kit_banned(kits.RAVAGER, [5], [kits.GROVE_WARDEN], 9))
        self.assertTrue(kits.dual_kit_banned(kits.GROVE_WARDEN, [10], [], 5))  # (a gladiator turned druid)
        self.assertTrue(kits.dual_banned(kits.GROVE_WARDEN, 10))
        self.assertTrue(kits.dual_kit_banned(kits.MIND_WARRIOR, [1], [kits.CRUSADER], 12))
        self.assertTrue(kits.dual_kit_banned(kits.SWASHBUCKLER, [11], [kits.BATTLE_MAGE], 17))
        self.assertFalse(kits.dual_kit_banned(kits.ASSASSIN, [11], [kits.BATTLE_MAGE], 17))

    def test_dual_kit(self):
        """PROBE_DUAL_KIT: the new class's kit on the game's three-choice menu (4D0:25h, through its
        stub at DS less 1A2h): "KIT: NONE", the class's three kits, a barred one blank; the row
        clicked goes in the kit byte's bits for the new class; an Elementalist's second sphere on
        the menu again. One kit a character: one with a kit already is asked none. Then the
        compare, its flags back."""
        from dsloader import kitpages, kits
        from dsloader.gamepatch import VEC_DUAL_KIT
        stub = (self.DS + 0x41B4 - 0x4356) * 16 + 0x25
        record = self.DS * 16 + 0xF000

        def run(new_class, rows):
            # the menu: its stack's args copied to DS:F010 + 40h a call, AX the next of ROWS
            self.mu.mem_write(record, struct.pack("<H", 0) + bytes(14))
            code = bytes.fromhex("5657511e07" "8b360" "0f0" "c1e606" "81c610f0".replace(" ", ""))
            code = bytes.fromhex(
                "56575106" "1e07"                   # push si/di/cx/es; push ds; pop es
                "8b3e00f0" "c1e706" "81c710f0"      # mov di,[F000h]; shl di,6; add di,F010h
                "89e6" "83c60c"                     # mov si,sp; add si,0Ch (past 4 pushes and the far return)
                "b91600" "36" "f3a4"                # mov cx,22; ss rep movsb... (ss: on the source)
                "8b3e00f0" "d1e7" "8b85f0f0"        # mov di,[F000h]; shl di,1; mov ax,[di+F0F0h]
                "ff0600f0" "07595f5e" "cb")         # inc word [F000h]; pop es/cx/di/si; retf
            self.mu.mem_write(stub, code)
            self.mu.mem_write(self.DS * 16 + 0xF0F0, b"".join(struct.pack("<H", x) for x in rows))
            self.mu.mem_write(SS * 16 + BP + 8, struct.pack("<H", new_class))
            self.run_vector(VEC_DUAL_KIT, 4, esi=3, eax=0x1234)
            calls, = struct.unpack("<H", self.mu.mem_read(record, 2))
            menus = []
            for n in range(calls):
                x, y, t_off, t_seg, flag, *opts = struct.unpack("<HHHHH6H", self.mu.mem_read(record + 0x10 + n * 0x40, 22))
                text = lambda off, seg: bytes(self.mu.mem_read(seg * 16 + off, 20)).split(b"\0")[0].decode()
                menus.append([text(t_off, t_seg)] + [text(opts[i], opts[i + 1]) for i in (0, 2, 4)])
            zf = bool(self.mu.reg_read(r.UC_X86_REG_EFLAGS) & 0x40)
            self.assertEqual(zf, new_class == 12)
            self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 0x1234)
            return menus, bytes(self.mu.mem_read(self.SHEET * 16 + 3 * 0x47, game.SHEET_SIZE))

        self.rules(game.RULE_KITS)
        # a fighter 5 with no kit becomes a preserver: Scholar taken; Battle Mage barred (a warrior THAC0)
        self.dual_sheet((11, 9), (1, 5), 0)
        menus, sheet = run(11, [1])
        self.assertEqual(menus, [["KIT: NONE", "SCHOLAR", "", "ARCANIST"]])
        self.assertEqual(kitpages.kits_of(sheet), [(kits.SCHOLAR, 0, True)])
        # the barred row clicked, or the title: none
        for row in (2, 0, 4):
            self.dual_sheet((11, 9), (1, 5), 0)
            _, sheet = run(11, [row])
            self.assertEqual(sheet[kitpages.KIT_BYTE], 0)
        # one kit a character: a Myrmidon fighter becomes a preserver: no menu, its kit as it was
        self.dual_sheet((11, 9), (1, 5), 1)
        menus, sheet = run(11, [1])
        self.assertEqual((menus, sheet[kitpages.KIT_BYTE]), ([], 1))
        # ... and a kit for the second class of three: none for the third
        self.dual_sheet((12, 11, 9), (1, 6, 5), 0b0100)
        menus, sheet = run(12, [1])
        self.assertEqual((menus, sheet[kitpages.KIT_BYTE]), ([], 0b0100))
        # a gladiator with no kit becomes a fire cleric: Healer and Crusader barred; an Elementalist picks water
        self.dual_sheet((3, 10), (1, 5), 0)
        menus, sheet = run(3, [1, 3])
        self.assertEqual(menus, [["KIT: NONE", "ELEMENTALIST", "", ""],
                                 ["SPHERE 2: NONE", "AIR", "EARTH", "WATER"]])
        self.assertEqual(kitpages.kits_of(sheet), [(kits.ELEMENTALIST, 0, True)])
        self.assertEqual(kits.second_sphere(kits.ELEMENTALIST, sheet), 3)
        # twice changed with no kit: the third class's bits above the others' places
        self.dual_sheet((12, 11, 9), (1, 6, 5), 0)
        menus, sheet = run(12, [1])
        self.assertEqual(menus, [["KIT: NONE", "MIND BENDER", "", "KINETICIST"]])  # (the Mind Warrior: a fighter's)
        self.assertEqual(sheet[kitpages.KIT_BYTE], 0b010000)
        # no kit chosen (KIT_OPEN), or the game's own party's feature alone (OWN_BIT): asked, as no kit
        for byte, after in ((kits.KIT_OPEN, 0b0100), (kits.OWN_BIT, kits.OWN_BIT | 0b0100)):  # (the new class's bits)
            with self.subTest(byte=byte):
                self.dual_sheet((11, 9), (1, 5), byte)
                menus, sheet = run(11, [1])
                self.assertEqual(menus, [["KIT: NONE", "SCHOLAR", "", "ARCANIST"]])
                self.assertEqual(sheet[kitpages.KIT_BYTE], after)
        # without the rule: no menu
        self.rules(0)
        self.dual_sheet((11, 9), (1, 5), 0)
        menus, sheet = run(11, [1])
        self.assertEqual((menus, sheet[kitpages.KIT_BYTE]), ([], 0))

    def test_dual_spells(self):
        """PROBE_DUAL_SPELLS: a new preserver picks two spells on CHOOSE A SPELL (620:5Ch, through
        its stub at DS less 4Ch), the spell levels on offer up to 1st meanwhile (PICK_CAP, as
        PROBE_PICK_LEVEL gives them), as it was after."""
        from dsloader.gamepatch import VEC_DUAL_SPELLS, VEC_PICK_LEVEL
        at = install_at(self.image, VEC_PICK_LEVEL)
        self.mu.mem_write(VEC_PICK_LEVEL * 4, struct.pack("<HH", struct.unpack_from("<H", self.image, at + 4)[0], TSR))
        self.rules(0)
        self.chooser(11, 0, 9, member=3)
        stub = (self.DS + 0x430A - 0x4356) * 16 + 0x5C
        # the stub as the window: count the call, and the preserver level 9's spell levels then
        self.mu.mem_write(stub, bytes.fromhex(PICK_STUB % VEC_PICK_LEVEL))
        self.mu.mem_write(self.DS * 16 + 0xF000, bytes(0x12))
        self.mu.mem_write((self.DS - 0xB56) * 16 + KNOWN_3, bytes(0x8A))
        self.run_vector(VEC_DUAL_SPELLS, 22, esi=3, eax=0x1234, ecx=0x5678)
        count, = struct.unpack("<H", self.mu.mem_read(self.DS * 16 + 0xF000, 2))
        self.assertEqual(count, 2)
        self.assertEqual(bytes(self.mu.mem_read(self.DS * 16 + 0xF002, 2)), bytes((2, 2)))  # (up to 1st: AL 1, + 1)
        self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_AX, r.UC_X86_REG_CX, r.UC_X86_REG_SI)],
                         [0x1234, 0x5678, 3])
        self.run_vector(VEC_PICK_LEVEL, 2, eax=9)
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AL), 10)  # (no cap after)

    def test_sound_bytes(self):
        """PROBE_SOUND_42 / PROBE_SOUND_44: the sheet's (ES:BX) sound numbers at 42h and 44h, read
        a byte only, the kit (43h) and the second sphere (45h) above them left out."""
        from dsloader.gamepatch import VEC_SOUND_42, VEC_SOUND_44
        sheet = 0x6666 * 16 + 0x2222
        self.mu.mem_write(sheet + 0x42, bytes((0x17, 0x05, 0x00, 0x03)))
        self.run_vector(VEC_SOUND_42, 4, ebx=0x2222, es=0x6666, edx=0xFFFF, eax=0x1111)
        self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_DX, r.UC_X86_REG_AX)], [0x17, 0x1111])
        self.run_vector(VEC_SOUND_44, 4, ebx=0x2222, es=0x6666, edx=0x3333, eax=0xFFFF)
        self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_AX, r.UC_X86_REG_DX)], [0, 0x3333])

    def test_pick_list(self):
        """PROBE_PICK_LIST: DI the list's length (AX), for a Shinobi its own spells of the page's
        spell level it doesn't know, put in the list (kits.pick_list)."""
        from dsloader import kits
        from dsloader.gamepatch import VEC_PICK_LIST
        seg, who = 0x8700, 2
        site = 0x400 + (VEC_PICK_LIST & 0x1F) * 0x10
        self.mu.mem_write(CALLER * 16 + site + 2 + (0x8562E - 0x85641), struct.pack("<H", seg))
        self.mu.mem_write(seg * 16 + 0x25B, struct.pack("<H", who))
        known_at = (self.DS - (0x4356 - 0x3800)) * 16 + 0x168 + who * 0x8A
        known = {2, 17, 29}
        self.mu.mem_write(known_at, bytes(1 if n in known else 0 for n in range(0x8A)))
        for rules in (game.RULE_KITS, 0):
            self.rules(rules)
            for cls, kit in self.SHINOBI_CASES:
                kid = self.kit_of(cls, kit, rules)
                for most in (1, 2, 3):
                    with self.subTest(rules=rules, cls=cls, kit=kit, most=most):
                        self.picker_sheet(cls, kit, 10)
                        self.mu.mem_write(self.DS * 16 + 0x4AEC, bytes((most,)))
                        self.mu.mem_write(seg * 16 + 7, struct.pack("<3H", 40, 41, 42))
                        self.run_vector(VEC_PICK_LIST, 2, eax=3, ebx=0x2222, ecx=0x3333, esi=0x4444, es=0x6666)
                        want = kits.pick_list(kid, known.__contains__, most, new_spells=False)
                        if want is None:
                            want = [40, 41, 42]
                        di = self.mu.reg_read(r.UC_X86_REG_DI)
                        self.assertEqual(list(struct.unpack("<%dH" % di, self.mu.mem_read(seg * 16 + 7, 2 * di))), want)
                        self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_AX, r.UC_X86_REG_BX, r.UC_X86_REG_CX,
                                                                        r.UC_X86_REG_SI, r.UC_X86_REG_ES, r.UC_X86_REG_DS)],
                                         [3, 0x2222, 0x3333, 0x4444, 0x6666, self.DS])
        self.assertEqual(kits.pick_list(kits.SHINOBI, known.__contains__, 2),
                         [19, 12, 13, 15])
        self.assertEqual(kits.pick_list(kits.SHINOBI, known.__contains__, 1, new_spells=False),
                         [6, 9, 4, 11])

    def test_pick_list_fogbolt(self):
        """PROBE_PICK_LIST with the new spells on: a Shinobi is offered Fogbolt (198) until its sheet's
        bit says it knows it (NS_KNOWS: +45h, 40h), as the game's own spells by their bytes."""
        from dsloader import kits
        from dsloader.gamepatch import VEC_PICK_LIST
        seg, who = 0x8700, 7  # (thing 7: creature 6, self.creature's)
        site = 0x400 + (VEC_PICK_LIST & 0x1F) * 0x10
        self.mu.mem_write(CALLER * 16 + site + 2 + (0x8562E - 0x85641), struct.pack("<H", seg))
        self.mu.mem_write(seg * 16 + 0x25B, struct.pack("<H", who))
        known_at = (self.DS - (0x4356 - 0x3800)) * 16 + 0x168 + who * 0x8A
        known = {2, 17, 29}
        self.mu.mem_write(known_at, bytes(1 if n in known else 0 for n in range(0x8A)))
        self.rules(game.RULE_KITS | game.RULE_NEW_SPELLS)
        for knows in (False, True):
            with self.subTest(knows=knows):
                self.creature(17, 3, index=6, level=10)
                self.mu.mem_write(self.SHEET * 16 + 6 * 0x47 + 0x45, bytes((0x40 if knows else 0,)))
                self.picker_sheet(17, 3, 10)
                self.mu.mem_write(self.DS * 16 + 0x4AEC, bytes((1,)))
                self.run_vector(VEC_PICK_LIST, 2, eax=3, ebx=0x2222, ecx=0x3333, esi=0x4444, es=0x6666)
                di = self.mu.reg_read(r.UC_X86_REG_DI)
                got = list(struct.unpack("<%dH" % di, self.mu.mem_read(seg * 16 + 7, 2 * di)))
                self.assertEqual(got, kits.pick_list(kits.SHINOBI, (known | ({198} if knows else set())).__contains__, 1))
                self.assertEqual(198 in got, not knows)

    def test_ranger_level(self):
        """PROBE_RANGER_LEVEL: AL the class's level (ES:BX the sheet + the class's place), a ranger's
        7 less (the rule always on: its bit clear too), a Seeker's 5 and a Justifier's 9
        (kits.spell_class_level)."""
        from dsloader import kits
        from dsloader.gamepatch import VEC_RANGER_LEVEL
        for rules in (game.RULE_KITS | game.RULE_RANGER_CAST, game.RULE_KITS, game.RULE_RANGER_CAST, 0):
            self.rules(rules)
            for cls, kit in ((13, 0), (14, 1), (13, 3), (16, 2), (1, 0), (11, 3), (17, 3)):
                kid = self.kit_of(cls, kit, rules)
                for level in (1, 7, 8, 9, 12):
                    with self.subTest(rules=rules, cls=cls, kit=kit, level=level):
                        self.creature(cls, kit, level=level)
                        self.mu.mem_write(SS * 16 + BP + 6, struct.pack("<H", 7))
                        self.run_vector(VEC_RANGER_LEVEL, 4, eax=0x1100, ebx=5 * 0x47, ecx=0x3333, es=self.SHEET)
                        want = kits.spell_class_level(kid, cls, level, True)
                        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 0x1100 | want)
                        self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_BX, r.UC_X86_REG_CX,
                                                                        r.UC_X86_REG_ES)], [5 * 0x47, 0x3333, self.SHEET])
        self.assertEqual([kits.spell_class_level(0, 13, 9, True), kits.spell_class_level(0, 13, 9, False),
                          kits.spell_class_level(kits.SEEKER, 13, 9, False), kits.spell_class_level(0, 1, 6, True),
                          kits.spell_class_level(kits.JUSTIFIER, 13, 7, True)], [2, 9, 4, 6, 0])

    def test_hit_die(self):
        """PROBE_HIT_DIE: AL the group's die (ES:BX), a Battle Mage's a d6 and an Arcanist's a d3 (kits.hit_die; [BP-4] the sheet)."""
        from dsloader import kits
        from dsloader.gamepatch import VEC_HIT_DIE
        group = 0x8800
        for rules in (game.RULE_KITS, 0):
            self.rules(rules)
            for cls, kit in ((11, 2), (11, 1), (11, 3), (12, 2), (12, 1), (9, 2), (17, 2)):
                kid = self.kit_of(cls, kit, rules)
                self.creature(cls, kit, index=5)
                for die in (4, 6, 10):
                    with self.subTest(rules=rules, cls=cls, kit=kit, die=die):
                        self.mu.mem_write(group * 16, bytes((die,)))
                        self.mu.mem_write(SS * 16 + BP - 4, struct.pack("<HH", 5 * 0x47, self.SHEET))
                        self.run_vector(VEC_HIT_DIE, 5, eax=0x1100, ebx=0, ecx=0x3333, es=group)
                        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 0x1100 | kits.hit_die(kid, die))
                        self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_BX, r.UC_X86_REG_CX,
                                                                        r.UC_X86_REG_ES)], [0, 0x3333, group])
        self.assertEqual([kits.hit_die(kits.BATTLE_MAGE, 4), kits.hit_die(kits.MIND_WARRIOR, 6),
                          kits.hit_die(kits.ARCANIST, 4), kits.hit_die(kits.SCHOLAR, 4)], [6, 6, 3, 4])

    def made(self, cls, kit, seen=True):
        """The sheet being made of creation class CLS (1-8) with kit KIT, PROBE_WP_CLASS having seen
        its classes (SEEN) or another's."""
        from dsloader import kitpages
        from dsloader.gamepatch import VEC_WP_CLASS
        mu = self.mu
        mu.mem_write(self.DS * 16 + 0xEA2, bytes(8))  # (no panel window up)
        sheet = bytearray(game.SHEET_SIZE)
        sheet[0x21] = cls if seen else cls % 8 + 1
        mu.mem_write(self.CREATION * 16, bytes(sheet))
        if not getattr(self, "hooked", False):
            mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
            self.hooked = True
        at = install_at(self.image, VEC_WP_CLASS)
        mu.mem_write(VEC_WP_CLASS * 4, struct.pack("<HH", struct.unpack_from("<H", self.image, at + 4)[0], TSR))
        site = 0x600  # (a site of its own: run_vector's for VEC_CR_DIE shares the low bits)
        mu.mem_write(CALLER * 16 + site, bytes((0xCD, VEC_WP_CLASS, 0x90)))
        for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7FC, ebp=BP, eflags=IF | 2).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(CALLER * 16 + site, CALLER * 16 + site + 3, count=20000)
        sheet[0x21], sheet[kitpages.KIT_BYTE] = cls, kit
        mu.mem_write(self.CREATION * 16, bytes(sheet))

    def test_cr_die(self):
        """PROBE_CR_DIE: AL the class's die at creation (ES:BX+14Ah), the kit's (kits.hit_die) for
        the sheet being made; a kit left from other classes (a class just clicked) taken away from it
        (none chosen: KIT_OPEN) and from the party's sheet (none; [348h:25Bh] its number, the segment read from the overlay's code
        past the INT), the class's die then; and the screen's text colour (DS:326Eh) its own white,
        34h, whatever the screen before left."""
        from dsloader import kits, kitpages
        from dsloader.gamepatch import VEC_CR_DIE
        table, member_seg = 0x8800, 0x8900
        site = 0x400 + (VEC_CR_DIE & 0x1F) * 0x10
        self.mu.mem_write(CALLER * 16 + site + 2 + 0x10, struct.pack("<H", member_seg))
        self.mu.mem_write(member_seg * 16 + 0x25B, struct.pack("<H", 2))
        self.mu.mem_write(self.DS * 16 + 0x1661, struct.pack("<HH", 0, self.SHEET))
        for rules in (game.RULE_KITS, 0):
            self.rules(rules)
            for cls, kit in ((5, 2), (5, 3), (5, 1), (6, 2), (6, 1), (3, 2)):
                for seen in (True, False):
                    for die in (4, 6, 10):
                        with self.subTest(rules=rules, cls=cls, kit=kit, seen=seen, die=die):
                            self.made(cls, kit, seen)
                            self.mu.mem_write(self.SHEET * 16 + 2 * 0x47 + kitpages.KIT_BYTE, bytes((kit,)))
                            self.mu.mem_write(table * 16 + cls + 0x14A, bytes((die,)))
                            self.mu.mem_write(self.DS * 16 + 0x326E, struct.pack("<H", 0x2F))  # (a character screen's yellow)
                            self.run_vector(VEC_CR_DIE, 5, eax=0x1100, ebx=cls, ecx=0x3333, es=table)
                            self.assertEqual(struct.unpack("<H", self.mu.mem_read(self.DS * 16 + 0x326E, 2))[0], 0x34)
                            kid = cls * 4 + kit if rules and seen else 0
                            self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 0x1100 | kits.hit_die(kid, die))
                            self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_BX, r.UC_X86_REG_CX,
                                                                            r.UC_X86_REG_ES)], [cls, 0x3333, table])
                            kept = seen or not rules  # (taken away: none chosen on the sheet being made, KIT_OPEN, as the
                            self.assertEqual([self.mu.mem_read(at * 16 + off + kitpages.KIT_BYTE, 1)[0] for at, off  # screen starts;
                                              in ((self.CREATION, 0), (self.SHEET, 2 * 0x47))],  # the party's none)
                                             [kit if kept else kits.KIT_OPEN, kit if kept else 0])

    def test_cr_psp(self):
        """PROBE_CR_PSP: the creation PSP routine's end ("pop bp / retf"), the sheet being made's
        most PSP (+0Ch) a fifth less for a Mind Warrior (kits.max_psp); the flags as at the INT
        (IF set again: a click on a score once stopped the game here)."""
        from dsloader import kits
        from dsloader.gamepatch import VEC_CR_PSP
        mu = self.mu
        if not getattr(self, "hooked", False):
            mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
            self.hooked = True
        at = install_at(self.image, VEC_CR_PSP)
        mu.mem_write(VEC_CR_PSP * 4, struct.pack("<HH", struct.unpack_from("<H", self.image, at + 4)[0], TSR))
        site, back = 0x500, 0x520
        mu.mem_write(CALLER * 16 + site, bytes((0xCD, VEC_CR_PSP)))
        for rules in (game.RULE_KITS, 0):
            self.rules(rules)
            for cls, kit in ((6, 2), (6, 1), (5, 2)):
                for psp in (0, 9, 10, 52, 125):
                    with self.subTest(rules=rules, cls=cls, kit=kit, psp=psp):
                        self.made(cls, kit)
                        mu.mem_write(self.CREATION * 16 + 0x0C, struct.pack("<H", psp))
                        mu.mem_write(SS * 16 + 0x7F6, struct.pack("<HHH", 0x1234, back, CALLER))
                        for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7F6, ebp=BP, eflags=IF | 2,
                                                eax=0x1111, ebx=0x2222, ecx=0x3333, edx=0x4444).items():
                            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                        mu.emu_start(CALLER * 16 + site, CALLER * 16 + back, count=20000)
                        kid = cls * 4 + kit if rules else 0
                        self.assertEqual(struct.unpack("<H", mu.mem_read(self.CREATION * 16 + 0x0C, 2))[0],
                                         kits.max_psp(kid, psp))
                        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_IP, r.UC_X86_REG_SP, r.UC_X86_REG_BP,
                                                                   r.UC_X86_REG_AX, r.UC_X86_REG_BX, r.UC_X86_REG_CX,
                                                                   r.UC_X86_REG_DX)],
                                         [back, 0x7FC, 0x1234, 0x1111, 0x2222, 0x3333, 0x4444])
                        self.assertTrue(mu.reg_read(r.UC_X86_REG_EFLAGS) & IF)

    PSP_TABLES = 0x8700  # (the overlay's segment for the PSP tables, its "mov dx,seg" 99h before the return)
    PSP_CREATION = 0x8800  # (the creation screen's record, DS:11A0h)

    def psp_scores(self, con, intel, wis, made_wis):
        """The member's (creature 5's) CON, INT and WIS, the creation screen's record's WIS, and the
        game's tables as it has them: a byte a score from 15, 8 to a table, CON, INT (its eighth 0),
        WIS, and the psionicist's WIS a level, then the bytes after them."""
        from dsloader.gamepatch import VEC_MAX_PSP
        site = 0x400 + (VEC_MAX_PSP & 0x1F) * 0x10
        self.mu.mem_write(CALLER * 16 + site + 2 - (0x87491 - 0x873F9), struct.pack("<H", self.PSP_TABLES))
        tables = bytes(range(8)) + bytes(range(7)) + b"\0" + bytes(range(20, 35, 2)) + bytes(range(8)) + bytes((8, 8, 10))
        self.mu.mem_write(self.PSP_TABLES * 16 + 0x11C + 15, tables)
        self.mu.mem_write(SS * 16 + BP - 4, struct.pack("<HH", 5 * 0x3A, self.CREATURES))
        self.mu.mem_write(self.CREATURES * 16 + 5 * 0x3A + 0x24, bytes((con, intel, wis)))
        self.mu.mem_write(self.DS * 16 + 0x11A0, struct.pack("<HH", 0, self.PSP_CREATION))
        self.mu.mem_write(self.PSP_CREATION * 16 + 0x26, bytes((made_wis,)))
        self.mu.mem_write(self.PSP_TABLES * 16 + 0x12C + 183 - 256, struct.pack("b", -100))  # (a stray WIS of 183: signed)
        whole = bytes(14) + tables + bytes(16)  # (from score 1: what the game reads below 15 and past the tables)
        game_term = lambda off, score: struct.unpack("b", whole[off + score - 1:off + score])[0] if score >= 15 else 0
        made = -100 if made_wis == 183 else game_term(16, made_wis)
        game_sum = game_term(0, con) + game_term(8, intel) + (made if wis >= 15 else 0)
        own = lambda score: max(min(score, 25) - 15, 0) if score >= 15 else 0
        own_sum = own(con) + own(intel) + (2 * min(wis, 25) - 10 if wis >= 15 else 0)
        return own_sum - game_sum

    def test_max_psp_scores(self):
        """PROBE_MAX_PSP's PSP_SCORES: the game's CON, INT and WIS bonuses taken off SI and the member's
        own put in: WIS its own (the game read the creation screen's record's), and CON and INT the
        score less 15, WIS twice it less 10, on past 22 (the game's tables ran into each other)."""
        from dsloader.gamepatch import VEC_MAX_PSP
        self.rules(0)
        self.creature(12, 0, index=5)
        for con, intel, wis, made_wis, want in ((10, 10, 10, 18, 0), (16, 16, 16, 16, 0), (16, 16, 16, 22, -12),
                                                (22, 22, 20, 14, 7 + 30), (23, 23, 23, 15, 8 - 0 + 8 - 20 + 36 - 20),
                                                (25, 25, 25, 25, 10 - 2 + 10 - 24 + 40 - 2), (14, 15, 14, 25, 0),
                                                (16, 16, 16, 183, 22 + 100)):
            with self.subTest(con=con, intel=intel, wis=wis, made_wis=made_wis):
                diff = self.psp_scores(con, intel, wis, made_wis)
                self.assertEqual(diff, want)
                self.mu.mem_write(SS * 16 + BP - 8, struct.pack("<HH", 5 * 0x47, self.SHEET))
                self.run_vector(VEC_MAX_PSP, 3, eax=0x1111, esi=200, ecx=0x3333, edx=0x4444, es=0x6666)
                self.assertEqual(self.mu.reg_read(r.UC_X86_REG_SI), 200 + diff)
                self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_AX, r.UC_X86_REG_BX, r.UC_X86_REG_CX,
                                                                r.UC_X86_REG_DX, r.UC_X86_REG_ES)],
                                 [0x1111, 5 * 0x47, 0x3333, 0x4444, self.SHEET])

    def test_max_psp(self):
        """PROBE_MAX_PSP: ES:BX the sheet ([BP-8]), and SI (the most PSP) a fifth less for a Mind
        Warrior (kits.max_psp)."""
        from dsloader import kits
        from dsloader.gamepatch import VEC_MAX_PSP
        for rules in (game.RULE_KITS, 0):
            self.rules(rules)
            for cls, kit in ((12, 2), (12, 1), (12, 0), (9, 2)):
                kid = self.kit_of(cls, kit, rules)
                self.creature(cls, kit, index=5)
                self.psp_scores(10, 10, 10, 18)  # (scores under 15: no bonus to put right)
                for psp in (0, 9, 10, 37, 125):
                    with self.subTest(rules=rules, cls=cls, kit=kit, psp=psp):
                        self.mu.mem_write(SS * 16 + BP - 8, struct.pack("<HH", 5 * 0x47, self.SHEET))
                        self.run_vector(VEC_MAX_PSP, 3, eax=0x1111, esi=psp, ecx=0x3333, edx=0x4444, es=0x6666)
                        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_SI), kits.max_psp(kid, psp))
                        self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_AX, r.UC_X86_REG_BX,
                                                                        r.UC_X86_REG_CX, r.UC_X86_REG_DX,
                                                                        r.UC_X86_REG_ES)],
                                         [0x1111, 5 * 0x47, 0x3333, 0x4444, self.SHEET])
        self.assertEqual([kits.max_psp(kits.MIND_WARRIOR, 37), kits.max_psp(kits.MIND_BENDER, 37)], [30, 37])

    def test_pick_any(self):
        """PROBE_PICK_ANY: [BP-2] and flags as "mov [bp-2],ax / or ax,ax" (the JG after going on for
        a preserver level); for a Shinobi, CHOOSE A SPELL (on PICK_OPEN past the INT, DI 1) while it
        has a spell to learn up to its spell level (kits.pick_list), else AX 0."""
        from dsloader import kits
        from dsloader.gamepatch import VEC_PICK_ANY
        who, site, open_at = 5, 0x700, 0x855CB - 0x85582
        at = install_at(self.image, VEC_PICK_ANY)
        self.mu.mem_write(VEC_PICK_ANY * 4, struct.pack("<HH", struct.unpack_from("<H", self.image, at + 4)[0], TSR))
        if not getattr(self, "hooked", False):
            self.mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
            self.hooked = True
        self.mu.mem_write(CALLER * 16 + site, bytes((0xCD, VEC_PICK_ANY, 0x90, 0x90, 0x90, 0xF4)))
        self.mu.mem_write(CALLER * 16 + site + 2 + open_at, bytes((0xF4,)))
        known_at = (self.DS - (0x4356 - 0x3800)) * 16 + 0x168 + who * 0x8A
        for rules in (game.RULE_KITS, 0):
            self.rules(rules)
            for cls, kit in self.SHINOBI_CASES:
                if cls == 11:  # (a preserver: PICK_INT_ANY's, INT always counting: test_int_pick's)
                    continue
                kid = self.kit_of(cls, kit, rules)
                three = tuple(n for n, lvl in kits.SHINOBI_SPELLS if lvl <= 3)
                for level, known in ((5, ()), (6, ()), (6, (6, 2, 9, 4, 11)), (8, (6, 2, 9, 4, 11)),
                                     (10, tuple(n for n, _ in kits.SHINOBI_SPELLS)), (12, three), (13, three)):
                    for ax in (0, 3):
                        with self.subTest(rules=rules, cls=cls, kit=kit, level=level, known=known, ax=ax):
                            self.creature(cls, kit, index=who, level=level)
                            self.mu.mem_write(known_at, bytes(1 if n in known else 0 for n in range(0x8A)))
                            self.mu.mem_write(SS * 16 + BP - 2, b"\xff\xff")
                            for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7FC, ebp=BP, eflags=IF | 2,
                                                    eax=ax, ebx=0x2222, ecx=0x3333, esi=who, edi=0, es=0x6666).items():
                                self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                            self.mu.emu_start(CALLER * 16 + site, 0, count=5000)
                            ip = self.mu.reg_read(r.UC_X86_REG_IP)
                            opens = kid == kits.SHINOBI and any(
                                kits.pick_list(kid, known.__contains__, page, new_spells=False)
                                for page in range(1, kits.shinobi_pick_level(level) + 1))
                            want_ax = (0 if kid == kits.SHINOBI else ax)
                            self.assertEqual(ip, site + 2 + open_at + 1 if opens else site + 6)
                            self.assertEqual(self.mu.reg_read(r.UC_X86_REG_DI), 1 if opens else 0)
                            if not opens:
                                self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), want_ax)
                                flags = self.mu.reg_read(r.UC_X86_REG_EFLAGS)
                                self.assertEqual((bool(flags & 0x40), bool(flags & 0x800)), (want_ax == 0, False))
                            self.assertEqual(struct.unpack("<H", self.mu.mem_read(SS * 16 + BP - 2, 2))[0], ax)
                            self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_BX, r.UC_X86_REG_CX, r.UC_X86_REG_SI,
                                                                            r.UC_X86_REG_ES, r.UC_X86_REG_SP, r.UC_X86_REG_BP)],
                                             [0x2222, 0x3333, who, 0x6666, 0x7FC, BP])
        self.assertEqual([kits.shinobi_pick_level(n) for n in (5, 6, 7, 8, 9, 10, 11, 12, 13)], [0, 1, 1, 2, 2, 3, 3, 3, 4])

    def test_scroll_learn(self):
        """PROBE_SCROLL_LEARN: AX and ZF as "or ax,ax", but a Shinobi learns no spell not its own
        from a scroll (AX 0, ZF: SHINOBI_READ)."""
        from dsloader import kits
        from dsloader.gamepatch import VEC_SCROLL_LEARN
        seg, who = 0x8700, 5
        site = 0x400 + (VEC_SCROLL_LEARN & 0x1F) * 0x10
        self.mu.mem_write(CALLER * 16 + site + 2 + (0x8B6C2 - 0x8B6D5), struct.pack("<H", seg))
        self.mu.mem_write(seg * 16 + 0x25B, struct.pack("<H", who))
        for rules in (game.RULE_KITS, 0):
            self.rules(rules)
            for cls, kit in self.SHINOBI_CASES:
                kid = self.kit_of(cls, kit, rules)
                self.creature(cls, kit, index=who, level=8)
                for ax in (0, 1):
                    with self.subTest(rules=rules, cls=cls, kit=kit, ax=ax):
                        self.mu.mem_write(SS * 16 + BP - 3, bytes((8,)))  # (Magic Missile: not a Shinobi's)
                        self.run_vector(VEC_SCROLL_LEARN, 2, eax=ax, ebx=0x2222, esi=0x4444, es=0x6666)
                        want = 0 if kid == kits.SHINOBI else ax
                        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), want)
                        self.assertEqual(bool(self.mu.reg_read(r.UC_X86_REG_EFLAGS) & 0x40), not want)
                        self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_BX, r.UC_X86_REG_SI,
                                                                        r.UC_X86_REG_ES)], [0x2222, 0x4444, 0x6666])

    # spell levels as the game's table has them (wizard spells 1-68)
    WIZARD_LEVELS = {s: 1 if s <= 11 else 2 if s <= 24 else 3 if s <= 39 else 4 if s <= 55 else 5 for s in range(1, 69)}

    def int_setup(self, who, intelligence, known, kit=0):
        """Party member WHO a preserver of INT INTELLIGENCE knowing the spells KNOWN (of KIT: 1 a
        Scholar, with the kits on); the game's spell levels; the rule for INT on."""
        self.rules(game.RULE_INT_LEARN | (game.RULE_KITS if kit else 0))
        self.creature(11, kit, index=who, level=5)
        self.mu.mem_write(self.CREATURES * 16 + who * 0x3A + 0x25, bytes((intelligence,)))
        levels = ((self.DS + 0x3FB9 - 0x4356) & 0xFFFF) * 16 + 0x19C
        for spell, level in self.WIZARD_LEVELS.items():
            self.mu.mem_write(levels + spell * 7, bytes((level,)))
        known_at = (self.DS - (0x4356 - 0x3800)) * 16 + 0x168 + who * 0x8A
        self.mu.mem_write(known_at, bytes(1 if n in known else 0 for n in range(0x8A)))
        return known_at

    def said(self, vector, site):
        """INT VECTOR (a message probe) run from SITE: the far pointer it leaves pushed, the text."""
        install = install_at(self.image, vector)
        self.mu.mem_write(vector * 4, struct.pack("<HH", struct.unpack_from("<H", self.image, install + 4)[0], TSR))
        if not getattr(self, "hooked", False):
            self.mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
            self.hooked = True
        self.mu.mem_write(CALLER * 16 + site, bytes((0xCD, vector, 0x90, 0x90, 0xF4)))
        for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=0x7FC, ebp=BP, eflags=IF | 2, eax=0x1111).items():
            self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        self.mu.emu_start(CALLER * 16 + site, CALLER * 16 + site + 4, count=500)
        self.assertEqual((self.mu.reg_read(r.UC_X86_REG_SP), self.mu.reg_read(r.UC_X86_REG_AX)), (0x7F8, 0x1111))
        off, seg = struct.unpack("<HH", self.mu.mem_read(SS * 16 + 0x7F8, 4))
        text = bytes(self.mu.mem_read(seg * 16 + off, 40)).split(b"\0")[0] if seg == TSR else b""
        return seg, off, text

    def test_int_learn(self):
        """PROBE_SCROLL_LEARN with the rule for INT (intlearn.py): a preserver's spell level full
        for its INT refuses the scroll (AX 0; PROBE_LEARN_REFUSED's TOO MANY..., the scroll kept);
        else a d100 against INT's chance, a failure letting the game teach it and use the scroll up,
        then PROBE_LEARN_SAID taking it back with YOU FAIL...; the try told in the header (+272).
        A priest spell the game's own (its messages pushed as they were); the rule's bit clear as on."""
        from dsloader import intlearn
        from dsloader.gamepatch import VEC_SCROLL_LEARN, VEC_LEARN_SAID, VEC_LEARN_REFUSED
        seg, who = 0x8700, 2
        site = 0x400 + (VEC_SCROLL_LEARN & 0x1F) * 0x10
        self.mu.mem_write(CALLER * 16 + site + 2 + (0x8B6C2 - 0x8B6D5), struct.pack("<H", seg))
        self.mu.mem_write(seg * 16 + 0x25B, struct.pack("<H", who))
        hdr = self.hdr
        def learn(spell, ax=1):
            self.mu.mem_write(SS * 16 + BP - 3, bytes((spell,)))
            before = struct.unpack("<H", self.mu.mem_read(hdr + 272, 2))[0]
            self.run_vector(VEC_SCROLL_LEARN, 2, eax=ax, ebx=0x2222, esi=0x4444, es=0x6666, edx=0x5555)
            self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_BX, r.UC_X86_REG_SI, r.UC_X86_REG_ES,
                                                            r.UC_X86_REG_DX)], [0x2222, 0x4444, 0x6666, 0x5555])
            ax = self.mu.reg_read(r.UC_X86_REG_AX)
            self.assertEqual(bool(self.mu.reg_read(r.UC_X86_REG_EFLAGS) & 0x40), not ax)
            seq, *told = struct.unpack("<H6B", self.mu.mem_read(hdr + 272, 8))
            return ax, (told if seq != before else None)
        first = [s for s in range(1, 12)]
        # INT 9: 6 1st-level spells at most, 35%
        known_at = self.int_setup(who, 9, first[:6])
        ax, told = learn(8)
        self.assertEqual((ax, told), (0, [who, 8, 9, 35, 6, intlearn.FULL]))
        self.assertEqual(self.said(VEC_LEARN_REFUSED, 0x680)[2], b"TOO MANY SPELLS OF THAT LEVEL")
        self.assertEqual(self.said(VEC_LEARN_REFUSED, 0x690)[:2], (self.DS, 0x3405))  # (once only)
        ax, told = learn(12)  # (a 2nd-level spell: room)
        self.assertEqual(told[:4], [who, 12, 9, 35])
        results = set()
        for n in range(40):
            self.int_setup(who, 9, first[:5])
            ax, told = learn(8)
            roll, result = told[4], told[5]
            self.assertTrue(1 <= roll <= 100)
            self.assertEqual(result, intlearn.LEARNT if roll <= 35 else intlearn.FAILED)
            self.assertEqual(ax, 1)
            self.mu.mem_write(known_at + 8, b"\1")  # (the game teaches it)
            seg_, off, text = self.said(VEC_LEARN_SAID, 0x6A0 + (n % 2) * 0x10)
            if result == intlearn.FAILED:
                self.assertEqual(text, b"YOU FAIL TO LEARN THE SPELL")
                self.assertEqual(self.mu.mem_read(known_at + 8, 1)[0] & 0x0F, 0)
            else:
                self.assertEqual((seg_, off), (self.DS, 0x33F1))
                self.assertEqual(self.mu.mem_read(known_at + 8, 1)[0], 1)
            results.add(result)
        self.assertEqual(results, {intlearn.LEARNT, intlearn.FAILED})
        # INT 19 and more: no most, 95%; no read roll told (a Shinobi's last one cleared)
        self.int_setup(who, 19, first[:10])
        self.mu.mem_write(hdr + 366, bytes((48, 100)))
        self.assertEqual(learn(11)[1][:4], [who, 11, 19, 95])
        self.assertEqual(list(self.mu.mem_read(hdr + 366, 2)), [0, 0])
        # a Scholar: the rule's chance, as any preserver's (its sure learning went in 2.18); no
        # more than its INT's most
        self.int_setup(who, 9, first[:5], kit=1)
        self.assertEqual(learn(8)[1][:4], [who, 8, 9, 35])
        self.int_setup(who, 9, first[:6], kit=1)
        self.assertEqual(learn(8)[1][5], intlearn.FULL)
        # the rule's bit clear: as on (refused); the game's own: a priest spell, or a spell it knows (AX 0 already)
        self.int_setup(who, 9, first[:6])
        self.rules(0)
        self.assertEqual(learn(8), (0, [who, 8, 9, 35, 6, intlearn.FULL]))
        self.rules(game.RULE_INT_LEARN)
        self.assertEqual(learn(80), (1, None))
        self.assertEqual(learn(8, ax=0), (0, None))
        self.assertEqual([intlearn.chance(i) for i in (3, 9, 12, 18, 19, 24, 25, 30)], [35, 35, 50, 85, 95, 100, 100, 100])
        self.assertEqual([intlearn.most(i) for i in (9, 13, 17, 18, 19)], [6, 9, 14, 18, None])

    def test_shinobi_read(self):
        """SHINOBI_READ: a Shinobi learns only its own spells from a scroll (another refused, AX 0,
        A SHINOBI CAN NOT...; the scroll kept); first a d100 against its chance to read languages
        (+362, the Loader's): above it, the game teaches it and uses the scroll up, and
        PROBE_LEARN_SAID takes it back with YOU CAN NOT READ...; read, the rule for INT's d100 as a
        preserver's (no most a level; the rule's bit clear the same). Told at +272 and +366."""
        from dsloader import intlearn, kits
        from dsloader.gamepatch import VEC_SCROLL_LEARN, VEC_LEARN_SAID, VEC_LEARN_REFUSED
        seg, who = 0x8700, 2
        site = 0x400 + (VEC_SCROLL_LEARN & 0x1F) * 0x10
        self.mu.mem_write(CALLER * 16 + site + 2 + (0x8B6C2 - 0x8B6D5), struct.pack("<H", seg))
        self.mu.mem_write(seg * 16 + 0x25B, struct.pack("<H", who))
        hdr = self.hdr
        known_at = self.int_setup(who, 9, [])
        def learn(spell, read, rules):
            self.rules(rules)
            self.creature(17, 3, index=who, level=8)  # (a thief, its kit the Shinobi)
            self.mu.mem_write(self.CREATURES * 16 + who * 0x3A + 0x25, bytes((9,)))
            self.mu.mem_write(hdr + 362 + who, bytes((read,)))
            self.mu.mem_write(SS * 16 + BP - 3, bytes((spell,)))
            before = struct.unpack("<H", self.mu.mem_read(hdr + 272, 2))[0]
            self.run_vector(VEC_SCROLL_LEARN, 2, eax=1, ebx=0x2222, esi=0x4444, es=0x6666, edx=0x5555)
            self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_BX, r.UC_X86_REG_SI, r.UC_X86_REG_ES,
                                                            r.UC_X86_REG_DX)], [0x2222, 0x4444, 0x6666, 0x5555])
            ax = self.mu.reg_read(r.UC_X86_REG_AX)
            self.assertEqual(bool(self.mu.reg_read(r.UC_X86_REG_EFLAGS) & 0x40), not ax)
            seq, *told = struct.unpack("<H6B", self.mu.mem_read(hdr + 272, 8))
            self.assertEqual(seq, (before + 1) & 0xFFFF)
            return ax, told, list(self.mu.mem_read(hdr + 366, 2))
        both = game.RULE_KITS | game.RULE_INT_LEARN
        self.assertEqual(self.kit_of(17, 3, both), kits.SHINOBI)
        # not its spell: refused, whatever it reads
        ax, told, read = learn(8, 100, both)
        self.assertEqual((ax, told[:2], told[5], read), (0, [who, 8], intlearn.NOT_ITS, [0, 0]))
        self.assertEqual(self.said(VEC_LEARN_REFUSED, 0x680)[2], b"THAT IS NOT A SHINOBI SPELL")
        self.assertEqual(self.said(VEC_LEARN_REFUSED, 0x690)[:2], (self.DS, 0x3405))  # (once only)
        # Shield (9), its own, unread at 0%: taught by the game, then taken back
        ax, told, read = learn(9, 0, both)
        self.assertEqual((ax, told[5], read[1]), (1, intlearn.UNREAD, 0))
        self.assertTrue(1 <= read[0] <= 100)
        self.mu.mem_write(known_at + 9, b"\1")
        self.assertEqual(self.said(VEC_LEARN_SAID, 0x6A0)[2], b"YOU CAN NOT READ THE SCROLL")
        self.assertEqual(self.mu.mem_read(known_at + 9, 1)[0] & 0x0F, 0)
        # read at 100%: INT 9's 35% (the rule's bit clear too)
        for rules in (both, game.RULE_KITS):
            results = set()
            for n in range(30):
                ax, told, read = learn(9, 100, rules)
                self.assertEqual((ax, told[2:4], read[1]), (1, [9, 35], 100))
                self.assertEqual(told[5], intlearn.LEARNT if told[4] <= 35 else intlearn.FAILED)
                results.add(told[5])
            self.assertEqual(results, {intlearn.LEARNT, intlearn.FAILED})
        # read languages 50%: both ways (read, then INT's roll)
        outcomes = set()
        for n in range(40):
            ax, told, read = learn(17, 50, game.RULE_KITS)
            self.assertEqual(told[5] == intlearn.UNREAD, read[0] > 50)
            outcomes.add(told[5])
        self.assertIn(intlearn.UNREAD, outcomes)
        self.assertTrue(outcomes & {intlearn.LEARNT, intlearn.FAILED})

    def test_int_pick(self):
        """CHOOSE A SPELL with the rule for INT: PROBE_PICK_LIST leaves out the spells of a level the
        preserver knows its INT's most of; PROBE_PICK_ANY doesn't open it (AX 0) when no spell is
        left to learn at a level on offer that isn't full."""
        from dsloader.gamepatch import VEC_PICK_LIST, VEC_PICK_ANY
        seg, who = 0x8700, 2
        site = 0x400 + (VEC_PICK_LIST & 0x1F) * 0x10
        self.mu.mem_write(CALLER * 16 + site + 2 + (0x8562E - 0x85641), struct.pack("<H", seg))
        self.mu.mem_write(seg * 16 + 0x25B, struct.pack("<H", who))
        first = list(range(1, 12))
        for rules, known, want in ((game.RULE_INT_LEARN, first[:6], [12, 13]), (game.RULE_INT_LEARN, first[:5], [7, 8, 12, 13]),
                                   (0, first[:6], [12, 13])):  # (the rule's bit clear: as on)
            with self.subTest(rules=rules, known=known):
                self.int_setup(who, 9, known)
                self.rules(rules)
                self.picker_sheet(11, 0, 5)
                self.mu.mem_write(self.DS * 16 + 0x4AEC, bytes((2,)))
                self.mu.mem_write(seg * 16 + 7, struct.pack("<4H", 7, 8, 12, 13))
                self.run_vector(VEC_PICK_LIST, 2, eax=4, ebx=0x2222, ecx=0x3333, esi=0x4444, es=0x6666)
                di = self.mu.reg_read(r.UC_X86_REG_DI)
                self.assertEqual(list(struct.unpack("<%dH" % di, self.mu.mem_read(seg * 16 + 7, 2 * di))), want)
                self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_AX, r.UC_X86_REG_BX, r.UC_X86_REG_CX,
                                                                r.UC_X86_REG_SI, r.UC_X86_REG_ES)],
                                 [4, 0x2222, 0x3333, 0x4444, 0x6666])
        # PROBE_PICK_ANY: preserver level 1 (1st-level spells on offer), INT 9
        at = install_at(self.image, VEC_PICK_ANY)
        self.mu.mem_write(VEC_PICK_ANY * 4, struct.pack("<HH", struct.unpack_from("<H", self.image, at + 4)[0], TSR))
        for rules, known, level, opens in ((game.RULE_INT_LEARN, first[:6], 1, False), (game.RULE_INT_LEARN, first[:5], 1, True),
                                           (game.RULE_INT_LEARN, first[:6], 3, True), (0, first[:6], 1, False)):
            with self.subTest(rules=rules, known=known, level=level):
                self.int_setup(who, 9, known)
                self.rules(rules)
                self.creature(11, 0, index=who, level=level)
                self.mu.mem_write(self.CREATURES * 16 + who * 0x3A + 0x25, bytes((9,)))
                self.run_vector(VEC_PICK_ANY, 5, eax=level, esi=who, ebx=0x2222, edi=0)
                self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), level if opens else 0)
                self.assertEqual(bool(self.mu.reg_read(r.UC_X86_REG_EFLAGS) & 0x40), not opens)

    def test_kit_at(self):
        """KIT_AT: the kit of the class at place DI (kitpages.kit_at), two bits a class in KIT_BYTE."""
        from dsloader import kitpages
        self.rules(game.RULE_KITS)
        cases = [((c, 0, 0), (1, 0, 0), kit, 1) for c in range(1, 18) for kit in (0, 1, 2, 3, 4, 0xFF)]
        cases += [((9, 12, 0), (1, 1, 0), 1, 1), ((9, 11, 0), (4, 3, 0), 0b0110, 1), ((9, 11, 0), (4, 3, 0), 0b0110, 2),
                  ((12, 9, 11), (5, 4, 3), 0b111001, 1), ((12, 9, 11), (5, 4, 3), 0b111001, 1)]
        # two classes at once: the multiclass groups' (kitpages.MULTI), and pairs and races with none
        cases += [(classes, (2, 2, 0), kit, race) for classes, race in (
            ((9, 17, 0), 4), ((17, 9, 0), 2), ((3, 9, 0), 3), ((9, 6, 0), 4), ((14, 2, 0), 4), ((9, 17, 0), 3),
            ((9, 17, 0), 1), ((9, 17, 12), 4), ((9, 11, 0), 4), ((5, 9, 12), 8), ((12, 9, 5), 8), ((5, 9, 0), 8))
            for kit in (0, 1, 2, 3, 0xFF)]
        for classes, levels, kit, race in cases:
            for place in range(3):
                with self.subTest(classes=classes, kit=kit, place=place):
                    sheet = bytearray(game.SHEET_SIZE)
                    sheet[0x18], sheet[kitpages.KIT_BYTE] = race, kit
                    sheet[0x21:0x24], sheet[0x24:0x27] = bytes(classes), bytes(levels)
                    self.mu.mem_write(self.SHEET * 16, bytes(sheet))
                    self.call(rb"\x51\x57\x30\xc9\x2e\xf7\x06..\x01\x00", es=self.SHEET, ebx=0, edi=place)
                    self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AL), kitpages.kit_at(bytes(sheet), place))
                    self.assertEqual(self.mu.reg_read(r.UC_X86_REG_DI), place)

    def test_kit_is(self):
        """KIT_IS and KIT_HAS: whether the sheet has kit AL, awake (kitpages.kit_ids) or at all, its
        class's place in KIT_WHERE (KIT_LEVEL's), AL kept."""
        from dsloader import kitpages
        self.rules(game.RULE_KITS)
        import re
        at = re.search(rb"\x56\xbe\x01\x00\xeb", self.image, re.S).start()  # (KIT_IS; KIT_HAS after it)
        where = struct.unpack_from("<H", self.image, re.search(rb"\x2e\x89\x3e(..)\x38\xc0", self.image, re.S).start() + 3)[0]
        # (a Myrmidon fighter 3, then a Scholar preserver 5 (fighter awake), then a psionicist 4 (fighter
        # awake, the preserver asleep))
        for classes, levels, kit in (((11, 9, 0), (5, 3, 0), 0b0101), ((12, 11, 9), (4, 5, 3), 0b000101),
                                     ((9, 0, 0), (3, 0, 0), 1)):
            sheet = bytearray(game.SHEET_SIZE)
            sheet[0x18], sheet[kitpages.KIT_BYTE] = 1, kit
            sheet[0x21:0x24], sheet[0x24:0x27] = bytes(classes), bytes(levels)
            self.mu.mem_write(self.SHEET * 16, bytes(sheet))
            for kid in sorted(kitpages.KIT_IDS.values()):
                for has, start in ((False, at), (True, at + 6)):
                    with self.subTest(classes=classes, kid=kid, has=has):
                        self.mu.mem_write(TSR * 16 + 0xFFF0, b"\x90")
                        mu = self.mu
                        mu.mem_write(SS * 16 + 0x7FC, struct.pack("<H", 0xFFF0))
                        for name, value in dict(cs=TSR, ds=self.DS, ss=SS, esp=0x7FC, es=self.SHEET, ebx=0,
                                                eax=0x1200 | kid).items():
                            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                        mu.emu_start(TSR * 16 + start, TSR * 16 + 0xFFF0)
                        found = [k for k, _, awake in kitpages.kits_of(bytes(sheet)) if has or awake]
                        self.assertEqual(not mu.reg_read(r.UC_X86_REG_EFLAGS) & 0x40, kid not in found)
                        self.assertEqual(mu.reg_read(r.UC_X86_REG_AX), 0x1200 | kid)
                        if kid in found:
                            place, = struct.unpack("<H", mu.mem_read(TSR * 16 + where, 2))
                            self.assertEqual(place, kitpages.kit_place_of(bytes(sheet), kid))
        self.assertEqual(kitpages.KIT_IDS["Ravager"], 15)
        self.assertEqual(kitpages.KIT_IDS["Shinobi"], 35)


@unittest.skipIf(Uc is None, "unicorn is not installed")
class AdndTablesTests(unittest.TestCase):
    """RULE_HI_TABLES (game.RULE_ADND_TABLES) against tables.py: PROBE_XP (the XP the next level
    needs), PROBE_PRIEST_THAC0 (what a class group takes off 20) and PROBE_ADND_SLOTS (a class's
    slots at a spell level); the rule always on, its bit clear (on False) the same."""
    DS, TABLE, PAIR = 0x9000, 0x8000, 0x700
    RULES, RULES_HI = 170, 270

    def setUp(self):
        self.image = load_image()
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, self.image)
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        self.hdr = TSR * 16 + self.image.find(HDR_SIG)

    def rules(self, on):
        self.mu.mem_write(self.hdr + self.RULES_HI, struct.pack("<H", 8 if on else 0))

    def run_vector(self, vector, code_len, stack=b"", **regs):
        """INT VECTOR and its NOPs (CODE_LEN in all), STACK the words on the stack at the INT."""
        at = install_at(self.image, vector)
        self.assertGreater(at, 0)
        self.mu.mem_write(vector * 4, struct.pack("<HH", struct.unpack_from("<H", self.image, at + 4)[0], TSR))
        site = 0x400 + (vector & 0x1F) * 0x10  # (one for each vector: the emulator keeps code it has seen)
        self.mu.mem_write(CALLER * 16 + site, bytes((0xCD, vector)) + b"\x90" * (code_len - 2))
        sp = 0x7FC - len(stack)
        self.mu.mem_write(SS * 16 + sp, stack)
        for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=sp, ebp=BP, eflags=IF | 2, **regs).items():
            self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        self.mu.emu_start(CALLER * 16 + site, CALLER * 16 + site + code_len, count=20000)
        self.assertEqual((self.mu.reg_read(r.UC_X86_REG_IP), self.mu.reg_read(r.UC_X86_REG_SP)),
                         (site + code_len, sp))

    def test_xp(self):
        """PROBE_XP: AD&D's (the table's word x 100 gone with the switch), the bit clear or set."""
        from dsloader import tables
        from dsloader.gamepatch import VEC_XP
        for on in (False, True):
            self.rules(on)
            for row, name in enumerate(tables.ROWS, 1):
                for level in (0, 1, 2, 5, 9, 10):
                    with self.subTest(on=on, row=name, level=level):
                        bx = row * 40 + level * 2
                        self.mu.mem_write(self.TABLE * 16 + bx + 0x27C, struct.pack("<H", 123))
                        self.run_vector(VEC_XP, 4, eax=0xDEAD0000 | 123, ebx=bx, ecx=0x3333, edx=0x4444,
                                        esi=0x5555, es=self.TABLE)
                        want = tables.xp_needed(name, level)
                        self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_EAX, r.UC_X86_REG_BX,
                                                                        r.UC_X86_REG_CX, r.UC_X86_REG_DX,
                                                                        r.UC_X86_REG_SI)],
                                         [want, bx, 0x3333, 0x4444, 0x5555])

    def test_priest_thac0(self):
        """PROBE_PRIEST_THAC0: [BP-2] the AX given, but a priest's (CX 0, its level at [BP-0Ah])
        AD&D's: 2 for every 3 levels (the bit clear or set)."""
        from dsloader import tables
        from dsloader.gamepatch import VEC_PRIEST_THAC0
        for on in (False, True):
            self.rules(on)
            for group in range(4):
                for level in range(1, 11):
                    with self.subTest(on=on, group=group, level=level):
                        self.mu.mem_write(SS * 16 + BP - 0x0A + group * 2, bytes((level, 0)))
                        self.run_vector(VEC_PRIEST_THAC0, 3, eax=77, ebx=0x2222, ecx=group, edx=0x4444,
                                        esi=0x5555)
                        got, = struct.unpack("<H", self.mu.mem_read(SS * 16 + BP - 2, 2))
                        want = 20 - tables.priest_thac0(level) if group == 0 else 77
                        self.assertEqual(got, want)
                        self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_BX, r.UC_X86_REG_CX,
                                                                        r.UC_X86_REG_DX, r.UC_X86_REG_SI)],
                                         [0x2222, group, 0x4444, 0x5555])

    # the game's routine, a stand-in: AX = the level x 100 + WIS + the spell level x 1000, BX and CX spoilt
    STUB = bytes.fromhex("55" "89e5" "8b5e08" "368a07" "b400" "6bc064" "360fb64f01" "01c8"
                         "8b4e0a" "69c9e803" "01c8" "bbffff" "b9ffff" "5d" "cb")

    def test_slots(self):
        """PROBE_ADND_SLOTS: the routine's count; for a cleric, druid or preserver (the bit clear or set),
        AD&D's for the level and the routine's for WIS alone (asked with the level 0, then the
        level put back)."""
        from dsloader import tables
        from dsloader.gamepatch import VEC_ADND_SLOTS
        self.mu.mem_write(CALLER * 16 + 0x400 + (VEC_ADND_SLOTS & 0x1F) * 0x10 + 2 + 0x5E4C2 - 0x5E242, self.STUB)
        for on in (False, True):
            self.rules(on)
            for cls in (1, 4, 5, 8, 11, 13, 9):
                for level in (1, 3, 9, 10):
                    for spell in range(1, 6):
                        with self.subTest(on=on, cls=cls, level=level, spell=spell):
                            self.mu.mem_write(SS * 16 + self.PAIR, bytes((level, 17)))
                            stack = struct.pack("<HHH", cls, self.PAIR, spell)
                            self.run_vector(VEC_ADND_SLOTS, 5, stack=stack, eax=0x1111, ebx=0x2222,
                                            ecx=0x3333, esi=0x5555, edi=0x6666)
                            ours = tables.slots(cls, level, spell)
                            want = ours + 17 + spell * 1000 if ours is not None else level * 100 + 17 + spell * 1000
                            self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), want)
                            self.assertEqual(bytes(self.mu.mem_read(SS * 16 + self.PAIR, 2)), bytes((level, 17)))
                            self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_BX, r.UC_X86_REG_CX,
                                                                            r.UC_X86_REG_SI, r.UC_X86_REG_DI,
                                                                            r.UC_X86_REG_BP)],
                                             [0x2222, 0x3333, 0x5555, 0x6666, BP])


@unittest.skipIf(Uc is None, "unicorn is not installed")
class ChaPriceTests(AdndTablesTests):
    """RULE_HI_CHA_PRICES (game.RULE_CHA_PRICES) against prices.py: PROBE_PRICE (CX the price a
    shop asks, ES:BX+6 the item's) and PROBE_PRICE_EAX (EAX, unsigned: a price over 32,767 isn't below 0, #1511),
    by the leader's CHA (the party member at DS:4979h, its creature record's +27h)."""
    test_xp = test_priest_thac0 = test_slots = None  # (AdndTablesTests' own)
    ITEM, CREATURES = 0x8000, 0x8100

    def setUp(self):
        super().setUp()
        self.mu.mem_write(self.DS * 16 + 0x1665, struct.pack("<HH", 0, self.CREATURES))

    def leader(self, member, cha, on=True):
        self.mu.mem_write(self.hdr + self.RULES_HI, struct.pack("<H", 16 if on else 0))
        self.mu.mem_write(self.DS * 16 + 0x4979, struct.pack("<H", member))
        self.mu.mem_write(self.CREATURES * 16 + member * 0x3A + 0x27, bytes((cha,)))

    def test_prices(self):
        from dsloader import prices
        from dsloader.gamepatch import VEC_PRICE, VEC_PRICE_EAX
        for on in (False, True):
            for member, cha in ((0, 15), (1, 16), (2, 18), (3, 19), (0, 20), (2, 25), (5, 25)):
                for value in (0, 1, 3, 10, 1000, 9999, 30000, 32767, 32768, 41600, 63600):
                    with self.subTest(on=on, member=member, cha=cha, value=value):
                        self.leader(member, cha, on)
                        self.mu.mem_write(self.ITEM * 16 + 0x20 + 6, struct.pack("<H", value))
                        want = prices.price(value, cha) if member < 4 else value  # (the bit clear or set)
                        self.run_vector(VEC_PRICE, 4, es=self.ITEM, ebx=0x20, ecx=0x3333, eax=0x1111,
                                        edx=0x4444)
                        self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_CX, r.UC_X86_REG_AX,
                                                                        r.UC_X86_REG_BX, r.UC_X86_REG_DX,
                                                                        r.UC_X86_REG_ES)],
                                         [want, 0x1111, 0x20, 0x4444, self.ITEM])
                        self.run_vector(VEC_PRICE_EAX, 6, es=self.ITEM, ebx=0x20, ecx=0x3333, eax=0xDEADBEEF)
                        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_EAX), want)
                        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_CX), 0x3333)


@unittest.skipIf(Uc is None, "unicorn is not installed")
class RolledTests(AdndTablesTests):
    """RULE_HI_ROLLED (game.RULE_ROLLED): the creation screen's sites sharing VEC_CR_SPELLS, the
    INT followed by the site's number. RL_ROLL keeps the die's total as a loop sets CHR, RL_SCORE
    keeps a click's raise to the points to spare, RL_HP leaves the hit points as they are, and
    RL_SUM draws "SUM:" and the totals; the rule always on, its bit clear (on False) the same."""
    test_xp = test_priest_thac0 = test_slots = None  # (AdndTablesTests' own)
    CREATURE, WINDOW, LOG = 0x8000, 0x12345678, 0x6800
    # the game's text routine, a stand-in: x, y and the text (its far pointer, the last argument)
    # added to a log at LOG:2, LOG:0 where the next goes
    TEXT = bytes.fromhex("5589e51e560657c5761eb800688ec0268b3e00008b460aab8b460cabacaa08c075fa26893e0000"
                         "5f075e1f5dcb")

    def setUp(self):
        super().setUp()
        self.mu.mem_write(self.DS * 16 + 0x11A0, struct.pack("<HH", 0, self.CREATURE))
        self.mu.mem_write(self.DS * 16 + 0x11A4, struct.pack("<I", self.WINDOW))
        self.mu.mem_write(self.DS * 16 + 0xF62, struct.pack("<4h", 33, 137, 77, 185))  # (the scores' box)
        self.mu.mem_write((self.DS + 0x2B7A - 0x4356) * 16 + 0x16D, self.TEXT)

    def rules(self, on):
        self.mu.mem_write(self.hdr + self.RULES_HI, struct.pack("<H", 32 if on else 0))

    def scores(self, *values):
        self.mu.mem_write(self.CREATURE * 16 + 0x22, bytes(values))

    def run_site(self, site, code_len, stack=b"", popped=0, **regs):
        """INT VEC_CR_SPELLS, the site's number and NOPs (CODE_LEN in all); STACK the words on the
        stack at the INT, POPPED bytes of it gone after."""
        from dsloader.gamepatch import VEC_CR_SPELLS
        at = install_at(self.image, VEC_CR_SPELLS)
        self.mu.mem_write(VEC_CR_SPELLS * 4, struct.pack("<HH", struct.unpack_from("<H", self.image, at + 4)[0], TSR))
        ip = 0x600 + site * 0x10  # (one for each site: the emulator keeps code it has seen)
        self.mu.mem_write(CALLER * 16 + ip, bytes((0xCD, VEC_CR_SPELLS, site)) + b"\x90" * (code_len - 3))
        sp = 0x7FC - len(stack)
        self.mu.mem_write(SS * 16 + sp, stack)
        for name, value in dict(cs=CALLER, ds=self.DS, ss=SS, esp=sp, ebp=BP, eflags=IF | 2, **regs).items():
            self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        self.mu.emu_start(CALLER * 16 + ip, CALLER * 16 + ip + code_len, count=20000)
        self.assertEqual((self.mu.reg_read(r.UC_X86_REG_IP), self.mu.reg_read(r.UC_X86_REG_SP)),
                         (ip + code_len, sp + popped))

    def roll(self, last, di=1):
        """RL_ROLL: CHR (SI 5) set to LAST, DI the die's flag."""
        from dsloader.gamepatch import RL_ROLL
        self.run_site(RL_ROLL, 4, es=self.CREATURE, ebx=5, esi=5, edi=di, eax=0x1100 | last)
        self.assertEqual(self.mu.mem_read(self.CREATURE * 16 + 0x27, 1)[0], last)

    def click(self, score, value):
        """RL_SCORE: AL the value a click on SCORE would set ([BP-2] the game's)."""
        from dsloader.gamepatch import RL_SCORE
        self.mu.mem_write(SS * 16 + BP - 2, struct.pack("<H", value))
        self.run_site(RL_SCORE, 3, es=self.CREATURE, ebx=score, esi=score, eax=0x2200, ecx=0x3333,
                      edx=0x4444)
        self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_AH, r.UC_X86_REG_BX, r.UC_X86_REG_CX,
                                                        r.UC_X86_REG_DX, r.UC_X86_REG_SI)],
                         [0x22, score, 0x3333, 0x4444, score])
        return self.mu.reg_read(r.UC_X86_REG_AL)

    def test_scores(self):
        for on in (False, True):
            with self.subTest(on=on):
                self.rules(on)
                self.scores(17, 14, 17, 18, 19, 0)
                self.roll(17)  # the die: 102
                self.assertEqual(self.click(0, 18), 17)  # nothing to spare
                self.assertEqual(self.click(0, 16), 16)  # lowering: always
                self.scores(17, 12, 17, 18, 19, 17)  # DEX lowered by 2
                self.assertEqual(self.click(0, 18), 18)
                self.assertEqual(self.click(0, 22), 19)  # as far as the 2 to spare
                self.assertEqual(self.click(3, 3), 3)  # round from the least: down
                self.scores(17, 12, 17, 18, 19, 0)
                self.roll(15)  # rolled again: 98
                self.assertEqual(self.click(1, 13), 12)
                self.scores(17, 12, 15, 18, 19, 0)
                self.roll(15, di=0)  # kept, not rolled (96): the die's 98 stays
                self.assertEqual(self.click(1, 14), 14)
                self.assertEqual(self.click(1, 15), 14)
                self.scores(18, 14, 17, 18, 19, 0)
                self.roll(18, di=0)  # raised to a new class's least (104): the most is 104
                self.assertEqual(self.click(1, 15), 14)
                self.scores(18, 13, 17, 18, 19, 18)
                self.assertEqual(self.click(1, 14), 14)

    def test_hit_points(self):
        from dsloader.gamepatch import RL_HP
        for on in (False, True):
            for step in (1, -1):
                with self.subTest(on=on, step=step):
                    self.rules(on)
                    self.mu.mem_write(SS * 16 + BP - 2, struct.pack("<h", step))
                    self.run_site(RL_HP, 3, eax=9, ebx=0x2222)
                    self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 9)

    def drawn(self):
        """The text routine's calls since the last: (x, y, text) each."""
        mem = self.mu.mem_read(self.LOG * 16, 0x100)
        end, at, out = struct.unpack_from("<H", mem)[0], 2, []
        while at < end:
            x, y = struct.unpack_from("<hh", mem, at)
            text = bytes(mem[at + 4:mem.index(0, at + 4)])
            out.append((x, y, text.decode()))
            at += 4 + len(text) + 1
        self.mu.mem_write(self.LOG * 16, struct.pack("<H", 2))
        return out

    def test_sum(self):
        from dsloader.gamepatch import RL_SUM
        self.mu.mem_write(self.LOG * 16, struct.pack("<H", 2))
        for on in (False, True):
            with self.subTest(on=on):
                self.rules(on)
                self.scores(17, 14, 17, 18, 19, 0)
                self.roll(17)
                self.scores(17, 12, 17, 18, 19, 17)
                self.run_site(RL_SUM, 3, stack=struct.pack("<HH", 0x1111, 0x2222), popped=4,
                              eax=0x1111, ebx=0x2222, esi=0x5555, edi=0x6666)
                self.assertEqual([self.mu.reg_read(x) for x in (r.UC_X86_REG_AX, r.UC_X86_REG_BX,
                                                                r.UC_X86_REG_SI, r.UC_X86_REG_DI,
                                                                r.UC_X86_REG_BP, r.UC_X86_REG_DS)],
                                 [0x1111, 0x2222, 0x5555, 0x6666, BP, self.DS])
                self.assertEqual(self.drawn(), [(10, 177, "SUM:"), (33, 177, "100/102")])

    SHEET = 0x8800

    def thac0_tables(self):
        """The game's STR to-hit (DS:7C2h) and DEX missile (DS:7DCh) adjustments, a byte a score, as
        AD&D's (and Dark Sun's past 18)."""
        str_hit = [-5, -3, -3, -2, -2, -1, -1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 3, 3, 4, 4, 5, 6]
        dex = [-6, -4, -3, -2, -1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 2, 3, 3, 4, 4, 4, 5, 5]
        self.mu.mem_write(self.DS * 16 + 0x7C2, struct.pack("26b", *str_hit))
        self.mu.mem_write(self.DS * 16 + 0x7DC, struct.pack("26b", *dex))
        return str_hit, dex

    def test_thac0_line(self):
        """CR_HP (after the hit points are drawn again): "THAC0: M18 R19" right of them, at AGE's x
        on the hit points' line, the creature's THAC0 less STR's to-hit (M) and DEX's missile
        adjustment (R), no less than 0; the registers kept, whatever the rules. RL_SUM (the scores'
        redraw, a click on STR or DEX): the hit points' box put back (its words, 3F0h's and 404h's),
        the hit points drawn again centred on it, then the THAC0; nothing with the operand not fixed
        up."""
        from dsloader.gamepatch import CR_HP_SITE, RL_SUM
        str_hit, dex = self.thac0_tables()
        self.mu.mem_write(self.DS * 16 + 0x119C, struct.pack("<HH", 0, self.SHEET))
        self.mu.mem_write(self.DS * 16 + 0xF92, struct.pack("<2h", 86, 172))  # (the hit points' box)
        self.mu.mem_write(self.LOG * 16, struct.pack("<H", 2))
        for thac0, strength, dexterity in ((18, 17, 16), (20, 9, 9), (12, 24, 22), (3, 25, 25)):
            with self.subTest(thac0=thac0, strength=strength, dexterity=dexterity):
                self.mu.mem_write(self.CREATURE * 16 + 0x1F, struct.pack("b", thac0))
                self.scores(strength, dexterity, 14, 12, 11, 10)
                self.run_site(CR_HP_SITE, 3, stack=bytes(16), popped=16, eax=0x1111, esi=0x5555)
                self.assertEqual((self.mu.reg_read(r.UC_X86_REG_AX), self.mu.reg_read(r.UC_X86_REG_SI)), (0x1111, 0x5555))
                m, rr = max(0, thac0 - str_hit[strength]), max(0, thac0 - dex[dexterity])
                self.assertEqual(self.drawn(), [(146, 170, f"THAC0: M{m} R{rr}")])
        self.assertEqual((18 - str_hit[17], 18 - dex[16]), (17, 17))
        # CR_AGE and CR_AGE_CON (after PSP, the hit points drawn before it): the age with ages on, and
        # the THAC0 whatever the rule
        from dsloader.gamepatch import CR_AGE_SITE, CR_AGE_CON_SITE
        self.mu.mem_write(self.DS * 16 + 0xF9A, struct.pack("<2h", 86, 179))  # (the PSP box)
        self.mu.mem_write(self.SHEET * 16 + 0x18, bytes([1]))  # (a human)
        self.mu.mem_write(self.CREATURE * 16 + 0x1F, struct.pack("b", 18))
        self.scores(17, 16, 14, 12, 11, 10)
        for site in (CR_AGE_SITE, CR_AGE_CON_SITE):
            for on in (True, False):
                with self.subTest(site=site, on=on):
                    self.mu.mem_write(self.hdr + self.RULES_HI, struct.pack("<H", 256 if on else 0))
                    self.run_site(site, 3, stack=bytes(16), popped=16)
                    drawn = self.drawn()
                    self.assertEqual(drawn[-1], (146, 170, "THAC0: M17 R17"))
                    self.assertEqual(len(drawn), 2)  # (ages always on: the bit clear the same)
                    self.assertEqual(drawn[0][:2], (146, 177))
        # with a THAC0 worked out on this screen (PROBE_THAC0's, no kit): the kit on the sheet being
        # made (kits.thac0): a Scholar 1 worse, a Battle Mage the game's (its warrior THAC0 is its
        # chosen weapon's alone, on the attack); kits off, none
        import re
        found = re.search(rb"\x2e\x88\x0e(..)\x2e\xc6\x06(..)\x01", self.image, re.S)
        game_at, seen_at = (struct.unpack("<H", found.group(n))[0] for n in (1, 2))
        self.mu.mem_write(TSR * 16 + game_at, bytes((20,)))
        self.mu.mem_write(TSR * 16 + seen_at, bytes((1,)))
        self.mu.mem_write(self.CREATURE * 16 + 0x1F, struct.pack("b", 20))
        for rules_hi, kit, want in ((1, 1, 21), (1, 2, 20), (1, 3, 20), (1, 0, 20), (0, 1, 20)):
            with self.subTest(rules_hi=rules_hi, kit=kit):
                self.mu.mem_write(self.hdr + self.RULES_HI, struct.pack("<H", rules_hi))
                sheet = bytearray(0x47)
                sheet[0x21], sheet[0x24], sheet[0x43], sheet[0x18] = 5, 3, kit, 1  # (a 3rd-level preserver)
                self.mu.mem_write(self.SHEET * 16, bytes(sheet))
                self.run_site(CR_HP_SITE, 3, stack=bytes(16), popped=16)
                self.assertEqual(self.drawn(), [(146, 170, f"THAC0: M{want - 1} R{want - 1}")])  # (STR 17, DEX 16)
        self.mu.mem_write(TSR * 16 + seen_at, bytes((0,)))  # (EDIT: none worked out, the creature's own)
        self.mu.mem_write(self.CREATURE * 16 + 0x1F, struct.pack("b", 19))
        self.run_site(CR_HP_SITE, 3, stack=bytes(16), popped=16)
        self.assertEqual(self.drawn(), [(146, 170, "THAC0: M18 R18")])
        # RL_SUM: the hit points' line put back and drawn again, the THAC0 after
        ip = 0x600 + RL_SUM * 0x10 + 3
        restore_at, seg_at = ip + 0x65181 - 0x65188, ip + 0x6516D - 0x65188
        self.mu.mem_write(CALLER * 16 + 0x100, bytes.fromhex("5589e58b46062ea3f0008b46082ea3f2005dcb"))
        self.mu.mem_write(CALLER * 16 + seg_at, struct.pack("<H", 0x9000))
        self.mu.mem_write(0x9000 * 16 + 0x3F0, struct.pack("<H", 0x1234))
        self.mu.mem_write(0x9000 * 16 + 0x404, struct.pack("<H", 0x5678))
        self.mu.mem_write(self.CREATURE * 16, struct.pack("<H", 32))  # (the hit points, and their most)
        self.mu.mem_write(self.SHEET * 16 + 8, struct.pack("<H", 32))
        self.mu.mem_write(self.CREATURE * 16 + 0x1F, struct.pack("b", 18))
        self.scores(18, 17, 14, 12, 11, 10)
        self.rules(False)
        for operand in (struct.pack("<HH", 0x100, CALLER), bytes(4)):
            with self.subTest(operand=operand):
                self.mu.mem_write(CALLER * 16 + restore_at, operand)
                self.mu.mem_write(CALLER * 16 + 0xF0, bytes(4))
                self.run_site(RL_SUM, 3, stack=struct.pack("<HH", 0x1111, 0x2222), popped=4, eax=0x1111, esi=0x5555)
                called = struct.unpack("<HH", self.mu.mem_read(CALLER * 16 + 0xF0, 4))
                if any(operand):
                    self.assertEqual(called, (0x5678, 0x1234))  # (pushed 3F0h's word, then 404h's)
                    self.assertEqual(self.drawn(), [(86 + 0x15 - 3 * 5, 170, "32/32"), (146, 170, "THAC0: M17 R16")])
                else:
                    self.assertEqual((called, self.drawn()), ((0, 0), []))

    def test_name_redraws_psp_and_age(self):
        """CR_NAME (a name the game gave copied to the creature, 66045h's "add sp,0Eh"): the PSP
        box's background put back by the far call whose operand is read from the overlay's code
        as loaded (CR_RESTORE_AT, back from the way back), with the two words of the segment read
        there too (CR_SEG340_AT's "mov ax,340h"); then PSP drawn again, centred on its box, and the
        age (the creation screen's roll, a human's). An operand not fixed up (0): no call and nothing drawn. Ages off:
        only the "add sp"."""
        from dsloader.gamepatch import CR_NAME_SITE
        ip = 0x600 + CR_NAME_SITE * 0x10 + 3  # (the way back, as run_site lays the site out)
        restore_at, seg_at = ip + 0x65A60 - 0x66048, ip + 0x65A4C - 0x66048  # (the operands' places)
        # (the restore routine's stand-in: its two words kept at CALLER:0F0h, F2h)
        self.mu.mem_write(CALLER * 16 + 0x100, bytes.fromhex("5589e58b46062ea3f0008b46082ea3f2005dcb"))
        self.mu.mem_write(CALLER * 16 + seg_at, struct.pack("<H", 0x9000))
        self.mu.mem_write(0x9000 * 16 + 0x3F2, struct.pack("<H", 0x1234))
        self.mu.mem_write(0x9000 * 16 + 0x406, struct.pack("<H", 0x5678))
        self.mu.mem_write(self.DS * 16 + 0x119C, struct.pack("<HH", 0, self.SHEET))
        self.mu.mem_write(self.DS * 16 + 0xF9A, struct.pack("<2h", 86, 179))  # (the PSP box)
        self.mu.mem_write(self.CREATURE * 16 + 2, struct.pack("<H", 28))
        self.mu.mem_write(self.SHEET * 16 + 0x0C, struct.pack("<H", 28))
        self.mu.mem_write(self.SHEET * 16 + 0x18, bytes([1]))
        self.mu.mem_write(self.CREATURE * 16 + 0x28, b"Gerakis\0")
        self.mu.mem_write(self.LOG * 16, struct.pack("<H", 2))
        for on, operand in ((True, struct.pack("<HH", 0x100, CALLER)), (True, bytes(4)), (False, struct.pack("<HH", 0x100, CALLER))):
            with self.subTest(on=on, operand=operand):
                self.mu.mem_write(self.hdr + self.RULES_HI, struct.pack("<H", 256 if on else 0))
                self.mu.mem_write(CALLER * 16 + restore_at, operand)
                self.mu.mem_write(CALLER * 16 + 0xF0, bytes(4))
                self.run_site(CR_NAME_SITE, 3, stack=bytes(14), popped=14, eax=0x1111, esi=0x5555)
                self.assertEqual((self.mu.reg_read(r.UC_X86_REG_AX), self.mu.reg_read(r.UC_X86_REG_SI)), (0x1111, 0x5555))
                called = struct.unpack("<HH", self.mu.mem_read(CALLER * 16 + 0xF0, 4))
                drawn = self.drawn()
                if any(operand):  # (ages always on: the bit clear the same)
                    self.assertEqual(called, (0x5678, 0x1234))  # (pushed 3F2h's word, then 406h's)
                    self.assertEqual(drawn[0], (86 + 0x15 - 3 * 5, 177, "28/28"))
                    self.assertEqual(drawn[1][:2], (146, 177))
                    self.assertIn(drawn[1][2], [f"AGE: {a}" for a in range(16, 24)])  # (a human: 15 + 1d8)
                else:
                    self.assertEqual((called, drawn), ((0, 0), []))

    def test_con(self):
        """RL_CON: after a click on CON (RL_SCORE keeping the most hit points before it), the sheet's
        hit points move as far as the most did (ES:BX the sheet, as "les bx,[119Ch]" leaves it)."""
        from dsloader.gamepatch import RL_CON
        self.mu.mem_write(self.DS * 16 + 0x119C, struct.pack("<HH", 0, self.SHEET))
        for on in (False, True):
            for before, after, hp in ((20, 23, 15), (23, 20, 18), (20, 20, 12)):
                with self.subTest(on=on, before=before, after=after):
                    self.rules(on)
                    self.scores(17, 14, 17, 18, 19, 17)
                    self.roll(17)
                    self.mu.mem_write(self.DS * 16 + 0x4996, struct.pack("<H", before))
                    self.click(2, 18)
                    self.mu.mem_write(self.DS * 16 + 0x4996, struct.pack("<H", after))
                    self.mu.mem_write(self.SHEET * 16 + 8, struct.pack("<H", hp))
                    self.run_site(RL_CON, 4, es=0, ebx=0, eax=0x1234)
                    self.assertEqual((self.mu.reg_read(r.UC_X86_REG_ES), self.mu.reg_read(r.UC_X86_REG_BX),
                                      self.mu.reg_read(r.UC_X86_REG_AX)), (self.SHEET, 0, 0x1234))
                    got, = struct.unpack("<H", self.mu.mem_read(self.SHEET * 16 + 8, 2))
                    self.assertEqual(got, hp + after - before)

    def test_tries(self):
        """RL_TRY: AX (a 4d4) plus the word at DS:499Ah, the 4d4 kept for the dice log at the
        header's +282 (four for each ability, [BP+8], the try in DI) and +280 counted."""
        from dsloader.gamepatch import RL_TRY
        self.mu.mem_write(self.DS * 16 + 0x499A, struct.pack("<H", 5))
        seq0, = struct.unpack("<H", self.mu.mem_read(self.hdr + 280, 2))
        for n, (ability, try_, roll) in enumerate(((0, 0, 7), (0, 3, 11), (5, 2, 16), (6, 0, 9), (2, 4, 9))):
            with self.subTest(ability=ability, try_=try_):
                self.mu.mem_write(SS * 16 + BP + 8, struct.pack("<H", ability))
                self.run_site(RL_TRY, 4, eax=roll, edi=try_, ebx=0x2222)
                self.assertEqual((self.mu.reg_read(r.UC_X86_REG_AX), self.mu.reg_read(r.UC_X86_REG_BX)),
                                 (roll + 5, 0x2222))
        tries = bytes(self.mu.mem_read(self.hdr + 282, 24))
        self.assertEqual((tries[0], tries[3], tries[22]), (7, 11, 16))
        self.assertEqual(struct.unpack("<H", self.mu.mem_read(self.hdr + 280, 2))[0], seq0 + 3)  # (not the two out of range)


@unittest.skipIf(Uc is None, "needs unicorn")
class KeepTests(unittest.TestCase):
    """KEEP, the last of installing: the buffers laid over the install code (AFTER_INSTALL) zeroed
    before its first DOS call, and the memory it keeps reaching past them."""

    def test_buffers_over_the_install_code(self):
        image = bytearray(load_image())
        zero = re.search(re.escape(bytes.fromhex("0e07bf")) + b"(..)" + re.escape(b"\xb9") + b"(..)" +
                         re.escape(bytes.fromhex("31c0fcf3ab")), image, re.S)
        self.assertIsNotNone(zero)
        keep = zero.start() - 9
        self.assertEqual(image[keep:keep + 2], bytes.fromhex("2ea1"))  # mov ax,[cs:psp]
        psp_at, = struct.unpack_from("<H", image, keep + 2)
        first, = struct.unpack_from("<H", zero.group(1))
        count, = struct.unpack_from("<H", zero.group(2))
        end = first + 2 * count
        self.assertGreaterEqual(count * 2, 980)  # (AFTER_INSTALL's buffers: the Look box's, the USE screen's...)
        self.assertLessEqual(end, len(image))  # (within the image loaded: over the install code)
        # the install's own "mov dx, paragraphs / jmp keep": the memory kept
        asked = [struct.unpack_from("<H", image, m.start() + 1)[0]
                 for m in re.finditer(re.escape(b"\xba"), image)
                 if image[m.start() + 3] == 0xE9
                 and m.start() + 6 + struct.unpack_from("<h", image, m.start() + 4)[0] == keep]
        self.assertEqual(len(asked), 1)
        self.assertGreaterEqual(asked[0] * 16, 0x100 + end)
        image[first:end] = b"\xcc" * (end - first)  # (the install code there)
        image[psp_at:psp_at + 2] = struct.pack("<H", TSR - 0x10)
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, bytes(image))
        calls = []

        def dos(mu, intno, _):
            if intno != 0x21:
                return
            ah, dx = mu.reg_read(r.UC_X86_REG_AH), mu.reg_read(r.UC_X86_REG_DX)
            calls.append((ah, dx, bytes(mu.mem_read(TSR * 16 + first, end - first))))
            flags = mu.reg_read(r.UC_X86_REG_EFLAGS)
            if ah == 0x31:
                mu.emu_stop()
            elif ah == 0x4A:
                mu.reg_write(r.UC_X86_REG_EFLAGS, flags & ~1)
            else:  # (no upper memory to give)
                mu.reg_write(r.UC_X86_REG_EFLAGS, flags | 1)
                mu.reg_write(r.UC_X86_REG_AX, 8)
        mu.hook_add(UC_HOOK_INTR, dos)
        mu.reg_write(r.UC_X86_REG_CS, TSR)
        mu.reg_write(r.UC_X86_REG_SS, SS)
        mu.reg_write(r.UC_X86_REG_SP, 0x1000)
        mu.reg_write(r.UC_X86_REG_DX, asked[0])
        mu.emu_start(TSR * 16 + keep, 0, count=100000)
        self.assertTrue(calls and calls[-1][0] == 0x31)
        self.assertEqual(calls[0][2], bytes(end - first))  # zeroed before the first DOS call
        self.assertEqual(calls[-1][1], asked[0])  # (and that kept)

    def test_shrink_names_the_psp(self):
        """KEEP's 4Ah (our block cut down before the upper memory blocks are taken) names the PSP's
        segment, though the word PSP is install data in the range zeroed before it, and asks for
        the paragraphs kept; it comes before every other DOS call but the zeroing's."""
        image = bytearray(load_image())
        zero = re.search(re.escape(bytes.fromhex("0e07bf")) + b"(..)" + re.escape(b"\xb9") + b"(..)" +
                         re.escape(bytes.fromhex("31c0fcf3ab")), image, re.S)
        keep = image.rfind(bytes.fromhex("2ea1"), 0, zero.start())
        psp_at, = struct.unpack_from("<H", image, keep + 2)
        psp = TSR - 0x10
        image[psp_at:psp_at + 2] = struct.pack("<H", psp)
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, bytes(image))
        calls = []

        def dos(mu, intno, _):
            if intno != 0x21:
                return
            ah = mu.reg_read(r.UC_X86_REG_AH)
            calls.append((ah, mu.reg_read(r.UC_X86_REG_ES), mu.reg_read(r.UC_X86_REG_BX)))
            flags = mu.reg_read(r.UC_X86_REG_EFLAGS)
            if ah == 0x31:
                mu.emu_stop()
            elif ah == 0x4A:
                mu.reg_write(r.UC_X86_REG_EFLAGS, flags & ~1)
            else:
                mu.reg_write(r.UC_X86_REG_EFLAGS, flags | 1)
                mu.reg_write(r.UC_X86_REG_AX, 8)
        mu.hook_add(UC_HOOK_INTR, dos)
        mu.reg_write(r.UC_X86_REG_CS, TSR)
        mu.reg_write(r.UC_X86_REG_SS, SS)
        mu.reg_write(r.UC_X86_REG_SP, 0x1000)
        mu.reg_write(r.UC_X86_REG_DX, 0x1234)
        mu.emu_start(TSR * 16 + keep, 0, count=100000)
        self.assertEqual(calls[0], (0x4A, psp, 0x1234))
        self.assertEqual(calls[-1][0], 0x31)


@unittest.skipIf(Uc is None, "unicorn not installed")
class PictureSlotTests(RuleTests):
    """PIC_REUSE: the picture cache's 300 slots (DSUN.EXE 25FA6h). Below 300 the game's own way; with
    all taken a slot out of memory that no wall or map thing names is reused (a STALE one first), its
    picture placed in the first gap of the store it fits, and the count left at 300."""
    TABLE = GAME_DS - (0x4356 - 0x3E60)  # (the table's segment, below the game's DS)

    def slot(self, k, number, length=0, place=-1, flags=0):
        self.mu.mem_write(self.TABLE * 16 + k * 16, struct.pack("<HIiIBB", number, length, place, 0, flags, 0))

    def entry(self, k):
        return struct.unpack("<HIiIBB", bytes(self.mu.mem_read(self.TABLE * 16 + k * 16, 16)))

    def count(self, value=None):
        if value is not None:
            self.mu.mem_write(GAME_DS * 16 + 0x1F84, struct.pack("<H", value))
        return struct.unpack("<H", self.mu.mem_read(GAME_DS * 16 + 0x1F84, 2))[0]

    def jump(self, number, stops, **regs):
        """INT 98h and site NUMBER; run until IP reaches one of STOPS (offsets after the site's
        number): which."""
        mu = self.mu
        self.at += 0x20
        base = CALLER * 16 + self.at
        mu.mem_write(base, bytes((0xCD, 0x98, number)))
        ends = {base + 3 + s: s for s in stops}
        hit = []
        def hook(uc, address, size, _):
            if address in ends:
                hit.append(ends[address])
                uc.emu_stop()
        h = mu.hook_add(UC_HOOK_CODE, hook)
        for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, **regs).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        try:
            mu.emu_start(base, 0xFFFFF, count=5_000_000)
        finally:
            mu.hook_del(h)
        self.assertEqual(len(hit), 1, "never came back")
        self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x800)
        return hit[0]

    def setUp(self):
        super().setUp()
        image = load_image()
        at = install_at(image, 0x98)
        self.mu.mem_write(0x98 * 4, struct.pack("<HH", struct.unpack_from("<H", image, at + 4)[0], TSR))
        self.mu.mem_write(self.TABLE * 16, bytes(300 * 16))
        self.mu.mem_write(GAME_DS * 16 + 0x6694, b"\xff" * (520 * 32))  # (no thing names a slot)
        self.mu.mem_write(GAME_DS * 16 + 0x574C, b"\xff" * (31 * 4))   # (nor a wall)

    FAIL, PLACED = 0x25FD0 - 0x2600C, 0x2610D - 0x260CF

    def full(self):
        """All 300 taken, in memory, one after another in the store, 100 bytes each."""
        for k in range(300):
            self.slot(k, 1000 + k, 100, k * 100, 3)
        self.count(300)

    def test_sites(self):
        from dsloader import gamepatch
        for name, offset, site in (("pic_full", 0x26009, gamepatch.PIC_FULL_SITE),
                                   ("pic_place", 0x260CC, gamepatch.PIC_PLACE_SITE),
                                   ("pic_count", 0x2612B, gamepatch.PIC_COUNT_SITE),
                                   ("pic_fail", 0x25FD0, gamepatch.PIC_FAIL_SITE)):
            p = next(p for p in gamepatch.PATCHES if p.name == name)
            self.assertEqual((p.offset, p.replacement[2]), (offset, site))
            self.assertEqual(len(p.original), len(p.replacement))

    def test_below_300_the_games_way(self):
        from dsloader import gamepatch
        self.count(203)
        self.assertEqual(self.jump(gamepatch.PIC_FULL_SITE, (0, self.FAIL)), 0)
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 203)
        self.mu.mem_write(SS * 16 + BP - 4, struct.pack("<HH", 0x40, 0x2345))
        self.assertEqual(self.jump(gamepatch.PIC_PLACE_SITE, (0, self.PLACED)), 0)  # (the game's place)
        self.assertEqual((self.mu.reg_read(r.UC_X86_REG_ES), self.mu.reg_read(r.UC_X86_REG_BX)), (0x2345, 0x40))
        self.jump(gamepatch.PIC_COUNT_SITE, (0,))
        self.assertEqual((self.mu.reg_read(r.UC_X86_REG_SI), self.count()), (203, 204))

    def test_full_nothing_free(self):
        """Every slot in memory: no slot, as the game (its "no slot" way on)."""
        from dsloader import gamepatch
        self.full()
        self.assertEqual(self.jump(gamepatch.PIC_FULL_SITE, (0, self.FAIL)), self.FAIL)
        self.assertEqual(self.count(), 300)

    def test_full_reuses_a_free_slot(self):
        """Out of memory and named by nothing: reused; a wall's, a thing's and one in memory not; a
        STALE one first; then the place: the first gap it fits; the count stays 300."""
        from dsloader import gamepatch
        self.full()
        for k in (10, 20, 30, 40, 250):
            self.slot(k, 1000 + k, 100, k * 100, 1)  # (stored, out of memory)
        self.mu.mem_write(GAME_DS * 16 + 0x574E + 4 * 3, struct.pack("<H", 10))  # a wall's
        self.mu.mem_write(GAME_DS * 16 + 0x6694 + 32 * 400 + 0x0F, struct.pack("<H", 20))  # a thing's
        self.assertEqual(self.jump(gamepatch.PIC_FULL_SITE, (0, self.FAIL)), 0)
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 30)
        self.assertEqual(self.entry(30)[0], 0xFFFE)  # (no number until its picture is in)
        self.slot(30, 1030, 100, 3000, 3)      # (its picture in: in memory)
        self.slot(250, 0xFFFE, 100, 25000, 1)  # a STALE one is taken before 40
        self.jump(gamepatch.PIC_FULL_SITE, (0, self.FAIL))
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 250)
        # its picture of 150 bytes: its own old 100 too short, every other place held: past the end
        self.slot(30, 0xFFFE, 100, 3000, 1)    # (30 let go again: its 100 free)
        self.slot(250, 0xFFFE, 150, 25000, 1)
        self.mu.mem_write(SS * 16 + BP - 4, struct.pack("<HH", 250 * 16, self.TABLE))
        self.assertEqual(self.jump(gamepatch.PIC_PLACE_SITE, (0, self.PLACED)), self.PLACED)
        self.assertEqual(self.entry(250)[2], 30000)
        # 80 bytes: the first gap, slot 30's old place (STALE) at 3000
        self.slot(250, 0xFFFE, 80, 25000, 1)
        self.jump(gamepatch.PIC_PLACE_SITE, (0, self.PLACED))
        self.assertEqual(self.entry(250)[2], 3000)
        self.jump(gamepatch.PIC_COUNT_SITE, (0,))
        self.assertEqual((self.mu.reg_read(r.UC_X86_REG_SI), self.count()), (250, 300))

    def test_failed_read_lets_the_reused_slot_go(self):
        """A reused slot whose picture then failed to load (the game's write of the new number and
        length, its read failing, its way out at 25FD0h): let go again, STALE and out of memory, so
        no later lookup by that number reads the old picture's place; the game's AX FFFFh as ever.
        Without a reuse (below 300, or no slot) the failure changes nothing."""
        from dsloader import gamepatch
        self.full()
        self.slot(30, 1030, 100, 3000, 1)
        self.jump(gamepatch.PIC_FULL_SITE, (0, self.FAIL))
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 30)
        self.slot(30, 2222, 180, 3000, 1)  # (the game's write: the new number and length, the old place)
        self.assertEqual(self.jump(gamepatch.PIC_FAIL_SITE, (0,)), 0)
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX) & 0xFFFF, 0xFFFF)
        number, _, _, _, flags, _ = self.entry(30)
        self.assertEqual((number, flags & 2), (0xFFFE, 0))
        # the next picture: slot 30 again, and counted as a reuse only once it is in
        self.jump(gamepatch.PIC_FULL_SITE, (0, self.FAIL))
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 30)
        self.jump(gamepatch.PIC_COUNT_SITE, (0,))
        self.assertEqual((self.mu.reg_read(r.UC_X86_REG_SI), self.count()), (30, 300))
        # a failure with no reuse pending: nothing written
        self.slot(40, 1040, 100, 4000, 3)
        before = self.entry(40)
        self.jump(gamepatch.PIC_FAIL_SITE, (0,))
        self.assertEqual(self.entry(40), before)
        self.assertEqual(self.entry(30)[0], 0xFFFE)  # (as left: the count's site doesn't write it)

    def test_round_from_the_last_reused(self):
        """The search goes round from after the last reused slot: two pictures loaded and let go in
        turn (an inventory's icons) take two slots, not one after the other in the same."""
        from dsloader import gamepatch
        self.full()
        for k in (12, 40):
            self.slot(k, 1000 + k, 100, k * 100, 1)
        self.jump(gamepatch.PIC_FULL_SITE, (0, self.FAIL))
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 12)
        self.slot(12, 2000, 100, 1200, 1)  # (its picture in, then let go: free again)
        self.jump(gamepatch.PIC_FULL_SITE, (0, self.FAIL))
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 40)
        self.slot(40, 2001, 100, 4000, 1)
        self.jump(gamepatch.PIC_FULL_SITE, (0, self.FAIL))  # (round past the end, back to 12)
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 12)

    def test_gap_between_slots(self):
        """A gap left where slots' places don't meet: the first one long enough."""
        from dsloader import gamepatch
        self.full()
        self.slot(5, 1005, 40, 500, 3)    # (60 free after it)
        self.slot(7, 1007, 10, 700, 3)    # (90 free after it)
        self.slot(9, 0xFFFE, 0, 900, 1)   # the one reused
        self.jump(gamepatch.PIC_FULL_SITE, (0, self.FAIL))
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AX), 9)
        for length, place in ((50, 540), (90, 710), (95, 900), (101, 30000)):
            self.slot(9, 0xFFFE, length, 900, 1)
            self.mu.mem_write(SS * 16 + BP - 4, struct.pack("<HH", 9 * 16, self.TABLE))
            self.jump(gamepatch.PIC_PLACE_SITE, (0, self.PLACED))
            self.assertEqual(self.entry(9)[2], place, length)


@unittest.skipIf(Uc is None, "unicorn not installed")
class LanternSquareTests(unittest.TestCase):
    """The inventory's lantern square (INVENTORY_LIGHT, through RL_SITES past the site table): its sites
    are numbers no site of the table has. Site 199 was the light's square clearing until PSI_DEF_SITE
    took it (2026-12-05): the inventory's opening ran the psionic defence instead, wrote a word at
    DS:0004 ("Null pointer assignment") and lost the stack on Recompiled."""
    TABLE = 0x9000  # (the squares' words, [DS:540Ch]'s, from its +8: square 4)

    def setUp(self):
        from dsloader import gamepatch
        image = load_image()
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        at = install_at(image, gamepatch.VEC_CR_SPELLS)
        mu.mem_write(gamepatch.VEC_CR_SPELLS * 4, struct.pack("<HH", struct.unpack_from("<H", image, at + 4)[0], TSR))
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        mu.mem_write(GAME_DS * 16, bytes(4) + game.BORLAND_SIG)

    def patch(self, name):
        from dsloader import gamepatch
        return next(p for p in gamepatch.PATCHES if p.name == name)

    def test_light_sites_past_every_site(self):
        """Every other site the Loader writes is below the lantern square's, which fit in a byte."""
        from dsloader import gamepatch
        light = {p.replacement[2] for p in gamepatch.PATCHES
                 if p.name.startswith("light_") and p.replacement[:2] == bytes((0xCD, gamepatch.VEC_CR_SPELLS))}
        self.assertEqual(light, set(range(gamepatch.LIGHT_SITE, gamepatch.LIGHT_SITE + gamepatch.LIGHT_SITES)))
        others = {p.replacement[at + 2] for p in gamepatch.PATCHES if not p.name.startswith("light_")
                  for at in range(len(p.replacement) - 2)
                  if p.replacement[at:at + 2] == bytes((0xCD, gamepatch.VEC_CR_SPELLS))}
        self.assertLess(max(others), gamepatch.LIGHT_SITE)
        self.assertIn(gamepatch.PSI_DEF_SITE, others)

    def test_clear(self):
        """The squares' clearing (6D824h, "rep stosw / mov cx,6"): the game's 26 squares from 4, the
        lantern's (59) too, CX 6 for the game's next fill; nothing else written, DS:0000 untouched."""
        mu = self.mu
        mu.mem_write(self.TABLE * 16, bytes(range(128)))
        code = self.patch("light_clear").replacement + bytes((0xF4,))  # (then HLT)
        mu.mem_write(CALLER * 16, code)
        for name, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, es=self.TABLE,
                                edi=8, ecx=26, eax=0xFFFF).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(CALLER * 16, CALLER * 16 + len(code) - 1, count=100_000)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_IP), len(code) - 1)
        self.assertEqual((mu.reg_read(r.UC_X86_REG_SP), mu.reg_read(r.UC_X86_REG_CX),
                          mu.reg_read(r.UC_X86_REG_DI)), (0x800, 6, 60))
        table = bytes(mu.mem_read(self.TABLE * 16, 128))
        expect = bytearray(range(128))
        expect[8:60] = b"\xff" * 52
        expect[118:120] = b"\xff\xff"
        self.assertEqual(table, bytes(expect))
        self.assertEqual(bytes(mu.mem_read(GAME_DS * 16, 4 + len(game.BORLAND_SIG))), bytes(4) + game.BORLAND_SIG)
