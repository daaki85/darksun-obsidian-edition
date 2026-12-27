"""An empty expansion of --ravager "$folder" must never select Shattered Lands."""

import io
import os
import sys
import unittest
from contextlib import redirect_stderr
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import __main__ as cli, launch, ravager, unblock


class RavagerFolderTests(unittest.TestCase):
    def test_empty_ravager_argument_with_only_shattered_lands_available(self):
        with patch.object(unblock, "unblock"), \
                patch.object(launch, "load_settings", return_value={"game_dir": "sl"}), \
                patch.object(launch, "find_game_dir", return_value="sl"), \
                patch.object(ravager, "find_dir", return_value=None), \
                patch.object(cli, "_remember"), \
                patch.object(launch, "launch", side_effect=launch.LaunchError("unexpected start")) as start, \
                redirect_stderr(io.StringIO()):
            status = cli.main(["launch", "--ravager", ""])
            start.assert_not_called()
            self.assertNotEqual(status, 0)

    def test_shattered_lands_folder_beside_ravagers(self):
        """--game-dir with --ravager says where Shattered Lands is: remembered, or refused when it isn't there."""
        for there in (True, False):
            with self.subTest(there), \
                    patch.object(launch, "load_settings", return_value={}), \
                    patch.object(ravager, "find_dir", return_value="wake"), \
                    patch.object(launch, "is_sl_dir", return_value=there), \
                    patch.object(launch, "why_not_sl", return_value="sl isn't Shattered Lands"), \
                    patch.object(launch, "update_settings") as kept:
                args = cli.argparse.Namespace(ravager="wake", game_dir="sl")
                if there:
                    self.assertEqual(cli._ravager_dir(args), "wake")
                    kept.assert_called_once_with({"game_dir": os.path.abspath("sl")})
                else:
                    with self.assertRaisesRegex(cli.CliError, "sl isn't"):
                        cli._ravager_dir(args)
                    kept.assert_not_called()
