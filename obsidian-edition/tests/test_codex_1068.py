"""Codex #1068: undone_on_error puts a two-byte list head back whole when the old bytes were read
short (no write made then) or the process's write failed part way (put back whole), and still
leaves out a refusal made before anything was written."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import guestmem
from dsloader.process import ProcessError

HEAD, BAG = 0x100, 0x200  # (the guard's list head, then the thief's backpack slot)


class Guest:
    def __init__(self):
        self.mem = bytearray(0x400)
        self.mem[HEAD:HEAD + 2] = (80).to_bytes(2, "little")
        self.short_read_at = self.partial_write_at = self.refuse_at = None

    def read(self, addr, n):
        if addr == self.short_read_at:
            self.short_read_at = None
            n = 1
        return bytes(self.mem[addr:addr + n])

    def write(self, addr, data):
        if addr == self.refuse_at:
            raise guestmem.WriteRefused("refused")
        if addr == self.partial_write_at:
            self.partial_write_at = None
            self.mem[addr] = data[0]
            raise ProcessError("write failed part way")
        self.mem[addr:addr + len(data)] = data


def move(guest):
    with guestmem.undone_on_error(guest):
        guest.write(HEAD, (300).to_bytes(2, "little"))
        guest.write(BAG, b"\x50\x00")


class Rollback(unittest.TestCase):
    def head(self, guest):
        return int.from_bytes(guest.mem[HEAD:HEAD + 2], "little")

    def test_short_read_of_the_head(self):
        guest = Guest()
        guest.short_read_at, guest.refuse_at = HEAD, BAG
        with self.assertRaises(ProcessError):
            move(guest)
        self.assertEqual(self.head(guest), 80)

    def test_head_written_part_way(self):
        guest = Guest()
        guest.partial_write_at = HEAD
        with self.assertRaises(ProcessError):
            move(guest)
        self.assertEqual(self.head(guest), 80)

    def test_an_ordinary_refusal(self):
        guest = Guest()
        guest.refuse_at = BAG
        with self.assertRaises(guestmem.WriteRefused):
            move(guest)
        self.assertEqual((self.head(guest), guest.mem[BAG]), (80, 0))

    def test_a_refusal_first_puts_nothing_back(self):
        guest = Guest()
        guest.refuse_at = HEAD
        writes = []
        real = guest.write
        guest.write = lambda a, d: (writes.append(a), real(a, d))[1]
        with self.assertRaises(guestmem.WriteRefused):
            move(guest)
        self.assertEqual(writes, [HEAD])  # (the refused one only: no put-back of what wasn't written)


if __name__ == "__main__":
    unittest.main()
