"""The keys 1 to 4 on the map give the lead to nobody who can't walk (both games' "dead_lead"), run in an emulator
from the games' own files."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import gamepatch, ravager

try:
    from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:  # pragma: no cover
    Uc = None

SL_EXE = os.environ.get("DSUN_EXE") or os.path.join(os.environ.get("DSUN_SL") or "/tmp/playtest/inst", "DSUN.EXE")
WOTR_EXE = os.path.join(os.environ.get("DSUN_WOTR") or "/tmp/playtest/rav", "DSUN.EXE")
CS, DS, SS, PARTY = 0x2000, 0x7000, 0x9000, 0xA000


def press(code, base, key, end, out, leader, party, size, status, fight_seg, members, fight=0, was=0, still=None):
    """The number key's handler at KEY run with MEMBERS (each a status, None an empty place): who has the lead after
    it, and whether the game was asked to give it (END reached, not OUT)."""
    mu = Uc(UC_ARCH_X86, UC_MODE_16)
    mu.mem_map(0, 0x110000)
    mu.mem_write(CS * 16, code)
    if still is not None:  # (the routine that asks whether the walker stands still: yes)
        mu.mem_write(CS * 16 + still - base, b"\x31\xc0\xcb")
    mu.mem_write(DS * 16 + party, struct.pack("<HH", 0x40, PARTY))
    mu.mem_write(DS * 16 + leader, struct.pack("<H", was))
    mu.mem_write(fight_seg * 16 + 0x19, struct.pack("<H", fight))
    for n, state in enumerate(members):
        rec = PARTY * 16 + 0x40 + n * size
        mu.mem_write(rec + 6, struct.pack("<H", 0 if state is None else 0x101 + n))
        mu.mem_write(rec + status, bytes((state or 0,)))
    for reg, value in ((r.UC_X86_REG_CS, CS), (r.UC_X86_REG_DS, DS), (r.UC_X86_REG_SS, SS), (r.UC_X86_REG_SP, 0x800),
                       (r.UC_X86_REG_AX, 0x5555), (r.UC_X86_REG_BX, 0x6666)):
        mu.reg_write(reg, value)
    seen = []

    def step(uc, address, _size, _):
        if address - CS * 16 + base in (end, out):
            seen.append(address - CS * 16 + base == end)
            uc.emu_stop()
    mu.hook_add(UC_HOOK_CODE, step)
    mu.emu_start(CS * 16 + key - base, 0, count=80)
    now = struct.unpack("<H", mu.mem_read(DS * 16 + leader, 2))[0]
    if seen[0]:  # (the member and a 1 on the stack for the call)
        assert mu.reg_read(r.UC_X86_REG_SP) == 0x800 - 4
        assert struct.unpack("<HH", mu.mem_read(SS * 16 + 0x7FC, 4)) == (now, 1)
    else:
        assert mu.reg_read(r.UC_X86_REG_SP) == 0x800
    return now, seen[0]


class DeadLead:
    def code(self, mended):
        start = self.BASE
        with open(self.EXE, "rb") as f:
            data = bytearray(f.read())
        patch = next(p for p in self.PATCHES if p.name == "dead_lead")
        self.assertEqual(data[patch.offset:patch.offset + len(patch.original)], patch.original)
        if mended:
            data[patch.offset:patch.offset + len(patch.original)] = patch.replacement
        return bytes(data[start:start + 0x1000])

    def key(self, number, members, mended=True, **more):
        return press(self.code(mended), self.BASE, self.KEYS[number], members=members, **self.PLACES, **more)

    def test_who_can_walk(self):
        for number in range(4):
            self.assertEqual(self.key(number, [1, 1, 1, 1], was=3 - number), (number, True))
            self.assertEqual(self.key(number, [1, 1, 1, 1], mended=False, was=3 - number), (number, True))

    def test_a_dead_member_not(self):
        for number in range(4):
            members = [1] * 4
            for state in (2, 3, 4, 5):
                members[number] = state
                self.assertEqual(self.key(number, members, was=3 - number), (3 - number, False))
                self.assertEqual(self.key(number, members, mended=False, was=3 - number), (number, True))

    def test_an_empty_place_not(self):
        for number in range(4):
            members = [1] * 4
            members[number] = None
            self.assertEqual(self.key(number, members, was=3 - number), (3 - number, False))

    def test_not_in_a_fight(self):
        self.assertEqual(self.key(2, [1] * 4, was=1, fight=2), (1, False))


@unittest.skipUnless(Uc and os.path.isfile(SL_EXE), "Unicorn or Shattered Lands' files not here")
class ShatteredLandsTests(DeadLead, unittest.TestCase):
    EXE, PATCHES, BASE = SL_EXE, gamepatch.PATCHES, 0x1B800
    KEYS = (0x1B8C9, 0x1B8DF, 0x1B8F5, 0x1B90B)
    PLACES = dict(end=0x1B937, out=0x1BC55, leader=0x4979, party=0x1665, size=0x3A, status=0x1C, fight_seg=0x377E)


@unittest.skipUnless(Uc and os.path.isfile(WOTR_EXE), "Unicorn or Wake of the Ravager's files not here")
class RavagerTests(DeadLead, unittest.TestCase):
    EXE, PATCHES, BASE = WOTR_EXE, ravager.PATCHES, 0x1EC00
    KEYS = (0x1EC9C, 0x1ECC3, 0x1ECEA, 0x1ED11)
    PLACES = dict(end=0x1ED4D, out=0x1F08C, leader=0x426D, party=0x19C9, size=0x31, status=0x14, fight_seg=0x3C10,
                  still=0x1F3FC)


if __name__ == "__main__":
    unittest.main()
