"""The strongest spells of the games' own enemies (dsloader/enemyspells.py): on for everyone, and the Options tab's box."""
import os
import struct
import unittest

from dsloader import areacasts, dicelog, enemyspells, gamepatch, launch, ravager

SL, WOTR = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")
LOAD = 0x1000
HARM = 211


class Guest:
    def __init__(self):
        self.mem, self.writes, self.allowed = bytearray(0x100000), 0, []

    def read(self, at, size):
        return bytes(self.mem[at:at + size])

    def write(self, at, data):
        self.writes += 1
        self.mem[at:at + len(data)] = data

    def allow(self, ranges):
        self.allowed += ranges


class Game:
    load_seg = LOAD

    def __init__(self):
        self.guest = Guest()


def at(place):
    return (LOAD + place.seg) * 16 + place.off


class SwitchTests(unittest.TestCase):
    def test_on_and_off_at_once(self):
        for variant, places in enemyspells.PLACES.items():
            with self.subTest(variant):
                game, switch = Game(), enemyspells.Switch(variant)
                for place in places:
                    game.guest.mem[at(place):at(place) + len(place.never)] = place.never
                switch.update(game, False)
                self.assertEqual(game.guest.writes, 0)
                switch.update(game, True)
                switch.update(game, True)  # (written once)
                self.assertEqual(game.guest.writes, len(places))
                self.assertEqual([game.guest.read(at(p), len(p.on)) for p in places], [p.on for p in places])
                self.assertEqual(game.guest.allowed, [(at(p), len(p.on)) for p in places] if variant == "wotr" else [])
                switch.update(game, False)
                self.assertEqual([game.guest.read(at(p), len(p.on)) for p in places], [p.never for p in places])

    def test_another_table_left_alone(self):
        for variant, places in enemyspells.PLACES.items():
            game = Game()
            for place in places:
                game.guest.mem[at(place):at(place) + len(place.on)] = b"\x07" * len(place.on)
            enemyspells.Switch(variant).update(game, True)
            enemyspells.Switch(variant).update(game, False)
            self.assertEqual(game.guest.writes, 0)

    def test_on_unless_unticked(self):
        self.assertIs(launch.SWITCH_DEFAULTS[enemyspells.SETTING], True)
        for settings, on in (({}, True), ({enemyspells.SETTING: None}, True), ({enemyspells.SETTING: False}, False),
                             ({enemyspells.SETTING: True}, True)):
            self.assertIs(enemyspells.chosen(settings), on)
        log = dicelog.DiceLog(guest=None)
        self.assertIs(log.strong_spells, True)

    def test_harm_left_out(self):
        """Every weight is areacasts'; a touch spell stays out, as these casters step back before they cast."""
        self.assertLessEqual(set(enemyspells.CAST), set(areacasts.WEIGHTS["wotr"]))
        self.assertNotIn(HARM, enemyspells.CAST)


@unittest.skipUnless(SL and WOTR, "needs both games' files")
class FilesTests(unittest.TestCase):
    @staticmethod
    def program(folder):
        with open(os.path.join(folder, "DSUN.EXE"), "rb") as f:
            data = f.read()
        return data, struct.unpack_from("<H", data, 8)[0] * 16

    def test_shattered_lands(self):
        """The game's lists hold the two spells there, and the mod's copy too, its look-up mended."""
        data, header = self.program(SL)
        mended = gamepatch.patched(data)
        for place in enemyspells.PLACES["sl"]:
            offset = header + place.seg * 16 + place.off
            self.assertEqual(data[offset:offset + 2], place.on)
            self.assertEqual(mended[offset:offset + 2], place.on)

    def test_wake(self):
        """The game's weights there are 0, in the mod's copy too, and each spell is on a list of its creatures'."""
        data, header = self.program(WOTR)
        self.assertEqual(struct.unpack_from("<H", data, 0x4B080 + 0x310)[0], enemyspells.WEIGHTS_SEG)
        for place in enemyspells.PLACES["wotr"]:
            offset = header + place.seg * 16 + place.off
            self.assertEqual(data[offset:offset + 1], place.never)
            self.assertFalse([p.name for p in ravager.PATCHES if p.offset <= offset < p.offset + len(p.original)])
        lists, on_lists = header + 16 * struct.unpack_from("<H", data, 0x4B080 + 0x478)[0] + 0x14, set()
        for n in range(1, 13):
            offset, seg = struct.unpack_from("<HH", data, lists + 4 * n)
            spells = struct.unpack_from("<40H", data, header + seg * 16 + offset)
            on_lists |= set(spells[:spells.index(0xFFFF)])
        self.assertLessEqual(set(enemyspells.CAST), on_lists)


if __name__ == "__main__":
    unittest.main()
