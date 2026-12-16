"""Codex's #972: a surviving NPC's light, staged in its pack for the death pass, was left there for good when the
first look at its record after the fight read short: the short record failed the alive test and the staging was
forgotten, so the next whole look never took the light back. Now a short read keeps it for the next look. Both
games' layouts."""

import os
import struct
import sys
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, npclights, ravlog  # noqa: E402

PICTURE, NAME = 77, b"Templar\0".ljust(16, b"\0")


def torch():
    data = bytearray(game.ITEM_SIZE)
    struct.pack_into("<h", data, 0, -PICTURE)
    return bytes(data)


class StagedLightShortReadTests(unittest.TestCase):
    def unlinked(self, sequel, short_first):
        ravlog.restore_layout()
        if sequel:
            ravlog.apply_layout()
        self.addCleanup(ravlog.restore_layout)
        record = bytearray(game.CREATURE_SIZE)
        struct.pack_into("<h", record, 0, 10)  # (alive at 10 HP)
        record[game.CREATURE_NAME:game.CREATURE_NAME + 16] = NAME
        reads = [bytes(record[:-1])] if short_first else []
        gd = Mock()
        gd.staged_npc_lights = {(41, 17, 12): (80, PICTURE, NAME)}
        gd.region.return_value = 41
        gd.in_combat.return_value = False
        gd.creature.side_effect = lambda owner: reads.pop(0) if reads else bytes(record)
        gd._worn.return_value = [(42, torch(), None), (80, torch(), None)]  # (42 its own, 80 the staged one)
        with patch.object(npclights.ring, "held", return_value=set()), \
                patch.object(npclights.ring, "unlink", return_value=True) as unlink:
            npclights.give_loot(gd, sequel, enabled=False)
            npclights.give_loot(gd, sequel, enabled=False)
        return [c.args[2] for c in unlink.call_args_list], gd.staged_npc_lights

    def test_short_read_retried(self):
        for sequel in (False, True):
            for short_first in (False, True):
                with self.subTest(sequel=sequel, short_first=short_first):
                    self.assertEqual(self.unlinked(sequel, short_first), ([80], {}))


if __name__ == "__main__":
    unittest.main()
