"""The title menu putting the leader's number back to the first member (gamepatch's title_leader), run in an emulator
from the games' own files: RESTART left the last party's leader, and a new party with nobody in that slot stood still
as its game began, its memory list written over (Shattered Lands), or had nobody on the map (Wake of the Ravager). A leader chosen as
the new party is made stays, and one who isn't there gives way to somebody who is (first_leader)."""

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

SL_EXE = os.environ.get("DSUN_EXE") or "/tmp/playtest/inst/DSUN.EXE"
WOTR_EXE = os.path.join(os.environ.get("DSUN_WOTR") or "/tmp/playtest/rav", "DSUN.EXE")
CS, SS = 0x6000, 0x4000
LEADER = 0x369  # (in the leader's segment)
FRAME = 0x8000


def title(code, start, jne, window_seg, leader_seg, window, argument):
    """The title menu's routine from its window's far pointer, WINDOW, just made (START), to its test of it (JNE), its
    argument ARGUMENT: (the leader's number after it, a third member's before; whether it took the window as opened)."""
    mu = Uc(UC_ARCH_X86, UC_MODE_16)
    mu.mem_map(0, 0x110000)
    length = jne - start
    mu.mem_write(CS * 16, code[start:jne + 0x10])
    # (the game's loader turns the segments' numbers into addresses; here the numbers are the addresses)
    mu.mem_write(leader_seg * 16 + LEADER, b"\x03\x00")
    mu.mem_write(SS * 16 + FRAME + 6, struct.pack("<H", argument))
    # (Shattered Lands' routine has its argument in SI, the sequel's keeps SI for its caller)
    for reg, value in ((r.UC_X86_REG_CS, CS), (r.UC_X86_REG_SS, SS), (r.UC_X86_REG_SP, FRAME - 0x20),
                       (r.UC_X86_REG_BP, FRAME), (r.UC_X86_REG_SI, argument), (r.UC_X86_REG_DI, 0x1234),
                       (r.UC_X86_REG_AX, window[0]), (r.UC_X86_REG_DX, window[1])):
        mu.reg_write(reg, value)
    refused, opened = CS * 16 + length + 2, CS * 16 + length + 2 + 9  # (after the "jne", and where it goes)
    seen = []

    def step(uc, address, size, _):
        if address in (refused, opened):
            seen.append(address == opened)
            uc.emu_stop()
    mu.hook_add(UC_HOOK_CODE, step)
    mu.emu_start(CS * 16, CS * 16 + length + 0x10, count=40)
    assert struct.unpack("<HH", mu.mem_read(window_seg * 16, 4)) == window
    assert mu.reg_read(r.UC_X86_REG_DI) == 0x1234 and mu.reg_read(r.UC_X86_REG_BP) == FRAME
    assert mu.reg_read(r.UC_X86_REG_SP) <= FRAME - 4  # (its own words stay below its frame's)
    return struct.unpack("<H", mu.mem_read(leader_seg * 16 + LEADER, 2))[0], seen[0]


RECORDS = 0x7000  # (a segment for the four members' records)


def left(code, patch, filled, leader):
    """CREATE CHARACTERS' loop over the four records as the screen is left, FILLED of them (a member number: its status)
    with LEADER leading: (the leader after it, each filled member's status)."""
    size, records, status = patch.replacement[0x1C], struct.unpack_from("<H", patch.original, 9)[0], patch.original[-8]
    below = struct.unpack_from("<H", patch.replacement, 4)[0]
    data = 0x5000
    mu = Uc(UC_ARCH_X86, UC_MODE_16)
    mu.mem_map(0, 0x110000)
    length = len(patch.original)
    mu.mem_write(CS * 16, code[patch.offset:patch.offset + length])
    mu.mem_write(data * 16 + records, struct.pack("<HH", 0x123, RECORDS))
    mu.mem_write((data - below) * 16 + LEADER, struct.pack("<H", leader))
    place = RECORDS * 16 + 0x123
    for member, state in filled.items():
        mu.mem_write(place + member * size + 6, b"\x07\x00")
        mu.mem_write(place + member * size + status, bytes([state]))
    for reg, value in ((r.UC_X86_REG_CS, CS), (r.UC_X86_REG_SS, SS), (r.UC_X86_REG_SP, FRAME), (r.UC_X86_REG_DS, data),
                       (r.UC_X86_REG_BP, FRAME), (r.UC_X86_REG_SI, 0x55), (r.UC_X86_REG_DI, 0x1234)):
        mu.reg_write(reg, value)
    mu.emu_start(CS * 16, CS * 16 + length, count=400)
    assert mu.reg_read(r.UC_X86_REG_IP) == length and mu.reg_read(r.UC_X86_REG_SP) == FRAME
    assert mu.reg_read(r.UC_X86_REG_DI) == 0x1234 and mu.reg_read(r.UC_X86_REG_DS) == data
    if code[patch.offset] == 0x56:  # (ours keeps SI: the first of the two routines doesn't save its caller's)
        assert mu.reg_read(r.UC_X86_REG_SI) == 0x55
    for member in set(range(4)) - set(filled):
        assert not any(mu.mem_read(place + member * size, size))
    return (struct.unpack("<H", mu.mem_read((data - below) * 16 + LEADER, 2))[0],
            {member: mu.mem_read(place + member * size + status, 1)[0] for member in filled})


