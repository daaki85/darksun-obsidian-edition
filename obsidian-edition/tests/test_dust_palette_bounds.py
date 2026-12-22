"""Dust must ignore animated colours and use the current game's palette bounds."""
import unittest

from dsloader import dust, ravlog


class DustPaletteBounds(unittest.TestCase):
    def test_same_palette_across_game_switches(self):
        dac = bytearray(768)
        for i in (15, 16, 31, 32, 223, 224, 255):
            dac[3*i:3*i+3] = bytes((50, 38, 27))
        # The best highlight is outside SL's range. Its runner-up cycles in Wake.
        dac[3*240:3*241] = bytes((57, 50, 44))
        dac[3*17:3*18] = bytes((61, 54, 49))
        data = bytes(dac)
        for wake in (False, True, False):
            with self.subTest(wake=wake):
                table = (dust.light_table(data, ravlog.RED_FIRST, ravlog.RED_LAST,
                                          ravlog.DUST_LEAST, ravlog.DUST_LIGHTER)
                         if wake else dust.light_table(data))
                expected = {32, 223, 224, 255} if wake else {16, 31, 32, 223}
                for i in (15, 16, 31, 32, 223, 224, 255):
                    self.assertEqual(table[i], (240 if wake else 17) if i in expected else 0)
