"""Codex's #1049: a game restarted in the same DOSBox (the dice log attached again to a new DSCLOG at the same
header) kept the last game's Shadows and Ghosts, which write only what differs from what they last wrote: the new
helper's switches and tables, left 0, were never set, so no shadows, and an invisible member drawn solid. Now
attach makes both afresh, as it makes the dust and the rings. The sequel's log is a DiceLog (its own ghosts made
again in its attach, ravlog), so its shadows are made afresh the same way."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import dicelog, game, ghost, shadows  # noqa: E402
from test_dicelog import DS, make_game  # noqa: E402


def attachable(log):
    m = log.guest.mem
    m[log.rand_addr:log.rand_addr + 2] = dicelog.RAND_PATCHED
    m[DS * 16 + game.BORLAND_SIG_OFFSET:DS * 16 + game.BORLAND_SIG_OFFSET + len(game.BORLAND_SIG)] = game.BORLAND_SIG


class ReattachTests(unittest.TestCase):
    def test_shadows_switched_on_again_in_a_new_helper(self):
        log = make_game()
        attachable(log)
        on_at = lambda: log.tsr_hdr + shadows.TSR_ON
        base = log.tsr_hdr - struct.unpack_from("<H", log.guest.mem, log.tsr_hdr + shadows.TSR_HDR_OFF)[0]
        struct.pack_into("<H", log.guest.mem, log.tsr_hdr + shadows.TSR_TABLE, log.tsr_hdr - base + 0x400)  # (the
        # table of who casts a shadow somewhere of its own in the fake helper, not over its header)
        log._shadows.update(log.game, log.tsr_hdr, True, 1.0, needed=True)
        self.assertEqual(struct.unpack_from("<H", log.guest.mem, on_at())[0], 1)
        struct.pack_into("<H", log.guest.mem, on_at(), 0)  # (the restarted game's DSCLOG: its switch 0)
        self.assertEqual(log.attach(), "Dice log attached.")
        log._shadows.update(log.game, log.tsr_hdr, True, 61.0, needed=True)
        self.assertEqual(struct.unpack_from("<H", log.guest.mem, on_at())[0], 1)

    def test_ghosts_made_afresh(self):
        log = make_game()
        attachable(log)
        old_shadows, old_ghosts = log._shadows, log._ghosts
        old_ghosts._on, old_ghosts._table, old_ghosts._written = True, b"\x01" * 65, b"key"
        self.assertEqual(log.attach(), "Dice log attached.")
        self.assertIsNot(log._shadows, old_shadows)
        self.assertIsNot(log._ghosts, old_ghosts)
        self.assertIsInstance(log._ghosts, ghost.Ghosts)
        fresh = ghost.Ghosts()
        self.assertEqual((log._ghosts._on, log._ghosts._table, log._ghosts._written),
                         (fresh._on, fresh._table, fresh._written))


if __name__ == "__main__":
    unittest.main()
