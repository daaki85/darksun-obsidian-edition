"""The Effects screen without READ LANG. in Recompiled's wide view (dsloader.widesheet._ef_wide): the Loader sets
the helper's EF_WIDE byte, DSCLOG's +307 and DSCLOG2's +2079 (its read-only view made writable for that byte
alone), once for a wide game, and nothing for a game the wide view isn't on for, nor for a sequel helper whose
header doesn't reach +2079 (header_holds: an older DSCLOG2's code may lie there)."""
import struct
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsloader import dicelog, ravlog, widesheet  # noqa: E402

HDR = 0x1000


class Guest:
    def __init__(self):
        self.memory = bytearray(0x2000)
        self.writes = 0

    def read(self, at: int, n: int) -> bytes:
        return bytes(self.memory[at:at + n])

    def write(self, at: int, data: bytes) -> None:
        self.memory[at:at + len(data)] = data
        self.writes += 1


class Log:
    header_holds = dicelog.DiceLog.header_holds

    def __init__(self, guest):
        self.guest, self.tsr_hdr = guest, HDR


class RavLog(Log):
    header_holds = ravlog.RavDiceLog.header_holds


class EfWideTests(unittest.TestCase):
    def test_shattered_lands(self):
        guest = Guest()
        widesheet._ef_wide(Log(guest))
        self.assertEqual(guest.memory[HDR + 307], 1)
        widesheet._ef_wide(Log(guest))
        self.assertEqual(guest.writes, 1)  # (set once: not written again each pass)

    def test_sequel(self):
        guest = Guest()
        guest.memory[HDR + ravlog.HDR_LEN:HDR + ravlog.HDR_LEN + 2] = struct.pack("<H", ravlog.SH_EF_WIDE + 1)
        view = ravlog.ReadOnlyGuest(guest)
        with mock.patch.object(dicelog, "TSR_EF_WIDE", ravlog.SH_EF_WIDE):
            widesheet._ef_wide(RavLog(view))
        self.assertEqual(guest.memory[HDR + 2079], 1)
        self.assertEqual(view.writable, [(HDR + 2079, 1)])
        self.assertEqual(view.dropped, 0)

    def test_older_sequel_helper(self):
        guest = Guest()  # (HDR_LEN 0: a helper from before the header grew)
        view = ravlog.ReadOnlyGuest(guest)
        with mock.patch.object(dicelog, "TSR_EF_WIDE", ravlog.SH_EF_WIDE):
            widesheet._ef_wide(RavLog(view))
        self.assertEqual(guest.memory[HDR + 2079], 0)
        self.assertEqual(view.writable, [])

    def test_not_attached(self):
        log = Log(Guest())
        log.tsr_hdr = None
        widesheet._ef_wide(log)
        self.assertEqual(log.guest.writes, 0)

    def test_only_a_wide_game(self):
        """publish (where _ef_wide is called) does nothing with the wide view off: no session."""
        guest = Guest()
        log = Log(guest)
        log.game = object()
        with mock.patch.object(widesheet, "_session", None):
            widesheet.publish(log)
        self.assertEqual(guest.memory[HDR + 307], 0)


if __name__ == "__main__":
    unittest.main()
