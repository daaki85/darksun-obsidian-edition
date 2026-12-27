"""The routine that clears the Dead Bodies off the map as the party leaves an area (DSUN.EXE 69DA2h,
gamepatch's bodies_cleared, bodies_search and bodies_round), run in an emulator: the game's own
deletes the bodies of object 1101 alone, so a dead thri-kreen's (2666, champions.BODY) stayed for
good (the arena's from one bout at the next, the user's find, 2026-12-04); the patched one goes round
four times, for the kreen's, a golem's rubble (4231) and a braxat's body (5796) too. The far calls are the game's: the finder (A0:0922h: the next thing at or after the index
[the near pointer] of the object asked for, the index set past it; none, 270Fh and the index
140h) and the delete (B8:0909h, the thing's +1 word), played here by hooks."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import champions, gamepatch

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_CODE
    from unicorn import x86_const as r
except ImportError:  # pragma: no cover
    Uc = None

START = 0x69DA2  # the routine, in DSUN.EXE
FINDER_CALL, DELETE_CALL = 0x69DDF, 0x69DD0  # (the far calls between the patches, left as they are)
FINDER, DELETE = bytes.fromhex("9a2209a000"), bytes.fromhex("9a0909b800")
CS, DS, STOP_CS = 0x6000, 0x2000, 0x7000
THINGS, LIMIT, NONE = 0x6694, 0x140, 0x270F


def routine(patched: bool) -> bytes:
    """The routine's 78 bytes, the game's or patched (the calls' bytes between the patches)."""
    out = bytearray(0x69DF0 - START)
    out[DELETE_CALL - START:DELETE_CALL - START + 5] = DELETE
    out[FINDER_CALL - START:FINDER_CALL - START + 5] = FINDER
    for p in gamepatch.PATCHES:
        if START <= p.offset < 0x69DF0:
            out[p.offset - START:p.offset - START + len(p.original)] = p.replacement if patched else p.original
    return bytes(out)


def run(code: bytes, things):
    """THINGS: {thing: (flags, object)}; the things deleted, in order."""
    mu = Uc(UC_ARCH_X86, UC_MODE_16)
    mu.mem_map(0, 0x100000)
    base = CS * 16
    mu.mem_write(base + 0x1DA2, code)
    for seg, off in ((0xA0, 0x922), (0xB8, 0x909)):
        mu.mem_write(seg * 16 + off, b"\xcb")  # (retf: the hook does the work)
    for t in range(LIMIT + 10):
        flags, obj = things.get(t, (0, 0))
        rec = bytearray(32)
        rec[0] = flags
        struct.pack_into("<H", rec, 1, 1000 + t)  # (the thing's item: the delete's argument)
        struct.pack_into("<h", rec, 0x1A, obj)
        mu.mem_write(DS * 16 + THINGS + t * 32, bytes(rec))
    deleted = []

    def word(at):
        return struct.unpack("<H", mu.mem_read(at, 2))[0]

    def hook(uc, address, size, _):
        sp = DS * 16 + uc.reg_read(r.UC_X86_REG_SP)
        if address == 0xA0 * 16 + 0x922:
            index_at, obj = word(sp + 4), struct.unpack("<h", mu.mem_read(sp + 6, 2))[0]
            index, found = word(DS * 16 + index_at), NONE
            for t in range(index, LIMIT):
                if struct.unpack("<h", mu.mem_read(DS * 16 + THINGS + t * 32 + 0x1A, 2))[0] == obj:
                    found = t
                    break
            mu.mem_write(DS * 16 + index_at, struct.pack("<H", LIMIT if found == NONE else found + 1))
            uc.reg_write(r.UC_X86_REG_AX, found)
        elif address == 0xB8 * 16 + 0x909:
            item = word(sp + 4)
            deleted.append(item - 1000)
            mu.mem_write(DS * 16 + THINGS + (item - 1000) * 32 + 0x1A, b"\0\0")

    mu.hook_add(UC_HOOK_CODE, hook)
    for reg, v in ((r.UC_X86_REG_CS, CS), (r.UC_X86_REG_DS, DS), (r.UC_X86_REG_SS, DS),
                   (r.UC_X86_REG_ES, DS), (r.UC_X86_REG_SP, 0xFFF0), (r.UC_X86_REG_BP, 0x1234)):
        mu.reg_write(reg, v)
    sp = 0xFFF0 - 4
    mu.mem_write(DS * 16 + sp, struct.pack("<HH", 0, STOP_CS))  # (the far way back: the stop)
    mu.reg_write(r.UC_X86_REG_SP, sp)
    mu.emu_start(base + 0x1DA2, STOP_CS * 16, count=200000)
    assert mu.reg_read(r.UC_X86_REG_SP) == 0xFFF0 and mu.reg_read(r.UC_X86_REG_BP) == 0x1234
    return deleted


@unittest.skipIf(Uc is None, "unicorn missing")
class BodiesClearedTests(unittest.TestCase):
    THINGS = {5: (0, -1101), 9: (2, -2666), 12: (6, -1101), 20: (1, -2666), 30: (3, -1101),
              40: (7, -2666), 50: (0, -292), 319: (0, -1101), 320: (0, -2666)}

    def test_the_patches_keep_the_calls(self):
        for p in gamepatch.PATCHES:
            if START <= p.offset < 0x69DF0:
                for call in (DELETE_CALL, FINDER_CALL):
                    self.assertFalse(p.offset <= call < p.offset + len(p.original) or
                                     p.offset < call + 5 <= p.offset + len(p.original), p.name)

    def test_the_games_own_clears_the_dead_body_alone(self):
        self.assertEqual(run(routine(False), self.THINGS), [5, 30, 319])

    def test_patched_clears_the_kreen_bodies_too(self):
        """Each Dead Body, then each kreen body, whose +0 & 7 is below 6 (12 and 40 are kept, as the
        game keeps them), among the first 320 things (320 is past the finder's reach)."""
        self.assertEqual(run(routine(True), self.THINGS), [5, 30, 319, 9, 20])

    def test_patched_with_no_bodies(self):
        self.assertEqual(run(routine(True), {50: (0, -292)}), [])
        self.assertEqual(run(routine(True), {9: (0, -2666)}), [9])

    def test_patched_clears_a_golems_rubble(self):
        """The third round's object is champions.RUBBLE; a kept one (its +0 & 7 is 6) stays."""
        self.assertEqual(run(routine(True), {**self.THINGS, 60: (2, -champions.RUBBLE), 61: (6, -champions.RUBBLE)}),
                         [5, 30, 319, 9, 20, 60])

    def test_patched_clears_a_braxats_body(self):
        """The fourth round's object is champions.BRAXAT_BODY, the last: a kept one stays, and so does what
        a fifth round (1565 further on) would ask for."""
        body = champions.BRAXAT_BODY
        self.assertEqual(body, champions.RUBBLE + 1565)
        things = {**self.THINGS, 60: (2, -champions.RUBBLE), 70: (0, -body), 71: (6, -body), 72: (3, -body),
                  80: (0, -body - 1565)}
        self.assertEqual(run(routine(True), things), [5, 30, 319, 9, 20, 60, 70, 72])

    def test_a_body_the_party_used_stays(self):
        """body_used's mark, 40h, on a body the party put something in: kept whatever its kind (Daaki, 2026-12-27)."""
        self.assertEqual(run(routine(True), {5: (0x40, -1101), 6: (0, -1101), 9: (0x42, -2666), 60: (0x65, -champions.RUBBLE),
                                             61: (0x25, -champions.RUBBLE)}), [6, 61])


if __name__ == "__main__":
    unittest.main()
