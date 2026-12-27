"""A script's harm to the whole party takes the same from everybody: gamepatch's and ravager's script_harm_kept* patches.
The games' own routine runs in an emulated CPU (needs unicorn) with its three helpers played here; the first member's
death writes over the scripts' numbers, as the game's scripts do. The bytes come from DSUN_SL and DSUN_WOTR, each game
skipped without its folder."""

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

STACK, OUT = 0x9000, 0xF0000
WHOM, HOW_MUCH, NOBODY = 0xB4, 0xB8, 0x270F     # (the scripts' first two numbers; the walk through the party's start and end)
WHOLE_PARTY, ALL_OF_IT = 0x7FFE, 0x7FFF
# the folder's variable, the patches, the header's bytes, the routine, its call of what reads the command's numbers, of the
# harm to one creature, of the party's next member (far), and the segment of the scripts' numbers
GAMES = {"Shattered Lands": ("DSUN_SL", gamepatch.PATCHES, 0x5400, 0xA45A, 0xA476, 0xA4B7, 0xA4BE, 0x3781),
         "Wake of the Ravager": ("DSUN_WOTR", ravager.PATCHES, 0x5200, 0xD01E, 0xD02B, 0xD070, 0xD077, 0x3C13)}


def harm(name, whom, how_much, patched=True):
    """[(member, how much)] of the harm done by the command to WHOM, the numbers written over at the first of it."""
    folder, patches, header, routine, reads, hits, walks, numbers = GAMES[name]
    if not os.environ.get(folder):
        raise unittest.SkipTest(folder + " names no game folder")
    with open(os.path.join(os.environ[folder], "DSUN.EXE"), "rb") as f:
        exe = bytearray(f.read())
    for p in patches:
        if p.name.startswith("script_harm"):
            assert exe[p.offset:p.offset + len(p.original)] == p.original, (name, p.name)
            if patched:
                exe[p.offset:p.offset + len(p.original)] = p.replacement

    def near(at):
        return at + 3 + struct.unpack_from("<h", exe, at + 1)[0] - header
    offset, segment = struct.unpack_from("<HH", exe, walks + 1)
    reads, hits, walks = near(reads), near(hits), segment * 16 + offset
    mu = Uc(UC_ARCH_X86, UC_MODE_16)
    mu.mem_map(0, 0x100000)
    mu.mem_write(0, bytes(exe[header:header + 0x60000]))
    mu.mem_write(numbers * 16 + WHOM, struct.pack("<II", whom, how_much))
    mu.mem_write(STACK * 16 + 0x8000, struct.pack("<3H", 0, 0, 0))
    mu.mem_write(STACK * 16 + 0x9C, b"\0\0")        # (the stack's end, for the game's own check)
    done = []

    def played(mu, at, _size, _data):
        if at not in (reads, hits, walks):
            return
        sp = mu.reg_read(r.UC_X86_REG_SP)
        words = struct.unpack("<6H", mu.mem_read(STACK * 16 + sp, 12))
        if at == walks:
            before = words[2]
            mu.reg_write(r.UC_X86_REG_AX, 0 if before == NOBODY else before + 1 if before < 3 else NOBODY)
            mu.reg_write(r.UC_X86_REG_CS, words[1])
        elif at == hits:
            done.append((words[2], words[3]))
            mu.mem_write(numbers * 16 + WHOM, struct.pack("<II", 5, 223))
        mu.reg_write(r.UC_X86_REG_SP, sp + (4 if at == walks else 2))
        mu.reg_write(r.UC_X86_REG_IP, words[0])
    mu.hook_add(UC_HOOK_CODE, played)
    # (the code's segment, from where the game's own routine looks for its table of the two: `mov bx, table`)
    table = exe.index(struct.pack("<II", WHOLE_PARTY, ALL_OF_IT), routine) - header
    code = next(p for p in patches if p.name == "script_harm_kept").original
    segment = (table - struct.unpack_from("<H", code, code.index(b"\xbb") + 1)[0]) >> 4
    for reg, value in ((r.UC_X86_REG_SS, STACK), (r.UC_X86_REG_DS, STACK), (r.UC_X86_REG_SP, 0x8000),
                       (r.UC_X86_REG_CS, segment)):
        mu.reg_write(reg, value)
    mu.emu_start(routine - header, segment * 16, count=5000)
    assert mu.reg_read(r.UC_X86_REG_SP) == 0x8002, name
    return done


@unittest.skipIf(Uc is None, "needs unicorn")
class ScriptHarmTests(unittest.TestCase):
    def test_the_whole_party_loses_the_same(self):
        for name in GAMES:
            with self.subTest(name):
                self.assertEqual(harm(name, WHOLE_PARTY, 50), [(m, 50) for m in range(4)])
                self.assertEqual(harm(name, WHOLE_PARTY, 50, False), [(0, 50)] + [(m, 223) for m in range(1, 4)])

    def test_the_other_ways_are_as_they_were(self):
        for name in GAMES:
            with self.subTest(name):
                self.assertEqual(harm(name, ALL_OF_IT, 50), harm(name, ALL_OF_IT, 50, False))


if __name__ == "__main__":
    unittest.main()