class Titles:
    path, patches, size = "", (), 0
    start = jne = window_seg = leader_seg = 0

    def setUp(self):
        with open(self.path, "rb") as f:
            self.game = f.read()
        self.ours = gamepatch.patched(self.game, patches=self.patches, size=self.size)

    def run_title(self, code, window, argument):
        return title(code, self.start, self.jne, self.window_seg, self.leader_seg, window, argument)

    def test_the_game_left_the_leader(self):
        for argument in (0, 1):
            self.assertEqual(self.run_title(self.game, (0x10, 0x5000), argument), (3, True))

    def test_the_first_member_leads_after_a_restart(self):
        for window in ((0x10, 0x5000), (0, 0x5000), (4, 0)):
            self.assertEqual(self.run_title(self.ours, window, 1), (0, True), window)

    def test_the_leader_chosen_for_the_new_party_stays(self):
        """The menu opens again after CREATE CHARACTERS (a second member as leader had nobody on the map)."""
        for window in ((0x10, 0x5000), (0, 0x5000), (4, 0)):
            self.assertEqual(self.run_title(self.ours, window, 0), (3, True), window)

    def test_a_window_that_did_not_open_is_still_told(self):
        for code in (self.game, self.ours):
            for argument in (0, 1):
                self.assertFalse(self.run_title(code, (0, 0), argument)[1])

    def test_somebody_who_is_there_leads_the_new_party(self):
        """CREATE CHARACTERS left (RETURN or Esc) with the first place empty, or the chosen leader dropped again."""
        ways = [p for p in self.patches if p.name.startswith("first_leader")]
        self.assertEqual(len(ways), 2)
        for patch in ways:
            self.assertEqual(self.game[patch.offset:patch.offset + len(patch.original)], patch.original)
            for places in range(16):
                filled = {m: (0, 1, 3, 0x80)[(m + places) % 4] for m in range(4) if places >> m & 1}
                states = {m: state or 1 for m, state in filled.items()}
                for leader in range(4):
                    after = next((m % 4 for m in range(leader, leader + 4) if m % 4 in filled), leader)
                    self.assertEqual(left(self.game, patch, filled, leader), (leader, states))
                    self.assertEqual(left(self.ours, patch, filled, leader), (after, states), (patch.name, filled, leader))

    def test_the_segments_words_stay_in_place(self):
        """The game's overlay loader writes an address over the words it knows of, wherever they are."""
        patch = next(p for p in self.patches if p.name == "title_leader")
        for at in (self.jne - 11, self.jne - 25):
            if patch.offset <= at < patch.offset + len(patch.original):
                self.assertEqual(struct.unpack_from("<H", self.game, at)[0], self.window_seg)
                self.assertIn(self.ours[at - 1], (0x68, 0xB8, 0xBB))  # (push, mov ax, mov bx)
                self.assertIn(struct.unpack_from("<H", self.ours, at)[0], (self.window_seg, self.leader_seg))


@unittest.skipUnless(Uc and os.path.exists(SL_EXE), "needs unicorn and the game's DSUN.EXE")
class ShatteredLands(Titles, unittest.TestCase):
    path, patches, size = SL_EXE, gamepatch.PATCHES, gamepatch.GOG_SIZE
    start, jne, window_seg, leader_seg = 0x77F87, 0x77FA4, 0x398, 0x2C0


@unittest.skipUnless(Uc and os.path.exists(WOTR_EXE), "needs unicorn and Wake of the Ravager's DSUN.EXE")
class Wake(Titles, unittest.TestCase):
    path, patches, size = WOTR_EXE, ravager.PATCHES, ravager.WOTR_SIZE
    start, jne, window_seg, leader_seg = 0x815D3, 0x815F0, 0x3B8, 0x2E8


if __name__ == "__main__":
    unittest.main()
