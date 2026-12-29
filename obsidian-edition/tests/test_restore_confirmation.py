"""Confirming or declining replacement of an occupied slot in the Loader."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from dsloader import namedsaves, ravager

try:
    import tkinter  # noqa: F401  (the only thing allowed to be missing: the viewer's own imports must not hide)
except ImportError:  # no tkinter in this Python
    viewer = None
else:
    from dsloader import viewer
from test_core import build_gff
from test_namedsaves import earlier, save


def ravager_save(name):
    return build_gff({("SAVE", 5): bytes(4 * ravager.CREATURE_SIZE), ravager.SHEETS_CHUNK: bytes(ravager.SHEETS_COUNT * ravager.SHEET_SIZE),
                      namedsaves.NAME_CHUNK: name.encode() + b"\0"})


@unittest.skipIf(viewer is None, "needs tkinter")
class RestoreConfirmationTests(unittest.TestCase):
    def test_occupied_slot(self):
        for game, make_save in (("SL", save), ("Ravager", ravager_save)):
            for accept in (False, True):
                with self.subTest(game=game, accept=accept), tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    named = root / "named"
                    named_ravager = root / "named-ravager"
                    source = root / "source.SAV"
                    source.write_bytes(make_save("Incoming"))
                    sl, rav = root / "SL", root / "Ravager"
                    sl.mkdir()
                    rav.mkdir()
                    slot = (sl if game == "SL" else rav) / "SAVB03.SAV"
                    old = make_save("Original")
                    slot.write_bytes(old)
                    window = Mock()
                    window._saves_game_dir.return_value = str(sl)
                    window._wotr_saves_dir.return_value = str(rav)
                    with patch.multiple(namedsaves, NAMED=str(named), NAMED_WOTR=str(named_ravager)), \
                            patch.object(viewer.filedialog, "askopenfilename", return_value=str(source)), \
                            patch.object(viewer.simpledialog, "askstring", return_value="2-3"), \
                            patch.object(viewer.messagebox, "askyesno", return_value=accept) as confirm:
                        viewer.Viewer.restore_save(window)
                    confirm.assert_called_once()
                    self.assertIn('Page 2 slot 3 has "Original"', confirm.call_args.args[1])
                    backups = {folder: earlier(folder) for folder in (named, named_ravager)}
                    if accept:
                        dest = named if game == "SL" else named_ravager
                        self.assertEqual(backups, {named: {}, named_ravager: {}, dest: {"Page 2 slot 03 - Original.SAV": old}})
                        self.assertEqual(slot.read_bytes(), source.read_bytes())
                    else:
                        self.assertEqual(backups, {named: {}, named_ravager: {}})
                        self.assertEqual(slot.read_bytes(), old)
