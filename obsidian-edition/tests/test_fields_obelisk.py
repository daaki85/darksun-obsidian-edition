import struct
import unittest
from unittest.mock import Mock

from dsloader import sprites, storyitems


class FieldsObelisk(unittest.TestCase):
    def test_saved_frame_follows_the_gem_only(self):
        gd = Mock(ds=0x2000)
        gd.region.return_value = 0x26
        gd.flags_ready.return_value = True
        gd.things_of.return_value = [21]
        at = gd.ds * 16 + sprites.MAP_ENTRIES + 21 * sprites.MAP_ENTRY_SIZE
        rec = bytearray(32)
        rec[0] = 0x18
        struct.pack_into("<HH", rec, 24, 1534, 1346)
        for frame, gem in ((1, False), (0, True), (0, False), (1, True)):
            rec[17] = frame
            gd.guest.read.return_value = bytes(rec)
            gd.flag.return_value = gem
            gd.guest.write.reset_mock()
            storyitems.fields_obelisk(gd)
            gd.things_of.assert_called_with(1346)
            gd.flag.assert_called_with(348)
            if frame != gem:
                gd.guest.write.assert_any_call(at + 23, bytes([1 - int(gem)]))
                gd.guest.write.assert_any_call(at, b"\x19")
                self.assertEqual(gd.guest.write.call_count, 2)
            else:
                gd.guest.write.assert_not_called()
        gd.guest.write.reset_mock()
        rec[17] = 0
        gd.guest.read.return_value = bytes(rec)
        gd.region.return_value = 0x25
        storyitems.fields_obelisk(gd)
        gd.region.return_value = 0x26
        gd.flags_ready.return_value = False
        storyitems.fields_obelisk(gd)
        gd.guest.write.assert_not_called()
