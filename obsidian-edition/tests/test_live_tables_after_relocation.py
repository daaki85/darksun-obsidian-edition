"""A previous save's flags and numbers must stay untouched after the live tables move."""
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dsloader import game, journal, ravlog
from dsloader.guestmem import GuestMemory
from test_guestmem import FakeProcess


class RelocatedTablesTests(unittest.TestCase):
    """(unittest, not pytest: the Windows job runs the suite without pytest)"""

    def test_shattered_lands(self):
        relocated_flags_and_journal(False, 0x3781)

    def test_wake_of_the_ravager(self):
        relocated_flags_and_journal(True, 0x3C13)


def relocated_flags_and_journal(ravager, money_segment):
    proc = FakeProcess(1 << 20)
    guest = GuestMemory(proc, 0, len(proc.mem))
    load = 0x300
    ravlog.restore_layout()
    try:
        if ravager:
            ravlog.apply_layout()
        gd = game.GameData(guest, load + game.DGROUP)
        live = (load + money_segment) * 16
        for field in (game.FLAGS_PTR, game.NUMBERS_PTR):
            proc.write(gd.ds * 16 + field, struct.pack("<HH", 0, 0x9000))
        proc.write(live + 0x34B, struct.pack("<HH", 0x10, 0x7000))
        proc.write(live + 0x347, struct.pack("<HH", 0x20, 0x8000))
        gd.set_flag(801)
        assert gd.flag(801)
        assert guest.read(0x70010 + 100, 1) == b"\x02"
        assert journal.write_head(gd, 0x12345678)
        assert guest.read(0x80020 + 396, 4) == bytes.fromhex("78563412")
        proc.write(live + 0x347, bytes(8))
        assert not gd.flags_ready()
        assert journal.read_head(gd) is None
        assert not journal.write_head(gd, 10)
        assert guest.read(0x90000, 400) == bytes(400)
    finally:
        ravlog.restore_layout()


if __name__ == "__main__":
    unittest.main()
