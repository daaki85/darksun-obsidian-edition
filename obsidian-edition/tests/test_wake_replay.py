"""Wake of the Ravager played a second time from the same Loader window: its copies are made as the first time."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import game, prepcache, ravager, ravlog


class SecondPlay(unittest.TestCase):
    def test_the_copies_are_written_with_shattered_lands_offsets(self):
        # The sequel's writers map game.py's offsets with creature_field, so the sequel's own would be mapped twice.
        ravlog.restore_layout()
        first = game.CREATURE_SIDE, game.CREATURE_NAME, game.SHEET_LEVELS
        self.addCleanup(ravlog.restore_layout)
        ravlog.apply_layout()  # (what its dice log does while the game runs, and leaves so)
        self.assertNotEqual(game.CREATURE_SIDE, first[0])
        seen = []

        def built(*_):
            seen.append((game.CREATURE_SIDE, game.CREATURE_NAME, game.SHEET_LEVELS))
            raise ravager.RavagerError("enough")
        with tempfile.TemporaryDirectory() as tmp, patch.object(prepcache, "built", built):
            self.assertEqual(ravager.prepare(tmp, tmp, {}), "enough")
        self.assertEqual(seen, [first])


if __name__ == "__main__":
    unittest.main()
